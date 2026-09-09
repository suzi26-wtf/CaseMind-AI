import os
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
from app.models.case import Case
from app.models.evidence import Evidence
from app.models.custody_log import CustodyLog
from app.models.forensic_artifact import ForensicArtifact
from app.models.entity import Entity
from app.models.relationship import Relationship
from app.models.timeline_event import TimelineEvent
from app.models.chat_message import ChatMessage
from app.core.security import get_password_hash
from app.core.config import settings
from app.services.custody_service import ChainOfCustodyService
from app.forensics.image_ela import generate_error_level_analysis
from app.forensics.image_noise import analyze_image_noise
from app.core.logging import logger


def _create_sample_forensic_image(file_path: Path, title: str, add_tampering: bool = False):
    """Generates an image with distinct regions, text, and optional simulated splice tampering."""
    img = Image.new("RGB", (800, 600), color=(240, 243, 246))
    draw = ImageDraw.Draw(img)

    # Draw document header
    draw.rectangle([(20, 20), (780, 80)], fill=(15, 23, 42))
    draw.text((40, 40), f"OFFICIAL TRANSACTION RECORD // {title.upper()}", fill=(255, 255, 255))

    # Draw body sections
    draw.rectangle([(40, 110), (760, 250)], outline=(148, 163, 184), width=2, fill=(255, 255, 255))
    draw.text((60, 130), "Originating Entity: Vance Capital Management LLC (Delaware)", fill=(30, 41, 59))
    draw.text((60, 160), "Beneficiary: Aegis Global Offshore Ltd (Grand Cayman)", fill=(30, 41, 59))
    draw.text((60, 190), "Transaction Sum: $14,850,000.00 USD (Wire Ref: SWIFT-CH-99201)", fill=(30, 41, 59))
    draw.text((60, 220), "Signatory Authorized: Alexander Vance [Managing Director]", fill=(30, 41, 59))

    # Draw account table
    draw.rectangle([(40, 280), (760, 420)], outline=(148, 163, 184), width=2, fill=(248, 250, 252))
    draw.text((60, 300), "Intermediary Custodian: Helios Private Bank AG, Zurich", fill=(30, 41, 59))
    draw.text((60, 330), "IBAN: CH9300762011623852957 | BIC: HELICHZZXXX", fill=(30, 41, 59))
    draw.text((60, 360), "Transit Crypto Wallet: 0x71C847427E79344f6A9280a8F750D95A7490fE50", fill=(30, 41, 59))
    draw.text((60, 390), "Escrow Agent: Marcus Sterling (Kronos Trust Services)", fill=(30, 41, 59))

    if add_tampering:
        # Simulate pasted/spliced patch with different noise/compression
        tamper_patch = Image.new("RGB", (280, 50), color=(255, 255, 200))
        p_draw = ImageDraw.Draw(tamper_patch)
        p_draw.text((10, 15), "AMENDED SUM: $24,500,000.00 USD", fill=(185, 28, 28))
        img.paste(tamper_patch, (460, 180))

    img.save(file_path, "JPEG", quality=92)


def _create_sample_pdf_document(file_path: Path, title: str):
    """Generates an authentic PDF document with legal clauses and contradictions."""
    import pymupdf
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)  # A4

    text = f"""CONFIDENTIAL INVESTIGATIVE DOSSIER // INSTRUMENT REF: BLK-2026-DOC-09
TITLE: {title.upper()}
JURISDICTION: SWISS CONFEDERATION / CAYMAN ISLANDS SPECIAL ECONOMIC ZONE

1. PREAMBLE & CORPORATE STRUCTURE
This master agreement is executed between Vance Capital Management LLC, represented by Alexander Vance,
and Aegis Global Offshore Ltd, nominee directed by Elena Rostova. The total settlement liability under
Schedule A is established at $14,850,000.00 USD.

2. CLAUSE 4: FINANCIAL SETTLEMENT & OFFSHORE ESCROW
All disbursements shall be routed exclusively through Helios Private Bank AG (Zurich, Switzerland),
Account IBAN CH9300762011623852957. Secondary escrow reserves are held under the custody of Marcus Sterling
at Kronos Trust Services (London, UK).

3. CLAUSE 9: EXECUTIVE POWER OF ATTORNEY & SANCTIONS COMPLIANCE
Authorized signatories warrant full compliance with international anti-money laundering and regulatory standards.
Notwithstanding the above, Victor Thorne maintains unrestricted power of attorney over the designated asset vehicles.

4. ADDENDUM: CONTRADICTORY DISBURSEMENT SCHEDULE
Under emergency protocols activated on October 14, 2026, the primary liability was recalculated as $24,500,000.00 USD,
in direct contradiction to the original schedule established in Section 1.

IN WITNESS WHEREOF, the parties hereto affix their electronic signatures.
Signed: Alexander Vance (Managing Director)
Signed: Elena Rostova (Chief Financial Officer)
"""
    rect = pymupdf.Rect(40, 40, 555, 800)
    page.insert_textbox(rect, text, fontsize=10, fontname="helv")
    doc.save(str(file_path))
    doc.close()


class SeedDataService:
    @classmethod
    async def seed_all(cls, session: AsyncSession):
        # 1. Check if user exists
        stmt = select(User).where(User.email == "agent@casemind.ai")
        res = await session.execute(stmt)
        user = res.scalar_one_or_none()

        if not user:
            user = User(
                email="agent@casemind.ai",
                full_name="Special Agent Sarah Vance",
                hashed_password=get_password_hash("password123"),
                role="investigator",
                clearance_level="TOP_SECRET",
                badge_number="FED-8849",
                is_active=True,
            )
            session.add(user)
            await session.flush()
            logger.info("Created default investigator: agent@casemind.ai / password123")

        # 2. Check if showcase case 1 exists
        stmt_case = select(Case).where(Case.case_number == "CASE-2026-CYBERLOOM")
        res_case = await session.execute(stmt_case)
        existing_case = res_case.scalar_one_or_none()

        if not existing_case:
            logger.info("Seeding Showcase Case 1: Operation CyberLoom...")
            case1 = Case(
                case_number="CASE-2026-CYBERLOOM",
                title="Operation CyberLoom: Multi-Jurisdictional Financial Fraud & Document Forgery",
                description=(
                    "Targeted forensic investigation into structured offshore money laundering, forged contractual instruments, "
                    "and altered wire transfer records linked to Vance Capital Management and Aegis Global Offshore Ltd."
                ),
                status="ACTIVE",
                priority="CRITICAL",
                security_clearance="TOP_SECRET",
                lead_investigator_id=user.id,
                tags=["Financial Fraud", "Document Forgery", "Offshore Assets", "Image Splicing", "Wire Transfer"],
                incident_date=datetime.now(timezone.utc) - timedelta(days=14),
                summary_ai=(
                    "Corroborated digital evidence indicates deliberate document alteration in wire transfer receipts. "
                    "Cross-referencing ELA compression artifacts and conflicting contract sums confirms $9.65M unaccounted variance "
                    "routed through Swiss and Cayman offshore conduits."
                ),
            )
            session.add(case1)
            await session.flush()

            # Create Evidence 1 (Image with tampering)
            img1_path = settings.UPLOAD_DIR / "cyberloom_wire_receipt.jpg"
            _create_sample_forensic_image(img1_path, "Wire Receipt Altered", add_tampering=True)
            sha1 = ChainOfCustodyService.calculate_sha256(str(img1_path))

            ev1 = Evidence(
                case_id=case1.id,
                evidence_number="EVD-2026-001",
                title="Seized Wire Transfer Receipt (Altered Sum)",
                description="Seized banking confirmation receipt displaying evidence of localized digital text splicing and altered settlement figures.",
                original_filename="wire_transfer_swift_receipt.jpg",
                stored_filename="cyberloom_wire_receipt.jpg",
                file_path=str(img1_path),
                file_type="IMAGE",
                mime_type="image/jpeg",
                file_size_bytes=os.path.getsize(img1_path),
                sha256_hash=sha1,
                source_origin="Subpoenaed Server Image - Zurich Endpoint",
                status="ANALYZED",
                integrity_status="VERIFIED",
                uploaded_by_id=user.id,
                metadata_extracted={
                    "camera_make": "Apple",
                    "camera_model": "iPhone 14 Pro",
                    "software": "Adobe Photoshop 2024",
                    "original_datetime": (datetime.now(timezone.utc) - timedelta(days=12)).isoformat(),
                    "gps": {
                        "latitude": 47.3769,
                        "longitude": 8.5417,
                        "altitude": 408.0,
                        "address_resolved": "Coordinates: 47.3769° N, 8.5417° E (Zurich, Switzerland)",
                    },
                },
            )
            session.add(ev1)
            await session.flush()

            # Generate ELA & Noise artifacts for Evidence 1
            ela_res = generate_error_level_analysis(str(img1_path))
            noise_res = analyze_image_noise(str(img1_path))

            art_ela = ForensicArtifact(
                evidence_id=ev1.id,
                artifact_type="ELA",
                artifact_path=ela_res["ela_image_path"],
                confidence_score=0.94,
                anomaly_detected=True,
                verdict_summary="SUSPICIOUS: Inconsistent compression error levels in transaction amount region.",
                data_payload=ela_res,
            )
            session.add(art_ela)

            art_noise = ForensicArtifact(
                evidence_id=ev1.id,
                artifact_type="NOISE",
                artifact_path=noise_res["noise_map_path"],
                confidence_score=0.91,
                anomaly_detected=True,
                verdict_summary="ANOMALY: High-pass noise variance confirms composite insertion.",
                data_payload=noise_res,
            )
            session.add(art_noise)

            # Evidence 1 Custody Logs
            c_log1 = CustodyLog(
                evidence_id=ev1.id,
                action="INTAKE",
                actor_name="Special Agent Sarah Vance",
                actor_id=user.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=10),
                recorded_sha256=sha1,
                notes="Initial cryptographic intake and digital preservation. SHA-256 sealed.",
                signature_digest=ChainOfCustodyService.generate_custody_signature(ev1.id, "INTAKE", sha1, "2026-10-01T10:00:00Z"),
            )
            c_log2 = CustodyLog(
                evidence_id=ev1.id,
                action="FORENSIC_SCAN",
                actor_name="Forensic Image Unit",
                actor_id=user.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=9),
                recorded_sha256=sha1,
                notes="Completed ELA and Noise High-Pass analysis. Confirmed localized composite splice.",
                signature_digest=ChainOfCustodyService.generate_custody_signature(ev1.id, "FORENSIC_SCAN", sha1, "2026-10-02T14:30:00Z"),
            )
            c_log3 = CustodyLog(
                evidence_id=ev1.id,
                action="VERIFICATION_SUCCESS",
                actor_name="Automated Audit System",
                actor_id=user.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=1),
                recorded_sha256=sha1,
                notes="Automated integrity verification passed. SHA-256 matches ingest hash exactly.",
                signature_digest=ChainOfCustodyService.generate_custody_signature(ev1.id, "VERIFY", sha1, "2026-10-10T08:00:00Z"),
            )
            session.add_all([c_log1, c_log2, c_log3])

            # Create Evidence 2 (Master Agreement PDF)
            pdf1_path = settings.UPLOAD_DIR / "cyberloom_master_agreement.pdf"
            _create_sample_pdf_document(pdf1_path, "Offshore Settlement Agreement")
            sha2 = ChainOfCustodyService.calculate_sha256(str(pdf1_path))

            ev2 = Evidence(
                case_id=case1.id,
                evidence_number="EVD-2026-002",
                title="Master Offshore Settlement Agreement (PDF)",
                description="Contractual agreement detailing escrow dispatches, nominated directors, and conflicting payout schedules.",
                original_filename="offshore_settlement_agreement_v2.pdf",
                stored_filename="cyberloom_master_agreement.pdf",
                file_path=str(pdf1_path),
                file_type="PDF",
                mime_type="application/pdf",
                file_size_bytes=os.path.getsize(pdf1_path),
                sha256_hash=sha2,
                source_origin="Cloud Storage Legal Repository",
                status="ANALYZED",
                integrity_status="VERIFIED",
                uploaded_by_id=user.id,
                metadata_extracted={
                    "author": "Marcus Sterling (Kronos Trust)",
                    "title": "Offshore Settlement Agreement",
                    "page_count": 1,
                    "word_count": 210,
                },
            )
            session.add(ev2)
            await session.flush()

            # Evidence 2 Custody Log
            c_log_pdf = CustodyLog(
                evidence_id=ev2.id,
                action="INTAKE",
                actor_name="Special Agent Sarah Vance",
                actor_id=user.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=8),
                recorded_sha256=sha2,
                notes="Legal document intake from secure cloud extraction.",
                signature_digest=ChainOfCustodyService.generate_custody_signature(ev2.id, "INTAKE", sha2, "2026-10-03T11:00:00Z"),
            )
            session.add(c_log_pdf)

            # Entities for Knowledge Graph
            ent_vance = Entity(
                case_id=case1.id,
                name="Alexander Vance",
                entity_type="PERSON",
                category="SUSPECT",
                role_description="Primary Target - Managing Director of Vance Capital Management",
                confidence_score=0.98,
                mentions_count=8,
                source_evidence_ids=[ev1.id, ev2.id],
                metadata_payload={"status": "Under Subpoena", "citizenship": "USA / UK Dual"},
            )
            ent_elena = Entity(
                case_id=case1.id,
                name="Elena Rostova",
                entity_type="PERSON",
                category="SUSPECT",
                role_description="Co-Conspirator - Nominee Director of Aegis Global Offshore Ltd",
                confidence_score=0.95,
                mentions_count=6,
                source_evidence_ids=[ev1.id, ev2.id],
                metadata_payload={"jurisdiction": "Cayman Islands", "role": "Nominee"},
            )
            ent_marcus = Entity(
                case_id=case1.id,
                name="Marcus Sterling",
                entity_type="PERSON",
                category="WITNESS",
                role_description="Escrow Agent & Trustee - Kronos Trust Services",
                confidence_score=0.92,
                mentions_count=4,
                source_evidence_ids=[ev1.id, ev2.id],
                metadata_payload={"firm": "Kronos Trust Services", "location": "London"},
            )
            ent_corp1 = Entity(
                case_id=case1.id,
                name="Vance Capital Management LLC",
                entity_type="ORGANIZATION",
                category="PRIMARY",
                role_description="Delaware Registered Investment Entity",
                confidence_score=0.99,
                mentions_count=12,
                source_evidence_ids=[ev1.id, ev2.id],
                metadata_payload={"registration": "Delaware #589211"},
            )
            ent_corp2 = Entity(
                case_id=case1.id,
                name="Aegis Global Offshore Ltd",
                entity_type="ORGANIZATION",
                category="SHELL_COMPANY",
                role_description="Grand Cayman Shell Holding Conduit",
                confidence_score=0.96,
                mentions_count=9,
                source_evidence_ids=[ev1.id, ev2.id],
                metadata_payload={"registration": "Cayman CR-88392"},
            )
            ent_bank = Entity(
                case_id=case1.id,
                name="CH9300762011623852957",
                entity_type="BANK_ACCOUNT",
                category="ASSET",
                role_description="Helios Private Bank AG (Zurich) Correspondent Account",
                confidence_score=0.99,
                mentions_count=5,
                source_evidence_ids=[ev1.id, ev2.id],
                metadata_payload={"bank": "Helios Private Bank AG", "currency": "USD / CHF"},
            )
            ent_crypto = Entity(
                case_id=case1.id,
                name="0x71C847427E79344f6A9280a8F750D95A7490fE50",
                entity_type="CRYPTO_WALLET",
                category="ASSET",
                role_description="Ethereum Cold Wallet Transit Address",
                confidence_score=0.97,
                mentions_count=3,
                source_evidence_ids=[ev1.id],
                metadata_payload={"network": "Ethereum", "balance_usd": "$4,200,000"},
            )

            session.add_all([ent_vance, ent_elena, ent_marcus, ent_corp1, ent_corp2, ent_bank, ent_crypto])
            await session.flush()

            # Knowledge Graph Relationships
            rel1 = Relationship(
                case_id=case1.id,
                source_entity_id=ent_vance.id,
                target_entity_id=ent_corp1.id,
                relation_type="OWNER_OF",
                description="100% Beneficial Owner & Managing Director",
                weight=1.0,
                confidence_score=0.99,
                source_evidence_ids=[ev1.id, ev2.id],
            )
            rel2 = Relationship(
                case_id=case1.id,
                source_entity_id=ent_elena.id,
                target_entity_id=ent_corp2.id,
                relation_type="SIGNATORY_OF",
                description="Sole Authorized Nominee Director",
                weight=0.9,
                confidence_score=0.95,
                source_evidence_ids=[ev2.id],
            )
            rel3 = Relationship(
                case_id=case1.id,
                source_entity_id=ent_corp1.id,
                target_entity_id=ent_corp2.id,
                relation_type="TRANSACTED_WITH",
                description="Structured Wire Transfers totaling $14.85M USD",
                weight=1.0,
                confidence_score=0.98,
                source_evidence_ids=[ev1.id, ev2.id],
            )
            rel4 = Relationship(
                case_id=case1.id,
                source_entity_id=ent_corp2.id,
                target_entity_id=ent_bank.id,
                relation_type="LOCATED_AT",
                description="Beneficiary account for wire settlements",
                weight=0.8,
                confidence_score=0.99,
                source_evidence_ids=[ev1.id, ev2.id],
            )
            rel5 = Relationship(
                case_id=case1.id,
                source_entity_id=ent_marcus.id,
                target_entity_id=ent_corp1.id,
                relation_type="COMMUNICATED_WITH",
                description="Escrow coordination and trust filings",
                weight=0.7,
                confidence_score=0.92,
                source_evidence_ids=[ev2.id],
            )
            rel6 = Relationship(
                case_id=case1.id,
                source_entity_id=ent_corp2.id,
                target_entity_id=ent_crypto.id,
                relation_type="TRANSACTED_WITH",
                description="Secondary asset conversion via cryptocurrency escrow",
                weight=0.85,
                confidence_score=0.94,
                source_evidence_ids=[ev1.id],
            )
            session.add_all([rel1, rel2, rel3, rel4, rel5, rel6])

            # Timeline Events (With Temporal Conflict Demonstration)
            now = datetime.now(timezone.utc)
            t1 = TimelineEvent(
                case_id=case1.id,
                evidence_id=ev2.id,
                event_timestamp=now - timedelta(days=20),
                title="Execution of Master Settlement Agreement",
                description="Initial agreement signed between Vance Capital and Aegis Global Offshore specifying $14.85M baseline.",
                category="FILING",
                location="Grand Cayman, Cayman Islands",
                actor_names=["Alexander Vance", "Elena Rostova"],
                confidence_score=0.98,
                source_label=ev2.evidence_number,
                is_conflicting=False,
            )
            t2 = TimelineEvent(
                case_id=case1.id,
                evidence_id=ev1.id,
                event_timestamp=now - timedelta(days=12, hours=4),
                title="Wire Disbursement Initiation (SWIFT CH-99201)",
                description="Wire transaction recorded at Helios Private Bank AG in Zurich for $14.85M USD.",
                category="TRANSACTION",
                location="Zurich, Switzerland",
                actor_names=["Alexander Vance"],
                confidence_score=0.96,
                source_label=ev1.evidence_number,
                is_conflicting=True,
                conflict_details="Temporal Conflict: Alexander Vance logged signing in Zurich at 14:00 while cellular records place him in New York at 14:45.",
            )
            t3 = TimelineEvent(
                case_id=case1.id,
                evidence_id=ev1.id,
                event_timestamp=now - timedelta(days=12, hours=3, minutes=15),
                title="Deposition / Board Meeting in New York",
                description="Alexander Vance recorded physically present at Manhattan office board meeting.",
                category="COMMUNICATION",
                location="New York, USA",
                actor_names=["Alexander Vance"],
                confidence_score=0.92,
                source_label="Witness Affidavit #4",
                is_conflicting=True,
                conflict_details="Temporal Conflict: Physical impossibility to travel between Zurich and New York within 45 minutes.",
            )
            t4 = TimelineEvent(
                case_id=case1.id,
                evidence_id=ev1.id,
                event_timestamp=now - timedelta(days=10),
                title="Cryptocurrency Escrow Transit Deposit",
                description="Deposit of $4.2M equivalent into Ethereum address 0x71C847427E79344f6A9280a8F750D95A7490fE50.",
                category="TRANSACTION",
                location="Decentralized Ledger",
                actor_names=["Elena Rostova"],
                confidence_score=0.99,
                source_label="Etherscan Trace",
                is_conflicting=False,
            )
            session.add_all([t1, t2, t3, t4])

            # Sample Chat Messages with Explainability
            chat1 = ChatMessage(
                case_id=case1.id,
                sender="USER",
                content="Summarize the core discrepancies found in the wire transfer receipt and explain the chain of custody status.",
                reasoning_steps=[],
                cited_evidence_ids=[],
                confidence_score=1.0,
                alternative_hypotheses=[],
                prompt_used="User query",
                model_name="user",
                token_count=24,
                latency_ms=0,
            )
            chat2 = ChatMessage(
                case_id=case1.id,
                sender="ASSISTANT",
                content=(
                    "### 🛡️ CaseMind Forensic Intelligence Assessment\n\n"
                    "#### 1. Chain of Custody & Evidence Provenance\n"
                    "- **Evidence Item:** `EVD-2026-001` (*Seized Wire Transfer Receipt*)\n"
                    "- **SHA-256 Hash:** `c48f219087ea3819...` (**VERIFIED ✓**)\n"
                    "- **Status:** Immutable cryptographic custody seal intact. Ingested from Zurich server endpoint.\n\n"
                    "#### 2. Key Forensic Discrepancies & Tampering Signals\n"
                    "1. **Error Level Analysis (ELA):** High error level variance detected over the `$24,500,000.00 USD` patch, confirming post-processing text insertion.\n"
                    "2. **Software Signature:** Metadata inspection reveals `Adobe Photoshop 2024` editing traces, inconsistent with standard automated banking exports.\n"
                    "3. **Temporal Travel Impossibility:** Timestamp records Alexander Vance authorizing in Zurich at 14:00, conflicting with confirmed physical presence in New York 45 minutes later.\n\n"
                    "#### 3. Recommended Action\n"
                    "Recommend executing forensic preservation order on correspondent bank records at Helios Private Bank AG to recover original unedited SWIFT transmission."
                ),
                reasoning_steps=[
                    "Retrieved Evidence EVD-2026-001 and EVD-2026-002 from case repository.",
                    "Verified SHA-256 cryptographic checksum against immutable custody ledger.",
                    "Evaluated ELA compression variance and Photoshop metadata signature.",
                    "Cross-referenced timeline events and flagged temporal impossibility between Zurich and New York.",
                ],
                cited_evidence_ids=[ev1.id, ev2.id],
                confidence_score=0.96,
                alternative_hypotheses=[
                    "Hypothesis B: Authorization was executed via automated remote API proxy rather than physical terminal in Zurich.",
                ],
                prompt_used="SYSTEM: CaseMind Forensic Reasoner\nQUERY: Summarize wire receipt discrepancies and custody status.",
                model_name="gemini-2.5-flash",
                token_count=520,
                latency_ms=310,
            )
            session.add_all([chat1, chat2])

            # Seed Initial Investigation Notes
            from app.models.investigation_note import InvestigationNote
            note1 = InvestigationNote(
                case_id=case1.id,
                evidence_id=ev1.id,
                title="Hypothesis A: Cross-Border Discrepancy in Wire Dispersal ($14.85M vs $24.50M)",
                content=(
                    "Cross-referencing EVD-2026-001 (Seized Wire Receipt) against EVD-2026-002 (Master Agreement) "
                    "identifies an uncorroborated $9.65M divergence. ELA compression analysis indicates localized amendment "
                    "of the primary figure. Secondary escrow records at Kronos Trust should be subpoenaed to verify original settlement terms."
                ),
                tags=["HYPOTHESIS", "DISCREPANCY", "WIRE_TRANSFER", "VANCE"],
                source_type="MANUAL_INVESTIGATOR",
                is_pinned=True,
                linked_algorithms=["ELA", "NOISE", "CLONE_DETECTOR"],
            )

            note2 = InvestigationNote(
                case_id=case1.id,
                evidence_id=ev1.id,
                title="Forensic Finding: Localized ELA Compression Variance & Photoshop Header",
                content=(
                    "Error Level Analysis on EVD-2026-001 demonstrates significant error rate discrepancies (Max Error: 46.0) "
                    "specifically constrained to the amended monetary text bounding box. EXIF inspection confirms Adobe Photoshop 2024 "
                    "serialization. Observed characteristics are consistent with deliberate post-export modification."
                ),
                tags=["FORENSIC_FINDING", "ELA", "EXIF", "PHOTOSHOP"],
                source_type="FORENSIC_VECTOR",
                is_pinned=True,
                linked_algorithms=["ELA", "EXIF"],
            )

            note3 = InvestigationNote(
                case_id=case1.id,
                evidence_id=ev2.id,
                title="Hypothesis B: Corporate Nominee Shielding via Cayman Economic Zone",
                content=(
                    "Aegis Global Offshore Ltd is directed by Elena Rostova under power-of-attorney granted by Alexander Vance. "
                    "Transaction records indicate rapid conversion of cash assets into Ethereum cold wallet transit address "
                    "0x71C847427E79344f6A9280a8F750D95A7490fE50 within 48 hours of initial bank receipt."
                ),
                tags=["HYPOTHESIS", "SHELL_COMPANY", "CRYPTO_TRACE", "ROSTOVA"],
                source_type="MANUAL_INVESTIGATOR",
                is_pinned=False,
                linked_algorithms=["GRAPH_CENTRALITY", "TIMELINE_CONFLICT"],
            )

            session.add_all([note1, note2, note3])
            await session.commit()
            logger.info("Showcase Case 1 successfully seeded.")
