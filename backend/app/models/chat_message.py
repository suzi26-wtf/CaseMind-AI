from typing import List, Dict, Any, Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, JSON, Float, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.case import Case


class ChatMessage(Base, UUIDMixin, TimestampMixin):
    """
    Investigative Copilot Chat Message with Explainability and Telemetry.
    """
    __tablename__ = "chat_messages"

    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=False)
    sender: Mapped[str] = mapped_column(String(20), nullable=False)  # USER, ASSISTANT, SYSTEM
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Explainability & Audit Telemetry
    reasoning_steps: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    cited_evidence_ids: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    alternative_hypotheses: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    
    prompt_used: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    model_name: Mapped[str] = mapped_column(String(100), default="gemini-2.5-flash", nullable=False)
    token_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    case: Mapped["Case"] = relationship("Case", back_populates="chat_messages")
