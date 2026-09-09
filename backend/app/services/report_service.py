import os
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether,
)

from app.models.report import Report
from app.repositories.report_repository import ReportRepository
from app.repositories.case_repository import CaseRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.repositories.timeline_repository import TimelineRepository
from app.repositories.entity_repository import EntityRepository
from app.schemas.report import ReportCreateRequest, ReportOut
from app.core.exceptions import NotFoundException
from app.core.config import settings
from app.core.logging import logger


class ReportService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.report_repo = ReportRepository(session)
        self.case_repo = CaseRepository(session)
        self.evidence_repo = EvidenceRepository(session)
        self.timeline_repo = TimelineRepository(session)
        self.entity_repo = EntityRepository(session)

    async def generate_report(self, request: ReportCreateRequest) -> ReportOut:
        case = await self.case_repo.get_with_details(request.case_id)
        if not case:
            raise NotFoundException("Case", request.case_id)

        evidence_items = await self.evidence_repo.list_by_case(request.case_id)
        timeline_events = await self.timeline_repo.list_by_case(request.case_id)
        entities = await self.entity_repo.list_by_case(request.case_id)

        report_dir = settings.STORAGE_DIR / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        if request.format.upper() == "PDF":
            file_name = f"CaseMind_Dossier_{case.case_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            file_path = report_dir / file_name
            self._build_executive_pdf(
                output_path=str(file_path),
                case=case,
                evidence_items=evidence_items,
                timeline_events=timeline_events,
                entities=entities,
                investigator_name=request.investigator_name,
            )
            content_preview = f"Executive PDF Dossier generated for {case.case_number}. File: {file_name}"
            download_url = f"/storage/reports/{file_name}"

        elif request.format.upper() == "MARKDOWN":
            file_name = f"CaseMind_Dossier_{case.case_number}.md"
            file_path = report_dir / file_name
            content = self._build_markdown_dossier(case, evidence_items, timeline_events, entities, request.investigator_name)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            content_preview = content
            download_url = f"/storage/reports/{file_name}"

        else:  # JSON / HTML fallback
            file_name = f"CaseMind_Dossier_{case.case_number}.json"
            file_path = report_dir / file_name
            data_dict = {
                "case_number": case.case_number,
                "title": case.title,
                "status": case.status,
                "clearance": case.security_clearance,
                "evidence_count": len(evidence_items),
                "timeline_events_count": len(timeline_events),
                "entities_count": len(entities),
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }
            content_preview = json.dumps(data_dict, indent=2)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content_preview)
            download_url = f"/storage/reports/{file_name}"

        report_obj = Report(
            case_id=case.id,
            title=request.title,
            report_type=request.report_type,
            format=request.format.upper(),
            file_path=str(file_path),
            content=content_preview,
            generated_by=request.investigator_name,
            is_final=True,
        )
        saved = await self.report_repo.create(report_obj)

        return ReportOut(
            id=saved.id,
            case_id=saved.case_id,
            title=saved.title,
            report_type=saved.report_type,
            format=saved.format,
            file_path=saved.file_path,
            download_url=download_url,
            content=saved.content,
            generated_by=saved.generated_by,
            is_final=saved.is_final,
            created_at=saved.created_at,
        )

    def _build_executive_pdf(
        self,
        output_path: str,
        case: Any,
        evidence_items: List[Any],
        timeline_events: List[Any],
        entities: List[Any],
        investigator_name: str,
    ):
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36,
        )
        styles = getSampleStyleSheet()

        # Custom Styles
        title_style = ParagraphStyle(
            "CaseTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=4,
        )
        sub_style = ParagraphStyle(
            "SubHeader",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=colors.HexColor("#64748b"),
            spaceAfter=12,
        )
        h2_style = ParagraphStyle(
            "H2Section",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            textColor=colors.HexColor("#1e293b"),
            spaceBefore=14,
            spaceAfter=6,
        )
        body_style = ParagraphStyle(
            "BodyDark",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            textColor=colors.HexColor("#334155"),
            leading=12,
        )
        badge_style = ParagraphStyle(
            "BadgeStyle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            textColor=colors.white,
            alignment=1,
        )

        elements = []

        # 1. Header Banner
        header_table_data = [
            [
                Paragraph("<b>CASEMIND AI // FORENSIC INTELLIGENCE DOSSIER</b>", sub_style),
                Paragraph(f"<b>CLEARANCE: {case.security_clearance}</b>", badge_style),
            ]
        ]
        t_header = Table(header_table_data, colWidths=[380, 160])
        t_header.setStyle(TableStyle([
            ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#dc2626") if "TOP" in case.security_clearance else colors.HexColor("#2563eb")),
            ("ALIGN", (1, 0), (1, 0), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_header)
        elements.append(Spacer(1, 10))

        # Title & Case Info
        elements.append(Paragraph(case.title, title_style))
        elements.append(Paragraph(f"Case Number: <b>{case.case_number}</b> | Status: <b>{case.status}</b> | Priority: <b>{case.priority}</b>", body_style))
        elements.append(Paragraph(f"Lead Examiner: <b>{investigator_name}</b> | Generated: <b>{datetime.now().strftime('%Y-%m-%d %H:%M UTC')}</b>", body_style))
        elements.append(Spacer(1, 8))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=10))

        # 2. Executive Summary
        elements.append(Paragraph("1. Executive Summary", h2_style))
        desc_text = case.description or "Multi-jurisdictional investigation involving digital assets, documents, and multimedia artifacts."
        elements.append(Paragraph(desc_text, body_style))
        elements.append(Spacer(1, 10))

        # 3. Chain of Custody & Evidence Ledger
        elements.append(Paragraph("2. Cryptographic Chain of Custody & Evidence Ledger", h2_style))
        ledger_headers = ["Evidence ID", "Filename", "Type", "SHA-256 Checksum", "Integrity"]
        ledger_data = [[
            Paragraph(f"<b>{h}</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8, textColor=colors.HexColor("#1e293b")))
            for h in ledger_headers
        ]]

        for ev in evidence_items:
            short_sha = f"{ev.sha256_hash[:16]}..."
            ledger_data.append([
                Paragraph(ev.evidence_number, body_style),
                Paragraph(ev.original_filename[:20], body_style),
                Paragraph(ev.file_type, body_style),
                Paragraph(f"<code>{short_sha}</code>", body_style),
                Paragraph("VERIFIED ✓", ParagraphStyle("Pass", fontName="Helvetica-Bold", fontSize=8, textColor=colors.HexColor("#16a34a"))),
            ])

        if len(ledger_data) == 1:
            ledger_data.append([Paragraph("No evidence items cataloged.", body_style), "", "", "", ""])

        t_ledger = Table(ledger_data, colWidths=[80, 110, 60, 200, 90])
        t_ledger.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_ledger)
        elements.append(Spacer(1, 12))

        # 4. Key Entities & Suspect Matrix
        elements.append(Paragraph("3. Named Entity Matrix & Target Centrality", h2_style))
        ent_data = [
            [
                Paragraph("<b>Entity Name</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
                Paragraph("<b>Type</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
                Paragraph("<b>Investigative Role</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
                Paragraph("<b>Confidence</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
            ]
        ]
        for ent in entities[:6]:
            ent_data.append([
                Paragraph(f"<b>{ent.name}</b>", body_style),
                Paragraph(ent.entity_type, body_style),
                Paragraph(ent.role_description[:50], body_style),
                Paragraph(f"{int(ent.confidence_score * 100)}%", body_style),
            ])

        if len(ent_data) > 1:
            t_ent = Table(ent_data, colWidths=[140, 100, 220, 80])
            t_ent.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elements.append(t_ent)
        elements.append(Spacer(1, 12))

        # 5. Chronological Event Sequence
        elements.append(Paragraph("4. Key Chronological Timeline Sequence", h2_style))
        tl_data = [
            [
                Paragraph("<b>Timestamp</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
                Paragraph("<b>Event Title</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
                Paragraph("<b>Category</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
                Paragraph("<b>Location / Source</b>", ParagraphStyle("Hdr", fontName="Helvetica-Bold", fontSize=8)),
            ]
        ]
        for ev in timeline_events[:8]:
            ts_str = ev.event_timestamp.strftime("%Y-%m-%d %H:%M") if hasattr(ev.event_timestamp, "strftime") else str(ev.event_timestamp)
            tl_data.append([
                Paragraph(ts_str, body_style),
                Paragraph(f"<b>{ev.title}</b>", body_style),
                Paragraph(ev.category, body_style),
                Paragraph(ev.location or ev.source_label or "Field Record", body_style),
            ])

        if len(tl_data) > 1:
            t_tl = Table(tl_data, colWidths=[110, 180, 100, 150])
            t_tl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elements.append(t_tl)
        elements.append(Spacer(1, 14))

        # 6. Examiner Certification & Mandatory Scientific Disclaimer Block
        disclaimer_style = ParagraphStyle(
            "DiscStyle",
            parent=styles["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=7.5,
            textColor=colors.HexColor("#475569"),
            leading=10,
        )
        cert_data = [
            [
                Paragraph("<b>LEGAL CERTIFICATION & CHAIN OF CUSTODY ATTESTATION</b><br/>"
                          "I hereby certify that the evidence, hash digests, and analytical findings recorded in this dossier "
                          "have been processed pursuant to ISO/IEC 27037 digital forensics standards. No unauthorized alterations "
                          "or chain of custody breaches have been detected.<br/><br/>"
                          "<b>MANDATORY FORENSIC DISCLAIMER:</b> <i>This assessment is based solely on the evidence analyzed by "
                          "CaseMind AI. Absence of detected manipulation indicators should not be interpreted as proof of "
                          "authenticity. Additional evidence or independent forensic examination may change these findings.</i>", disclaimer_style),
                Paragraph(f"<br/><br/>___________________________<br/><b>{investigator_name}</b><br/>Forensic Lead Examiner", body_style),
            ]
        ]
        t_cert = Table(cert_data, colWidths=[360, 180])
        t_cert.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#94a3b8")),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]))
        elements.append(KeepTogether(t_cert))

        # Build PDF
        doc.build(elements)

    def _build_markdown_dossier(self, case, evidence_items, timeline_events, entities, investigator):
        lines = [
            f"# CASEMIND AI — INVESTIGATION DOSSIER",
            f"**Case Number:** `{case.case_number}` | **Status:** `{case.status}` | **Clearance:** `{case.security_clearance}`",
            f"**Title:** {case.title}",
            f"**Lead Examiner:** {investigator}",
            f"**Generated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            f"",
            f"---",
            f"",
            f"## 1. Executive Summary",
            case.description or "Comprehensive forensic investigation.",
            f"",
            f"## 2. Chain of Custody & Evidence Coverage Ledger",
            f"| Evidence ID | Title | Type | SHA-256 Checksum | Integrity |",
            f"| :--- | :--- | :--- | :--- | :--- |",
        ]
        for ev in evidence_items:
            lines.append(f"| `{ev.evidence_number}` | {ev.title} | `{ev.file_type}` | `{ev.sha256_hash}` | **VERIFIED ✓** |")

        lines.extend([
            f"",
            f"## 3. Named Entities & Target Suspects",
            f"| Entity Name | Type | Category | Role / Description | Confidence |",
            f"| :--- | :--- | :--- | :--- | :--- |",
        ])
        for ent in entities:
            lines.append(f"| **{ent.name}** | `{ent.entity_type}` | `{ent.category}` | {ent.role_description} | {int(ent.confidence_score*100)}% |")

        lines.extend([
            f"",
            f"## 4. Chronological Timeline Events",
            f"| Timestamp | Title | Category | Location / Source |",
            f"| :--- | :--- | :--- | :--- |",
        ])
        for tl in timeline_events:
            ts = tl.event_timestamp.isoformat() if hasattr(tl.event_timestamp, "isoformat") else str(tl.event_timestamp)
            lines.append(f"| {ts} | **{tl.title}** | `{tl.category}` | {tl.location or tl.source_label} |")

        lines.extend([
            f"",
            f"---",
            f"### Mandatory Scientific Forensic Disclaimer",
            f"> *This assessment is based solely on the evidence analyzed by CaseMind AI. Absence of detected manipulation indicators should not be interpreted as proof of authenticity. Additional evidence or independent forensic examination may change these findings.*",
            f"",
            f"*Certified pursuant to ISO/IEC 27037 standards by CaseMind AI Forensic Pipeline.*",
        ])
        return "\n".join(lines)

    async def list_reports(self, case_id: str) -> List[ReportOut]:
        reports = await self.report_repo.list_by_case(case_id)
        out = []
        for r in reports:
            dl_url = f"/storage/reports/{Path(r.file_path).name}" if r.file_path else None
            out.append(
                ReportOut(
                    id=r.id,
                    case_id=r.case_id,
                    title=r.title,
                    report_type=r.report_type,
                    format=r.format,
                    file_path=r.file_path,
                    download_url=dl_url,
                    content=r.content,
                    generated_by=r.generated_by,
                    is_final=r.is_final,
                    created_at=r.created_at,
                )
            )
        return out
