from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.investigation_note import InvestigationNote
from app.repositories.note_repository import NoteRepository
from app.repositories.case_repository import CaseRepository
from app.schemas.note import InvestigationNoteCreate, InvestigationNoteUpdate, InvestigationNoteRead
from app.core.exceptions import NotFoundException


class NoteService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.note_repo = NoteRepository(session)
        self.case_repo = CaseRepository(session)

    async def create_note(self, data: InvestigationNoteCreate) -> InvestigationNoteRead:
        case = await self.case_repo.get(data.case_id)
        if not case:
            raise NotFoundException("Case", data.case_id)

        note = InvestigationNote(
            case_id=data.case_id,
            evidence_id=data.evidence_id,
            title=data.title,
            content=data.content,
            tags=data.tags,
            source_type=data.source_type,
            is_pinned=data.is_pinned,
            linked_algorithms=data.linked_algorithms,
        )
        created = await self.note_repo.create(note)
        return InvestigationNoteRead.model_validate(created)

    async def list_notes_by_case(self, case_id: str) -> List[InvestigationNoteRead]:
        notes = await self.note_repo.list_by_case(case_id)
        return [InvestigationNoteRead.model_validate(n) for n in notes]

    async def update_note(self, note_id: str, data: InvestigationNoteUpdate) -> InvestigationNoteRead:
        note = await self.note_repo.get(note_id)
        if not note:
            raise NotFoundException("InvestigationNote", note_id)

        if data.title is not None:
            note.title = data.title
        if data.content is not None:
            note.content = data.content
        if data.tags is not None:
            note.tags = data.tags
        if data.is_pinned is not None:
            note.is_pinned = data.is_pinned
        if data.linked_algorithms is not None:
            note.linked_algorithms = data.linked_algorithms

        updated = await self.note_repo.update(note)
        return InvestigationNoteRead.model_validate(updated)

    async def delete_note(self, note_id: str) -> bool:
        note = await self.note_repo.get(note_id)
        if not note:
            raise NotFoundException("InvestigationNote", note_id)
        return await self.note_repo.delete(note_id)
