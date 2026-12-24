import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.api_router import api_router
from app.db.init_db import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("smart_agriculture.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown lifecycle manager.
    Auto-initializes tables and seeds initial scientific knowledge base data.
    """
    try:
        init_db()
        logger.info("Database schemas and seed data verified successfully.")
    except Exception as e:
        logger.warning(f"Database auto-initialization warning: {e}")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Production REST API for Smart Agriculture AI Assistant. "
        "Integrates PyTorch CNN crop diagnosis, YOLO lesion localization, "
        "NASA POWER climatological risk prediction via XGBoost, "
        "scientifically ranked management options, localized agri-marketplace, "
        "and expert consultation escalation."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# CORS Configuration for React.js client
origins = [str(origin) for origin in settings.BACKEND_CORS_ORIGINS]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:[0-9]+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes under /api/v1
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["Health"])
def root():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "api_docs": "/docs",
        "api_prefix": settings.API_V1_STR,
    }


@app.get("/healthz", tags=["Health"])
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
