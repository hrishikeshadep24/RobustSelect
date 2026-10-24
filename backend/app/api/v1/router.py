"""API v1 router."""
from fastapi import APIRouter
from .endpoints import research, literature, datasets, phase1, phase2, phase3, phase4, phase5, phase6, phase7, jobs

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(research.router)
api_router.include_router(literature.router)
api_router.include_router(datasets.router)
api_router.include_router(phase1.router)
api_router.include_router(phase2.router)
api_router.include_router(phase3.router)
api_router.include_router(phase4.router)
api_router.include_router(phase5.router)
api_router.include_router(phase6.router)
api_router.include_router(phase7.router)
api_router.include_router(jobs.router)

