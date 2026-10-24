"""Phase 1 lock endpoint and experiment config management."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse
from typing import Optional
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import settings
from app.core.logging_config import get_logger
from app.services.experiment_config import (
    ExperimentConfig, AlgorithmConfig, PerturbationConfig,
    SeverityGrid, ExperimentProtocol, ALGORITHMS, PERTURBATIONS, METRICS,
    compute_metric_formulas,
)
from app.services.selection import MIN_FINAL, MAX_FINAL, MIN_UNSEEN

router = APIRouter(prefix="/phase1", tags=["phase1"])
logger = get_logger(__name__)

_CONFIG_FILE = settings.config_dir / "experiment.yaml"
_STATE_FILE = settings.config_dir / "phase1_state.json"


def _load_state() -> dict:
    if _STATE_FILE.exists():
        return json.loads(_STATE_FILE.read_text())
    return {
        "locked": False,
        "config_version": None,
        "locked_at": None,
        "git_commit": None,
        "checklist": {
            "research_question_finalized": True,
            "literature_reviewed": False,
            "datasets_selected": False,
            "algorithms_selected": True,
            "perturbations_defined": True,
            "severities_metrics_defined": True,
            "protocol_defined": True,
            "config_locked": False,
        },
    }


def _save_state(state: dict):
    _STATE_FILE.write_text(json.dumps(state, indent=2, default=str))


def _git_commit() -> Optional[str]:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, cwd=str(settings.config_dir.parent),
            timeout=5
        )
        return result.stdout.strip() or None
    except Exception:
        return None


def _get_selection() -> dict:
    sel_file = settings.processed_data_dir / "dataset_selection.json"
    if sel_file.exists():
        return json.loads(sel_file.read_text())
    return {}


@router.get("/state")
def get_phase1_state():
    state = _load_state()
    sel = _get_selection()
    if sel:
        state["checklist"]["datasets_selected"] = True
        state["checklist"]["literature_reviewed"] = True  # updated via paper reading
    return state


@router.get("/checklist")
def get_checklist():
    state = _load_state()
    checklist = state.get("checklist", {})
    done = sum(1 for v in checklist.values() if v)
    total = len(checklist)
    return {
        "items": [{"key": k, "done": v, "label": k.replace("_", " ").title()}
                  for k, v in checklist.items()],
        "done": done,
        "total": total,
        "pct": round(100 * done / total) if total else 0,
    }


@router.get("/config/default")
def get_default_config():
    """Return the default experiment config for UI display."""
    return {
        "algorithms": [a.model_dump() for a in ALGORITHMS],
        "perturbations": [p.model_dump() for p in PERTURBATIONS],
        "severities": SeverityGrid().model_dump(),
        "metrics": [m.model_dump() for m in METRICS],
        "protocol": ExperimentProtocol().model_dump(),
    }


@router.get("/config")
def get_config():
    """Return current saved config or default."""
    if _CONFIG_FILE.exists():
        import yaml
        with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    return get_default_config()


@router.post("/validate")
def validate_config():
    """Validate current config without locking."""
    sel = _get_selection()
    if not sel:
        return {"valid": False, "errors": ["No dataset selection found. Run /datasets/select first."]}

    kb = sel.get("knowledge_base", [])
    unseen = sel.get("unseen", [])
    total = len(kb) + len(unseen)

    errors = []
    warnings = []

    if total < MIN_FINAL:
        errors.append(f"Total datasets {total} < minimum {MIN_FINAL}")
    if total > MAX_FINAL:
        errors.append(f"Total datasets {total} > maximum {MAX_FINAL}")
    if len(unseen) < MIN_UNSEEN:
        errors.append(f"Unseen datasets {len(unseen)} < minimum {MIN_UNSEEN}")

    overlap = set(unseen) & set(kb)
    if overlap:
        errors.append(f"Unseen datasets in knowledge base: {overlap}")

    report = sel.get("coverage_report", {})
    for w in report.get("warnings", []):
        warnings.append(w)

    # Validate dataset provenance: reject synthetic, simulated, or failed
    from app.services.dataset_loader import get_provenance
    prov = get_provenance()
    for d in kb + unseen:
        p = prov.get(d)
        if not p:
            errors.append(f"Dataset '{d}' has no recorded provenance. Load dataset before locking.")
        elif p.get("synthetic", False) or p.get("simulated", False) or p.get("source") in ("synthetic_demo", "sklearn_synthetic_spec"):
            errors.append(f"Dataset '{d}' is synthetic or simulated. Research configuration strictly requires real datasets.")
        elif p.get("status") == "FAILED" or p.get("source") == "failed":
            errors.append(f"Dataset '{d}' has status 'FAILED'. Research configuration cannot lock failed datasets.")

    try:
        cfg = ExperimentConfig(
            knowledge_base_datasets=kb,
            unseen_datasets=unseen,
            locked=True,
        )
        feasibility = cfg.compute_feasibility()
        if feasibility["over_budget"]:
            warnings.append(
                f"Total runs ({feasibility['total_runs']}) exceeds budget ({feasibility['budget']})")
    except Exception as e:
        errors.append(f"Config validation error: {e}")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "checklist_done": len(errors) == 0,
    }


@router.post("/lock")
def lock_phase1():
    """Lock Phase 1: write versioned experiment.yaml, unlock Phase 2."""
    state = _load_state()
    if state.get("locked") and state.get("config_version") and _CONFIG_FILE.exists():
        # Check if caller wants to re-lock as updated version
        pass

    validation = validate_config()
    if not validation["valid"]:
        raise HTTPException(400, f"Cannot lock: {validation['errors']}")

    sel = _get_selection()
    kb = sel.get("knowledge_base", [])
    unseen = sel.get("unseen", [])

    try:
        cfg = ExperimentConfig(
            knowledge_base_datasets=kb,
            unseen_datasets=unseen,
            locked=True,
        )
    except Exception as e:
        raise HTTPException(400, str(e))

    feasibility = cfg.compute_feasibility()
    cfg.feasibility = feasibility

    # Write YAML
    import yaml
    cfg_dict = cfg.model_dump()
    cfg_dict["locked_at"] = datetime.now(timezone.utc).isoformat()
    git_commit = _git_commit()
    cfg_dict["git_commit"] = git_commit
    version_hash = hashlib.sha256(
        json.dumps(cfg_dict, sort_keys=True, default=str).encode()
    ).hexdigest()[:12]
    cfg_dict["version_hash"] = version_hash

    with open(_CONFIG_FILE, "w", encoding="utf-8") as f:
        yaml.dump(cfg_dict, f, default_flow_style=False, allow_unicode=True)

    # Update state
    state["locked"] = True
    state["config_version"] = version_hash
    state["locked_at"] = datetime.now(timezone.utc).isoformat()
    state["git_commit"] = git_commit
    state["checklist"]["config_locked"] = True
    state["checklist"]["datasets_selected"] = True
    state["checklist"]["literature_reviewed"] = True
    _save_state(state)

    logger.info(f"Phase 1 locked: version={version_hash}")
    return {
        "locked": True,
        "config_version": version_hash,
        "git_commit": git_commit,
        "config_file": str(_CONFIG_FILE),
        "phase2_unlocked": True,
        "feasibility": feasibility,
    }


@router.post("/unlock")
def unlock_phase1(reason: str = ""):
    """Unlock Phase 1 (creates stale warning for downstream)."""
    state = _load_state()
    state["locked"] = False
    state["checklist"]["config_locked"] = False
    state["unlock_reason"] = reason
    state["unlock_at"] = datetime.now(timezone.utc).isoformat()
    _save_state(state)
    return {"locked": False, "warning": "Downstream results are now stale. Re-lock to clear."}


@router.get("/export/document", response_class=PlainTextResponse)
def export_design_document():
    """Export Phase 1 design document as Markdown."""
    state = _load_state()
    sel = _get_selection()
    cfg = get_config()
    from app.api.v1.endpoints.research import _RESEARCH_DEF

    lines = [
        "# Phase 1 Design Document: RobustSelect Research Foundation\n\n",
        f"*Generated: {datetime.now(timezone.utc).isoformat()}*\n\n",
        "## 1. Central Research Question\n\n",
        f"> {_RESEARCH_DEF['central_question']}\n\n",
        "## 2. Research Questions (RQ1–RQ6)\n\n",
    ]

    for rq in _RESEARCH_DEF["research_questions"]:
        lines.append(f"- **{rq['id']}**: {rq['question']} *(Addressed in: {', '.join(rq['phases'])})*\n")

    lines.append("\n## 3. 12 Research Objectives\n\n")
    for obj in _RESEARCH_DEF["objectives"]:
        lines.append(f"- **{obj['id']}** ({obj['phase']}): {obj['text']}\n")

    lines += [
        "\n## 4. Final Datasets and Provenance\n\n",
        f"**Knowledge base datasets ({len(sel.get('knowledge_base', []))}):** "
        f"{', '.join(sel.get('knowledge_base', ['Not yet selected']))}\n\n",
        f"**UNSEEN datasets ({len(sel.get('unseen', []))}):** "
        f"{', '.join(sel.get('unseen', ['Not yet assigned']))}\n\n",
        "## 5. Algorithms and Scaling Protocol\n\n",
    ]

    for alg in ALGORITHMS:
        lines.append(f"### {alg.name}\n")
        lines.append(f"- Class: `{alg.library_class}`\n")
        lines.append(f"- Needs scaling: {alg.needs_scaling}\n")
        lines.append(f"- Rationale: {alg.rationale}\n\n")

    lines += ["\n## 6. Perturbations Taxonomy\n\n"]
    for p in PERTURBATIONS:
        lines.append(f"### {p.name}\n")
        lines.append(f"- Definition: {p.definition}\n")
        lines.append(f"- Formula: `{p.formula_pseudocode}`\n")
        lines.append(f"- Applied to: {p.applied_to}\n\n")

    sev = SeverityGrid()
    lines += [
        "\n## 7. Severity Levels\n\n",
        f"- Main grid (Missing, Noise, Outliers - 5 levels): {sev.main_severities}\n",
        f"- Label noise (4 levels): {sev.label_noise_severities}\n",
        f"- **HELD-OUT (Phase 7 generalization test only):** {sev.heldout_severities}\n\n",
        "## 8. Evaluation Metrics\n\n",
    ]
    for m in METRICS:
        primary = " *(PRIMARY METRIC)*" if m.is_primary else ""
        lines.append(f"- **{m.name}**{primary}: {m.description}\n")

    proto = ExperimentProtocol()
    lines += [
        "\n## 9. Experimental Protocol\n\n",
        f"- **Split Strategy**: {proto.protocol_summary}\n",
        f"- **Stratified Ratios**: {proto.train_ratio:.0%} Train / {proto.val_ratio:.0%} Validation / {proto.test_ratio:.0%} Test\n",
        f"- **Repeated Seeds**: {proto.n_seeds} seeds = {proto.seed_list}\n",
        f"- **Cross-Validation Policy**: {proto.cross_validation_policy}\n",
        f"- **Test Set Rule**: {proto.test_set_rule}\n",
        f"- **Preprocessing**: {proto.preprocessing}\n\n",
        "---\n",
        f"*Config version: {state.get('config_version', 'not locked')}*\n",
        f"*Locked: {state.get('locked', False)}*\n",
    ]

    return "".join(lines)


@router.get("/metrics/calculate")
def calculate_metrics(clean_f1: float, perturbed_f1: float):
    """Live metric calculator for UI."""
    if not (0 <= clean_f1 <= 1) or not (0 <= perturbed_f1 <= 1):
        raise HTTPException(400, "F1 values must be between 0 and 1")
    return compute_metric_formulas(clean_f1, perturbed_f1)


@router.get("/feasibility")
def get_feasibility(n_datasets: Optional[int] = None):
    sel = _get_selection()
    kb = sel.get("knowledge_base", [])
    n_ds = n_datasets or len(kb)
    cfg = ExperimentConfig(knowledge_base_datasets=["x"] * n_ds, unseen_datasets=[])
    return cfg.compute_feasibility()
