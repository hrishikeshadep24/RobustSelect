"""API v1 router."""
from fastapi import APIRouter
from .endpoints import research, literature, datasets, phase1, jobs

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(research.router)
api_router.include_router(literature.router)
api_router.include_router(datasets.router)
api_router.include_router(phase1.router)
api_router.include_router(jobs.router)
