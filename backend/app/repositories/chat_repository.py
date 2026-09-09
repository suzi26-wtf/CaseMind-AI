from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.chat_message import ChatMessage
from app.repositories.base_repository import BaseRepository


class ChatRepository(BaseRepository[ChatMessage]):
    def __init__(self, session: AsyncSession):
        super().__init__(ChatMessage, session)

    async def list_by_case(self, case_id: str, limit: int = 100) -> List[ChatMessage]:
        stmt = (
            select(ChatMessage)
            .where(ChatMessage.case_id == case_id)
            .order_by(ChatMessage.created_at.asc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
