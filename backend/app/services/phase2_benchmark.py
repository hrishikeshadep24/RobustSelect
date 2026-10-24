"""Phase 2 Benchmark execution, metrics calculation, and statistical aggregation.

Rules strictly enforced:
- Clean data ONLY. No perturbations applied.
- Training strictly on TRAIN split.
- Model ranking, selection, and analysis use VALIDATION set ONLY.
- Test set evaluation is marked test_reference=true and never used for ranking.
- Checkpointing per (dataset, model, seed) allows cancellation and resuming.
- Reproducible over fixed seeds [42, 123, 456, 789, 1001].
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Callable, Coroutine
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)
from sklearn.preprocessing import LabelEncoder

from app.core.config import settings
from app.core.logging_config import get_logger
from app.models.preprocessing import build_model_pipeline, detect_features, SCALE_SENSITIVE_MODELS
from app.services.splits import load_split, get_splits_dir, DEFAULT_SEEDS
from app.services.dataset_loader import DATASET_REGISTRY, load_dataset

logger = get_logger(__name__)

RESULTS_DIR = settings.results_dir / "phase2"
BASELINE_PARQUET = RESULTS_DIR / "baseline.parquet"
AGGREGATED_JSON = RESULTS_DIR / "baseline_aggregated.json"


def evaluate_single_run(
    dataset_name: str,
    model_name: str,
    seed: int,
    df: pd.DataFrame,
    target_col: str,
    split_info: dict[str, Any],
    hyperparameters: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Fits one model on train split and computes validation & test reference metrics."""
    train_idx = split_info["train_indices"]
    val_idx = split_info["val_indices"]
    test_idx = split_info["test_indices"]

    num_cols, cat_cols = detect_features(df, target_col)
    X = df[num_cols + cat_cols]
    y_raw = df[target_col]

    # Target label encoding (fitted strictly on training target)
    le = LabelEncoder()
    # Fill rare unseen categories or strings cleanly
    y_str = y_raw.astype(str)
    le.fit(y_str.iloc[train_idx])

    # Transform targets, handling unseen classes if any by mapping
    def safe_transform_y(series_slice):
        known = set(le.classes_)
        # If unseen class exists in val/test, map to most frequent
        cleaned = series_slice.map(lambda c: c if c in known else le.classes_[0])
        return le.transform(cleaned)

    y_train = safe_transform_y(y_str.iloc[train_idx])
    y_val = safe_transform_y(y_str.iloc[val_idx])
    y_test = safe_transform_y(y_str.iloc[test_idx])

    X_train = X.iloc[train_idx]
    X_val = X.iloc[val_idx]
    X_test = X.iloc[test_idx]

    # Build model pipeline
    scale = SCALE_SENSITIVE_MODELS.get(model_name, False)
    pipeline = build_model_pipeline(
        model_name=model_name,
        numeric_features=num_cols,
        categorical_features=cat_cols,
        hyperparameters=hyperparameters,
        scale=scale,
    )

    # 1. Train on training split
    t0 = time.perf_counter()
    pipeline.fit(X_train, y_train)
    train_time = time.perf_counter() - t0

    # 2. Evaluate on validation split (the decision set)
    t0_pred = time.perf_counter()
    y_val_pred = pipeline.predict(X_val)
    predict_time = time.perf_counter() - t0_pred

    val_acc = float(accuracy_score(y_val, y_val_pred))
    val_prec = float(precision_score(y_val, y_val_pred, average="macro", zero_division=0))
    val_rec = float(recall_score(y_val, y_val_pred, average="macro", zero_division=0))
    val_f1 = float(f1_score(y_val, y_val_pred, average="macro", zero_division=0))

    # Per-class F1 and Confusion Matrix on validation set for drilldown
    cm_val = confusion_matrix(y_val, y_val_pred).tolist()
    per_class_f1 = f1_score(y_val, y_val_pred, average=None, zero_division=0).tolist()

    # 3. Evaluate on untouched test split (flagged as REFERENCE ONLY)
    y_test_pred = pipeline.predict(X_test)
    test_acc = float(accuracy_score(y_test, y_test_pred))
    test_prec = float(precision_score(y_test, y_test_pred, average="macro", zero_division=0))
    test_rec = float(recall_score(y_test, y_test_pred, average="macro", zero_division=0))
    test_f1 = float(f1_score(y_test, y_test_pred, average="macro", zero_division=0))

    return {
        "dataset": dataset_name,
        "model": model_name,
        "seed": seed,
        "val_accuracy": round(val_acc, 4),
        "val_precision_macro": round(val_prec, 4),
        "val_recall_macro": round(val_rec, 4),
        "val_f1_macro": round(val_f1, 4),
        "train_time_sec": round(train_time, 4),
        "predict_time_sec": round(predict_time, 4),
        "val_confusion_matrix": json.dumps(cm_val),
        "val_per_class_f1": json.dumps([round(f, 4) for f in per_class_f1]),
        # Untouched test reference metrics
        "test_reference": True,
        "test_accuracy": round(test_acc, 4),
        "test_precision_macro": round(test_prec, 4),
        "test_recall_macro": round(test_rec, 4),
        "test_f1_macro": round(test_f1, 4),
    }


def load_baseline_results() -> pd.DataFrame:
    """Loads existing baseline results parquet if present, else empty DataFrame."""
    if BASELINE_PARQUET.exists():
        try:
            return pd.read_parquet(BASELINE_PARQUET)
        except Exception as e:
            logger.error(f"Error reading {BASELINE_PARQUET}: {e}")
    return pd.DataFrame()


def save_baseline_results(df: pd.DataFrame) -> None:
    """Persists baseline results DataFrame to Parquet."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(BASELINE_PARQUET, index=False)


def compute_aggregations(df: pd.DataFrame, persist: bool = True) -> dict[str, Any]:
    """Computes mean, std, 95% CI across seeds, ranks, and Friedman test."""
    if df.empty:
        return {"records": [], "rankings": [], "friedman": None}

    # Group by dataset and model
    grouped = df.groupby(["dataset", "model"])
    records = []

    for (dataset, model), group in grouped:
        n = len(group)
        f1_vals = group["val_f1_macro"].values
        acc_vals = group["val_accuracy"].values
        prec_vals = group["val_precision_macro"].values
        rec_vals = group["val_recall_macro"].values
        t_train_vals = group["train_time_sec"].values
        t_pred_vals = group["predict_time_sec"].values
        test_f1_vals = group["test_f1_macro"].values
        test_acc_vals = group["test_accuracy"].values

        # 95% Confidence Interval for val F1
        std_f1 = float(np.std(f1_vals, ddof=1)) if n > 1 else 0.0
        ci95 = float(1.96 * std_f1 / np.sqrt(n)) if n > 1 else 0.0

        records.append({
            "dataset": dataset,
            "model": model,
            "n_seeds": n,
            "mean_val_f1": round(float(np.mean(f1_vals)), 4),
            "std_val_f1": round(std_f1, 4),
            "ci95_val_f1": round(ci95, 4),
            "mean_val_accuracy": round(float(np.mean(acc_vals)), 4),
            "std_val_accuracy": round(float(np.std(acc_vals, ddof=1)) if n > 1 else 0.0, 4),
            "mean_val_precision": round(float(np.mean(prec_vals)), 4),
            "std_val_precision": round(float(np.std(prec_vals, ddof=1)) if n > 1 else 0.0, 4),
            "mean_val_recall": round(float(np.mean(rec_vals)), 4),
            "std_val_recall": round(float(np.std(rec_vals, ddof=1)) if n > 1 else 0.0, 4),
            "mean_train_time_sec": round(float(np.mean(t_train_vals)), 4),
            "mean_predict_time_sec": round(float(np.mean(t_pred_vals)), 4),
            # Test references
            "mean_test_f1_reference": round(float(np.mean(test_f1_vals)), 4),
            "mean_test_acc_reference": round(float(np.mean(test_acc_vals)), 4),
            # Raw seed results for error bars / charts
            "seed_val_f1": [round(float(x), 4) for x in f1_vals],
        })

def compute_tied_ranks(scores: list[float] | np.ndarray, tol: float = 0.001) -> np.ndarray:
    """Computes average ranks with tolerance-based tie grouping using scipy.stats.rankdata(..., method='average')."""
    scores_arr = np.asarray(scores, dtype=float)
    order = np.argsort(-scores_arr)  # descending order
    sorted_scores = scores_arr[order]

    cluster_ids = np.zeros(len(scores_arr), dtype=int)
    current_cluster = 0
    cluster_ids[order[0]] = current_cluster

    for i in range(1, len(scores_arr)):
        if sorted_scores[i - 1] - sorted_scores[i] <= tol + 1e-9:
            cluster_ids[order[i]] = current_cluster
        else:
            current_cluster += 1
            cluster_ids[order[i]] = current_cluster

    ranks = stats.rankdata(cluster_ids, method="average")
    return ranks


def compute_aggregations(df: pd.DataFrame, persist: bool = True) -> dict[str, Any]:
    """Computes mean, std, 95% CI across seeds, ranks with ties, fractional wins, and Friedman test."""
    if df.empty:
        return {"records": [], "rankings": [], "friedman": None}

    # Group by dataset and model
    grouped = df.groupby(["dataset", "model"])
    records = []

    for (dataset, model), group in grouped:
        n = len(group)
        f1_vals = group["val_f1_macro"].values
        acc_vals = group["val_accuracy"].values
        prec_vals = group["val_precision_macro"].values
        rec_vals = group["val_recall_macro"].values
        t_train_vals = group["train_time_sec"].values
        t_pred_vals = group["predict_time_sec"].values
        test_f1_vals = group["test_f1_macro"].values
        test_acc_vals = group["test_accuracy"].values

        # 95% Confidence Interval for val F1
        std_f1 = float(np.std(f1_vals, ddof=1)) if n > 1 else 0.0
        ci95 = float(1.96 * std_f1 / np.sqrt(n)) if n > 1 else 0.0

        records.append({
            "dataset": dataset,
            "model": model,
            "n_seeds": n,
            "mean_val_f1": round(float(np.mean(f1_vals)), 4),
            "std_val_f1": round(std_f1, 4),
            "ci95_val_f1": round(ci95, 4),
            "mean_val_accuracy": round(float(np.mean(acc_vals)), 4),
            "std_val_accuracy": round(float(np.std(acc_vals, ddof=1)) if n > 1 else 0.0, 4),
            "mean_val_precision": round(float(np.mean(prec_vals)), 4),
            "std_val_precision": round(float(np.std(prec_vals, ddof=1)) if n > 1 else 0.0, 4),
            "mean_val_recall": round(float(np.mean(rec_vals)), 4),
            "std_val_recall": round(float(np.std(rec_vals, ddof=1)) if n > 1 else 0.0, 4),
            "mean_train_time_sec": round(float(np.mean(t_train_vals)), 4),
            "mean_predict_time_sec": round(float(np.mean(t_pred_vals)), 4),
            # Test references
            "mean_test_f1_reference": round(float(np.mean(test_f1_vals)), 4),
            "mean_test_acc_reference": round(float(np.mean(test_acc_vals)), 4),
            # Raw seed results for error bars / charts
            "seed_val_f1": [round(float(x), 4) for x in f1_vals],
        })

    # Model Rankings per dataset with average rank ties
    agg_df = pd.DataFrame(records)
    dataset_summaries = []
    datasets = sorted(agg_df["dataset"].unique())
    models = sorted(agg_df["model"].unique())

    rank_matrix = {m: [] for m in models}
    score_matrix = {m: [] for m in models}
    win_fractions = {m: 0.0 for m in models}

    for d in datasets:
        d_sub = agg_df[agg_df["dataset"] == d].copy()
        d_sub = d_sub.sort_values("model")
        scores_list = d_sub["mean_val_f1"].values
        ranks_arr = compute_tied_ranks(scores_list, tol=0.001)
        d_sub["rank"] = ranks_arr

        min_rank = min(ranks_arr)
        winning_models = [m for m, r in zip(d_sub["model"], ranks_arr) if np.isclose(r, min_rank)]
        split_win = 1.0 / len(winning_models)
        for wm in winning_models:
            win_fractions[wm] += split_win

        best_row = d_sub.sort_values("mean_val_f1", ascending=False).iloc[0]
        worst_row = d_sub.sort_values("mean_val_f1", ascending=True).iloc[0]
        spread = round(float(best_row["mean_val_f1"] - worst_row["mean_val_f1"]), 4)

        for _, row in d_sub.iterrows():
            m_name = row["model"]
            r_val = float(row["rank"])
            rank_matrix[m_name].append(r_val)
            score_matrix[m_name].append(row["mean_val_f1"])

        dataset_summaries.append({
            "dataset": d,
            "best_model": ", ".join(winning_models) if len(winning_models) > 1 else best_row["model"],
            "best_f1": best_row["mean_val_f1"],
            "worst_model": worst_row["model"],
            "worst_f1": worst_row["mean_val_f1"],
            "spread": spread,
            "model_ranks": {row["model"]: round(float(row["rank"]), 2) for _, row in d_sub.iterrows()},
            "tied_winners": winning_models,
        })

    # Model summary across datasets: fractional win counts & mean rank
    model_summaries = []
    for m in models:
        m_ranks = rank_matrix[m]
        m_scores = score_matrix[m]
        wins = round(win_fractions[m], 4)
        mean_rank = round(float(np.mean(m_ranks)), 4) if m_ranks else 0.0
        avg_f1 = round(float(np.mean(m_scores)), 4) if m_scores else 0.0

        model_summaries.append({
            "model": m,
            "mean_rank": mean_rank,
            "win_count": wins,
            "average_f1": avg_f1,
            "ranks_per_dataset": {d: round(float(r), 2) for d, r in zip(datasets, m_ranks)},
        })

    model_summaries.sort(key=lambda x: x["mean_rank"])

    # Friedman test across datasets using average ranks convention
    friedman_result = None
    N = len(datasets)
    K = len(models)
    if N >= 2 and K >= 3:
        try:
            mean_ranks_arr = np.array([np.mean(rank_matrix[m]) for m in models])
            expected_rank = (K + 1) / 2.0
            stat = (12.0 * N) / (K * (K + 1)) * np.sum((mean_ranks_arr - expected_rank) ** 2)
            p_val = float(stats.chi2.sf(stat, df=K - 1))
            sig = bool(p_val < 0.05)
            interp = (
                f"Statistically significant difference among model performances (Q={stat:.2f}, p={p_val:.4e} < 0.05). "
                f"The models exhibit distinct baseline performance profiles across these datasets."
                if sig else
                f"No statistically significant difference detected among models at baseline (Q={stat:.2f}, p={p_val:.4e} >= 0.05)."
            )
            friedman_result = {
                "statistic": round(float(stat), 4),
                "p_value": float(p_val),
                "significant": sig,
                "interpretation": interp,
                "models_tested": models,
                "n_datasets": N,
                "degrees_of_freedom": K - 1,
            }
        except Exception as e:
            logger.warning(f"Friedman test computation failed: {e}")

    result = {
        "records": records,
        "dataset_summaries": dataset_summaries,
        "model_summaries": model_summaries,
        "friedman": friedman_result,
        "total_runs": len(df),
        "total_wins": round(sum(win_fractions.values()), 2),
        "sum_of_mean_ranks": round(sum(ms["mean_rank"] for ms in model_summaries), 2),
        "updated_at": pd.Timestamp.now(tz="UTC").isoformat(),
    }

    # Persist aggregated JSON
    if persist:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        AGGREGATED_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def load_aggregated_results() -> dict[str, Any] | None:
    """Loads existing aggregated benchmark results."""
    if AGGREGATED_JSON.exists():
        try:
            return json.loads(AGGREGATED_JSON.read_text(encoding="utf-8"))
        except Exception as e:
            logger.error(f"Error loading {AGGREGATED_JSON}: {e}")
    return None


async def run_benchmark_job(
    dataset_names: list[str],
    model_names: list[str],
    seeds: list[int],
    reporter: Any,
    cancel_check: Callable[[], bool] | None = None,
) -> dict[str, Any]:
    """Executes the clean baseline benchmark with live SSE progress and checkpointing."""
    from app.services.experiment_config import ALGORITHMS
    hyperparams_map = {a.name: a.default_hyperparameters for a in ALGORITHMS}

    # Load existing results for checkpointing / resume
    existing_df = load_baseline_results()
    completed_keys = set()
    rows = []
    if not existing_df.empty:
        rows = existing_df.to_dict(orient="records")
        for r in rows:
            completed_keys.add((r["dataset"], r["model"], int(r["seed"])))

    # Total combinations
    all_combos = [
        (d, m, s)
        for d in dataset_names
        for m in model_names
        for s in seeds
    ]
    total_runs = len(all_combos)
    runs_done = len(completed_keys)

    logger.info(f"Starting baseline benchmark: {total_runs} total runs, {runs_done} already checkpointed.")

    # Cache loaded datasets in memory for speed during this job
    loaded_cache: dict[str, dict] = {}

    for idx, (d_name, m_name, s_val) in enumerate(all_combos):
        # Check cancellation
        if cancel_check and cancel_check():
            logger.info("Baseline benchmark job cancelled by user.")
            break

        # Check if already completed
        if (d_name, m_name, s_val) in completed_keys:
            continue

        pct = int((idx / total_runs) * 100)
        await reporter.update(
            pct,
            f"Training {m_name} on {d_name} (seed {s_val}) [{idx + 1}/{total_runs}]",
            {"dataset": d_name, "model": m_name, "seed": s_val, "progress": f"{idx + 1}/{total_runs}"}
        )

        # Load dataset if not in memory
        if d_name not in loaded_cache:
            entry = next((r for r in DATASET_REGISTRY if r["name"] == d_name), None)
            if not entry:
                logger.error(f"Dataset {d_name} not in registry!")
                continue
            loaded = load_dataset(entry)
            loaded_cache[d_name] = loaded

        ds_data = loaded_cache[d_name]
        df = ds_data["df"]
        target_col = ds_data["target_col"]

        # Load split for this dataset and seed
        split_info = load_split(d_name, s_val)

        # Execute training and evaluation
        hp = hyperparams_map.get(m_name, {})
        res = evaluate_single_run(
            dataset_name=d_name,
            model_name=m_name,
            seed=s_val,
            df=df,
            target_col=target_col,
            split_info=split_info,
            hyperparameters=hp,
        )

        rows.append(res)
        completed_keys.add((d_name, m_name, s_val))

        # Checkpoint every 6 runs
        if len(rows) % 6 == 0 or idx == total_runs - 1:
            save_baseline_results(pd.DataFrame(rows))

    # Final persist and aggregation
    final_df = pd.DataFrame(rows)
    save_baseline_results(final_df)
    aggregated = compute_aggregations(final_df)

    await reporter.update(100, f"Benchmark complete: {len(rows)} runs finished.", {"total_completed": len(rows)})
    return aggregated
