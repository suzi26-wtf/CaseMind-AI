from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import engine, Base, async_session_maker
from app.core.logging import setup_logging, logger
from app.core.exceptions import CaseMindException
from app.api.v1 import api_v1_router
from app.services.seed_service import SeedDataService


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Initializing CaseMind AI Database Engine...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Auto-seed demo cases
    async with async_session_maker() as session:
        try:
            await SeedDataService.seed_all(session)
        except Exception as e:
            logger.warning(f"Initial seed notice: {e}")

    logger.info("CaseMind AI Backend initialized and ready for investigation workflows.")
    yield
    logger.info("Shutting down CaseMind AI Backend.")
    await engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-Powered Digital Investigation & Multimedia Forensics Workspace.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Exception Handler for Domain Errors
@app.exception_handler(CaseMindException)
async def casemind_exception_handler(request: Request, exc: CaseMindException):
    return JSONResponse(
        status_code=400,
        content={"error": exc.code, "message": exc.message},
    )

# Mount static storage for evidence files and generated reports
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads")
app.mount("/storage", StaticFiles(directory=str(settings.STORAGE_DIR)), name="storage")

# Mount API Routers
app.include_router(api_v1_router, prefix=settings.API_V1_STR)


@app.get("/")
async def root():
    return {
        "title": settings.PROJECT_NAME,
        "tagline": settings.TAGLINE,
        "version": settings.VERSION,
        "status": "OPERATIONAL",
        "docs": "/docs",
        "api_v1": settings.API_V1_STR,
    }
