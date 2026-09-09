from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.entity import Entity
from app.repositories.base_repository import BaseRepository


class EntityRepository(BaseRepository[Entity]):
    def __init__(self, session: AsyncSession):
        super().__init__(Entity, session)

    async def list_by_case(self, case_id: str) -> List[Entity]:
        stmt = (
            select(Entity)
            .where(Entity.case_id == case_id)
            .order_by(Entity.mentions_count.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_name(self, case_id: str, name: str) -> Optional[Entity]:
        stmt = (
            select(Entity)
            .where(
                Entity.case_id == case_id,
                Entity.name.ilike(name.strip()),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
