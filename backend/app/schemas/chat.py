from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    case_id: str
    message: str = Field(..., min_length=1)
    focus_evidence_ids: List[str] = Field(default_factory=list)
    temperature: float = 0.2
    stream: bool = False


class ChatMessageOut(BaseModel):
    id: str
    case_id: str
    sender: str  # USER, ASSISTANT, SYSTEM
    content: str
    reasoning_steps: List[str] = Field(default_factory=list)
    cited_evidence_ids: List[str] = Field(default_factory=list)
    confidence_score: float = 0.95
    alternative_hypotheses: List[str] = Field(default_factory=list)
    prompt_used: Optional[str] = None
    model_name: str = "gemini-2.5-flash"
    token_count: int = 0
    latency_ms: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}
