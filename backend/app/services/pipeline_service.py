import re
from datetime import datetime, timezone
from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import UploadFile

from app.services.evidence_service import EvidenceService
from app.services.forensics_service import ForensicsService
from app.services.graph_service import KnowledgeGraphService
from app.services.timeline_service import TimelineService
from app.services.custody_service import ChainOfCustodyService
from app.forensics.entity_extractor import EntityExtractionEngine
from app.schemas.graph import EntityCreate, RelationshipCreate
from app.schemas.timeline import TimelineEventCreate
from app.schemas.evidence import EvidenceOut
from app.schemas.forensics import ForensicsReportOut
from app.core.logging import logger


class PipelineService:
    """
    Automated Multi-Modal AI Forensic Pipeline.
    Orchestrates: Ingest -> Forensic Scan -> NER Extraction -> Knowledge Graph Linker -> Timeline Sequencer.
    """

    def __init__(self, session: AsyncSession):
        self.session = session
        self.evidence_service = EvidenceService(session)
        self.forensics_service = ForensicsService(session)
        self.graph_service = KnowledgeGraphService(session)
        self.timeline_service = TimelineService(session)
        self.custody_service = ChainOfCustodyService(session)

    async def execute_full_pipeline(
        self,
        case_id: str,
        upload_file: UploadFile,
        title: str = "",
        description: str = "",
        source_origin: str = "Digital Ingest",
        actor_name: str = "Lead Forensic Examiner",
    ) -> Dict[str, Any]:
        # Step 1: Ingest and seal SHA-256 in Chain of Custody
        evidence_out: EvidenceOut = await self.evidence_service.ingest_file(
            case_id=case_id,
            upload_file=upload_file,
            title=title,
            description=description,
            source_origin=source_origin,
            actor_name=actor_name,
        )

        # Step 2: Run Forensics (Image ELA/Noise/EXIF or PDF OCR/Clauses)
        forensic_report: ForensicsReportOut = await self.forensics_service.run_forensic_analysis(
            evidence_id=evidence_out.id,
            actor_name=actor_name,
        )

        # Step 3: Extract Entities & Relationships
        text_corpus = f"{evidence_out.title} {evidence_out.description}\n"
        if forensic_report.document:
            text_corpus += f" {forensic_report.document.extracted_text_preview}"
        if forensic_report.exif:
            text_corpus += f" Camera: {forensic_report.exif.camera_make} {forensic_report.exif.camera_model} Software: {forensic_report.exif.software}"

        raw_entities = EntityExtractionEngine.extract_all_entities(text_corpus, source_evidence_id=evidence_out.id)
        created_entities = []
        for ent in raw_entities:
            entity_obj = await self.graph_service.add_entity(
                EntityCreate(
                    case_id=case_id,
                    name=ent["name"],
                    entity_type=ent["entity_type"],
                    category=ent["category"],
                    role_description=ent["role_description"],
                    confidence_score=ent["confidence_score"],
                    source_evidence_ids=ent["source_evidence_ids"],
                    metadata_payload=ent["metadata_payload"],
                )
            )
            created_entities.append(entity_obj)

        # Link co-occurring entities in the document
        if len(created_entities) >= 2:
            for i in range(len(created_entities) - 1):
                e1 = created_entities[i]
                e2 = created_entities[i + 1]
                if e1.id != e2.id:
                    await self.graph_service.add_relationship(
                        RelationshipCreate(
                            case_id=case_id,
                            source_entity_id=e1.id,
                            target_entity_id=e2.id,
                            relation_type="CO_OCCURRENCE",
                            description=f"Identified together in {evidence_out.evidence_number}",
                            weight=1.0,
                            confidence_score=0.90,
                            source_evidence_ids=[evidence_out.id],
                        )
                    )

        # Step 4: Extract and Sequence Timeline Events
        # Check EXIF timestamp
        if forensic_report.exif and forensic_report.exif.original_datetime:
            try:
                dt = forensic_report.exif.original_datetime
                if isinstance(dt, str):
                    dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
                loc = None
                if forensic_report.exif.gps and forensic_report.exif.gps.address_resolved:
                    loc = forensic_report.exif.gps.address_resolved

                await self.timeline_service.add_event(
                    TimelineEventCreate(
                        case_id=case_id,
                        evidence_id=evidence_out.id,
                        event_timestamp=dt,
                        title=f"Media Capture: {evidence_out.title}",
                        description=f"EXIF Hardware signature: {forensic_report.exif.camera_make or 'Device'}",
                        category="MEDIA_CREATION",
                        location=loc,
                        actor_names=[e.name for e in created_entities if e.entity_type == "PERSON"],
                        confidence_score=0.95,
                        source_label=evidence_out.evidence_number,
                    )
                )
            except Exception as e:
                logger.warning(f"Could not parse EXIF timeline timestamp: {e}")

        # Check document creation date
        if forensic_report.document and forensic_report.document.clauses:
            for clause in forensic_report.document.clauses[:3]:
                await self.timeline_service.add_event(
                    TimelineEventCreate(
                        case_id=case_id,
                        evidence_id=evidence_out.id,
                        event_timestamp=evidence_out.created_at,
                        title=clause.title,
                        description=clause.text_snippet[:200],
                        category="FILING",
                        location="Document Record",
                        actor_names=[e.name for e in created_entities if e.entity_type == "PERSON"][:2],
                        confidence_score=0.92,
                        source_label=evidence_out.evidence_number,
                    )
                )

        # Run conflict detector on timeline
        await self.timeline_service.detect_temporal_conflicts(case_id)

        # Log pipeline completion
        await self.custody_service.log_custody_event(
            evidence_id=evidence_out.id,
            action="PIPELINE_COMPLETE",
            actor_name=actor_name,
            notes=f"AI Pipeline completed. Extracted {len(created_entities)} entities, updated Knowledge Graph & Timeline.",
        )

        return {
            "evidence": evidence_out,
            "forensics": forensic_report,
            "entities_extracted": len(created_entities),
            "pipeline_status": "SUCCESS",
        }
