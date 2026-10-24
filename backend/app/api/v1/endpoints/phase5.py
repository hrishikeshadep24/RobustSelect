"""Phase 5 API endpoints: Robustness Knowledge Base & Prior Recommendation Engine."""
from __future__ import annotations

import json
from pathlib import Path
from fastapi import APIRouter
import pandas as pd
from app.core.config import settings

router = APIRouter(prefix="/phase5", tags=["phase5"])
PHASE5_DIR = settings.results_dir / "phase5"


@router.get("/summary")
def get_phase5_summary():
    """Retrieve Phase 5 knowledge base summary."""
    sum_path = PHASE5_DIR / "summary.json"
    if sum_path.exists():
        with open(sum_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"status": "unavailable"}


@router.get("/lodo")
def get_phase5_lodo():
    """Retrieve Phase 5 Nested LODO evaluation results and verdict."""
    lodo_path = PHASE5_DIR / "lodo_evaluation.json"
    if lodo_path.exists():
        with open(lodo_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"status": "unavailable", "comparison_table": [], "outer_folds": []}


@router.get("/unseen")
def get_phase5_unseen():
    """Retrieve Phase 5 unseen datasets prior recommendations."""
    unseen_path = PHASE5_DIR / "unseen_priors.json"
    if unseen_path.exists():
        with open(unseen_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"status": "unavailable"}


@router.get("/kb")
def get_phase5_kb():
    """Retrieve Knowledge Base schema, columns, and records."""
    kb_path = PHASE5_DIR / "knowledge_base.parquet"
    if not kb_path.exists():
        return {"status": "unavailable", "columns": [], "n_rows": 0, "records": []}
    df = pd.read_parquet(kb_path)
    # Convert first 100 rows to records for inspection
    records = df.head(100).to_dict(orient="records")
    return {
        "status": "available",
        "n_rows": len(df),
        "columns": list(df.columns),
        "datasets": sorted(list(df["dataset"].unique())),
        "models": sorted(list(df["model"].unique())),
        "perturbations": sorted(list(df["perturbation"].unique())),
        "sample_records": records,
    }
