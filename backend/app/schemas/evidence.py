from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.schemas.custody import CustodyLogOut


class EvidenceBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    description: str = Field(default="")
    source_origin: str = Field(default="Digital Ingest")


class EvidenceCreate(EvidenceBase):
    case_id: str


class EvidenceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    source_origin: Optional[str] = None


class EvidenceOut(EvidenceBase):
    id: str
    case_id: str
    evidence_number: str
    original_filename: str
    stored_filename: str
    file_type: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    status: str
    integrity_status: str
    last_verified_at: Optional[datetime] = None
    uploaded_by_id: Optional[str] = None
    metadata_extracted: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
    custody_logs: List[CustodyLogOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}
