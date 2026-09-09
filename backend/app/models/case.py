from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.evidence import Evidence
    from app.models.entity import Entity
    from app.models.relationship import Relationship
    from app.models.timeline_event import TimelineEvent
    from app.models.chat_message import ChatMessage
    from app.models.report import Report
    from app.models.investigation_note import InvestigationNote


class Case(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "cases"

    case_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", index=True, nullable=False)  # ACTIVE, IN_PROGRESS, REVIEW, CLOSED, ARCHIVED
    priority: Mapped[str] = mapped_column(String(50), default="HIGH", nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    security_clearance: Mapped[str] = mapped_column(String(50), default="CONFIDENTIAL", nullable=False)  # UNCLASSIFIED, RESTRICTED, CONFIDENTIAL, SECRET, TOP_SECRET
    lead_investigator_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    tags: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    incident_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    summary_ai: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    lead_investigator: Mapped[Optional["User"]] = relationship("User", back_populates="assigned_cases")
    evidence_items: Mapped[List["Evidence"]] = relationship("Evidence", back_populates="case", cascade="all, delete-orphan")
    entities: Mapped[List["Entity"]] = relationship("Entity", back_populates="case", cascade="all, delete-orphan")
    relationships: Mapped[List["Relationship"]] = relationship("Relationship", back_populates="case", cascade="all, delete-orphan")
    timeline_events: Mapped[List["TimelineEvent"]] = relationship("TimelineEvent", back_populates="case", cascade="all, delete-orphan")
    chat_messages: Mapped[List["ChatMessage"]] = relationship("ChatMessage", back_populates="case", cascade="all, delete-orphan")
    reports: Mapped[List["Report"]] = relationship("Report", back_populates="case", cascade="all, delete-orphan")
    notes: Mapped[List["InvestigationNote"]] = relationship("InvestigationNote", back_populates="case", cascade="all, delete-orphan")
