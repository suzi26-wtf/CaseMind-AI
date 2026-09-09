from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.timeline_service import TimelineService
from app.schemas.timeline import TimelineSummary, TimelineEventCreate, TimelineEventOut

router = APIRouter(prefix="/timeline", tags=["Dynamic Timeline"])


@router.get("/{case_id}", response_model=TimelineSummary)
async def get_case_timeline(
    case_id: str,
    category: Optional[str] = None,
    conflicts_only: bool = Query(False),
    session: AsyncSession = Depends(get_db),
):
    service = TimelineService(session)
    return await service.get_case_timeline(case_id, category=category, conflicts_only=conflicts_only)


@router.post("/event", response_model=TimelineEventOut, status_code=status.HTTP_201_CREATED)
async def add_timeline_event(data: TimelineEventCreate, session: AsyncSession = Depends(get_db)):
    service = TimelineService(session)
    return await service.add_event(data)


@router.post("/{case_id}/detect-conflicts")
async def detect_timeline_conflicts(case_id: str, session: AsyncSession = Depends(get_db)):
    service = TimelineService(session)
    count = await service.detect_temporal_conflicts(case_id)
    return {"status": "SUCCESS", "conflicts_detected": count}
