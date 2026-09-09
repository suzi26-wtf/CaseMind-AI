from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.custody_log import CustodyLog
from app.repositories.base_repository import BaseRepository


class CustodyRepository(BaseRepository[CustodyLog]):
    def __init__(self, session: AsyncSession):
        super().__init__(CustodyLog, session)

    async def list_by_evidence(self, evidence_id: str) -> List[CustodyLog]:
        stmt = (
            select(CustodyLog)
            .where(CustodyLog.evidence_id == evidence_id)
            .order_by(CustodyLog.timestamp.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
