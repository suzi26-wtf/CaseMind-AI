from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.explainability_service import ExplainabilityService
from app.schemas.explainability import ExplainabilityTelemetry

router = APIRouter(prefix="/explainability", tags=["Explainability & Audit Telemetry"])


@router.get("/{message_id}", response_model=ExplainabilityTelemetry)
async def get_explainability_telemetry(message_id: str, session: AsyncSession = Depends(get_db)):
    service = ExplainabilityService(session)
    return await service.get_message_explainability(message_id)
