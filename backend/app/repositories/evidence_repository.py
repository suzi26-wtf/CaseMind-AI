from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.evidence import Evidence
from app.repositories.base_repository import BaseRepository


class EvidenceRepository(BaseRepository[Evidence]):
    def __init__(self, session: AsyncSession):
        super().__init__(Evidence, session)

    async def get_with_custody(self, evidence_id: str) -> Optional[Evidence]:
        stmt = (
            select(Evidence)
            .options(
                selectinload(Evidence.custody_logs),
                selectinload(Evidence.forensic_artifacts),
                selectinload(Evidence.timeline_events),
            )
            .where(Evidence.id == evidence_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_case(self, case_id: str) -> List[Evidence]:
        stmt = (
            select(Evidence)
            .options(selectinload(Evidence.custody_logs))
            .where(Evidence.case_id == case_id)
            .order_by(Evidence.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_sha256(self, sha256_hash: str) -> Optional[Evidence]:
        stmt = select(Evidence).where(Evidence.sha256_hash == sha256_hash)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
