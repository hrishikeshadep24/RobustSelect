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


@router.get("/profiles")
def get_phase4_profiles():
    """Retrieve Phase 4 robustness profiles and thresholds."""
    prof_path = RESULTS_DIR / "profiles.json"
    if prof_path.exists():
        with open(prof_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"profiles": [], "thresholds": {}}


@router.get("/metafeatures")
def get_phase4_metafeatures():
    """Retrieve dataset meta-features."""
    meta_path = RESULTS_DIR / "metafeatures.json"
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


@router.get("/correlations")
def get_phase4_correlations():
    """Retrieve univariate correlations with permutation p-values and FDR."""
    corr_path = RESULTS_DIR / "correlations.json"
    if corr_path.exists():
        with open(corr_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"top10": [], "all_tests": []}


@router.get("/similarity")
def get_phase4_similarity():
    """Retrieve behaviour distance, Mantel test, and 2D PCA coordinates."""
    sim_path = RESULTS_DIR / "similarity.json"
    if sim_path.exists():
        with open(sim_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


@router.get("/consistency")
def get_phase4_consistency():
    """Retrieve cross-dataset Kendall W and leave-one-dataset-out stability."""
    cons_path = RESULTS_DIR / "consistency.json"
    if cons_path.exists():
        with open(cons_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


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

