from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.models.case import Case
from app.models.evidence import Evidence
from app.models.entity import Entity
from app.models.timeline_event import TimelineEvent
from app.repositories.base_repository import BaseRepository


class CaseRepository(BaseRepository[Case]):
    def __init__(self, session: AsyncSession):
        super().__init__(Case, session)

    async def get_by_case_number(self, case_number: str) -> Optional[Case]:
        stmt = (
            select(Case)
            .options(
                selectinload(Case.evidence_items),
                selectinload(Case.entities),
                selectinload(Case.timeline_events),
            )
            .where(Case.case_number == case_number)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_details(self, case_id: str) -> Optional[Case]:
        stmt = (
            select(Case)
            .options(
                selectinload(Case.evidence_items),
                selectinload(Case.entities),
                selectinload(Case.relationships),
                selectinload(Case.timeline_events),
                selectinload(Case.reports),
            )
            .where(Case.id == case_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_cases_summary(self, status: Optional[str] = None, limit: int = 50, skip: int = 0) -> List[Case]:
        stmt = (
            select(Case)
            .options(
                selectinload(Case.evidence_items),
                selectinload(Case.entities),
                selectinload(Case.timeline_events),
            )
            .order_by(Case.created_at.desc())
        )
        if status:
            stmt = stmt.where(Case.status == status)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
