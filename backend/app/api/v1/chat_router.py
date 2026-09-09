from typing import List
from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.chat_service import ChatService
from app.schemas.chat import ChatRequest, ChatMessageOut

router = APIRouter(prefix="/chat", tags=["AI Copilot"])


@router.post("", response_model=ChatMessageOut)
async def send_chat_message(request: ChatRequest, session: AsyncSession = Depends(get_db)):
    service = ChatService(session)
    return await service.send_message(request)


@router.post("/stream")
async def stream_chat_message(request: ChatRequest, session: AsyncSession = Depends(get_db)):
    service = ChatService(session)
    return StreamingResponse(
        service.stream_chat(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/history/{case_id}", response_model=List[ChatMessageOut])
async def get_chat_history(case_id: str, session: AsyncSession = Depends(get_db)):
    service = ChatService(session)
    return await service.list_history(case_id)
