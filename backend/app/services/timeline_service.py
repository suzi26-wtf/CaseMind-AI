from datetime import datetime
from typing import List, Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.timeline_event import TimelineEvent
from app.repositories.timeline_repository import TimelineRepository
from app.schemas.timeline import TimelineEventCreate, TimelineEventOut, TimelineSummary
from app.core.exceptions import NotFoundException
from app.core.logging import logger


class TimelineService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = TimelineRepository(session)

    async def get_case_timeline(
        self,
        case_id: str,
        category: Optional[str] = None,
        conflicts_only: bool = False,
    ) -> TimelineSummary:
        events = await self.repo.list_by_case(case_id, category=category, conflicts_only=conflicts_only)

        # Build categories breakdown
        cat_counts: Dict[str, int] = {}
        conflict_count = 0
        date_start: Optional[datetime] = None
        date_end: Optional[datetime] = None

        if events:
            date_start = events[0].event_timestamp
            date_end = events[-1].event_timestamp

        for ev in events:
            cat = ev.category
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
            if ev.is_conflicting:
                conflict_count += 1

        out_events = [TimelineEventOut.model_validate(ev) for ev in events]

        return TimelineSummary(
            total_events=len(out_events),
            categories_breakdown=cat_counts,
            conflict_count=conflict_count,
            date_range_start=date_start,
            date_range_end=date_end,
            events=out_events,
        )

    async def add_event(self, data: TimelineEventCreate) -> TimelineEventOut:
        ev = TimelineEvent(
            case_id=data.case_id,
            evidence_id=data.evidence_id,
            event_timestamp=data.event_timestamp,
            title=data.title,
            description=data.description,
            category=data.category,
            location=data.location,
            actor_names=data.actor_names,
            confidence_score=data.confidence_score,
            source_label=data.source_label,
            is_conflicting=data.is_conflicting,
            conflict_details=data.conflict_details,
        )
        saved = await self.repo.create(ev)
        return TimelineEventOut.model_validate(saved)

    async def detect_temporal_conflicts(self, case_id: str) -> int:
        """
        Analyzes chronological events for temporal impossibility:
        e.g. Same actor documented in two distant geographic locations within < 1 hour.
        """
        events = await self.repo.list_by_case(case_id)
        conflicts_found = 0

        # Group by actor
        actor_events: Dict[str, List[TimelineEvent]] = {}
        for ev in events:
            for actor in ev.actor_names:
                actor_events.setdefault(actor, []).append(ev)

        for actor, ev_list in actor_events.items():
            if len(ev_list) < 2:
                continue
            for i in range(len(ev_list) - 1):
                ev1 = ev_list[i]
                ev2 = ev_list[i + 1]
                time_diff = abs((ev2.event_timestamp - ev1.event_timestamp).total_seconds())

                # If within 2 hours but differing distinct cities
                if time_diff < 7200 and ev1.location and ev2.location and ev1.location != ev2.location:
                    ev1.is_conflicting = True
                    ev2.is_conflicting = True
                    conflict_msg = (
                        f"Temporal Conflict: Actor '{actor}' recorded in '{ev1.location}' at {ev1.event_timestamp.strftime('%H:%M')} "
                        f"and in '{ev2.location}' at {ev2.event_timestamp.strftime('%H:%M')} (Delta: {int(time_diff/60)} min)."
                    )
                    ev1.conflict_details = conflict_msg
                    ev2.conflict_details = conflict_msg
                    await self.repo.update(ev1)
                    await self.repo.update(ev2)
                    conflicts_found += 1

        return conflicts_found
