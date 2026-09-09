from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class TimelineEventBase(BaseModel):
    event_timestamp: datetime
    title: str = Field(..., min_length=2, max_length=255)
    description: str = Field(default="")
    category: str = Field(default="INCIDENT")  # COMMUNICATION, TRANSACTION, TRAVEL, FORENSIC_DISCOVERY, INCIDENT, FILING, MEDIA_CREATION
    location: Optional[str] = None
    actor_names: List[str] = Field(default_factory=list)
    confidence_score: float = 0.95
    source_label: str = Field(default="Evidence Artifact")
    evidence_id: Optional[str] = None
    is_conflicting: bool = False
    conflict_details: Optional[str] = None


class TimelineEventCreate(TimelineEventBase):
    case_id: str


class TimelineEventOut(TimelineEventBase):
    id: str
    case_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TimelineSummary(BaseModel):
    total_events: int
    categories_breakdown: dict[str, int]
    conflict_count: int
    date_range_start: Optional[datetime] = None
    date_range_end: Optional[datetime] = None
    events: List[TimelineEventOut]
