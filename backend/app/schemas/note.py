from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class InvestigationNoteBase(BaseModel):
    title: str
    content: str
    tags: List[str] = Field(default_factory=list)
    source_type: str = "MANUAL_INVESTIGATOR"
    is_pinned: bool = False
    linked_algorithms: List[str] = Field(default_factory=list)


class InvestigationNoteCreate(InvestigationNoteBase):
    case_id: str
    evidence_id: Optional[str] = None


class InvestigationNoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[List[str]] = None
    is_pinned: Optional[bool] = None
    linked_algorithms: Optional[List[str]] = None


class InvestigationNoteRead(InvestigationNoteBase):
    id: str
    case_id: str
    evidence_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
