from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from sqlalchemy.orm import selectinload
from app.models.relationship import Relationship
from app.repositories.base_repository import BaseRepository


class RelationshipRepository(BaseRepository[Relationship]):
    def __init__(self, session: AsyncSession):
        super().__init__(Relationship, session)

    async def list_by_case(self, case_id: str) -> List[Relationship]:
        stmt = (
            select(Relationship)
            .options(
                selectinload(Relationship.source_entity),
                selectinload(Relationship.target_entity),
            )
            .where(Relationship.case_id == case_id)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_between_entities(self, case_id: str, entity_a_id: str, entity_b_id: str) -> Optional[Relationship]:
        stmt = (
            select(Relationship)
            .where(
                Relationship.case_id == case_id,
                or_(
                    and_(Relationship.source_entity_id == entity_a_id, Relationship.target_entity_id == entity_b_id),
                    and_(Relationship.source_entity_id == entity_b_id, Relationship.target_entity_id == entity_a_id),
                )
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
