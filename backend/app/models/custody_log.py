from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin

if TYPE_CHECKING:
    from app.models.evidence import Evidence


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class CustodyLog(Base, UUIDMixin):
    """
    Immutable Audit Trail for Evidence Chain of Custody.
    Logs every action: INTAKE, VERIFICATION, TRANSFER, FORENSIC_SCAN, ANNOTATION, EXPORT.
    """
    __tablename__ = "custody_logs"

    evidence_id: Mapped[str] = mapped_column(String(36), ForeignKey("evidence.id", ondelete="CASCADE"), index=True, nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # INTAKE, VERIFICATION_SUCCESS, VERIFICATION_FAILURE, FORENSIC_SCAN, ANNOTATION, TRANSFER, EXPORT
    actor_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    actor_name: Mapped[str] = mapped_column(String(255), default="System Ingest", nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    recorded_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    signature_digest: Mapped[str] = mapped_column(String(128), default="", nullable=False)

    # Relationships
    evidence: Mapped["Evidence"] = relationship("Evidence", back_populates="custody_logs")
