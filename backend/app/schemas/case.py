from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class CaseBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(default="")
    status: str = Field(default="ACTIVE")
    priority: str = Field(default="HIGH")
    security_clearance: str = Field(default="CONFIDENTIAL")
    tags: List[str] = Field(default_factory=list)
    incident_date: Optional[datetime] = None


class CaseCreate(CaseBase):
    pass


class CaseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    security_clearance: Optional[str] = None
    tags: Optional[List[str]] = None
    incident_date: Optional[datetime] = None
    summary_ai: Optional[str] = None


class CaseOut(CaseBase):
    id: str
    case_number: str
    lead_investigator_id: Optional[str] = None
    summary_ai: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    evidence_count: int = 0
    entity_count: int = 0
    timeline_event_count: int = 0

    model_config = {"from_attributes": True}
