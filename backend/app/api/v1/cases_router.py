from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.case_service import CaseService
from app.schemas.case import CaseCreate, CaseUpdate, CaseOut
from app.api.deps import get_current_user_optional
from app.models.user import User

router = APIRouter(prefix="/cases", tags=["Case Workspaces"])


@router.get("", response_model=List[CaseOut])
async def list_cases(
    status: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    session: AsyncSession = Depends(get_db),
):
    service = CaseService(session)
    return await service.list_cases(status=status, skip=skip, limit=limit)


@router.post("", response_model=CaseOut, status_code=status.HTTP_201_CREATED)
async def create_case(
    data: CaseCreate,
    user: Optional[User] = Depends(get_current_user_optional),
    session: AsyncSession = Depends(get_db),
):
    service = CaseService(session)
    lead_id = user.id if user else None
    return await service.create_case(data, lead_investigator_id=lead_id)


@router.get("/{case_id}", response_model=CaseOut)
async def get_case(case_id: str, session: AsyncSession = Depends(get_db)):
    service = CaseService(session)
    return await service.get_case(case_id)


@router.patch("/{case_id}", response_model=CaseOut)
async def update_case(case_id: str, data: CaseUpdate, session: AsyncSession = Depends(get_db)):
    service = CaseService(session)
    return await service.update_case(case_id, data)


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_case(case_id: str, session: AsyncSession = Depends(get_db)):
    service = CaseService(session)
    await service.delete_case(case_id)
    return None
