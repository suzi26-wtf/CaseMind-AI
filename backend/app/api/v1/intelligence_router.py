from typing import Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.investigation import MissionControlData
from app.services.intelligence_service import IntelligenceService

router = APIRouter(prefix="/intelligence", tags=["Mission Control & Intelligence"])


@router.get("/case/{case_id}/mission-control", response_model=MissionControlData)
async def get_case_mission_control(
    case_id: str,
    session: AsyncSession = Depends(get_db),
):
    service = IntelligenceService(session)
    return await service.get_mission_control(case_id)


@router.post("/case/{case_id}/missions/{mission_id}/execute")
async def execute_case_mission(
    case_id: str,
    mission_id: str,
    session: AsyncSession = Depends(get_db),
):
    service = IntelligenceService(session)
    return await service.execute_mission(case_id, mission_id)
