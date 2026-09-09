from typing import Dict, Any, Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, JSON, Float, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.evidence import Evidence


class ForensicArtifact(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "forensic_artifacts"

    evidence_id: Mapped[str] = mapped_column(String(36), ForeignKey("evidence.id", ondelete="CASCADE"), index=True, nullable=False)
    artifact_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)  # EXIF, ELA, NOISE, OCR_TEXT, CLAUSES, CONTRADICTIONS, AI_GENERATED_ESTIMATE
    artifact_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    anomaly_detected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verdict_summary: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    data_payload: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    evidence: Mapped["Evidence"] = relationship("Evidence", back_populates="forensic_artifacts")
