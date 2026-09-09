from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.graph_service import KnowledgeGraphService
from app.schemas.graph import KnowledgeGraphData, EntityCreate, EntityOut, RelationshipCreate, RelationshipOut

router = APIRouter(prefix="/graph", tags=["Knowledge Graph"])


@router.get("/{case_id}", response_model=KnowledgeGraphData)
async def get_case_knowledge_graph(case_id: str, session: AsyncSession = Depends(get_db)):
    service = KnowledgeGraphService(session)
    return await service.get_case_graph(case_id)


@router.post("/entity", response_model=EntityOut, status_code=status.HTTP_201_CREATED)
async def create_entity(data: EntityCreate, session: AsyncSession = Depends(get_db)):
    service = KnowledgeGraphService(session)
    saved = await service.add_entity(data)
    return EntityOut.model_validate(saved)


@router.post("/relationship", response_model=RelationshipOut, status_code=status.HTTP_201_CREATED)
async def create_relationship(data: RelationshipCreate, session: AsyncSession = Depends(get_db)):
    service = KnowledgeGraphService(session)
    saved = await service.add_relationship(data)
    return RelationshipOut.model_validate(saved)
