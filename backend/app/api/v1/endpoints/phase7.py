"""Phase 7 API endpoints: Frozen Plan Provenance & Final Test Evaluation Status."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from fastapi import APIRouter
import yaml
from app.core.config import settings

router = APIRouter(prefix="/phase7", tags=["phase7"])
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
CONFIG_DIR = ROOT_DIR / "config"
DOCS_DIR = ROOT_DIR / "docs"
RESULTS_PHASE7 = ROOT_DIR / "results" / "phase7"


@router.get("/status")
def get_phase7_status():
    """Retrieve frozen plan hash, amendments, deviations log, and execution status."""
    plan_file = CONFIG_DIR / "phase7_plan.yaml"
    hash_file = CONFIG_DIR / "phase7_plan.hash"
    dev_file = DOCS_DIR / "phase7_deviations.md"
    results_file = RESULTS_PHASE7 / "phase7_results.json"

    # Plan details
    plan_info = {}
    plan_hash_recorded = ""
    plan_hash_computed = ""
    if plan_file.exists():
        raw_bytes = plan_file.read_bytes()
        plan_hash_computed = hashlib.sha256(raw_bytes).hexdigest()
        try:
            plan_info = yaml.safe_load(raw_bytes.decode("utf-8"))
        except Exception:
            pass

    if hash_file.exists():
        plan_hash_recorded = hash_file.read_text(encoding="utf-8").strip()

    # Amendments
    amendments = []
    for am_name in ["phase7_plan_amendment_1.yaml", "phase7_plan_amendment_2.yaml"]:
        am_path = CONFIG_DIR / am_name
        if am_path.exists():
            raw = am_path.read_bytes()
            am_hash = hashlib.sha256(raw).hexdigest()
            try:
                am_data = yaml.safe_load(raw.decode("utf-8"))
            except Exception:
                am_data = {}
            amendments.append({
                "filename": am_name,
                "sha256": am_hash,
                "title": am_data.get("title", am_name),
                "date": am_data.get("date", "2026-10-24"),
                "summary": am_data.get("summary", ""),
            })

    # Deviations markdown
    deviations_md = ""
    if dev_file.exists():
        deviations_md = dev_file.read_text(encoding="utf-8")

    # Results check
    executed = results_file.exists()
    results_data = None
    if executed:
        try:
            with open(results_file, "r", encoding="utf-8") as f:
                results_data = json.load(f)
        except Exception:
            executed = False

    return {
        "status": "completed" if executed else "not executed",
        "plan_frozen": True,
        "plan_version": plan_info.get("version", "1.0.0"),
        "plan_hash_recorded": plan_hash_recorded,
        "plan_hash_computed": plan_hash_computed,
        "plan_hash_matches": (plan_hash_recorded == plan_hash_computed),
        "amendments": amendments,
        "deviations_markdown": deviations_md,
        "results": results_data,
        "methods_evaluated": plan_info.get("methods", {}).get("methods_evaluated", []),
        "decision_rule": plan_info.get("research_questions", {}).get("primary", {}).get("decision_rule", ""),
    }
