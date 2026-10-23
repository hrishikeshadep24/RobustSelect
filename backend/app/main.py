"""FastAPI application factory."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .core.config import settings
from .core.logging_config import configure_logging, get_logger
from .core.database import create_db_and_tables
from .api.v1.router import api_router

configure_logging()
logger = get_logger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Research platform for adaptive ensemble meta-learning under data quality perturbations.",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)

    @app.get("/health")
    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "version": settings.app_version, "app": settings.app_name}

    @app.on_event("startup")
    def startup():
        create_db_and_tables()
        logger.info(f"DataSense API starting — {settings.app_name} v{settings.app_version}")

    return app


app = create_app()
