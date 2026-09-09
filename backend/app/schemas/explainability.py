from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class RetrievedEvidenceSnippet(BaseModel):
    evidence_id: str
    evidence_number: str
    title: str
    file_type: str
    snippet: str
    relevance_score: float
    sha256_hash: str


class ConfidenceFactor(BaseModel):
    factor_name: str
    weight: float
    score: float
    rationale: str


class ExplainabilityTelemetry(BaseModel):
    message_id: str
    case_id: str
    model_used: str
    latency_ms: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    system_prompt_preview: str
    user_prompt_sent: str
    retrieved_evidence: List[RetrievedEvidenceSnippet] = Field(default_factory=list)
    chain_of_thought: List[str] = Field(default_factory=list)
    confidence_breakdown: List[ConfidenceFactor] = Field(default_factory=list)
    overall_confidence: float
    alternative_possibilities: List[str] = Field(default_factory=list)
    chain_of_custody_verified: bool = True
