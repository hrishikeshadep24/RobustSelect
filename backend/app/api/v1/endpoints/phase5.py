"""Phase 5 API endpoints: Robustness Knowledge Base & Prior Recommendation Engine."""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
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


@router.post("/recommend")
async def recommend_custom_csv(
    file: UploadFile = File(...),
    target: str = Form(...),
    perturbation: str | None = Form(None),
    lmbda: float = Form(0.5),
):
    """
    On-the-fly CSV recommendation:
    Parses CSV, computes metafeatures, nearest KB neighbors, OOD flag, and prior ranking.
    """
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV files are supported.")

    temp_dir = settings.data_dir / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_file = temp_dir / f"rec_{int(time.time())}_{file.filename}"

    try:
        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Basic validation
        try:
            df = pd.read_csv(temp_file)
        except Exception as e:
            raise HTTPException(400, f"Malformed CSV file: {str(e)}")

        if target not in df.columns:
            raise HTTPException(400, f"Target column '{target}' not found in CSV. Available columns: {list(df.columns)}")

        if len(df) < 10:
            raise HTTPException(400, f"CSV contains only {len(df)} rows. Minimum required is 10 rows.")

        kb_path = PHASE5_DIR / "knowledge_base.parquet"
        if not kb_path.exists():
            raise HTTPException(503, "Knowledge base parquet is not yet built.")

        df_kb = pd.read_parquet(kb_path)
        from app.services.phase4_analysis import compute_metafeatures_table
        from app.knowledge.recommender import PriorRecommendationEngine
        from app.knowledge.on_the_fly import recommend_for_csv

        raw_meta, _, _ = compute_metafeatures_table()
        engine = PriorRecommendationEngine(df_kb, raw_meta)

        result = recommend_for_csv(
            engine,
            temp_file,
            target_col=target,
            perturbation=perturbation,
            lmbda=lmbda,
        )
        return result

    finally:
        if temp_file.exists():
            temp_file.unlink()

