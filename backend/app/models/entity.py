from typing import List, Dict, Any, Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, JSON, Float, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.case import Case
    from app.models.relationship import Relationship


class Entity(Base, UUIDMixin, TimestampMixin):
    """
    Named Entity extracted from evidence items (Person, Org, Account, Location, IP, etc.).
    """
    __tablename__ = "entities"

    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)  # PERSON, ORGANIZATION, LOCATION, BANK_ACCOUNT, CRYPTO_WALLET, EMAIL, PHONE, VEHICLE, IP_ADDRESS, DATE
    category: Mapped[str] = mapped_column(String(50), default="PRIMARY", nullable=False)  # SUSPECT, VICTIM, SHELL_COMPANY, ASSET, INFRASTRUCTURE, WITNESS
    role_description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    mentions_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    source_evidence_ids: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    metadata_payload: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    case: Mapped["Case"] = relationship("Case", back_populates="entities")
    outgoing_relationships: Mapped[List["Relationship"]] = relationship(
        "Relationship",
        foreign_keys="[Relationship.source_entity_id]",
        back_populates="source_entity",
        cascade="all, delete-orphan",
    )
    incoming_relationships: Mapped[List["Relationship"]] = relationship(
        "Relationship",
        foreign_keys="[Relationship.target_entity_id]",
        back_populates="target_entity",
        cascade="all, delete-orphan",
    )
