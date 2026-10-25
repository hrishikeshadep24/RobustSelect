"""API v1 router."""
from fastapi import APIRouter
from app.core.config import settings
from .endpoints import research, literature, datasets, phase1, phase2, phase3, phase4, phase5, phase6, phase7, jobs, user_datasets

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
api_router.include_router(user_datasets.router)


@api_router.get("/methodology")
def get_methodology():
    """Retrieve rendered methodology and limitations document."""
    meth_path = settings.config_dir.parent / "docs" / "methodology.md"
    if meth_path.exists():
        return {"content": meth_path.read_text(encoding="utf-8")}
    return {"content": "Methodology document not found."}


# Evidence aliases
@api_router.get("/evidence/status")
def get_evidence_status():
    return phase7.get_phase7_status()


@api_router.get("/evidence/bundle")
def get_evidence_bundle():
    return phase7.download_evidence_bundle()
