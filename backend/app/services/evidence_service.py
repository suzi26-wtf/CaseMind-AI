import os
import uuid
import mimetypes
from pathlib import Path
from typing import List, Optional, Dict, Any, BinaryIO
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import UploadFile

from app.models.evidence import Evidence
from app.repositories.evidence_repository import EvidenceRepository
from app.repositories.case_repository import CaseRepository
from app.services.custody_service import ChainOfCustodyService
from app.schemas.evidence import EvidenceOut, EvidenceCreate
from app.schemas.custody import CustodyLogOut
from app.core.exceptions import NotFoundException
from app.core.config import settings
from app.core.logging import logger


class EvidenceService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = EvidenceRepository(session)
        self.case_repo = CaseRepository(session)
        self.custody_service = ChainOfCustodyService(session)

    @staticmethod
    def determine_file_type(mime_type: str, filename: str) -> str:
        lower = filename.lower()
        if mime_type.startswith("image/") or lower.endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff")):
            return "IMAGE"
        elif mime_type == "application/pdf" or lower.endswith(".pdf"):
            return "PDF"
        elif lower.endswith((".docx", ".doc", ".xlsx", ".xls", ".pptx", ".csv", ".json", ".md")):
            return "DOCUMENT"
        elif mime_type.startswith("text/") or lower.endswith(".txt"):
            return "TEXT"
        return "OTHER"

    async def ingest_file(
        self,
        case_id: str,
        upload_file: UploadFile,
        title: Optional[str] = None,
        description: str = "",
        source_origin: str = "Digital Ingest",
        actor_name: str = "Evidence Officer",
        actor_id: Optional[str] = None,
    ) -> EvidenceOut:
        case = await self.case_repo.get(case_id)
        if not case:
            raise NotFoundException("Case", case_id)

        # Generate unique stored filename
        orig_filename = upload_file.filename or "evidence.bin"
        ext = Path(orig_filename).suffix
        unique_name = f"evd_{uuid.uuid4().hex[:10]}{ext}"
        target_path = settings.UPLOAD_DIR / unique_name

        # Save file to disk
        content = await upload_file.read()
        with open(target_path, "wb") as f:
            f.write(content)

        file_size = len(content)
        mime_type, _ = mimetypes.guess_type(orig_filename)
        mime_type = mime_type or upload_file.content_type or "application/octet-stream"
        file_type = self.determine_file_type(mime_type, orig_filename)

        # Compute initial SHA-256 for immutable Chain of Custody
        sha256_hash = self.custody_service.calculate_sha256(str(target_path))

        # Generate evidence number e.g. EVD-2026-001
        ev_short = uuid.uuid4().hex[:4].upper()
        evidence_number = f"EVD-2026-{ev_short}"
        display_title = title or orig_filename

        evidence_obj = Evidence(
            case_id=case_id,
            evidence_number=evidence_number,
            title=display_title,
            description=description,
            original_filename=orig_filename,
            stored_filename=unique_name,
            file_path=str(target_path),
            file_type=file_type,
            mime_type=mime_type,
            file_size_bytes=file_size,
            sha256_hash=sha256_hash,
            source_origin=source_origin,
            status="PENDING",
            integrity_status="VERIFIED",
            uploaded_by_id=actor_id,
            metadata_extracted={},
        )

        created = await self.repo.create(evidence_obj)

        # Log initial INTAKE event in Chain of Custody ledger
        await self.custody_service.log_custody_event(
            evidence_id=created.id,
            action="INTAKE",
            actor_name=actor_name,
            actor_id=actor_id,
            notes=f"Evidence ingested from {source_origin}. Initial SHA-256 sealed: {sha256_hash}",
            recorded_sha256=sha256_hash,
        )

        logger.info(f"Evidence {created.evidence_number} successfully ingested into Case {case_id}")
        return await self.get_evidence(created.id)

    async def get_evidence(self, evidence_id: str) -> EvidenceOut:
        ev = await self.repo.get_with_custody(evidence_id)
        if not ev:
            raise NotFoundException("Evidence", evidence_id)
        return self._to_evidence_out(ev)

    async def list_by_case(self, case_id: str) -> List[EvidenceOut]:
        items = await self.repo.list_by_case(case_id)
        return [self._to_evidence_out(ev) for ev in items]

    async def delete_evidence(self, evidence_id: str) -> bool:
        ev = await self.repo.get(evidence_id)
        if not ev:
            raise NotFoundException("Evidence", evidence_id)
        # Attempt to delete file on disk if exists
        try:
            if os.path.exists(ev.file_path):
                os.remove(ev.file_path)
        except Exception as e:
            logger.warning(f"Could not remove evidence file from disk: {e}")
        return await self.repo.delete(evidence_id)

    def _to_evidence_out(self, ev: Evidence) -> EvidenceOut:
        custody_list = [
            CustodyLogOut.model_validate(c) for c in (ev.custody_logs if hasattr(ev, "custody_logs") and ev.custody_logs else [])
        ]
        return EvidenceOut(
            id=ev.id,
            case_id=ev.case_id,
            evidence_number=ev.evidence_number,
            title=ev.title,
            description=ev.description,
            original_filename=ev.original_filename,
            stored_filename=ev.stored_filename,
            file_type=ev.file_type,
            mime_type=ev.mime_type,
            file_size_bytes=ev.file_size_bytes,
            sha256_hash=ev.sha256_hash,
            source_origin=ev.source_origin,
            status=ev.status,
            integrity_status=ev.integrity_status,
            last_verified_at=ev.last_verified_at,
            uploaded_by_id=ev.uploaded_by_id,
            metadata_extracted=ev.metadata_extracted or {},
            created_at=ev.created_at,
            updated_at=ev.updated_at,
            custody_logs=custody_list,
        )
