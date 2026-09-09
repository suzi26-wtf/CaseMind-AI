from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.report_service import ReportService
from app.schemas.report import ReportCreateRequest, ReportOut
from app.api.deps import get_current_user_optional
from app.models.user import User

router = APIRouter(prefix="/reports", tags=["Forensic Reports"])


@router.post("/generate", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
async def generate_investigation_report(
    request: ReportCreateRequest,
    user: User = Depends(get_current_user_optional),
    session: AsyncSession = Depends(get_db),
):
    service = ReportService(session)
    if user and user.full_name:
        request.investigator_name = user.full_name
    return await service.generate_report(request)


@router.get("/case/{case_id}", response_model=List[ReportOut])
async def list_case_reports(case_id: str, session: AsyncSession = Depends(get_db)):
    service = ReportService(session)
    return await service.list_reports(case_id)
