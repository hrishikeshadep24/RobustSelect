"""Phase 3 Robustness Study API endpoints."""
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
from app.services.phase3_robustness import (
    load_robustness_results,
    load_robustness_aggregated,
    compute_robustness_aggregations,
    run_robustness_job,
    load_config_metadata,
    ROBUSTNESS_PARQUET,
    AGGREGATED_JSON,
)
from app.services.phase2_benchmark import load_baseline_results

router = APIRouter(prefix="/phase3", tags=["phase3"])
logger = get_logger(__name__)

_CONFIG_FILE = settings.config_dir / "experiment.yaml"


def _check_prerequisites() -> dict[str, Any]:
    """Verifies that Phase 1 is locked and Phase 2 baseline runs are complete."""
    p1_locked = False
    cfg_hash = ""
    kb_datasets = []

    if _CONFIG_FILE.exists():
        try:
            with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f)
            p1_locked = bool(cfg.get("locked", False))
            cfg_hash = cfg.get("version_hash", "")
            kb_datasets = cfg.get("knowledge_base_datasets", [])
        except Exception:
            pass

    p2_df = load_baseline_results()
    p2_completed = len(p2_df)
    p2_expected = len(kb_datasets) * 6 * 5  # 240
    p2_done = p2_completed >= p2_expected and p2_expected > 0

    return {
        "phase1_locked": p1_locked,
        "config_hash": cfg_hash,
        "knowledge_base_datasets": kb_datasets,
        "phase2_completed_runs": p2_completed,
        "phase2_expected_runs": p2_expected,
        "phase2_ready": p2_done,
        "ready": p1_locked and p2_done,
    }


@router.get("/status")
def get_phase3_status():
    """Returns prerequisite status, completed runs, and active job details."""
    prereqs = _check_prerequisites()
    df = load_robustness_results()
    n_completed = len(df) if not df.empty else 0
    total_expected = 3120  # 6 * 15 * 30 + 2 * 7 * 30

    active_jobs = [
        j.to_dict() for j in job_runner.list_jobs()
        if j.name.startswith("phase3_robustness") and j.status in ("running", "pending")
    ]

    return {
        **prereqs,
        "completed_runs": n_completed,
        "total_expected_runs": total_expected,
        "is_complete": n_completed >= total_expected and total_expected > 0,
        "active_job": active_jobs[0] if active_jobs else None,
    }


@router.get("/results")
def get_robustness_results():
    """Returns raw individual perturbation evaluation runs."""
    df = load_robustness_results()
    if df.empty:
        return {"records": [], "total": 0}
    return {
        "records": df.to_dict(orient="records"),
        "total": len(df),
    }


@router.get("/aggregated")
def get_aggregated_results():
    """Returns statistical aggregations across severities, AUC, stability, and Friedman test."""
    agg = load_robustness_aggregated()
    if agg is None:
        df = load_robustness_results()
        if not df.empty:
            agg = compute_robustness_aggregations(df)
        else:
            return {"summary_records": [], "friedman_by_perturbation": {}, "total_runs": 0}
    return agg


@router.get("/export/csv", response_class=PlainTextResponse)
def export_robustness_csv():
    """Exports raw robustness results table as CSV."""
    df = load_robustness_results()
    if df.empty:
        return "dataset,perturbation,severity,model,seed,clean_f1,perturbed_f1,abs_drop,rel_drop,accuracy,precision,recall,train_time,log_id,config_hash\n"
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    return stream.getvalue()


@router.post("/run")
async def start_robustness_job(background_tasks: BackgroundTasks, quick: bool = Query(False)):
    """Launches the Phase 3 robustness study in the background with SSE progress."""
    prereqs = _check_prerequisites()
    if not prereqs["ready"]:
        raise HTTPException(
            status_code=400,
            detail=f"Prerequisites not met: Phase 1 locked={prereqs['phase1_locked']}, Phase 2 ready={prereqs['phase2_ready']}",
        )

    job_name = f"phase3_robustness_{'quick' if quick else 'full'}"
    # Check if already running
    for j in job_runner.list_jobs():
        if j.name.startswith("phase3_robustness") and j.status in ("running", "pending"):
            return {"message": "Job already active", "job": j.to_dict()}

    job = job_runner.create_job(job_name)

    async def _execute_job():
        await job_runner.update_job(job.id, status="running", progress=0.0, message="Initializing Phase 3 runner...")
        try:
            class JobReporter:
                async def update(self, pct: int, msg: str, data: dict = None):
                    await job_runner.update_job(job.id, progress=pct, message=msg, data=data)

            cancel_flag = False
            def check_cancelled():
                nonlocal cancel_flag
                current_job = job_runner.get_job(job.id)
                if current_job and current_job.status == "cancelled":
                    cancel_flag = True
                return cancel_flag

            reporter = JobReporter()
            result = await run_robustness_job(
                quick=quick,
                reporter=reporter,
                cancel_check=check_cancelled,
            )

            if check_cancelled():
                await job_runner.update_job(job.id, status="cancelled", message="Job cancelled by user.")
            else:
                await job_runner.update_job(job.id, status="done", progress=100.0, message="Robustness study complete.", result=result)
        except Exception as e:
            logger.error(f"Error in Phase 3 job {job.id}: {e}", exc_info=True)
            await job_runner.update_job(job.id, status="failed", error=str(e), message=f"Failed: {e}")

    background_tasks.add_task(_execute_job)
    return {"message": "Phase 3 robustness job started", "job_id": job.id, "quick": quick}


@router.post("/cancel")
async def cancel_robustness_job():
    """Cancels any running Phase 3 robustness job."""
    cancelled = []
    for j in job_runner.list_jobs():
        if j.name.startswith("phase3_robustness") and j.status in ("running", "pending"):
            await job_runner.update_job(j.id, status="cancelled", message="Cancelled by user request.")
            cancelled.append(j.id)
    return {"cancelled_jobs": cancelled}
