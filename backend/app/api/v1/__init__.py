from fastapi import APIRouter
from app.api.v1.auth_router import router as auth_router
from app.api.v1.cases_router import router as cases_router
from app.api.v1.evidence_router import router as evidence_router
from app.api.v1.forensics_router import router as forensics_router
from app.api.v1.graph_router import router as graph_router
from app.api.v1.timeline_router import router as timeline_router
from app.api.v1.chat_router import router as chat_router
from app.api.v1.explainability_router import router as explainability_router
from app.api.v1.reports_router import router as reports_router
from app.api.v1.notes_router import router as notes_router
from app.api.v1.intelligence_router import router as intelligence_router
from app.api.v1.health_router import router as health_router

api_v1_router = APIRouter()

api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(cases_router)
api_v1_router.include_router(evidence_router)
api_v1_router.include_router(forensics_router)
api_v1_router.include_router(graph_router)
api_v1_router.include_router(timeline_router)
api_v1_router.include_router(chat_router)
api_v1_router.include_router(explainability_router)
api_v1_router.include_router(reports_router)
api_v1_router.include_router(notes_router)
api_v1_router.include_router(intelligence_router)

__all__ = ["api_v1_router"]
