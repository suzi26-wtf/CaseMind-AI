from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.forensic_artifact import ForensicArtifact
from app.repositories.base_repository import BaseRepository


class ForensicArtifactRepository(BaseRepository[ForensicArtifact]):
    def __init__(self, session: AsyncSession):
        super().__init__(ForensicArtifact, session)

    async def list_by_evidence(self, evidence_id: str) -> List[ForensicArtifact]:
        stmt = (
            select(ForensicArtifact)
            .where(ForensicArtifact.evidence_id == evidence_id)
            .order_by(ForensicArtifact.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_type(self, evidence_id: str, artifact_type: str) -> Optional[ForensicArtifact]:
        stmt = (
            select(ForensicArtifact)
            .where(
                ForensicArtifact.evidence_id == evidence_id,
                ForensicArtifact.artifact_type == artifact_type,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
