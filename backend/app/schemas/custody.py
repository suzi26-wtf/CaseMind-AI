from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CustodyLogCreate(BaseModel):
    action: str = Field(..., description="Action type, e.g. INTAKE, VERIFICATION, TRANSFER, FORENSIC_SCAN, ANNOTATION, EXPORT")
    actor_name: str = Field(default="Investigator")
    notes: str = Field(default="")


class CustodyLogOut(BaseModel):
    id: str
    evidence_id: str
    action: str
    actor_id: Optional[str] = None
    actor_name: str
    timestamp: datetime
    recorded_sha256: str
    notes: str
    signature_digest: str

    model_config = {"from_attributes": True}


class IntegrityVerificationResult(BaseModel):
    evidence_id: str
    original_sha256: str
    computed_sha256: str
    is_valid: bool
    status: str
    verified_at: datetime
    message: str
