from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.investigation_note import InvestigationNote
from app.repositories.base_repository import BaseRepository


class NoteRepository(BaseRepository[InvestigationNote]):
    def __init__(self, session: AsyncSession):
        super().__init__(InvestigationNote, session)

    async def list_by_case(self, case_id: str) -> List[InvestigationNote]:
        stmt = (
            select(InvestigationNote)
            .where(InvestigationNote.case_id == case_id)
            .order_by(InvestigationNote.is_pinned.desc(), InvestigationNote.created_at.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def list_by_evidence(self, evidence_id: str) -> List[InvestigationNote]:
        stmt = (
            select(InvestigationNote)
            .where(InvestigationNote.evidence_id == evidence_id)
            .order_by(InvestigationNote.created_at.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())
