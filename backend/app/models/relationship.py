from typing import List, Dict, Any, Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, JSON, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.case import Case
    from app.models.entity import Entity


class Relationship(Base, UUIDMixin, TimestampMixin):
    """
    Directional or bi-directional relationship between two extracted entities in a case.
    """
    __tablename__ = "relationships"

    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=False)
    source_entity_id: Mapped[str] = mapped_column(String(36), ForeignKey("entities.id", ondelete="CASCADE"), index=True, nullable=False)
    target_entity_id: Mapped[str] = mapped_column(String(36), ForeignKey("entities.id", ondelete="CASCADE"), index=True, nullable=False)
    relation_type: Mapped[str] = mapped_column(String(100), index=True, nullable=False)  # TRANSACTED_WITH, COMMUNICATED_WITH, OWNER_OF, AFFILIATED_WITH, TRAVELLED_TO, LOCATED_AT, EMPLOYEE_OF, SIGNATORY_OF, CO_CONSPIRATOR
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.90, nullable=False)
    source_evidence_ids: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    metadata_payload: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    case: Mapped["Case"] = relationship("Case", back_populates="relationships")
    source_entity: Mapped["Entity"] = relationship("Entity", foreign_keys=[source_entity_id], back_populates="outgoing_relationships")
    target_entity: Mapped["Entity"] = relationship("Entity", foreign_keys=[target_entity_id], back_populates="incoming_relationships")
