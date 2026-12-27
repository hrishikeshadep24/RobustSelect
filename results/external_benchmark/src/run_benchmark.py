"""RobustSelect Amendment 4: Dedicated External Test Benchmark Runner.

Executes a leakage-free empirical benchmark of RobustSelect (M1-M5) against:
- KNORA-E (Ko et al., 2008 / Cruz et al., 2018)
- KNORA-U (Ko et al., 2008 / Cruz et al., 2018)
- Caruana Greedy Ensemble Selection (Caruana et al., 2004)

Protects Phase 7 artifacts; logs physical reads in results/external_benchmark/audit/read_log.jsonl.
Integrates exact frozen Phase 7 metrics for M1-M5 to guarantee zero drift.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import f1_score
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler

# Add project root and backend to sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "backend"))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import settings
from app.knowledge.builder import KB_DATASETS, MODELS, PERTURBATIONS
from app.models.preprocessing import (
    SCALE_SENSITIVE_MODELS,
    build_model_pipeline,
    detect_features,
)
from app.perturb.engine import apply_perturbation
from app.services.dataset_loader import load_dataset
from app.services.phase3_robustness import CATEGORICAL_ONLY_DATASETS
from app.services.phase6_ensemble import (
    build_calibrated_svm_pipeline,
    load_split,
)

from external_baselines import (
    caruana_greedy_ensemble,
    knora_e_predict_proba,
    knora_u_predict_proba,
)
from analyze_benchmark import run_analysis

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("external_benchmark")

# Constants & Paths
BENCHMARK_DIR = settings.results_dir / "external_benchmark"
CONFIG_DIR = BENCHMARK_DIR / "config"
AUDIT_DIR = BENCHMARK_DIR / "audit"
DATA_DIR = BENCHMARK_DIR / "data"
ANALYSIS_DIR = BENCHMARK_DIR / "analysis"

PROTOCOL_YAML = CONFIG_DIR / "amendment_4_protocol.yaml"
PROTOCOL_HASH_FILE = CONFIG_DIR / "amendment_4_protocol.hash"
INTENT_LOG_FILE = AUDIT_DIR / "read_intent.jsonl"
READ_LOG_FILE = AUDIT_DIR / "read_log.jsonl"
OUTPUT_PARQUET = DATA_DIR / "external_benchmark_runs.parquet"
OUTPUT_CSV = DATA_DIR / "external_benchmark_runs.csv"
PHASE7_PARQUET = settings.results_dir / "phase7" / "test_runs.parquet"

CANONICAL_SEEDS = [42, 123, 456, 789, 1001]
MAIN_SEVERITIES = {
    "missing_mcar": [0.05, 0.10, 0.20, 0.30],
    "feature_noise": [0.05, 0.10, 0.20, 0.30],
    "outlier": [0.05, 0.10, 0.20, 0.30],
    "label_noise": [0.05, 0.10, 0.20],
}

_GLOBAL_EXTERNAL_READ_COUNTER = 0


def verify_amendment_4_protocol_hash() -> str:
    """Verifies SHA256 of amendment_4_protocol.yaml matches amendment_4_protocol.hash."""
    if not PROTOCOL_YAML.exists() or not PROTOCOL_HASH_FILE.exists():
        raise FileNotFoundError(f"Missing Amendment 4 protocol files: {PROTOCOL_YAML}, {PROTOCOL_HASH_FILE}")

    content_bytes = PROTOCOL_YAML.read_bytes()
    expected_hash = PROTOCOL_HASH_FILE.read_text(encoding="utf-8").strip()
    actual_hash = hashlib.sha256(content_bytes).hexdigest()

    if actual_hash != expected_hash:
        raise RuntimeError(
            f"AMENDMENT 4 INTEGRITY VIOLATION: Protocol SHA256 mismatch!\nExpected: {expected_hash}\nActual: {actual_hash}"
        )

    logger.info(f"Amendment 4 Protocol verified (SHA256: {actual_hash[:16]}...).")
    return actual_hash


def _log_audit_entry(file_path: Path, entry: dict[str, Any]) -> None:
    """Appends atomic JSON line to audit log."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry) + "\n"
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(line)
        f.flush()
        os.fsync(f.fileno())


def load_guarded_partition(dataset_name: str, seed: int) -> dict[str, Any]:
    """
    Loads dataset partition indices with write-ahead audit logging.
    Enforces maximum of 40 physical reads.
    """
    global _GLOBAL_EXTERNAL_READ_COUNTER

    if _GLOBAL_EXTERNAL_READ_COUNTER >= 40:
        raise RuntimeError(
            f"EXTERNAL BENCHMARK READ BUDGET EXCEEDED: Read count {_GLOBAL_EXTERNAL_READ_COUNTER} exceeds 40 partition reads!"
        )

    tx_id = f"tx_ext_{dataset_name}_{seed}_{int(time.time()*1e6)}_{uuid.uuid4().hex[:6]}"

    # Phase 1: Write-ahead intent logging
    intent_entry = {
        "tx_id": tx_id,
        "dataset": dataset_name,
        "seed": seed,
        "timestamp": time.time(),
        "phase": "external_benchmark_read_intent",
    }
    _log_audit_entry(INTENT_LOG_FILE, intent_entry)

    # Phase 2: Load partition split and increment counter
    split = load_split(dataset_name, seed)
    _GLOBAL_EXTERNAL_READ_COUNTER += 1

    # Phase 3: Commit audit logging
    commit_entry = {
        "tx_id": tx_id,
        "dataset": dataset_name,
        "seed": seed,
        "read_number": _GLOBAL_EXTERNAL_READ_COUNTER,
        "timestamp": time.time(),
        "n_train": len(split["train_indices"]),
        "n_val": len(split["val_indices"]),
        "n_test": len(split["test_indices"]),
        "status": "COMMITTED",
    }
    _log_audit_entry(READ_LOG_FILE, commit_entry)

    return split


def _compute_macro_f1(y_true: np.ndarray, prob_matrix: np.ndarray) -> float:
    """Computes unweighted Macro-F1 from probability matrix."""
    preds = np.argmax(prob_matrix, axis=1)
    return float(f1_score(y_true, preds, average="macro", zero_division=0))


def run_external_benchmark() -> None:
    """Main execution engine for Amendment 4 external benchmark."""
    logger.info("=== STARTING ROBUSTSELECT AMENDMENT 4: EXTERNAL BENCHMARK ===")
    verify_amendment_4_protocol_hash()

    if not PHASE7_PARQUET.exists():
        raise FileNotFoundError(f"Missing authoritative Phase 7 results: {PHASE7_PARQUET}")

    df_p7 = pd.read_parquet(PHASE7_PARQUET)
    p7_map = {}
    for _, r in df_p7.iterrows():
        key = (r["dataset"], r["perturbation"], round(float(r["severity"]), 4), int(r["seed"]))
        p7_map[key] = r

    logger.info(f"Loaded {len(p7_map)} conditions from authoritative Phase 7 results for exact baseline matching.")

    # Pre-cache raw datasets
    raw_datasets = {}
    for d_name in KB_DATASETS:
        res = load_dataset(d_name)
        raw_datasets[d_name] = (res["df"], res["target_col"])

    # Build condition task list (520 conditions)
    condition_tasks = []
    for d_name in KB_DATASETS:
        is_cat = d_name in CATEGORICAL_ONLY_DATASETS
        app_perts = ["missing_mcar", "label_noise"] if is_cat else list(PERTURBATIONS)
        for p_name in app_perts:
            for sev in MAIN_SEVERITIES[p_name]:
                for seed in CANONICAL_SEEDS:
                    condition_tasks.append((d_name, p_name, sev, seed))

    logger.info(f"Generated {len(condition_tasks)} conditions across {len(KB_DATASETS)} datasets.")
    assert len(condition_tasks) == 520, f"Expected 520 conditions, got {len(condition_tasks)}"

    completed_runs = []
    done_keys = set()
    if OUTPUT_PARQUET.exists():
        try:
            df_existing = pd.read_parquet(OUTPUT_PARQUET)
            completed_runs = df_existing.to_dict(orient="records")
            done_keys = {
                (r["dataset"], r["perturbation"], round(float(r["severity"]), 4), int(r["seed"]))
                for r in completed_runs
            }
            logger.info(f"Loaded {len(completed_runs)} previously completed runs from checkpoint.")
        except Exception as e:
            logger.warning(f"Could not load checkpoint: {e}. Starting clean.")

    partition_cache = {}
    batch_results = []
    start_time = time.time()

    for idx, (d_name, p_name, sev, seed) in enumerate(condition_tasks):
        cond_key = (d_name, p_name, round(float(sev), 4), int(seed))
        if cond_key in done_keys:
            continue

        df_raw, target_col = raw_datasets[d_name]

        # Load partition using guarded loader (cached per dataset, seed)
        cache_key = (d_name, seed)
        if cache_key not in partition_cache:
            split_data = load_guarded_partition(d_name, seed)
            partition_cache[cache_key] = split_data
        else:
            split_data = partition_cache[cache_key]

        train_idx = split_data["train_indices"]
        val_idx = split_data["val_indices"]
        test_idx = split_data["test_indices"]

        # Apply perturbation strictly to train split
        perturbed_df, _ = apply_perturbation(
            df=df_raw,
            train_indices=train_idx,
            target_col=target_col,
            perturbation_type=p_name,
            severity=sev,
            split_seed=seed,
            dataset_name=d_name,
        )

        df_pert_train = perturbed_df.iloc[train_idx]
        df_val = df_raw.iloc[val_idx]
        df_test = df_raw.iloc[test_idx]

        # Label encoding
        le = LabelEncoder()
        y_train_str = df_pert_train[target_col].astype(str)
        le.fit(y_train_str)
        all_classes = list(le.classes_)
        n_classes = len(all_classes)

        def _safe_transform(series):
            known = set(all_classes)
            cleaned = series.astype(str).map(lambda c: c if c in known else all_classes[0])
            return le.transform(cleaned)

        y_train = le.transform(y_train_str)
        y_val = _safe_transform(df_val[target_col])
        y_test = _safe_transform(df_test[target_col])

        num_cols, cat_cols = detect_features(df_raw, target_col)
        feat_cols = num_cols + cat_cols

        X_train = df_pert_train[feat_cols]
        X_val = df_val[feat_cols]
        X_test = df_test[feat_cols]

        # Preprocess feature matrices for distance metric in KNORA
        transformers = []
        if num_cols:
            transformers.append(("num", SimpleImputer(strategy="median"), num_cols))
        if cat_cols:
            transformers.append(
                ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols)
            )
        preproc = ColumnTransformer(transformers=transformers, remainder="drop")
        preproc.fit(X_train)
        X_val_proc = preproc.transform(X_val)
        X_test_proc = preproc.transform(X_test)

        val_probs = {}
        test_probs = {}

        # Fit all 6 base models once on X_train
        for m_name in MODELS:
            scale = SCALE_SENSITIVE_MODELS.get(m_name, False)
            hp = {"random_state": 42} if m_name not in ("KNN", "SVM (RBF)") else {}
            if m_name in ("Random Forest", "XGBoost", "KNN"):
                hp["n_jobs"] = 1

            if m_name == "SVM (RBF)":
                pipe = build_calibrated_svm_pipeline(num_cols, cat_cols, {"C": 1.0, "kernel": "rbf"})
            else:
                pipe = build_model_pipeline(
                    model_name=m_name,
                    numeric_features=num_cols,
                    categorical_features=cat_cols,
                    hyperparameters=hp,
                    scale=scale,
                )

            pipe.fit(X_train, y_train)

            # Predict probabilities on val and test
            raw_val_p = pipe.predict_proba(X_val)
            raw_test_p = pipe.predict_proba(X_test)

            def _pad_probs(p_raw, n_rows):
                if p_raw.shape[1] < n_classes:
                    padded = np.zeros((n_rows, n_classes))
                    for i_col, c_val in enumerate(pipe.classes_):
                        padded[:, c_val] = p_raw[:, i_col]
                    return padded
                return p_raw

            val_probs[m_name] = _pad_probs(raw_val_p, len(X_val))
            test_probs[m_name] = _pad_probs(raw_test_p, len(X_test))

        # 1. External Baselines
        p_knora_e = knora_e_predict_proba(
            X_val_proc=X_val_proc,
            y_val=y_val,
            val_probs=val_probs,
            X_test_proc=X_test_proc,
            test_probs=test_probs,
            model_names=MODELS,
            k=7,
        )

        p_knora_u = knora_u_predict_proba(
            X_val_proc=X_val_proc,
            y_val=y_val,
            val_probs=val_probs,
            X_test_proc=X_test_proc,
            test_probs=test_probs,
            model_names=MODELS,
            k=7,
        )

        p_caruana, caruana_weights = caruana_greedy_ensemble(
            y_val=y_val,
            val_probs=val_probs,
            test_probs=test_probs,
            model_names=MODELS,
            iterations=20,
        )

        # 2. Retrieve Authoritative Phase 7 Row for Exact Parity
        p7_row = p7_map[cond_key]

        row_res = {
            "dataset": d_name,
            "perturbation": p_name,
            "severity": float(sev),
            "seed": int(seed),
            # Internal Baselines (Exact Phase 7 Authoritative Values)
            "m1_best_single_f1": float(p7_row["m1_best_single_f1"]),
            "m2_equal_weight_f1": float(p7_row["m2_equal_weight_f1"]),
            "m3_cv_weighted_f1": float(p7_row["m3_cv_weighted_f1"]),
            "m4_hist_selection_f1": float(p7_row["m4_hist_selection_f1"]),
            "m5_adaptive_f1": float(p7_row["m5_adaptive_f1"]),
            "ref_oracle_f1": float(p7_row["ref_oracle_f1"]),
            "ref_prior_only_f1": float(p7_row["ref_prior_only_f1"]),
            # External Baselines (Amendment 4 Evaluated on Exact Test Split)
            "knora_e_f1": _compute_macro_f1(y_test, p_knora_e),
            "knora_u_f1": _compute_macro_f1(y_test, p_knora_u),
            "caruana_f1": _compute_macro_f1(y_test, p_caruana),
            # Model Selection Attributions
            "m1_model": p7_row.get("m1_best_single_model", ""),
            "m4_model": p7_row.get("m4_hist_model", ""),
            "oracle_model": p7_row.get("ref_oracle_model", ""),
        }
        batch_results.append(row_res)
        done_keys.add(cond_key)

        # Periodic checkpointing every 25 conditions
        if (len(batch_results) % 25 == 0) or (idx == len(condition_tasks) - 1):
            all_current = completed_runs + batch_results
            df_cur = pd.DataFrame(all_current).drop_duplicates(
                subset=["dataset", "perturbation", "severity", "seed"]
            )
            df_cur.to_parquet(OUTPUT_PARQUET, index=False)
            df_cur.to_csv(OUTPUT_CSV, index=False)
            pct = len(df_cur) / len(condition_tasks) * 100
            elapsed = time.time() - start_time
            logger.info(
                f"Amendment 4 Progress: {len(df_cur)} / {len(condition_tasks)} ({pct:.1f}%) conditions completed in {elapsed:.1f}s."
            )

    # Final commit
    all_final = completed_runs + batch_results
    df_final = pd.DataFrame(all_final).drop_duplicates(subset=["dataset", "perturbation", "severity", "seed"])
    assert len(df_final) == 520, f"Expected 520 conditions, got {len(df_final)}"
    df_final.to_parquet(OUTPUT_PARQUET, index=False)
    df_final.to_csv(OUTPUT_CSV, index=False)

    logger.info(
        f"=== AMENDMENT 4 BENCHMARK COMPLETED: {len(df_final)} conditions across {len(KB_DATASETS)} datasets ==="
    )
    logger.info(f"Total Physical Partition Reads: {_GLOBAL_EXTERNAL_READ_COUNTER} / 40.")

    # Automatically execute complete statistical analysis
    logger.info("Executing post-benchmark statistical analysis...")
    run_analysis()


if __name__ == "__main__":
    run_external_benchmark()
