from datetime import datetime
from typing import List, Optional, Dict, Any, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, JSON, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.case import Case
    from app.models.custody_log import CustodyLog
    from app.models.forensic_artifact import ForensicArtifact
    from app.models.timeline_event import TimelineEvent
    from app.models.investigation_note import InvestigationNote


class Evidence(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "evidence"

    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=False)
    evidence_number: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)  # IMAGE, PDF, DOCUMENT, TEXT, OTHER
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)  # Immutable Ingest Hash
    source_origin: Mapped[str] = mapped_column(String(255), default="Digital Ingest", nullable=False)
    
    status: Mapped[str] = mapped_column(String(50), default="PENDING", index=True, nullable=False)  # PENDING, PROCESSING, ANALYZED, FAILED
    integrity_status: Mapped[str] = mapped_column(String(50), default="VERIFIED", nullable=False)  # VERIFIED, TAMPERED, UNCHECKED
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    uploaded_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    metadata_extracted: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    case: Mapped["Case"] = relationship("Case", back_populates="evidence_items")
    custody_logs: Mapped[List["CustodyLog"]] = relationship("CustodyLog", back_populates="evidence", cascade="all, delete-orphan")
    forensic_artifacts: Mapped[List["ForensicArtifact"]] = relationship("ForensicArtifact", back_populates="evidence", cascade="all, delete-orphan")
    timeline_events: Mapped[List["TimelineEvent"]] = relationship("TimelineEvent", back_populates="evidence", cascade="all, delete-orphan")
    notes: Mapped[List["InvestigationNote"]] = relationship("InvestigationNote", back_populates="evidence")
