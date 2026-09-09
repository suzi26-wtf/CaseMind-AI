from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ReportCreateRequest(BaseModel):
    case_id: str
    title: str = Field(..., min_length=2, max_length=255)
    report_type: str = "EXECUTIVE_DOSSIER"  # EXECUTIVE_DOSSIER, FORENSIC_SUMMARY, TIMELINE_CHRONOLOGY, CUSTODY_AUDIT
    format: str = "PDF"  # PDF, MARKDOWN, HTML, JSON
    include_summary: bool = True
    include_evidence_ledger: bool = True
    include_custody_audit: bool = True
    include_forensics: bool = True
    include_knowledge_graph: bool = True
    include_timeline: bool = True
    investigator_name: str = "Lead Special Agent"


class ReportOut(BaseModel):
    id: str
    case_id: str
    title: str
    report_type: str
    format: str
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    content: str
    generated_by: str
    is_final: bool
    created_at: datetime

    model_config = {"from_attributes": True}
