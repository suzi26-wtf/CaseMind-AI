from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.forensics_service import ForensicsService
from app.schemas.forensics import ForensicsReportOut
from app.api.deps import get_current_user_optional
from app.models.user import User

router = APIRouter(prefix="/forensics", tags=["Forensics Suite"])


@router.get("/{evidence_id}", response_model=ForensicsReportOut)
async def get_forensics_report(evidence_id: str, session: AsyncSession = Depends(get_db)):
    service = ForensicsService(session)
    return await service.get_forensics_report(evidence_id)


@router.post("/{evidence_id}/rerun", response_model=ForensicsReportOut)
async def rerun_forensics_analysis(
    evidence_id: str,
    user: User = Depends(get_current_user_optional),
    session: AsyncSession = Depends(get_db),
):
    service = ForensicsService(session)
    actor_name = user.full_name if user else "Lead Examiner"
    return await service.run_forensic_analysis(evidence_id, actor_name=actor_name)
