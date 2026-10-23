"""Diversity-based dataset selection: greedy max-min distance (farthest-point)."""
from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from ..core.logging_config import get_logger

logger = get_logger(__name__)

DIVERSITY_DIMENSIONS = [
    "size",          # log(n_samples)
    "n_features",    # log(n_features)
    "n_classes",     # n_classes
    "balance",       # imbalance_ratio
    "numeric_ratio", # 0=categorical, 1=numeric
    "missingness",   # missing_pct_overall
    "difficulty",    # mean(lr_f1, dt_f1) proxy
    "domain",        # handled separately (domain coverage)
]

SOFT_REQUIREMENTS = {
    "n_binary": {"min": 2, "key": lambda r: r["n_classes"] == 2},
    "n_multiclass": {"min": 2, "key": lambda r: r["n_classes"] > 2},
    "n_imbalanced": {"min": 2, "key": lambda r: r["imbalance_ratio"] >= 3.0},
    "n_mostly_categorical": {"min": 1, "key": lambda r: r["numeric_ratio"] < 0.3},
    "n_purely_numeric": {"min": 1, "key": lambda r: r["numeric_ratio"] == 1.0},
    "n_with_missing": {"min": 1, "key": lambda r: r["has_natural_missing"]},
    "n_domains": {"min": 5, "key": None},  # handled separately
}

MIN_FINAL = 8
MAX_FINAL = 12
MIN_UNSEEN = 2
MAX_UNSEEN = 3


def _build_feature_matrix(chars: list[dict]) -> tuple[np.ndarray, list[str]]:
    """Build standardized feature matrix for distance computation."""
    records = []
    for c in chars:
        # Proxy difficulty: average of LR and DT f1, or 0 if not computed
        lr = c.get("difficulty_proxy_lr_f1") or 0.5
        dt = c.get("difficulty_proxy_dt_f1") or 0.5
        records.append([
            np.log1p(c["n_samples"]),
            np.log1p(c["n_features"]),
            float(c["n_classes"]),
            float(c["imbalance_ratio"]),
            float(c["numeric_ratio"]),
            float(c["missing_pct_overall"]),
            float((lr + dt) / 2),
        ])
    mat = np.array(records, dtype=float)
    # Standardize
    means = mat.mean(axis=0)
    stds = mat.std(axis=0)
    stds[stds == 0] = 1.0
    mat_std = (mat - means) / stds
    return mat_std, DIVERSITY_DIMENSIONS[:7]


def greedy_maxmin_selection(
    chars: list[dict],
    target_n: int,
    forced_keep: list[str] | None = None,
    forced_drop: list[str] | None = None,
) -> tuple[list[str], list[dict]]:
    """
    Greedy farthest-point (max-min) selection.
    Returns (selected_names, ranked_candidates).
    """
    forced_keep = set(forced_keep or [])
    forced_drop = set(forced_drop or [])

    names = [c["name"] for c in chars]
    n = len(chars)
    mat, _ = _build_feature_matrix(chars)

    # Available indices (not force-dropped)
    available = [i for i, c in enumerate(chars) if c["name"] not in forced_drop]
    selected = [i for i, c in enumerate(chars) if c["name"] in forced_keep]

    # Start from forced-keep or the first point if none
    if not selected:
        # Pick the most "central" point (closest to centroid) to start
        centroid = mat[available].mean(axis=0)
        dists_to_centroid = np.linalg.norm(mat[available] - centroid, axis=1)
        seed_local = int(np.argmin(dists_to_centroid))
        selected = [available[seed_local]]

    remaining = [i for i in available if i not in selected]

    while len(selected) < min(target_n, len(available)):
        # Min distance from each remaining point to any selected point
        min_dists = []
        for idx in remaining:
            dists = [np.linalg.norm(mat[idx] - mat[s]) for s in selected]
            min_dists.append(min(dists))
        # Pick the point with maximum min-distance
        best_local = int(np.argmax(min_dists))
        best_global = remaining[best_local]
        selected.append(best_global)
        remaining.remove(best_global)

    selected_names = {names[i] for i in selected}

    # Build ranked candidate list with reasons
    ranked = []
    for i, c in enumerate(chars):
        name = c["name"]
        is_kept = name in selected_names
        is_forced_keep = name in forced_keep
        is_forced_drop = name in forced_drop

        # Nearest kept neighbor
        if is_kept:
            nearest = None
            nearest_dist = None
        else:
            kept_indices = [j for j, cn in enumerate(chars) if cn["name"] in selected_names]
            if kept_indices:
                dists = [np.linalg.norm(mat[i] - mat[j]) for j in kept_indices]
                nn_j = kept_indices[int(np.argmin(dists))]
                nearest = names[nn_j]
                nearest_dist = round(float(min(dists)), 4)
            else:
                nearest = None
                nearest_dist = None

        reason = _build_reason(c, is_kept, is_forced_keep, is_forced_drop,
                               nearest, chars, selected_names)

        ranked.append({
            "name": name,
            "kept": is_kept,
            "forced_keep": is_forced_keep,
            "forced_drop": is_forced_drop,
            "nearest_kept_neighbor": nearest,
            "nearest_distance": nearest_dist,
            "reason": reason,
            "unique_contributions": _unique_contributions(c, chars, selected_names),
        })

    return list(selected_names), ranked


def _build_reason(c: dict, is_kept: bool, is_forced_keep: bool, is_forced_drop: bool,
                  nearest: str | None, all_chars: list[dict],
                  selected_names: set[str]) -> str:
    if is_forced_keep:
        return "User forced keep."
    if is_forced_drop:
        return "User forced drop."
    if is_kept:
        contribs = _unique_contributions(c, all_chars, selected_names)
        if contribs:
            return f"Kept: uniquely covers {', '.join(contribs)}."
        return "Kept: maximally distant from other selected datasets."
    # Dropped
    if nearest:
        return (f"Dropped: very similar to '{nearest}' in size, features, and balance; "
                f"'{nearest}' covers this region of characteristic space better.")
    return "Dropped: redundant with selected set."


def _unique_contributions(c: dict, all_chars: list[dict],
                          selected_names: set[str]) -> list[str]:
    """Which diversity dimensions does this dataset uniquely contribute to?"""
    contribs = []
    name = c["name"]
    selected = [x for x in all_chars if x["name"] in selected_names and x["name"] != name]

    def check(dim_name, fn):
        if fn(c) and not any(fn(s) for s in selected):
            contribs.append(dim_name)

    check("binary class", lambda x: x["n_classes"] == 2)
    check("multi-class", lambda x: x["n_classes"] > 2)
    check("imbalanced", lambda x: x["imbalance_ratio"] >= 3.0)
    check("mostly categorical", lambda x: x["numeric_ratio"] < 0.3)
    check("purely numeric", lambda x: x["numeric_ratio"] == 1.0)
    check("natural missing values", lambda x: x.get("has_natural_missing", False))
    return contribs


def coverage_report(
    candidates: list[dict],
    selected: list[dict],
    selected_names: set[str],
) -> dict:
    """8-dimension coverage report: pool range vs final range."""
    dims = []
    for dim_name, fn in [
        ("Sample size", lambda x: np.log1p(x["n_samples"])),
        ("Feature count", lambda x: np.log1p(x["n_features"])),
        ("Class count", lambda x: float(x["n_classes"])),
        ("Imbalance ratio", lambda x: float(x["imbalance_ratio"])),
        ("Numeric ratio", lambda x: float(x["numeric_ratio"])),
        ("Missingness %", lambda x: float(x["missing_pct_overall"])),
        ("Difficulty (proxy)", lambda x: float(((x.get("difficulty_proxy_lr_f1") or 0.5) + (x.get("difficulty_proxy_dt_f1") or 0.5)) / 2)),
    ]:
        pool_vals = [fn(c) for c in candidates]
        sel_vals = [fn(c) for c in selected]
        pool_range = max(pool_vals) - min(pool_vals) if pool_vals else 0
        sel_range = max(sel_vals) - min(sel_vals) if len(sel_vals) > 1 else 0
        coverage_pct = round(100 * sel_range / pool_range, 1) if pool_range > 0 else 100.0
        dims.append({
            "dimension": dim_name,
            "pool_min": round(min(pool_vals), 3),
            "pool_max": round(max(pool_vals), 3),
            "selected_min": round(min(sel_vals), 3) if sel_vals else None,
            "selected_max": round(max(sel_vals), 3) if sel_vals else None,
            "coverage_pct": coverage_pct,
        })

    # Domain coverage
    pool_domains = set(c.get("domain", "other") for c in candidates)
    sel_domains = set(c.get("domain", "other") for c in selected)
    dims.append({
        "dimension": "Domain diversity",
        "pool_min": 0,
        "pool_max": len(pool_domains),
        "selected_min": 0,
        "selected_max": len(sel_domains),
        "coverage_pct": round(100 * len(sel_domains) / len(pool_domains), 1) if pool_domains else 100.0,
        "pool_domains": sorted(pool_domains),
        "selected_domains": sorted(sel_domains),
    })

    # Warnings
    warnings = []
    n_binary = sum(1 for c in selected if c["n_classes"] == 2)
    n_multiclass = sum(1 for c in selected if c["n_classes"] > 2)
    n_imbalanced = sum(1 for c in selected if c["imbalance_ratio"] >= 3.0)
    n_mostly_cat = sum(1 for c in selected if c["numeric_ratio"] < 0.3)
    n_pure_num = sum(1 for c in selected if c["numeric_ratio"] == 1.0)
    n_missing = sum(1 for c in selected if c.get("has_natural_missing", False))

    if n_binary < 2:
        warnings.append(f"Only {n_binary} binary dataset(s) in final set (need >= 2)")
    if n_multiclass < 2:
        warnings.append(f"Only {n_multiclass} multi-class dataset(s) in final set (need >= 2)")
    if n_imbalanced < 2:
        warnings.append(f"Only {n_imbalanced} imbalanced dataset(s) in final set (need >= 2)")
    if n_mostly_cat < 1:
        warnings.append("No mostly-categorical dataset in final set")
    if n_pure_num < 1:
        warnings.append("No purely-numeric dataset in final set")
    if n_missing < 1:
        warnings.append("No dataset with natural missing values in final set")
    if len(sel_domains) < 5:
        warnings.append(f"Only {len(sel_domains)} domain(s) in final set (need >= 5)")

    diversity_score = round(np.mean([d["coverage_pct"] for d in dims]), 1)

    return {
        "dimensions": dims,
        "warnings": warnings,
        "n_binary": n_binary,
        "n_multiclass": n_multiclass,
        "n_imbalanced": n_imbalanced,
        "n_mostly_categorical": n_mostly_cat,
        "n_purely_numeric": n_pure_num,
        "n_with_missing": n_missing,
        "n_domains_covered": len(sel_domains),
        "diversity_score": diversity_score,
        "valid": len(warnings) == 0,
    }


def assign_unseen(
    selected_names: list[str],
    chars_by_name: dict[str, dict],
    n_unseen: int = 2,
) -> tuple[list[str], list[str]]:
    """
    Default policy: pick N unseen datasets spread over domain and size.
    Returns (knowledge_base_names, unseen_names).
    """
    selected_chars = [chars_by_name[n] for n in selected_names if n in chars_by_name]
    if not selected_chars:
        return selected_names, []

    domains = list(set(c.get("domain", "other") for c in selected_chars))
    # Try to cover different domains in unseen
    unseen = []
    used_domains: set[str] = set()
    # Sort by size descending to spread unseen across large/small
    by_size = sorted(selected_chars, key=lambda x: x["n_samples"], reverse=True)
    for c in by_size:
        domain = c.get("domain", "other")
        if domain not in used_domains and len(unseen) < n_unseen:
            unseen.append(c["name"])
            used_domains.add(domain)
    # If still need more
    for c in by_size:
        if c["name"] not in unseen and len(unseen) < n_unseen:
            unseen.append(c["name"])

    kb = [n for n in selected_names if n not in unseen]
    return kb, unseen
