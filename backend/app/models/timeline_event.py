from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, Float, Boolean, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.case import Case
    from app.models.evidence import Evidence


class TimelineEvent(Base, UUIDMixin, TimestampMixin):
    """
    Chronological event sequenced across extracted evidence, EXIF timestamps, and documents.
    """
    __tablename__ = "timeline_events"

    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=False)
    evidence_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("evidence.id", ondelete="SET NULL"), nullable=True)
    event_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="INCIDENT", index=True, nullable=False)  # COMMUNICATION, TRANSACTION, TRAVEL, FORENSIC_DISCOVERY, INCIDENT, FILING, MEDIA_CREATION
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    actor_names: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    source_label: Mapped[str] = mapped_column(String(255), default="Document Ingest", nullable=False)
    
    # Conflict detection
    is_conflicting: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    conflict_details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    case: Mapped["Case"] = relationship("Case", back_populates="timeline_events")
    evidence: Mapped[Optional["Evidence"]] = relationship("Evidence", back_populates="timeline_events")
