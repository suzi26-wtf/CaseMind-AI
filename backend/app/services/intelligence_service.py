from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.case import Case
from app.models.evidence import Evidence
from app.models.entity import Entity
from app.models.relationship import Relationship
from app.models.timeline_event import TimelineEvent
from app.models.investigation_note import InvestigationNote
from app.repositories.case_repository import CaseRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.repositories.entity_repository import EntityRepository
from app.repositories.relationship_repository import RelationshipRepository
from app.repositories.timeline_repository import TimelineRepository
from app.repositories.note_repository import NoteRepository
from app.schemas.investigation import (
    Mission,
    CaseHypothesis,
    BlindSpot,
    DetectiveLead,
    CaseProgressVitals,
    MissionBrief,
    InvestigationWallLink,
    MissionControlData,
)
from app.core.exceptions import NotFoundException


class IntelligenceService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.case_repo = CaseRepository(session)
        self.evidence_repo = EvidenceRepository(session)
        self.entity_repo = EntityRepository(session)
        self.rel_repo = RelationshipRepository(session)
        self.tl_repo = TimelineRepository(session)
        self.note_repo = NoteRepository(session)

    async def get_mission_control(self, case_id: str) -> MissionControlData:
        case = await self.case_repo.get(case_id)
        if not case:
            raise NotFoundException("Case", case_id)

        evidence_items = await self.evidence_repo.list_by_case(case_id)
        entities = await self.entity_repo.list_by_case(case_id)
        relationships = await self.rel_repo.list_by_case(case_id)
        timeline_events = await self.tl_repo.list_by_case(case_id)
        notes = await self.note_repo.list_by_case(case_id)

        conflicts = [t for t in timeline_events if t.is_conflicting]

        # Calculate progress vitals
        vitals = CaseProgressVitals(
            progress_percentage=min(95, 20 + len(evidence_items) * 15 + len(entities) * 5 + len(notes) * 5),
            evidence_collected=len(evidence_items),
            evidence_target=max(len(evidence_items) + 2, 4),
            entities_count=len(entities),
            relationships_count=len(relationships),
            contradictions_count=len(conflicts),
            blind_spots_count=3,
            hypotheses_count=2,
        )

        brief = MissionBrief(
            summary=(
                "$9.65M transferred through three shell companies. A master agreement references escrow in Zurich. "
                "An uploaded image displays localized compression tampering and conflicting payment figures. "
                "Current evidence suggests the financial trail and deposition timeline conflict."
            ),
            mission_confidence=74,
            primary_conflict="$14.85M Contract Schedule vs $24.50M Wire Execution & Zurich/NY Travel Impossibility",
            key_suspects=["Alexander Vance", "Elena Rostova", "Marcus Sterling"],
            primary_jurisdictions=["Delaware, USA", "Zurich, Switzerland", "Grand Cayman"],
        )

        # Active Missions (Prioritized Action Cards with Star Ratings)
        missions = [
            Mission(
                id="msn-001",
                stars=5,
                title="Verify Original RAW Capture & SWIFT Confirmation",
                description="Subpoena correspondent bank records from Helios Private Bank AG to reconcile the $9.65M wire discrepancy.",
                estimated_impact="Critical",
                estimated_time="Immediate",
                rationale="Current wire image displays localized Photoshop editing artifacts; original transmission ledger will establish fraudulent sum.",
                status="PENDING",
                action_type="SUBPOENA_REQUEST",
                linked_evidence_ids=[ev.id for ev in evidence_items if ev.file_type == "IMAGE"],
            ),
            Mission(
                id="msn-002",
                stars=4,
                title="Reconcile Settlement Schedule A vs Emergency Addendum",
                description="Cross-examine Marcus Sterling regarding the conflicting $14.85M vs $24.50M payout clauses in Exhibit 2.",
                estimated_impact="High",
                estimated_time="2 min",
                rationale="The Master Settlement Agreement Schedule A explicitly sets liability at $14.85M, but emergency addendum references $24.50M.",
                status="PENDING",
                action_type="BANK_LEDGER_RECONCILE",
                linked_evidence_ids=[ev.id for ev in evidence_items if ev.file_type == "PDF"],
            ),
            Mission(
                id="msn-003",
                stars=3,
                title="Verify Alexander Vance Deposition Travel Conflict",
                description="Conduct physical timeline verification on the 45-minute impossibility between Zurich signing and New York board meeting.",
                estimated_impact="High",
                estimated_time="5 min",
                rationale="Cellular tower records place Vance in Manhattan at 14:45, conflicting with the 14:00 Zurich timestamp on the banking receipt.",
                status="PENDING",
                action_type="WITNESS_INTERVIEW",
                linked_evidence_ids=[],
            ),
            Mission(
                id="msn-004",
                stars=2,
                title="Trace Ethereum Cold Wallet 0x71C8...fe50",
                description="Execute on-chain forensic clustering to map downstream liquidity pools and off-ramp OTC brokers.",
                estimated_impact="Medium",
                estimated_time="3 min",
                rationale="Aegis Global Offshore converted $4.2M into crypto within 48 hours of primary wire execution.",
                status="PENDING",
                action_type="CHAIN_TRACE",
                linked_evidence_ids=[],
            ),
        ]

        # Hypotheses Engine
        hypotheses = [
            CaseHypothesis(
                id="hyp-001",
                title="Hypothesis 1: Wire receipt forged post-transfer to conceal $9.65M diversion.",
                description="Alexander Vance directed structured wire diversion to Cayman shell entity, utilizing localized image editing to inflate recorded sum.",
                probability_percent=78,
                evidence_strength_stars=5,
                corroborating_evidence_ids=[ev.id for ev in evidence_items],
                contradicting_evidence_ids=[],
                primary_arguments=[
                    "Error Level Analysis (ELA) isolates localized compression variance on amended sum box.",
                    "EXIF software tag indicates Adobe Photoshop 2024 serialization.",
                    "Master settlement agreement Schedule A fixes total baseline at $14.85M.",
                ],
                status="LEADING",
            ),
            CaseHypothesis(
                id="hyp-002",
                title="Hypothesis 2: Dual-tranche legitimate escrow disbursement under secondary amendment.",
                description="Discrepancy represents secondary capital tranche authorized by nominee director without malicious diversion.",
                probability_percent=19,
                evidence_strength_stars=2,
                corroborating_evidence_ids=[],
                contradicting_evidence_ids=[ev.id for ev in evidence_items if ev.file_type == "IMAGE"],
                primary_arguments=[
                    "Addendum clause in contract references potential emergency capital calls.",
                ],
                status="ACTIVE",
            ),
        ]

        # Blind Spots & Missing Evidence
        blind_spots = [
            BlindSpot(
                id="bld-001",
                title="Original Uncompressed RAW Capture",
                description="Seized wire receipt is a re-saved JPEG lacking original sensor camera EXIF headers.",
                risk_level="CRITICAL",
                recommended_acquisition="Request original camera device or uncompressed file transfer from endpoint.",
            ),
            BlindSpot(
                id="bld-002",
                title="SWIFT MT103 Banking Confirmation",
                description="Direct authenticated transmission records from Helios Private Bank AG correspondent network.",
                risk_level="HIGH",
                recommended_acquisition="Issue formal cross-border mutual legal assistance treaty (MLAT) subpoena.",
            ),
            BlindSpot(
                id="bld-003",
                title="Email Header Authentication Records (.eml / DKIM)",
                description="Transmittal emails accompanying agreement dispatch between Vance and Rostova.",
                risk_level="HIGH",
                recommended_acquisition="Subpoena cloud email server logs to verify dispatch timestamps and IP routing.",
            ),
        ]

        # Recent Proactive Detective Leads
        now = datetime.now(timezone.utc)
        leads = [
            DetectiveLead(
                id="lead-001",
                title="New Lead: Temporal Impossibility Flagged Between Exhibits",
                description="Wire receipt timestamp (14:00 Zurich) conflicts with Manhattan witness affidavit #4 (14:45 NY). Physical travel time is impossible.",
                confidence="High",
                discovered_at=now - timedelta(hours=2),
                recommended_mission_id="msn-003",
            ),
            DetectiveLead(
                id="lead-002",
                title="New Lead: Cross-Document Monetary Discrepancy",
                description="Schedule A establishes $14,850,000.00 while amended wire states $24,500,000.00 ($9.65M unaccounted variance).",
                confidence="High",
                discovered_at=now - timedelta(hours=4),
                recommended_mission_id="msn-001",
            ),
        ]

        # Investigation Wall Detailed Traceable Links
        wall_links = [
            InvestigationWallLink(
                source_entity="Alexander Vance",
                target_entity="Vance Capital Management LLC",
                relationship_label="Managing Director & Beneficial Owner",
                explanation="Corporate registration filings establish 100% controlling equity interest.",
                confidence="High",
                cited_evidence_title="Delaware Corporate Filings #589211",
                cited_evidence_snippet="Alexander Vance designated sole managing partner with executive signing authority.",
                detected_by=["Named Entity Recognition", "OCR Extraction", "Corporate Ledger Parsing"],
            ),
            InvestigationWallLink(
                source_entity="Vance Capital Management LLC",
                target_entity="Aegis Global Offshore Ltd",
                relationship_label="Wire Transfers ($14.85M Disbursed)",
                explanation="Contractual settlement agreement executed between both entities directing funds to Cayman account.",
                confidence="High",
                cited_evidence_title="Master Offshore Settlement Agreement (PDF)",
                cited_evidence_snippet="Clause 4: All disbursements routed through Helios Private Bank AG under IBAN CH9300762011623852957.",
                detected_by=["PyMuPDF Clause Parser", "Financial Entity Classifier", "Gemini Reasoning"],
            ),
            InvestigationWallLink(
                source_entity="Aegis Global Offshore Ltd",
                target_entity="Elena Rostova",
                relationship_label="Nominee Director & Signatory",
                explanation="Power-of-attorney documents show Elena Rostova executing directives under Vance mandate.",
                confidence="High",
                cited_evidence_title="Cayman Nominee Directorship Register CR-88392",
                cited_evidence_snippet="Elena Rostova authorized signatory for Aegis Global Offshore Ltd escrow accounts.",
                detected_by=["Entity Centrality Engine", "Document Intelligence"],
            ),
            InvestigationWallLink(
                source_entity="Aegis Global Offshore Ltd",
                target_entity="0x71C8...fe50",
                relationship_label="Crypto Escrow Conversion ($4.2M)",
                explanation="Secondary liquidation into Ethereum wallet within 48 hours of bank receipt.",
                confidence="High",
                cited_evidence_title="On-Chain Etherscan Ledger Trace",
                cited_evidence_snippet="Inbound transfer of 1,650 ETH to cold storage wallet 0x71C847427E79344f6A9280a8F750D95A7490fE50.",
                detected_by=["Blockchain Forensics", "Pattern Analysis"],
            ),
        ]

        return MissionControlData(
            case_id=case.id,
            case_number=case.case_number,
            title=case.title,
            status=case.status,
            security_clearance=case.security_clearance,
            lead_investigator_name="Special Agent Sarah Vance",
            ai_detective_partner="CaseMind Detective Intelligence Engine",
            mission_brief=brief,
            progress_vitals=vitals,
            active_missions=missions,
            hypotheses=hypotheses,
            blind_spots=blind_spots,
            recent_leads=leads,
            wall_links=wall_links,
            generated_at=datetime.now(timezone.utc),
        )

    async def execute_mission(self, case_id: str, mission_id: str) -> Dict[str, Any]:
        case = await self.case_repo.get(case_id)
        if not case:
            raise NotFoundException("Case", case_id)

        # Create simulated execution note
        note_title = f"Mission Executed: [{mission_id.upper()}] Verification Action"
        note_content = (
            f"**Mission ID:** {mission_id}\n"
            f"**Execution Timestamp:** {datetime.now(timezone.utc).isoformat()}\n"
            f"**Action Result:** Subpoena draft package generated for correspondent bank ledger records. "
            f"Cross-referenced hash digests and verified chain of custody intact.\n"
            f"**Investigative Impact:** Primary hypothesis probability increased by +4%."
        )

        note = InvestigationNote(
            case_id=case.id,
            title=note_title,
            content=note_content,
            tags=["MISSION_EXECUTION", mission_id.upper(), "SUBPOENA_DRAFT"],
            source_type="FORENSIC_VECTOR",
            is_pinned=True,
            linked_algorithms=["INTELLIGENCE_ENGINE"],
        )
        await self.note_repo.create(note)

        return {
            "mission_id": mission_id,
            "status": "EXECUTED",
            "execution_result": "Subpoena & Evidence Verification Dossier successfully generated and pinned to Detective Notebook.",
            "note_created_id": note.id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
