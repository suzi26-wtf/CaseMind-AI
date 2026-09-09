from typing import Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.case import Case


class Report(Base, UUIDMixin, TimestampMixin):
    """
    Generated Forensic & Executive Investigation Reports.
    """
    __tablename__ = "reports"

    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), default="EXECUTIVE_DOSSIER", nullable=False)  # EXECUTIVE_DOSSIER, FORENSIC_SUMMARY, TIMELINE_CHRONOLOGY, CUSTODY_AUDIT
    format: Mapped[str] = mapped_column(String(20), default="PDF", nullable=False)  # PDF, MARKDOWN, HTML, JSON
    file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    generated_by: Mapped[str] = mapped_column(String(255), default="System", nullable=False)
    is_final: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    case: Mapped["Case"] = relationship("Case", back_populates="reports")
