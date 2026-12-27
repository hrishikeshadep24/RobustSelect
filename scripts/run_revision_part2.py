"""Revision Experiments Part 2:
- Module D: Expanded Unseen Transfer Benchmark across all N=12 unseen datasets:
  (adult, letter, bank-marketing, satimage, phoneme, spambase, credit-g,
   vehicle, diabetes, breast-w, ionosphere, heart-disease)
  Evaluating M1-M5, Prior-Only, Oracle, Always-RF, Always-XGB, Top-2 CV,
  Linear-CV, and Matched-Information Caruana/KNORA (CleanVal, CorruptVal, OOF).
- Module F: Clean baseline (severity=0.0) & degradation profiling on the 12 unseen
  datasets so N=20 meta-feature correlation + BH-FDR + Mantel tests can be computed.
"""
from __future__ import annotations

import os
for _env_k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_env_k, "1")

import json
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.preprocessing import LabelEncoder
import yaml

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))
sys.path.insert(0, str(PROJECT_ROOT / "results" / "external_benchmark" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from app.core.config import settings
from app.knowledge.builder import MODELS
from app.models.preprocessing import SCALE_SENSITIVE_MODELS, build_model_pipeline, detect_features
from app.perturb.engine import apply_perturbation
from app.services.dataset_loader import DATASET_REGISTRY, load_dataset
from app.services.phase6_ensemble import build_calibrated_svm_pipeline
from app.services.splits import DEFAULT_SEEDS, generate_stratified_splits, save_split

from run_revision_part1 import _fit_and_eval_all_strategies, _pad_probs

OUT_DIR = settings.results_dir / "revision_experiments"
SPLITS_DIR = OUT_DIR / "splits"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SPLITS_DIR.mkdir(parents=True, exist_ok=True)

UNSEEN_12 = [
    "heart-disease",
    "ionosphere",
    "breast-w",
    "diabetes",
    "vehicle",
    "credit-g",
    "spambase",
    "phoneme",
    "satimage",
    "letter",
    "bank-marketing",
    "adult",
]

LARGE_DATASETS = {"letter", "bank-marketing", "adult"}

MAIN_SEVS = {
    "missing_mcar": [0.05, 0.10, 0.20, 0.30],
    "feature_noise": [0.05, 0.10, 0.20, 0.30],
    "outlier": [0.05, 0.10, 0.20, 0.30],
    "label_noise": [0.05, 0.10, 0.20],
}

_W_DS: dict[str, dict[str, Any]] = {}
_W_PRIOR: np.ndarray = np.ones(len(MODELS)) / len(MODELS)
_W_ALPHA: float = 0.25


def ensure_splits_for_12() -> None:
    for d_name in UNSEEN_12:
        if d_name in ("adult", "letter"):
            continue
        ds = load_dataset(next(r for r in DATASET_REGISTRY if r["name"] == d_name))
        df, tc = ds["df"], ds["target_col"]
        y = LabelEncoder().fit_transform(df[tc].astype(str))
        for seed in DEFAULT_SEEDS:
            fpath = SPLITS_DIR / f"{d_name}_seed_{seed}.json"
            if not fpath.exists():
                tr, va, te = generate_stratified_splits(y, seed=seed)
                save_split(d_name, seed, tr, va, te, splits_dir=SPLITS_DIR)


def _load_unseen_split(d_name: str, seed: int) -> dict[str, Any]:
    if d_name in ("adult", "letter"):
        fpath = settings.results_dir / "phase5" / "unseen_splits" / f"{d_name}_seed_{seed}.json"
    else:
        fpath = SPLITS_DIR / f"{d_name}_seed_{seed}.json"
    return json.loads(fpath.read_text(encoding="utf-8"))


def _init_worker(prior_list: list[float], alpha_val: float, datasets_to_load: list[str]) -> None:
    warnings.filterwarnings("ignore")
    global _W_DS, _W_PRIOR, _W_ALPHA
    _W_PRIOR = np.array(prior_list, dtype=float)
    _W_ALPHA = float(alpha_val)
    for d in datasets_to_load:
        entry = next(r for r in DATASET_REGISTRY if r["name"] == d)
        _W_DS[d] = load_dataset(entry)


def _worker_unseen_task(task: tuple[str, str, float, int]) -> dict[str, Any]:
    d_name, p_type, sev, seed = task
    ds = _W_DS[d_name]
    df_raw, target_col = ds["df"], ds["target_col"]
    split = _load_unseen_split(d_name, seed)
    train_idx = split["train_indices"]
    val_idx = split["val_indices"]
    test_idx = split["test_indices"]

    if sev == 0.0:
        pert_train_df = df_raw
        pert_val_df = df_raw
    else:
        pert_train_df, _ = apply_perturbation(
            df=df_raw, train_indices=train_idx, target_col=target_col,
            perturbation_type=p_type, severity=sev, split_seed=seed, dataset_name=d_name,
        )
        pert_val_df, _ = apply_perturbation(
            df=df_raw, train_indices=val_idx, target_col=target_col,
            perturbation_type=p_type, severity=sev, split_seed=seed + 99991, dataset_name=d_name,
        )

    num_cols, cat_cols = detect_features(df_raw, target_col)
    res = _fit_and_eval_all_strategies(
        dataset_name=d_name,
        pert_label=p_type,
        severity_label=sev,
        seed=seed,
        df_pert_train=pert_train_df.iloc[train_idx],
        df_clean_val=df_raw.iloc[val_idx],
        df_corrupt_val=pert_val_df.iloc[val_idx],
        df_test=df_raw.iloc[test_idx],
        target_col=target_col,
        num_cols=num_cols,
        cat_cols=cat_cols,
        prior_vec=_W_PRIOR,
        alpha_star=_W_ALPHA,
        run_fold_ablation=False,
        run_sensitivities=False,
    )
    return res


def main() -> None:
    t0 = time.perf_counter()
    ensure_splits_for_12()

    with open(settings.config_dir / "phase7_plan.yaml", "r", encoding="utf-8") as f:
        plan = yaml.safe_load(f)
    alpha_val = float(plan["hyperparameters_and_priors"]["unseen_datasets"]["alpha_selected"])
    p_dict = plan["hyperparameters_and_priors"]["unseen_datasets"]["p_global_weights"]
    p_vec = np.array([p_dict[m] for m in MODELS], dtype=float)
    p_vec = p_vec / np.sum(p_vec)

    # Check existing checkpoint if resuming
    out_parquet = OUT_DIR / "unseen_12_revision.parquet"
    existing_rows = []
    done_keys = set()
    if out_parquet.exists():
        df_ex = pd.read_parquet(out_parquet)
        existing_rows = df_ex.to_dict(orient="records")
        done_keys = {
            (r["dataset"], r["perturbation"], round(float(r["severity"]), 4), int(r["seed"]))
            for r in existing_rows
        }
        print(f"Resuming Part 2 with {len(existing_rows)} cached rows.", flush=True)

    tasks = []
    for d in UNSEEN_12:
        seeds_use = [42] if d in LARGE_DATASETS else DEFAULT_SEEDS
        # Clean baseline s=0.0
        for s in seeds_use:
            key = (d, "clean", 0.0, s)
            if key not in done_keys:
                tasks.append(key)
        # Main perturbations
        for p in ["missing_mcar", "feature_noise", "outlier", "label_noise"]:
            for sev in MAIN_SEVS[p]:
                for s in seeds_use:
                    key = (d, p, sev, s)
                    if key not in done_keys:
                        tasks.append(key)

    print(f"Launching Part 2: {len(tasks)} unseen tasks across 12 workers...", flush=True)
    if tasks:
        # Process smaller datasets first, then letter, adult, bank-marketing
        ds_order = {"letter": 1, "adult": 2, "bank-marketing": 3}
        tasks.sort(key=lambda t: (ds_order.get(t[0], 0), t[0], t[1], t[2], t[3]))
        with ProcessPoolExecutor(max_workers=8, initializer=_init_worker, initargs=(p_vec.tolist(), alpha_val, UNSEEN_12)) as ex:
            futs = [ex.submit(_worker_unseen_task, t) for t in tasks]
            done = 0
            for f in as_completed(futs):
                existing_rows.append(f.result())
                done += 1
                if done % 1 == 0 or done == len(futs):
                    df_tmp = pd.DataFrame(existing_rows).drop_duplicates(subset=["dataset", "perturbation", "severity", "seed"])
                    df_tmp.to_parquet(out_parquet, index=False)
                    print(f"  [Unseen 12] {done}/{len(futs)} completed (total={len(df_tmp)}, {time.perf_counter()-t0:.1f}s)", flush=True)

    df_final = pd.DataFrame(existing_rows).drop_duplicates(subset=["dataset", "perturbation", "severity", "seed"])
    df_final.to_parquet(out_parquet, index=False)
    print(f"Part 2 completed cleanly in {time.perf_counter()-t0:.1f}s! Rows={len(df_final)}", flush=True)


if __name__ == "__main__":
    main()
