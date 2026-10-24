"""Phase 2 Clean Baseline Benchmark endpoints."""
from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Optional
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from fastapi.responses import PlainTextResponse
import pandas as pd
import yaml

from app.core.config import settings
from app.core.logging_config import get_logger
from app.jobs.runner import job_runner
from app.services.phase2_benchmark import (
    load_baseline_results,
    load_aggregated_results,
    compute_aggregations,
    run_benchmark_job,
    BASELINE_PARQUET,
    AGGREGATED_JSON,
)
from app.services.splits import DEFAULT_SEEDS

router = APIRouter(prefix="/phase2", tags=["phase2"])
logger = get_logger(__name__)

_CONFIG_FILE = settings.config_dir / "experiment.yaml"


def _is_phase1_locked() -> tuple[bool, str, list[str]]:
    """Checks if Phase 1 configuration is locked and extracts KB datasets and config hash."""
    if not _CONFIG_FILE.exists():
        return False, "", []
    try:
        with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        locked = bool(cfg.get("locked", False))
        cfg_hash = cfg.get("version_hash", "")
        kb_datasets = cfg.get("knowledge_base_datasets", [])
        return locked, cfg_hash, kb_datasets
    except Exception:
        return False, "", []


@router.get("/status")
def get_phase2_status():
    """Returns Phase 2 prerequisite state, progress, and run counts."""
    locked, cfg_hash, kb_datasets = _is_phase1_locked()
    df = load_baseline_results()
    n_completed = len(df) if not df.empty else 0
    total_expected = len(kb_datasets) * 6 * len(DEFAULT_SEEDS)

    active_jobs = [
        j.to_dict() for j in job_runner.list_jobs()
        if j.name.startswith("phase2_benchmark") and j.status in ("running", "pending")
    ]

    return {
        "prerequisite_locked": locked,
        "config_version_hash": cfg_hash,
        "prerequisite_message": "Phase 1 is locked. Ready to execute clean baseline benchmark." if locked else "Phase 1 configuration must be locked before running Phase 2.",
        "knowledge_base_datasets": kb_datasets,
        "completed_runs": n_completed,
        "total_expected_runs": total_expected,
        "is_complete": n_completed >= total_expected and total_expected > 0,
        "active_job": active_jobs[0] if active_jobs else None,
    }


@router.get("/results")
def get_baseline_results():
    """Returns the raw individual baseline evaluation runs."""
    df = load_baseline_results()
    if df.empty:
        return {"records": [], "total": 0}
    return {
        "records": df.to_dict(orient="records"),
        "total": len(df),
    }


@router.get("/aggregated")
def get_aggregated_results():
    """Returns statistical aggregations across seeds, rankings, and Friedman test."""
    agg = load_aggregated_results()
    if agg is None:
        df = load_baseline_results()
        if not df.empty:
            agg = compute_aggregations(df)
        else:
            return {"records": [], "dataset_summaries": [], "model_summaries": [], "friedman": None, "total_runs": 0}
    return agg


@router.get("/export/csv", response_class=PlainTextResponse)
def export_baseline_csv():
    """Exports raw baseline results table as CSV."""
    df = load_baseline_results()
    if df.empty:
        return "dataset,model,seed,val_accuracy,val_precision_macro,val_recall_macro,val_f1_macro,train_time_sec,predict_time_sec,test_f1_macro\n"
    csv_buffer = io.StringIO()
    # Exclude internal large JSON columns from CSV export
    cols = [c for c in df.columns if c not in ("val_confusion_matrix", "val_per_class_f1")]
    df[cols].to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue()


@router.post("/run")
async def start_baseline_benchmark(quick_mode: bool = False):
    """Launches the clean baseline benchmark background job."""
    locked, cfg_hash, kb_datasets = _is_phase1_locked()
    if not locked:
        raise HTTPException(
            status_code=400,
            detail="Cannot run baseline benchmark: Phase 1 configuration is not locked. Please lock Phase 1 first."
        )

    if not kb_datasets:
        raise HTTPException(status_code=400, detail="No knowledge base datasets found in locked config.")

    # Select datasets & seeds based on quick_mode
    if quick_mode:
        # 2 datasets, 6 models, 2 seeds = 24 runs
        selected_datasets = kb_datasets[:2]
        selected_seeds = DEFAULT_SEEDS[:2]
        job_title = f"phase2_benchmark_quick:{','.join(selected_datasets)}"
    else:
        # All 8 datasets, 6 models, 5 seeds = 240 runs
        selected_datasets = kb_datasets
        selected_seeds = DEFAULT_SEEDS
        job_title = "phase2_benchmark_full"

    from app.services.experiment_config import ALGORITHMS
    model_names = [a.name for a in ALGORITHMS]

    async def execute_job(reporter):
        return await run_benchmark_job(
            dataset_names=selected_datasets,
            model_names=model_names,
            seeds=selected_seeds,
            reporter=reporter,
            cancel_check=lambda: (
                reporter.job is not None
                and (
                    reporter.job.status == "cancelled"
                    or getattr(reporter.job.status, "value", None) == "cancelled"
                )
            ),
        )

    job = await job_runner.run(job_title, execute_job)
    return {
        "job_id": job.id,
        "quick_mode": quick_mode,
        "datasets": selected_datasets,
        "seeds": selected_seeds,
        "total_planned_runs": len(selected_datasets) * len(model_names) * len(selected_seeds),
    }


@router.post("/reset")
def reset_baseline_results():
    """Resets Phase 2 results (for testing or re-running from scratch)."""
    if BASELINE_PARQUET.exists():
        BASELINE_PARQUET.unlink()
    if AGGREGATED_JSON.exists():
        AGGREGATED_JSON.unlink()
    return {"ok": True, "message": "Phase 2 baseline results reset."}
