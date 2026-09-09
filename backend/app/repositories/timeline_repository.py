from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.timeline_event import TimelineEvent
from app.repositories.base_repository import BaseRepository


class TimelineRepository(BaseRepository[TimelineEvent]):
    def __init__(self, session: AsyncSession):
        super().__init__(TimelineEvent, session)

    async def list_by_case(
        self,
        case_id: str,
        category: Optional[str] = None,
        conflicts_only: bool = False,
    ) -> List[TimelineEvent]:
        stmt = (
            select(TimelineEvent)
            .where(TimelineEvent.case_id == case_id)
            .order_by(TimelineEvent.event_timestamp.asc())
        )
        if category:
            stmt = stmt.where(TimelineEvent.category == category)
        if conflicts_only:
            stmt = stmt.where(TimelineEvent.is_conflicting == True)
        
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
