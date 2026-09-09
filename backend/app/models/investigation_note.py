from sqlalchemy import Column, String, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class InvestigationNote(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "investigation_notes"

    case_id = Column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True)
    evidence_id = Column(String(36), ForeignKey("evidence.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    tags = Column(JSON, default=list, nullable=False)
    source_type = Column(String(50), default="MANUAL_INVESTIGATOR", nullable=False)
    is_pinned = Column(Boolean, default=False, nullable=False)
    linked_algorithms = Column(JSON, default=list, nullable=False)

    case = relationship("Case", back_populates="notes")
    evidence = relationship("Evidence", back_populates="notes")
