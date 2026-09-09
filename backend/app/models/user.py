from typing import List, TYPE_CHECKING
from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.case import Case


class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="investigator", nullable=False)  # admin, investigator, analyst, auditor
    clearance_level: Mapped[str] = mapped_column(String(50), default="CONFIDENTIAL", nullable=False)  # UNCLASSIFIED, RESTRICTED, CONFIDENTIAL, SECRET, TOP_SECRET
    badge_number: Mapped[str] = mapped_column(String(50), default="INV-001", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    assigned_cases: Mapped[List["Case"]] = relationship(
        "Case",
        back_populates="lead_investigator",
        cascade="all, delete-orphan",
    )
