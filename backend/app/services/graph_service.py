from typing import List, Dict, Any, Optional, Tuple
import networkx as nx
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entity import Entity
from app.models.relationship import Relationship
from app.repositories.entity_repository import EntityRepository
from app.repositories.relationship_repository import RelationshipRepository
from app.schemas.graph import GraphNode, GraphEdge, KnowledgeGraphData, EntityCreate, RelationshipCreate
from app.core.exceptions import NotFoundException
from app.core.logging import logger


class KnowledgeGraphService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.entity_repo = EntityRepository(session)
        self.rel_repo = RelationshipRepository(session)

    async def get_case_graph(self, case_id: str) -> KnowledgeGraphData:
        entities = await self.entity_repo.list_by_case(case_id)
        relationships = await self.rel_repo.list_by_case(case_id)

        # Build NetworkX Graph for centrality analytics
        G = nx.Graph()
        for e in entities:
            G.add_node(e.id, name=e.name, entity_type=e.entity_type, category=e.category)

        for r in relationships:
            G.add_edge(r.source_entity_id, r.target_entity_id, weight=r.weight, relation=r.relation_type)

        degree_centrality: Dict[str, float] = {}
        betweenness_centrality: Dict[str, float] = {}

        if len(G.nodes) > 0:
            degree_centrality = nx.degree_centrality(G)
            if len(G.nodes) > 2:
                betweenness_centrality = nx.betweenness_centrality(G, weight="weight")
            else:
                betweenness_centrality = {n: 0.0 for n in G.nodes}

        # Build GraphNode list
        nodes: List[GraphNode] = []
        for e in entities:
            deg = round(degree_centrality.get(e.id, 0.0), 3)
            bet = round(betweenness_centrality.get(e.id, 0.0), 3)
            nodes.append(
                GraphNode(
                    id=e.id,
                    label=e.name,
                    type=e.entity_type,
                    category=e.category,
                    role=e.role_description,
                    confidence=e.confidence_score,
                    mentions=e.mentions_count,
                    degree=deg,
                    betweenness=bet,
                    metadata=e.metadata_payload or {},
                )
            )

        # Build GraphEdge list
        edges: List[GraphEdge] = []
        for r in relationships:
            edges.append(
                GraphEdge(
                    id=r.id,
                    source=r.source_entity_id,
                    target=r.target_entity_id,
                    label=r.relation_type.replace("_", " "),
                    relation_type=r.relation_type,
                    weight=r.weight,
                    confidence=r.confidence_score,
                    evidence_ids=r.source_evidence_ids or [],
                )
            )

        # Identify key suspects by highest betweenness / degree centrality
        sorted_nodes = sorted(nodes, key=lambda n: (n.betweenness, n.degree), reverse=True)
        key_suspects = [n.label for n in sorted_nodes[:3]]
        high_centrality = [
            {"id": n.id, "label": n.label, "type": n.type, "betweenness": n.betweenness, "degree": n.degree}
            for n in sorted_nodes[:5]
        ]

        return KnowledgeGraphData(
            nodes=nodes,
            edges=edges,
            total_nodes=len(nodes),
            total_edges=len(edges),
            key_suspects=key_suspects,
            high_centrality_nodes=high_centrality,
        )

    async def add_entity(self, data: EntityCreate) -> Entity:
        existing = await self.entity_repo.get_by_name(data.case_id, data.name)
        if existing:
            existing.mentions_count += 1
            if data.source_evidence_ids:
                existing.source_evidence_ids = list(set(existing.source_evidence_ids + data.source_evidence_ids))
            return await self.entity_repo.update(existing)

        entity = Entity(
            case_id=data.case_id,
            name=data.name,
            entity_type=data.entity_type,
            category=data.category,
            role_description=data.role_description,
            confidence_score=data.confidence_score,
            source_evidence_ids=data.source_evidence_ids,
            metadata_payload=data.metadata_payload,
        )
        return await self.entity_repo.create(entity)

    async def add_relationship(self, data: RelationshipCreate) -> Relationship:
        existing = await self.rel_repo.get_between_entities(
            data.case_id, data.source_entity_id, data.target_entity_id
        )
        if existing:
            existing.weight += 0.5
            if data.source_evidence_ids:
                existing.source_evidence_ids = list(set(existing.source_evidence_ids + data.source_evidence_ids))
            return await self.rel_repo.update(existing)

        rel = Relationship(
            case_id=data.case_id,
            source_entity_id=data.source_entity_id,
            target_entity_id=data.target_entity_id,
            relation_type=data.relation_type,
            description=data.description,
            weight=data.weight,
            confidence_score=data.confidence_score,
            source_evidence_ids=data.source_evidence_ids,
            metadata_payload=data.metadata_payload,
        )
        return await self.rel_repo.create(rel)
