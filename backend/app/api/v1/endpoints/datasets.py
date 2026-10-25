"""Phase 1 dataset management endpoints."""
from fastapi import APIRouter, HTTPException, BackgroundTasks, Body
from typing import Optional
import json
import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path

from app.core.config import settings
from app.core.logging_config import get_logger
from app.jobs.runner import job_runner
from app.services.dataset_loader import DATASET_REGISTRY, load_dataset, get_provenance
from app.services.characterization import characterize_dataset, compute_difficulty_proxy
from app.services.selection import (
    greedy_maxmin_selection, coverage_report, assign_unseen,
    MIN_FINAL, MAX_FINAL, MIN_UNSEEN
)

router = APIRouter(prefix="/datasets", tags=["datasets"])
logger = get_logger(__name__)

_CHARS_FILE = settings.processed_data_dir / "dataset_characteristics.json"
_SELECTION_FILE = settings.processed_data_dir / "dataset_selection.json"


def _load_chars() -> dict:
    if _CHARS_FILE.exists():
        return json.loads(_CHARS_FILE.read_text())
    return {}


def _save_chars(chars: dict):
    _CHARS_FILE.write_text(json.dumps(chars, indent=2, default=str))
    # Also save as parquet
    if chars:
        rows = []
        for r in chars.values():
            r_copy = dict(r)
            r_copy.pop("class_distribution", None)
            rows.append(r_copy)
        try:
            df = pd.DataFrame(rows)
            df.to_parquet(settings.processed_data_dir / "dataset_characteristics.parquet",
                          index=False)
        except Exception as e:
            logger.warning(f"Could not save parquet: {e}")


def _load_selection() -> dict:
    if _SELECTION_FILE.exists():
        return json.loads(_SELECTION_FILE.read_text())
    return {}


def _save_selection(sel: dict):
    _SELECTION_FILE.write_text(json.dumps(sel, indent=2, default=str))


@router.get("/registry")
def list_registry():
    return {
        "candidates": DATASET_REGISTRY,
        "total": len(DATASET_REGISTRY),
    }


@router.get("/provenance")
def get_provenance_endpoint():
    return get_provenance()


@router.post("/load/{name}")
async def load_single_dataset(name: str, background_tasks: BackgroundTasks):
    """Trigger loading of a single dataset."""
    entry = next((r for r in DATASET_REGISTRY if r["name"] == name), None)
    if not entry:
        raise HTTPException(404, f"Dataset '{name}' not in registry")

    async def do_load(reporter):
        await reporter.update(10, f"Loading {name}...")
        result = load_dataset(entry)
        if result is None:
            raise ValueError(f"Failed to load dataset '{name}'")
        await reporter.update(60, "Computing characteristics...")
        chars = characterize_dataset(result["df"], result["target_col"], name=name)
        await reporter.update(90, "Computing difficulty proxy...")
        proxy = compute_difficulty_proxy(result["df"], result["target_col"])
        chars.update(proxy)
        chars["domain"] = entry.get("domain", "other")
        chars["tags"] = entry.get("tags", [])

        stored = _load_chars()
        stored[name] = chars
        _save_chars(stored)
        await reporter.update(100, f"Done: {name}")
        return chars

    job = await job_runner.run(f"load_dataset:{name}", do_load)
    return {"job_id": job.id, "name": name}


@router.post("/load-all")
async def load_all_datasets():
    """Load all datasets in the registry."""
    async def do_load_all(reporter):
        total = len(DATASET_REGISTRY)
        chars_all = _load_chars()
        failed = []
        for i, entry in enumerate(DATASET_REGISTRY):
            name = entry["name"]
            pct = int(5 + (i / total) * 80)
            await reporter.update(pct, f"Loading {name} ({i+1}/{total})")
            try:
                result = load_dataset(entry)
                if result is None:
                    failed.append(name)
                    continue
                chars = characterize_dataset(result["df"], result["target_col"], name=name)
                proxy = compute_difficulty_proxy(result["df"], result["target_col"])
                chars.update(proxy)
                chars["domain"] = entry.get("domain", "other")
                chars["tags"] = entry.get("tags", [])
                chars_all[name] = chars
                _save_chars(chars_all)
            except Exception as e:
                logger.error(f"Error loading {name}: {e}")
                failed.append(name)

        await reporter.update(98, "Saving characteristics...")
        _save_chars(chars_all)
        return {"loaded": len(chars_all), "failed": failed, "total": total}

    job = await job_runner.run("load_all_datasets", do_load_all)
    return {"job_id": job.id}


@router.get("/characteristics")
def get_characteristics():
    chars = _load_chars()
    return {
        "datasets": list(chars.values()),
        "total": len(chars),
    }


@router.post("/select")
def run_selection(
    target_n: int = 10,
    forced_keep: list[str] = Body(default=[]),
    forced_drop: list[str] = Body(default=[]),
    n_unseen: int = 2,
):
    """Run diversity selection on characterized datasets."""
    chars = _load_chars()
    if len(chars) < MIN_FINAL:
        raise HTTPException(400, f"Need at least {MIN_FINAL} characterized datasets")

    chars_list = list(chars.values())
    target_n = max(MIN_FINAL, min(MAX_FINAL, target_n))

    selected_names, ranked = greedy_maxmin_selection(
        chars_list, target_n, forced_keep=forced_keep, forced_drop=forced_drop
    )

    selected_chars = [c for c in chars_list if c["name"] in set(selected_names)]
    report = coverage_report(chars_list, selected_chars, set(selected_names))
    kb, unseen = assign_unseen(selected_names, chars, n_unseen=n_unseen)

    result = {
        "selected_names": selected_names,
        "knowledge_base": kb,
        "unseen": unseen,
        "ranked_candidates": ranked,
        "coverage_report": report,
        "n_selected": len(selected_names),
        "n_candidates": len(chars_list),
    }
    _save_selection(result)
    return result


@router.get("/selection")
def get_selection():
    sel = _load_selection()
    if not sel:
        raise HTTPException(404, "No selection computed yet. POST /select first.")
    return sel


@router.patch("/overrides/{name}")
def set_override(name: str, action: str, reason: str = "", is_unseen: bool = False):
    """Force keep/drop and optionally mark as unseen."""
    if action not in ("keep", "drop"):
        raise HTTPException(400, "action must be 'keep' or 'drop'")
    # Store in selection
    sel = _load_selection()
    if "overrides" not in sel:
        sel["overrides"] = {}
    sel["overrides"][name] = {"action": action, "reason": reason, "is_unseen": is_unseen}
    _save_selection(sel)
    return {"ok": True, "override": sel["overrides"][name]}


@router.get("/details/{name}")
def get_dataset_details(name: str, n_preview: int = 100):
    chars = _load_chars()
    prov = get_provenance()
    if name not in chars:
        raise HTTPException(404, f"Dataset '{name}' not characterized yet")

    cache_path = settings.raw_data_dir / f"{name}.parquet"
    preview = None
    corr = None
    if cache_path.exists():
        df = pd.read_parquet(cache_path)
        preview = df.head(n_preview).to_dict(orient="records")
        # Correlation heatmap top 15
        num_df = df.select_dtypes(include=["number"])
        if len(num_df.columns) > 1:
            top15 = num_df.columns[:15].tolist()
            corr = num_df[top15].corr().round(3).to_dict()

    return {
        "characteristics": chars[name],
        "provenance": prov.get(name),
        "preview": preview,
        "correlation": corr,
    }


@router.post("/upload")
async def upload_custom_dataset():
    """Placeholder for CSV upload — returns instructions."""
    return {
        "message": "Upload a CSV with features + target column",
        "note": "Implemented as multipart form upload in full version",
    }
