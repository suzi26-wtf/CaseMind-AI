from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class Mission(BaseModel):
    id: str
    stars: int = 5  # 1 to 5 stars
    title: str
    description: str
    estimated_impact: str  # "Critical", "High", "Medium"
    estimated_time: str  # "Immediate", "2 min", "5 min"
    rationale: str
    status: str = "PENDING"  # "PENDING", "EXECUTED", "RESOLVED"
    action_type: str  # "SUBPOENA_REQUEST", "RAW_IMAGE_REQUEST", "BANK_LEDGER_RECONCILE", "WITNESS_INTERVIEW", "CHAIN_TRACE"
    linked_evidence_ids: List[str] = Field(default_factory=list)
    execution_result: Optional[str] = None


class CaseHypothesis(BaseModel):
    id: str
    title: str
    description: str
    probability_percent: int  # e.g. 78%
    evidence_strength_stars: int  # 1 to 5 stars
    corroborating_evidence_ids: List[str] = Field(default_factory=list)
    contradicting_evidence_ids: List[str] = Field(default_factory=list)
    primary_arguments: List[str] = Field(default_factory=list)
    status: str = "ACTIVE"  # "LEADING", "ACTIVE", "DISPROVED"


class BlindSpot(BaseModel):
    id: str
    title: str
    description: str
    risk_level: str  # "CRITICAL", "HIGH", "MEDIUM"
    recommended_acquisition: str


class DetectiveLead(BaseModel):
    id: str
    title: str
    description: str
    confidence: str  # "High", "Medium", "Low"
    discovered_at: datetime
    recommended_mission_id: Optional[str] = None


class CaseProgressVitals(BaseModel):
    progress_percentage: int = 63
    evidence_collected: int = 2
    evidence_target: int = 4
    entities_count: int = 7
    relationships_count: int = 6
    contradictions_count: int = 2
    blind_spots_count: int = 4
    hypotheses_count: int = 2


class MissionBrief(BaseModel):
    summary: str
    mission_confidence: int = 72
    primary_conflict: str
    key_suspects: List[str] = Field(default_factory=list)
    primary_jurisdictions: List[str] = Field(default_factory=list)


class InvestigationWallLink(BaseModel):
    source_entity: str
    target_entity: str
    relationship_label: str
    explanation: str
    confidence: str
    cited_evidence_title: str
    cited_evidence_snippet: str
    detected_by: List[str] = Field(default_factory=list)


class MissionControlData(BaseModel):
    case_id: str
    case_number: str
    title: str
    status: str
    security_clearance: str
    lead_investigator_name: str
    ai_detective_partner: str = "CaseMind Detective Intelligence Engine"
    mission_brief: MissionBrief
    progress_vitals: CaseProgressVitals
    active_missions: List[Mission] = Field(default_factory=list)
    hypotheses: List[CaseHypothesis] = Field(default_factory=list)
    blind_spots: List[BlindSpot] = Field(default_factory=list)
    recent_leads: List[DetectiveLead] = Field(default_factory=list)
    wall_links: List[InvestigationWallLink] = Field(default_factory=list)
    generated_at: datetime
