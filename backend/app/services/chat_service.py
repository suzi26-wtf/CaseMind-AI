import time
from typing import List, Dict, Any, Optional, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_message import ChatMessage
from app.repositories.chat_repository import ChatRepository
from app.repositories.case_repository import CaseRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.providers.provider_registry import AIProviderRegistry
from app.schemas.chat import ChatRequest, ChatMessageOut
from app.core.exceptions import NotFoundException
from app.core.logging import logger


class ChatService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.chat_repo = ChatRepository(session)
        self.case_repo = CaseRepository(session)
        self.evidence_repo = EvidenceRepository(session)

    async def _gather_context_items(self, case_id: str, focus_ids: List[str] = None) -> List[Dict[str, Any]]:
        evidence_items = await self.evidence_repo.list_by_case(case_id)
        if focus_ids:
            evidence_items = [e for e in evidence_items if e.id in focus_ids]

        context_items = []
        for ev in evidence_items:
            snippet = f"Title: {ev.title}\nOrigin: {ev.source_origin}\nFile: {ev.original_filename}"
            if ev.description:
                snippet += f"\nDescription: {ev.description}"
            context_items.append({
                "id": ev.id,
                "evidence_number": ev.evidence_number,
                "title": ev.title,
                "file_type": ev.file_type,
                "sha256_hash": ev.sha256_hash,
                "integrity_status": ev.integrity_status,
                "content_snippet": snippet,
            })
        return context_items

    async def send_message(self, request: ChatRequest) -> ChatMessageOut:
        case = await self.case_repo.get(request.case_id)
        if not case:
            raise NotFoundException("Case", request.case_id)

        # 1. Save user query
        user_msg = ChatMessage(
            case_id=request.case_id,
            sender="USER",
            content=request.message,
            reasoning_steps=[],
            cited_evidence_ids=[],
            confidence_score=1.0,
            alternative_hypotheses=[],
            prompt_used="",
            model_name="user",
            token_count=len(request.message) // 4,
            latency_ms=0,
        )
        await self.chat_repo.create(user_msg)

        # 2. Gather evidence context
        context_items = await self._gather_context_items(request.case_id, request.focus_evidence_ids)

        # 3. Call AI Provider
        provider = AIProviderRegistry.get_provider()
        ai_res = await provider.generate_reasoning(
            prompt=request.message,
            context_items=context_items,
            temperature=request.temperature,
        )

        # 4. Save assistant response with explainability metadata
        assistant_msg = ChatMessage(
            case_id=request.case_id,
            sender="ASSISTANT",
            content=ai_res["content"],
            reasoning_steps=ai_res.get("reasoning_steps", []),
            cited_evidence_ids=ai_res.get("cited_evidence_ids", []),
            confidence_score=ai_res.get("confidence_score", 0.95),
            alternative_hypotheses=ai_res.get("alternative_hypotheses", []),
            prompt_used=ai_res.get("prompt_used", ""),
            model_name=ai_res.get("model_name", provider.model_name),
            token_count=ai_res.get("token_count", 0),
            latency_ms=ai_res.get("latency_ms", 0),
        )
        saved_msg = await self.chat_repo.create(assistant_msg)

        return ChatMessageOut.model_validate(saved_msg)

    async def stream_chat(self, request: ChatRequest) -> AsyncGenerator[str, None]:
        context_items = await self._gather_context_items(request.case_id, request.focus_evidence_ids)
        provider = AIProviderRegistry.get_provider()
        async for chunk in provider.stream_reasoning(request.message, context_items, temperature=request.temperature):
            yield chunk

    async def list_history(self, case_id: str) -> List[ChatMessageOut]:
        messages = await self.chat_repo.list_by_case(case_id)
        return [ChatMessageOut.model_validate(m) for m in messages]
