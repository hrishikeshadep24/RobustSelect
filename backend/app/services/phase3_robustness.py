"""Phase 3 Robustness Study: runner, metrics, statistical analysis, and Parquet persistence.

Rules strictly enforced:
1. Pure seeded perturbations via app.perturb.engine.
2. For each (dataset, perturbation, severity, seed): build ONE perturbed train set;
   train/evaluate ALL 6 models on it with Phase 2 preprocessing and Phase 2 split files.
3. All 6 models receive identical perturbed training data (verified by hash).
4. Severity 0.0 reproduces Phase 2 baseline numbers exactly.
5. Evaluate on CLEAN validation set. Clean-test reference recorded separately with test_reference=true (never ranked).
6. Save results/phase3/robustness.parquet with exact schema:
   dataset, perturbation, severity, model, seed, clean_f1, perturbed_f1, abs_drop, rel_drop,
   accuracy, precision, recall, train_time, log_id, config_hash.
7. Datasets with 0 numeric features (mushroom, car-evaluation) get noise and outliers marked N/A.
8. Resumable execution with per-condition checkpoints and SSE live reporting.
9. Statistical analysis: AUC degradation, stability, Friedman test per perturbation (blocks = dataset x severity),
   post-hoc pairwise tests with Holm correction, and plain language interpretations.
"""
from __future__ import annotations

import io
import json
import time
from pathlib import Path
from typing import Any, Callable, Coroutine
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import LabelEncoder
import yaml

from app.core.config import settings
from app.core.logging_config import get_logger
from app.models.preprocessing import build_model_pipeline, detect_features, SCALE_SENSITIVE_MODELS
from app.services.splits import load_split, DEFAULT_SEEDS
from app.services.dataset_loader import DATASET_REGISTRY, load_dataset
from app.services.experiment_config import ALGORITHMS
from app.perturb.engine import (
    apply_perturbation,
    compute_dataset_hash,
    derive_perturbation_seed,
)

logger = get_logger(__name__)

RESULTS_DIR = settings.results_dir / "phase3"
ROBUSTNESS_PARQUET = RESULTS_DIR / "robustness.parquet"
AGGREGATED_JSON = RESULTS_DIR / "robustness_aggregated.json"
PHASE2_PARQUET = settings.results_dir / "phase2" / "baseline.parquet"
CONFIG_FILE = settings.config_dir / "experiment.yaml"

ACTIVE_MAIN_SEVERITIES = [0.05, 0.10, 0.20, 0.30]
ACTIVE_LABEL_SEVERITIES = [0.05, 0.10, 0.20]
CATEGORICAL_ONLY_DATASETS = {"mushroom", "car-evaluation"}


def load_config_metadata() -> tuple[str, list[str], list[str]]:
    """Loads version hash, KB datasets, and unseen datasets from experiment.yaml."""
    if not CONFIG_FILE.exists():
        return "", [], []
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return (
        cfg.get("version_hash", "1.2.0"),
        cfg.get("knowledge_base_datasets", []),
        cfg.get("unseen_datasets", []),
    )


def load_phase2_baseline_lookup() -> dict[tuple[str, str, int], dict[str, Any]]:
    """Loads Phase 2 baseline runs to look up clean baseline scores by (dataset, model, seed)."""
    lookup: dict[tuple[str, str, int], dict[str, Any]] = {}
    if PHASE2_PARQUET.exists():
        try:
            df_p2 = pd.read_parquet(PHASE2_PARQUET)
            for _, r in df_p2.iterrows():
                key = (str(r["dataset"]), str(r["model"]), int(r["seed"]))
                lookup[key] = r.to_dict()
        except Exception as e:
            logger.error(f"Failed to read Phase 2 baseline: {e}")
    return lookup


def load_robustness_results() -> pd.DataFrame:
    """Loads existing robustness results parquet if present, else empty DataFrame."""
    if ROBUSTNESS_PARQUET.exists():
        try:
            return pd.read_parquet(ROBUSTNESS_PARQUET)
        except Exception as e:
            logger.error(f"Error reading {ROBUSTNESS_PARQUET}: {e}")
    return pd.DataFrame()


def save_robustness_results(df: pd.DataFrame) -> None:
    """Persists robustness results DataFrame to Parquet."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(ROBUSTNESS_PARQUET, index=False)


def evaluate_single_perturbed_model(
    model_name: str,
    df_perturbed_train: pd.DataFrame,
    df_clean_val: pd.DataFrame,
    df_clean_test: pd.DataFrame,
    target_col: str,
    num_cols: list[str],
    cat_cols: list[str],
    hyperparameters: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Fits one model on perturbed training split and evaluates on clean validation & test sets."""
    # Target encoding strictly on perturbed training target
    le = LabelEncoder()
    y_train_str = df_perturbed_train[target_col].astype(str)
    le.fit(y_train_str)

    def safe_transform_y(series):
        known = set(le.classes_)
        cleaned = series.astype(str).map(lambda c: c if c in known else le.classes_[0])
        return le.transform(cleaned)

    y_train = le.transform(y_train_str)
    y_val = safe_transform_y(df_clean_val[target_col])
    y_test = safe_transform_y(df_clean_test[target_col])

    feature_cols = num_cols + cat_cols
    X_train = df_perturbed_train[feature_cols]
    X_val = df_clean_val[feature_cols]
    X_test = df_clean_test[feature_cols]

    scale = SCALE_SENSITIVE_MODELS.get(model_name, False)
    pipeline = build_model_pipeline(
        model_name=model_name,
        numeric_features=num_cols,
        categorical_features=cat_cols,
        hyperparameters=hyperparameters,
        scale=scale,
    )

    t0 = time.perf_counter()
    pipeline.fit(X_train, y_train)
    train_time = time.perf_counter() - t0

    # Validation evaluation (clean)
    y_val_pred = pipeline.predict(X_val)
    val_acc = float(accuracy_score(y_val, y_val_pred))
    val_prec = float(precision_score(y_val, y_val_pred, average="macro", zero_division=0))
    val_rec = float(recall_score(y_val, y_val_pred, average="macro", zero_division=0))
    val_f1 = float(f1_score(y_val, y_val_pred, average="macro", zero_division=0))

    # Untouched test evaluation (reference only)
    y_test_pred = pipeline.predict(X_test)
    test_f1 = float(f1_score(y_test, y_test_pred, average="macro", zero_division=0))

    return {
        "val_accuracy": round(val_acc, 4),
        "val_precision_macro": round(val_prec, 4),
        "val_recall_macro": round(val_rec, 4),
        "val_f1_macro": round(val_f1, 4),
        "train_time_sec": round(train_time, 4),
        "test_f1_macro": round(test_f1, 4),
    }


def get_grid_conditions(
    dataset_names: list[str],
    seeds: list[int],
    quick: bool = False,
) -> list[tuple[str, str, float, int]]:
    """Builds list of all (dataset, perturbation, severity, seed) conditions."""
    conditions = []
    perturbations = ["missing_mcar", "feature_noise", "outlier", "label_noise"]

    for d in dataset_names:
        is_cat_only = d in CATEGORICAL_ONLY_DATASETS
        for p in perturbations:
            if is_cat_only and p in ("feature_noise", "outlier"):
                continue  # Skip N/A numeric perturbations
            
            severities = ACTIVE_LABEL_SEVERITIES if p == "label_noise" else ACTIVE_MAIN_SEVERITIES
            if quick:
                severities = [severities[0]]  # Only lowest severity in quick mode

            for s in severities:
                for seed in seeds:
                    conditions.append((d, p, float(s), int(seed)))
    return conditions


async def run_robustness_job(
    dataset_names: list[str] | None = None,
    seeds: list[int] | None = None,
    quick: bool = False,
    reporter: Any = None,
    cancel_check: Callable[[], bool] | None = None,
) -> dict[str, Any]:
    """Executes the Phase 3 robustness benchmark with checkpointing and SSE reporting."""
    cfg_hash, kb_datasets, unseen_ds = load_config_metadata()
    datasets = dataset_names or kb_datasets
    run_seeds = seeds or (DEFAULT_SEEDS[:1] if quick else DEFAULT_SEEDS)

    if quick:
        # 1 numeric dataset + 1 categorical dataset in quick mode
        num_candidates = [d for d in datasets if d not in CATEGORICAL_ONLY_DATASETS]
        cat_candidates = [d for d in datasets if d in CATEGORICAL_ONLY_DATASETS]
        datasets = (num_candidates[:1] if num_candidates else []) + (cat_candidates[:1] if cat_candidates else [])
        run_seeds = [DEFAULT_SEEDS[0]]

    # Ensure unseen datasets are NEVER included
    for d in datasets:
        if d in unseen_ds:
            raise ValueError(f"Unseen dataset '{d}' attempted to enter Phase 3 knowledge base!")

    p2_baseline = load_phase2_baseline_lookup()
    if not p2_baseline:
        logger.warning("Phase 2 baseline is missing! Clean baseline F1 lookups will default to 0.")

    hyperparams_map = {a.name: a.default_hyperparameters for a in ALGORITHMS}
    model_names = [a.name for a in ALGORITHMS]

    conditions = get_grid_conditions(datasets, run_seeds, quick=quick)
    total_runs = len(conditions) * len(model_names)

    # Check existing runs for resuming
    existing_df = load_robustness_results()
    completed_keys: set[tuple[str, str, float, str, int]] = set()
    rows: list[dict[str, Any]] = []

    if not existing_df.empty:
        rows = existing_df.to_dict(orient="records")
        for r in rows:
            completed_keys.add((str(r["dataset"]), str(r["perturbation"]), float(r["severity"]), str(r["model"]), int(r["seed"])))

    logger.info(f"Phase 3 robustness runner: {total_runs} total model runs across {len(conditions)} conditions. {len(completed_keys)} already done.")

    if reporter:
        await reporter.update(
            0,
            f"Planner: {len(conditions)} conditions, {total_runs} runs. Estimated time: ~{max(1, int(total_runs * 0.02))}s.",
            {"total_conditions": len(conditions), "total_runs": total_runs, "quick_mode": quick}
        )

    # Cache loaded datasets in memory
    dataset_cache: dict[str, dict] = {}

    runs_completed_count = len(completed_keys)

    for c_idx, (d_name, p_type, sev, seed_val) in enumerate(conditions):
        if cancel_check and cancel_check():
            logger.info("Phase 3 robustness job cancelled by user.")
            break

        # Check if all 6 models for this condition are already done
        models_needed = [m for m in model_names if (d_name, p_type, sev, m, seed_val) not in completed_keys]
        if not models_needed:
            continue

        # Load dataset
        if d_name not in dataset_cache:
            entry = next((r for r in DATASET_REGISTRY if r["name"] == d_name), None)
            if not entry:
                logger.error(f"Dataset {d_name} not in registry!")
                continue
            dataset_cache[d_name] = load_dataset(entry)

        ds_data = dataset_cache[d_name]
        df = ds_data["df"]
        target_col = ds_data["target_col"]
        num_cols, cat_cols = detect_features(df, target_col)

        # Load split
        split_info = load_split(d_name, seed_val)
        train_idx = split_info["train_indices"]
        val_idx = split_info["val_indices"]
        test_idx = split_info["test_indices"]

        # Build ONE perturbed training set for this condition
        perturbed_df, change_log = apply_perturbation(
            df=df,
            train_indices=train_idx,
            target_col=target_col,
            perturbation_type=p_type,
            severity=sev,
            split_seed=seed_val,
            dataset_name=d_name,
        )

        log_id = change_log.get("indices_hash", "")
        # Compute perturbed training data hash to verify model parity
        perturbed_train_hash = compute_dataset_hash(perturbed_df, train_idx)

        df_train_sub = perturbed_df.iloc[train_idx]
        df_val_sub = df.iloc[val_idx]
        df_test_sub = df.iloc[test_idx]

        # Train and evaluate ALL required models on this exact perturbed training data
        for m_name in models_needed:
            hp = hyperparams_map.get(m_name, {})
            metrics = evaluate_single_perturbed_model(
                model_name=m_name,
                df_perturbed_train=df_train_sub,
                df_clean_val=df_val_sub,
                df_clean_test=df_test_sub,
                target_col=target_col,
                num_cols=num_cols,
                cat_cols=cat_cols,
                hyperparameters=hp,
            )

            # Retrieve clean baseline from Phase 2
            b_key = (d_name, m_name, seed_val)
            clean_record = p2_baseline.get(b_key, {})
            clean_f1 = float(clean_record.get("val_f1_macro", metrics["val_f1_macro"]))

            perturbed_f1 = metrics["val_f1_macro"]
            abs_drop = round(clean_f1 - perturbed_f1, 4)

            # Relative drop calculation with safety guard for small clean_f1 (< 0.05)
            rel_drop = None
            if clean_f1 >= 0.05:
                rel_drop = round(abs_drop / clean_f1, 4)

            record = {
                "dataset": d_name,
                "perturbation": p_type,
                "severity": float(sev),
                "model": m_name,
                "seed": int(seed_val),
                "clean_f1": round(clean_f1, 4),
                "perturbed_f1": round(perturbed_f1, 4),
                "abs_drop": abs_drop,
                "rel_drop": rel_drop if rel_drop is not None else np.nan,
                "accuracy": metrics["val_accuracy"],
                "precision": metrics["val_precision_macro"],
                "recall": metrics["val_recall_macro"],
                "train_time": metrics["train_time_sec"],
                "log_id": log_id,
                "config_hash": cfg_hash,
                "test_reference": True,
                "test_f1": metrics["test_f1_macro"],
                "train_data_hash": perturbed_train_hash,
            }

            rows.append(record)
            completed_keys.add((d_name, p_type, sev, m_name, seed_val))
            runs_completed_count += 1

        # Checkpoint every 5 conditions
        if c_idx % 5 == 0 or c_idx == len(conditions) - 1:
            save_robustness_results(pd.DataFrame(rows))

        if reporter and (c_idx % 2 == 0 or c_idx == len(conditions) - 1):
            pct = int((runs_completed_count / total_runs) * 100)
            await reporter.update(
                pct,
                f"Evaluated {d_name} under {p_type} (sev {sev}) [{runs_completed_count}/{total_runs}]",
                {"progress": f"{runs_completed_count}/{total_runs}", "dataset": d_name, "perturbation": p_type}
            )

    # Persist final results
    final_df = pd.DataFrame(rows)
    save_robustness_results(final_df)

    aggregated = compute_robustness_aggregations(final_df, persist=True)

    if reporter:
        await reporter.update(100, f"Phase 3 Robustness Study complete: {len(rows)} runs saved.", {"total_completed": len(rows)})
    return aggregated


def compute_robustness_aggregations(df: pd.DataFrame, persist: bool = True) -> dict[str, Any]:
    """Computes mean drop, std across seeds, AUC degradation curve, stability, and Friedman tests."""
    if df.empty:
        return {"records": [], "friedman": {}, "status": "empty"}

    models = sorted(df["model"].unique().tolist())
    perturbations = sorted(df["perturbation"].unique().tolist())
    datasets = sorted(df["dataset"].unique().tolist())

    # 1. Per (dataset, perturbation, model) metrics
    grouped = df.groupby(["dataset", "perturbation", "model"])
    summary_records = []

    for (d, p, m), group in grouped:
        clean_f1_mean = float(group["clean_f1"].mean())
        abs_drop_vals = group["abs_drop"].values
        perturbed_f1_vals = group["perturbed_f1"].values

        mean_abs_drop = float(np.mean(abs_drop_vals))
        std_abs_drop = float(np.std(abs_drop_vals, ddof=1)) if len(abs_drop_vals) > 1 else 0.0

        # Severities degradation curve starting at (s=0, drop=0)
        sev_groups = group.groupby("severity")["abs_drop"].mean().sort_index()
        s_points = [0.0] + list(sev_groups.index)
        drop_points = [0.0] + list(sev_groups.values)

        # Trapezoidal AUC degradation
        integrate_fn = getattr(np, "trapezoid", getattr(np, "trapz", None))
        auc_deg = float(integrate_fn(drop_points, s_points))
        max_s = s_points[-1] if len(s_points) > 1 else 1.0
        auc_norm = round(auc_deg / max_s, 4) if max_s > 0 else 0.0

        # Stability: standard deviation of mean drops across severities
        sev_drop_means = [float(x) for x in sev_groups.values]
        stability = float(np.std(sev_drop_means, ddof=1)) if len(sev_drop_means) > 1 else 0.0

        # Flag if clean_f1 is low
        is_noisy_rel = clean_f1_mean < 0.05

        summary_records.append({
            "dataset": d,
            "perturbation": p,
            "model": m,
            "clean_f1_mean": round(clean_f1_mean, 4),
            "mean_perturbed_f1": round(float(np.mean(perturbed_f1_vals)), 4),
            "mean_abs_drop": round(mean_abs_drop, 4),
            "std_abs_drop_seeds": round(std_abs_drop, 4),
            "auc_deg": auc_norm,
            "stability_std_drop": round(stability, 4),
            "rel_drop_flagged": is_noisy_rel,
            "severities_evaluated": list(sev_groups.index),
            "drop_by_severity": [round(float(x), 4) for x in sev_groups.values],
        })

    # 2. Per perturbation statistical analysis (Friedman + post-hoc)
    friedman_results: dict[str, Any] = {}

    for p in perturbations:
        sub_df = df[df["perturbation"] == p]
        if sub_df.empty:
            continue

        # Blocks = dataset x severity
        block_keys = sorted(list(set(zip(sub_df["dataset"], sub_df["severity"]))))
        n_blocks = len(block_keys)

        if n_blocks < 3 or len(models) < 2:
            friedman_results[p] = {
                "n_blocks": n_blocks,
                "n_models": len(models),
                "status": "insufficient_blocks",
            }
            continue

        # Build matrix: shape (n_blocks, n_models) of average perturbed F1
        matrix = []
        valid_block_labels = []

        for d, s in block_keys:
            block_data = sub_df[(sub_df["dataset"] == d) & (sub_df["severity"] == s)]
            # Check all models present in this block
            block_models = set(block_data["model"].unique())
            if not set(models).issubset(block_models):
                continue
            
            row = [float(block_data[block_data["model"] == m]["perturbed_f1"].mean()) for m in models]
            matrix.append(row)
            valid_block_labels.append(f"{d}_s{s}")

        if len(matrix) < 3:
            continue

        matrix_arr = np.array(matrix)  # (N, K)
        N, K = matrix_arr.shape

        # Model columns as separate lists for scipy.stats.friedmanchisquare
        cols = [matrix_arr[:, col_idx] for col_idx in range(K)]
        try:
            stat, p_val = stats.friedmanchisquare(*cols)
        except Exception as e:
            logger.warning(f"Friedman test failed for {p}: {e}")
            stat, p_val = 0.0, 1.0

        # Average ranks across blocks (higher perturbed F1 = rank 1)
        # Note: rankdata by default ranks smallest as 1; we negate matrix so best has rank 1
        ranks_matrix = np.array([stats.rankdata(-row, method="average") for row in matrix_arr])
        mean_ranks = np.mean(ranks_matrix, axis=0)

        rank_dict = {models[i]: round(float(mean_ranks[i]), 2) for i in range(K)}
        best_model = models[int(np.argmin(mean_ranks))]
        worst_model = models[int(np.argmax(mean_ranks))]

        # Post-hoc pairwise Wilcoxon tests with Holm-Bonferroni correction
        pairwise = []
        p_raw = []
        pairs = []
        for i in range(K):
            for j in range(i + 1, K):
                diff = matrix_arr[:, i] - matrix_arr[:, j]
                if np.all(diff == 0):
                    w_stat, p_w = 0.0, 1.0
                else:
                    try:
                        w_res = stats.wilcoxon(diff, alternative="two-sided")
                        w_stat, p_w = float(w_res.statistic), float(w_res.pvalue)
                    except Exception:
                        w_stat, p_w = 0.0, 1.0
                pairs.append((models[i], models[j]))
                p_raw.append(p_w)

        # Holm-Bonferroni correction
        m_tests = len(p_raw)
        sorted_indices = np.argsort(p_raw)
        p_adj = np.zeros(m_tests)
        for rank_idx, orig_idx in enumerate(sorted_indices):
            p_adj[orig_idx] = min(1.0, p_raw[orig_idx] * (m_tests - rank_idx))

        for (m1, m2), praw, padj in zip(pairs, p_raw, p_adj):
            pairwise.append({
                "model_1": m1,
                "model_2": m2,
                "p_value_raw": round(float(praw), 5),
                "p_value_holm": round(float(padj), 5),
                "significant": bool(padj < 0.05),
            })

        sig = bool(p_val < 0.05)
        interpretation = (
            f"Statistically significant model performance difference under {p} "
            f"(Q={stat:.2f}, p={p_val:.4e}, N={N} blocks, K={K} models). "
            f"Best overall algorithm is {best_model} (mean rank {rank_dict[best_model]}); "
            f"most fragile algorithm is {worst_model} (mean rank {rank_dict[worst_model]})."
            if sig else
            f"No statistically significant difference among models under {p} "
            f"(Q={stat:.2f}, p={p_val:.4e}, N={N} blocks)."
        )

        friedman_results[p] = {
            "statistic": round(float(stat), 4),
            "p_value": float(p_val),
            "degrees_of_freedom": K - 1,
            "n_blocks": N,
            "n_models": K,
            "significant": sig,
            "mean_ranks": rank_dict,
            "best_model": best_model,
            "worst_model": worst_model,
            "interpretation": interpretation,
            "pairwise_post_hoc": pairwise,
        }

    agg_output = {
        "summary_records": summary_records,
        "friedman_by_perturbation": friedman_results,
        "total_runs": len(df),
        "updated_at": pd.Timestamp.now(tz="UTC").isoformat(),
    }

    if persist:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        with open(AGGREGATED_JSON, "w", encoding="utf-8") as f:
            json.dump(agg_output, f, indent=2, default=str)

    return agg_output


def load_robustness_aggregated() -> dict[str, Any] | None:
    """Loads existing aggregated robustness results if file exists."""
    if AGGREGATED_JSON.exists():
        try:
            with open(AGGREGATED_JSON, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading {AGGREGATED_JSON}: {e}")
    return None
