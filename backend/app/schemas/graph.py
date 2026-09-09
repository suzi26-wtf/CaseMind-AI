from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class EntityBase(BaseModel):
    name: str
    entity_type: str  # PERSON, ORGANIZATION, LOCATION, BANK_ACCOUNT, CRYPTO_WALLET, EMAIL, PHONE, VEHICLE, IP_ADDRESS, DATE
    category: str = "PRIMARY"
    role_description: str = ""
    confidence_score: float = 0.95
    source_evidence_ids: List[str] = Field(default_factory=list)
    metadata_payload: Dict[str, Any] = Field(default_factory=dict)


class EntityCreate(EntityBase):
    case_id: str


class EntityOut(EntityBase):
    id: str
    case_id: str
    mentions_count: int = 1
    degree_centrality: float = 0.0
    betweenness_centrality: float = 0.0

    model_config = {"from_attributes": True}


class RelationshipBase(BaseModel):
    source_entity_id: str
    target_entity_id: str
    relation_type: str  # TRANSACTED_WITH, COMMUNICATED_WITH, OWNER_OF, AFFILIATED_WITH, TRAVELLED_TO, LOCATED_AT, EMPLOYEE_OF, SIGNATORY_OF, CO_CONSPIRATOR
    description: str = ""
    weight: float = 1.0
    confidence_score: float = 0.90
    source_evidence_ids: List[str] = Field(default_factory=list)
    metadata_payload: Dict[str, Any] = Field(default_factory=dict)


class RelationshipCreate(RelationshipBase):
    case_id: str


class RelationshipOut(RelationshipBase):
    id: str
    case_id: str
    source_name: Optional[str] = None
    target_name: Optional[str] = None

    model_config = {"from_attributes": True}


class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    category: str
    role: str
    confidence: float
    mentions: int
    degree: float
    betweenness: float
    metadata: Dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    label: str
    relation_type: str
    weight: float
    confidence: float
    evidence_ids: List[str] = Field(default_factory=list)


class KnowledgeGraphData(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    total_nodes: int
    total_edges: int
    key_suspects: List[str] = Field(default_factory=list)
    high_centrality_nodes: List[Dict[str, Any]] = Field(default_factory=list)
