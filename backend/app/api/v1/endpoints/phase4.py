"""Phase 4 API endpoints."""
from fastapi import APIRouter
from app.services.phase4_analysis import run_phase4_analysis, RESULTS_DIR
import json

router = APIRouter(prefix="/phase4", tags=["phase4"])


@router.get("/summary")
def get_phase4_summary():
    """Retrieve Phase 4 analysis summary."""
    summary_path = RESULTS_DIR / "summary.json"
    if not summary_path.exists():
        res = run_phase4_analysis()
        return res["findings"]
    with open(summary_path, "r", encoding="utf-8") as f:
        return json.load(f)


@router.post("/run")
def execute_phase4():
    """Execute full Phase 4 analysis job."""
    res = run_phase4_analysis()
    return {
        "status": "complete",
        "n_profiles": len(res["df_profiles"]),
        "n_tests": len(res["df_all_tests"]),
        "findings": res["findings"],
    }
