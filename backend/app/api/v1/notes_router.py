from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.note import InvestigationNoteCreate, InvestigationNoteUpdate, InvestigationNoteRead
from app.services.note_service import NoteService

router = APIRouter(prefix="/notes", tags=["Investigation Notes"])


@router.post("", response_model=InvestigationNoteRead)
async def create_investigation_note(
    data: InvestigationNoteCreate,
    session: AsyncSession = Depends(get_db),
):
    service = NoteService(session)
    return await service.create_note(data)


@router.get("/case/{case_id}", response_model=List[InvestigationNoteRead])
async def list_case_notes(
    case_id: str,
    session: AsyncSession = Depends(get_db),
):
    service = NoteService(session)
    return await service.list_notes_by_case(case_id)


@router.put("/{note_id}", response_model=InvestigationNoteRead)
async def update_investigation_note(
    note_id: str,
    data: InvestigationNoteUpdate,
    session: AsyncSession = Depends(get_db),
):
    service = NoteService(session)
    return await service.update_note(note_id, data)


@router.delete("/{note_id}")
async def delete_investigation_note(
    note_id: str,
    session: AsyncSession = Depends(get_db),
):
    service = NoteService(session)
    success = await service.delete_note(note_id)
    return {"status": "success", "deleted": success}
