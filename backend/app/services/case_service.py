import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.case import Case
from app.repositories.case_repository import CaseRepository
from app.schemas.case import CaseCreate, CaseUpdate, CaseOut
from app.core.exceptions import NotFoundException


class CaseService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = CaseRepository(session)

    async def create_case(self, data: CaseCreate, lead_investigator_id: Optional[str] = None) -> CaseOut:
        # Generate case number e.g. CASE-2026-XXXX
        short_id = uuid.uuid4().hex[:6].upper()
        case_number = f"CASE-2026-{short_id}"

        case_obj = Case(
            case_number=case_number,
            title=data.title,
            description=data.description,
            status=data.status,
            priority=data.priority,
            security_clearance=data.security_clearance,
            tags=data.tags,
            incident_date=data.incident_date,
            lead_investigator_id=lead_investigator_id,
            summary_ai="",
        )
        created = await self.repo.create(case_obj)
        return self._to_case_out(created)

    async def get_case(self, case_id: str) -> CaseOut:
        case_obj = await self.repo.get_with_details(case_id)
        if not case_obj:
            raise NotFoundException("Case", case_id)
        return self._to_case_out(case_obj)

    async def list_cases(self, status: Optional[str] = None, skip: int = 0, limit: int = 50) -> List[CaseOut]:
        cases = await self.repo.list_cases_summary(status=status, skip=skip, limit=limit)
        return [self._to_case_out(c) for c in cases]

    async def update_case(self, case_id: str, data: CaseUpdate) -> CaseOut:
        case_obj = await self.repo.get(case_id)
        if not case_obj:
            raise NotFoundException("Case", case_id)

        update_dict = data.model_dump(exclude_unset=True)
        for key, val in update_dict.items():
            setattr(case_obj, key, val)

        updated = await self.repo.update(case_obj)
        return await self.get_case(updated.id)

    async def delete_case(self, case_id: str) -> bool:
        exists = await self.repo.get(case_id)
        if not exists:
            raise NotFoundException("Case", case_id)
        return await self.repo.delete(case_id)

    def _to_case_out(self, case_obj: Case) -> CaseOut:
        ev_count = len(case_obj.evidence_items) if hasattr(case_obj, "evidence_items") and case_obj.evidence_items else 0
        ent_count = len(case_obj.entities) if hasattr(case_obj, "entities") and case_obj.entities else 0
        tl_count = len(case_obj.timeline_events) if hasattr(case_obj, "timeline_events") and case_obj.timeline_events else 0

        return CaseOut(
            id=case_obj.id,
            case_number=case_obj.case_number,
            title=case_obj.title,
            description=case_obj.description,
            status=case_obj.status,
            priority=case_obj.priority,
            security_clearance=case_obj.security_clearance,
            lead_investigator_id=case_obj.lead_investigator_id,
            tags=case_obj.tags or [],
            incident_date=case_obj.incident_date,
            summary_ai=case_obj.summary_ai,
            created_at=case_obj.created_at,
            updated_at=case_obj.updated_at,
            evidence_count=ev_count,
            entity_count=ent_count,
            timeline_event_count=tl_count,
        )
