"""
Phase 7 Pilot Service — Validation-Only Demonstration.
RobustSelect Research Platform.

Executes a small, representative 56-condition demonstration of Phase 7 adaptive
model selection strictly on validation data with ZERO held-out test partition reads.
All outputs are isolated to results/phase7_pilot/.
"""

import hashlib
import json
import logging
import os
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from joblib import Parallel, delayed

from app.core.config import settings
from app.services.dataset_loader import load_dataset, DATASET_REGISTRY
from app.services.phase6_ensemble import compute_ensemble_weights, compute_outer_lodo_priors
from app.services.phase7_eval import (
    MODELS,
    TAU,
    LOW_SPREAD_THRESHOLD,
    KB_DATASETS,
    UNSEEN_DATASETS,
    CATEGORICAL_ONLY_DATASETS,
    PLAN_YAML,
    PLAN_HASH_FILE,
    evaluate_condition_on_test,
    convert_v_to_distribution,
    compute_metrics,
    get_global_test_read_counter,
    friedman_test,
    bootstrap_ci_over_datasets,
    verify_phase7_plan_hash,
)

logger = logging.getLogger("phase7_pilot")

PILOT_PLAN_YAML = settings.config_dir / "phase7_pilot_plan.yaml"
PILOT_RESULTS_DIR = settings.results_dir / "phase7_pilot"
PILOT_RUNS_PARQUET = PILOT_RESULTS_DIR / "pilot_runs.parquet"
PILOT_RESULTS_JSON = PILOT_RESULTS_DIR / "pilot_results.json"
PILOT_REPORT_MD = PILOT_RESULTS_DIR / "pilot_report.md"


def load_pilot_plan() -> dict[str, Any]:
    """Loads and validates config/phase7_pilot_plan.yaml."""
    if not PILOT_PLAN_YAML.exists():
        raise FileNotFoundError(f"Pilot plan not found: {PILOT_PLAN_YAML}")
    with open(PILOT_PLAN_YAML, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if cfg.get("status") != "VALIDATION_ONLY_PILOT":
        raise ValueError(f"Invalid pilot plan status: {cfg.get('status')}")
    return cfg


def run_phase7_pilot_evaluation(n_jobs: int = 1) -> dict[str, Any]:
    """
    Executes the 56-condition validation-only Phase 7 pilot.
    STRICT SAFETY INVARIANTS:
    1. Zero test partition disk reads (get_global_test_read_counter() == 0).
    2. Writes strictly to results/phase7_pilot/ (results/phase7/ is never touched).
    3. Evaluates predictions on split['val_indices'] (validation data only).
    """
    logger.info("Starting Phase 7 Pilot Evaluation (Validation-Only)...")
    t_start = time.perf_counter()

    # 1. Assert pre-conditions
    initial_reads = get_global_test_read_counter()
    assert initial_reads == 0, f"SAFETY VIOLATION: Test reads occurred prior to pilot! ({initial_reads})"

    # Verify frozen research plan hash remains untouched
    frozen_plan_hash = verify_phase7_plan_hash()
    logger.info(f"Pilot: Verified frozen research plan hash ({frozen_plan_hash[:16]}...)")

    # Load pilot plan
    pilot_cfg = load_pilot_plan()
    PILOT_RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Load Priors and Hyperparameters from frozen plan
    with open(PLAN_YAML, "r", encoding="utf-8") as f:
        plan_cfg = yaml.safe_load(f)

    # Outer LODO priors for KB datasets
    priors_by_dataset = compute_outer_lodo_priors(KB_DATASETS)
    outer_lodo_alphas = plan_cfg["hyperparameters_and_priors"]["knowledge_base_datasets"]["alpha_stars"]

    # Unseen dataset parameters
    alpha_unseen = plan_cfg["hyperparameters_and_priors"]["unseen_datasets"]["alpha_selected"]
    unseen_alpha = alpha_unseen
    unseen_p_global_dict = plan_cfg["hyperparameters_and_priors"]["unseen_datasets"]["p_global_weights"]
    unseen_p_global = np.array([unseen_p_global_dict[m] for m in MODELS], dtype=float)
    unseen_p_global = unseen_p_global / np.sum(unseen_p_global)

    # 3. Pre-load raw datasets into memory
    raw_ds_cache = {}
    for d_spec in pilot_cfg["evaluation_grid"]["datasets"]:
        d_name = d_spec["name"]
        reg_entry = next(r for r in DATASET_REGISTRY if r["name"] == d_name)
        raw_ds_cache[d_name] = load_dataset(reg_entry)

    # 4. Compile Pilot Tasks (exactly 56 conditions)
    cond_tasks = []
    for d_spec in pilot_cfg["evaluation_grid"]["datasets"]:
        d_name = d_spec["name"]
        is_unseen = (d_spec["category"] == "unseen")
        perts = d_spec["perturbations"]
        sevs = d_spec["severities"]
        seeds = d_spec["seeds"]
        for p in perts:
            for s in sevs:
                for seed in seeds:
                    cond_tasks.append((d_name, p, float(s), int(seed), False, is_unseen))

    expected_conditions = pilot_cfg["evaluation_grid"]["total_conditions"]
    assert len(cond_tasks) == expected_conditions, (
        f"Pilot task count mismatch: compiled {len(cond_tasks)}, expected {expected_conditions}"
    )
    logger.info(f"Pilot: Compiled {len(cond_tasks)} validation-only conditions.")

    # 5. Define condition evaluation worker (STRICTLY use_val_only=True)
    def _eval_pilot_single_condition(d_name, p_type, sev, seed, is_heldout_sev, is_unseen):
        ds_data = raw_ds_cache[d_name]
        cond_res = evaluate_condition_on_test(
            dataset_name=d_name,
            perturbation_type=p_type,
            severity=sev,
            seed=seed,
            df_raw=ds_data["df"],
            target_col=ds_data["target_col"],
            use_val_only=True,  # STRICTLY VALIDATION ONLY
        )
        y_val = cond_res["y_eval"]
        eval_probs = cond_res["eval_probs"]
        v_scores = cond_res["v_scores"]

        v_list = [v_scores[m] for m in MODELS]
        v_hat, _ = convert_v_to_distribution(v_list, tau=TAU)

        # Single model scores on validation split
        single_metrics = {m: compute_metrics(y_val, eval_probs[m]) for m in MODELS}

        # M1: Best single by CV on train
        best_cv_model = max(MODELS, key=lambda m: v_scores[m])
        m1_m = single_metrics[best_cv_model]

        # M2: Equal-weight soft vote
        w_eq = np.ones(len(MODELS)) / len(MODELS)
        p_eq = sum(w_eq[i] * eval_probs[m] for i, m in enumerate(MODELS))
        m2_m = compute_metrics(y_val, p_eq)

        # M3: CV-weighted soft vote (alpha = 0.0)
        p_cv = sum(v_hat[i] * eval_probs[m] for i, m in enumerate(MODELS))
        m3_m = compute_metrics(y_val, p_cv)

        # Retrieve prior and alpha for M4 and M5
        if is_unseen:
            prior_vec = unseen_p_global
            alpha_val = unseen_alpha
        else:
            prior_vec = np.array(priors_by_dataset[d_name]["agnostic"]["P_global"])
            alpha_val = outer_lodo_alphas.get(d_name, 0.25)

        # M4: Historical selection only
        best_hist_model = MODELS[int(np.argmax(prior_vec))]
        m4_m = single_metrics[best_hist_model]

        # M5: Adaptive hybrid ensemble
        w_m5 = compute_ensemble_weights(prior_vec, v_hat, alpha_val, formula="linear")
        p_m5 = sum(w_m5[i] * eval_probs[m] for i, m in enumerate(MODELS))
        m5_m = compute_metrics(y_val, p_m5)

        # Ref Oracle: Best single on validation split
        best_oracle_model = max(MODELS, key=lambda m: single_metrics[m]["macro_f1"])
        oracle_m = single_metrics[best_oracle_model]

        # Ref Prior-only: alpha = 1.0
        p_prior = sum(prior_vec[i] * eval_probs[m] for i, m in enumerate(MODELS))
        prior_m = compute_metrics(y_val, p_prior)

        return {
            "dataset": d_name,
            "perturbation": p_type,
            "severity": float(sev),
            "seed": int(seed),
            "is_heldout_severity": is_heldout_sev,
            "is_unseen_dataset": is_unseen,
            "m1_best_single_f1": m1_m["macro_f1"],
            "m2_equal_weight_f1": m2_m["macro_f1"],
            "m3_cv_weighted_f1": m3_m["macro_f1"],
            "m4_hist_selection_f1": m4_m["macro_f1"],
            "m5_adaptive_f1": m5_m["macro_f1"],
            "ref_oracle_f1": oracle_m["macro_f1"],
            "ref_prior_only_f1": prior_m["macro_f1"],
            "m1_best_single_model": best_cv_model,
            "m4_hist_model": best_hist_model,
            "ref_oracle_model": best_oracle_model,
        }

    # 6. Checkpoint Resumption & Execution
    REQUIRED_COLUMNS = [
        "dataset", "perturbation", "severity", "seed",
        "is_heldout_severity", "is_unseen_dataset",
        "m1_best_single_f1", "m2_equal_weight_f1", "m3_cv_weighted_f1",
        "m4_hist_selection_f1", "m5_adaptive_f1", "ref_oracle_f1", "ref_prior_only_f1",
        "m1_best_single_model", "m4_hist_model", "ref_oracle_model",
    ]
    planned_keys = {
        (t[0], t[1], round(float(t[2]), 4), int(t[3])) for t in cond_tasks
    }

    completed_runs = []
    existing_keys = set()
    if PILOT_RUNS_PARQUET.exists():
        try:
            df_existing = pd.read_parquet(PILOT_RUNS_PARQUET)
            missing_cols = [c for c in REQUIRED_COLUMNS if c not in df_existing.columns]
            if missing_cols:
                raise ValueError(f"Checkpoint schema invalid: missing required columns {missing_cols}")
            metric_cols = [
                "m1_best_single_f1", "m2_equal_weight_f1", "m3_cv_weighted_f1",
                "m4_hist_selection_f1", "m5_adaptive_f1", "ref_oracle_f1", "ref_prior_only_f1"
            ]
            if df_existing[metric_cols].isnull().any().any():
                raise ValueError("Checkpoint contains null/NaN values in metric columns")

            for _, row in df_existing.iterrows():
                k = (str(row["dataset"]), str(row["perturbation"]), round(float(row["severity"]), 4), int(row["seed"]))
                if k not in planned_keys:
                    raise ValueError(f"Checkpoint contains condition outside planned 56-condition grid: {k}")
                if k in existing_keys:
                    raise ValueError(f"Checkpoint contains duplicate condition record: {k}")
                existing_keys.add(k)

            completed_runs = df_existing.to_dict(orient="records")
            logger.info(
                f"Pilot Resume: Safely verified and loaded {len(completed_runs)} valid existing records from {PILOT_RUNS_PARQUET}."
            )
        except Exception as e:
            logger.error(f"Pilot checkpoint resumption halted due to integrity error: {e}", exc_info=True)
            raise

    pending_tasks = [
        task for task in cond_tasks
        if (task[0], task[1], round(float(task[2]), 4), int(task[3])) not in existing_keys
    ]
    logger.info(
        f"Pilot: {len(completed_runs)} conditions already completed. Evaluating {len(pending_tasks)} remaining conditions."
    )

    def _save_checkpoint(runs_list):
        df_chk = pd.DataFrame(runs_list).drop_duplicates(
            subset=["dataset", "perturbation", "severity", "seed"]
        )
        tmp_parquet = PILOT_RUNS_PARQUET.with_suffix(".tmp.parquet")
        df_chk.to_parquet(tmp_parquet, index=False)
        tmp_parquet.replace(PILOT_RUNS_PARQUET)

    if pending_tasks:
        if n_jobs == 1:
            for idx, task in enumerate(pending_tasks, 1):
                d_name, p_type, sev, seed, is_heldout_sev, is_unseen = task
                try:
                    res = _eval_pilot_single_condition(*task)
                    completed_runs.append(res)
                    _save_checkpoint(completed_runs)
                    pct = len(completed_runs) / len(cond_tasks) * 100
                    logger.info(
                        f"Phase 7 Pilot Progress: {len(completed_runs)} / {len(cond_tasks)} conditions ({pct:.1f}%) "
                        f"[{d_name} | {p_type} | sev={sev} | seed={seed}]"
                    )
                except Exception as e:
                    logger.error(
                        f"Phase 7 Pilot Condition Failed: [{d_name} | {p_type} | sev={sev} | seed={seed}]: {e}",
                        exc_info=True,
                    )
                    raise
        else:
            batch_size = 10
            for b_idx in range(0, len(pending_tasks), batch_size):
                batch = pending_tasks[b_idx : b_idx + batch_size]
                batch_results = Parallel(n_jobs=n_jobs, prefer="threads")(
                    delayed(_eval_pilot_single_condition)(*task) for task in batch
                )
                completed_runs.extend(batch_results)
                _save_checkpoint(completed_runs)
                pct = len(completed_runs) / len(cond_tasks) * 100
                logger.info(f"Phase 7 Pilot Progress: {len(completed_runs)} / {len(cond_tasks)} conditions ({pct:.1f}%).")

    df_runs = pd.DataFrame(completed_runs).drop_duplicates(
        subset=["dataset", "perturbation", "severity", "seed"]
    )
    assert len(df_runs) == expected_conditions, (
        f"Pilot condition count mismatch: expected {expected_conditions}, got {len(df_runs)}"
    )
    _save_checkpoint(completed_runs)

    # 7. Post-Run Safety Verification
    final_reads = get_global_test_read_counter()
    assert final_reads == 0, f"SAFETY VIOLATION: Test reads occurred during pilot execution! ({final_reads})"

    # 8. Compute Aggregates per Dataset
    pilot_datasets = [d["name"] for d in pilot_cfg["evaluation_grid"]["datasets"]]
    kb_pilot_datasets = [d["name"] for d in pilot_cfg["evaluation_grid"]["datasets"] if d["category"] == "knowledge_base"]
    unseen_pilot_datasets = [d["name"] for d in pilot_cfg["evaluation_grid"]["datasets"] if d["category"] == "unseen"]

    dataset_summaries = []
    for d in pilot_datasets:
        sub = df_runs[df_runs.dataset == d]
        dataset_summaries.append({
            "dataset": d,
            "category": "unseen" if d in unseen_pilot_datasets else "knowledge_base",
            "n_conditions": len(sub),
            "m1_best_single": round(float(sub["m1_best_single_f1"].mean()), 4),
            "m2_equal_weight": round(float(sub["m2_equal_weight_f1"].mean()), 4),
            "m3_cv_weighted": round(float(sub["m3_cv_weighted_f1"].mean()), 4),
            "m4_hist_selection": round(float(sub["m4_hist_selection_f1"].mean()), 4),
            "m5_adaptive": round(float(sub["m5_adaptive_f1"].mean()), 4),
            "ref_oracle": round(float(sub["ref_oracle_f1"].mean()), 4),
            "ref_prior_only": round(float(sub["ref_prior_only_f1"].mean()), 4),
        })

    # Overall Means
    def _calc_overall(sub_rows):
        if not sub_rows:
            return {}
        return {
            "m1_best_single": round(float(np.mean([r["m1_best_single"] for r in sub_rows])), 4),
            "m2_equal_weight": round(float(np.mean([r["m2_equal_weight"] for r in sub_rows])), 4),
            "m3_cv_weighted": round(float(np.mean([r["m3_cv_weighted"] for r in sub_rows])), 4),
            "m4_hist_selection": round(float(np.mean([r["m4_hist_selection"] for r in sub_rows])), 4),
            "m5_adaptive": round(float(np.mean([r["m5_adaptive"] for r in sub_rows])), 4),
            "ref_oracle": round(float(np.mean([r["ref_oracle"] for r in sub_rows])), 4),
            "ref_prior_only": round(float(np.mean([r["ref_prior_only"] for r in sub_rows])), 4),
        }

    kb_rows = [r for r in dataset_summaries if r["category"] == "knowledge_base"]
    unseen_rows = [r for r in dataset_summaries if r["category"] == "unseen"]

    overall_kb = _calc_overall(kb_rows)
    overall_unseen = _calc_overall(unseen_rows)
    overall_all = _calc_overall(dataset_summaries)

    # 9. Compute Aggregates per Perturbation & Severity
    perturbation_summaries = []
    for p in ["missing_mcar", "feature_noise", "outlier", "label_noise"]:
        sub = df_runs[df_runs.perturbation == p]
        if len(sub) > 0:
            perturbation_summaries.append({
                "perturbation": p,
                "n_conditions": len(sub),
                "m1_best_single": round(float(sub["m1_best_single_f1"].mean()), 4),
                "m2_equal_weight": round(float(sub["m2_equal_weight_f1"].mean()), 4),
                "m3_cv_weighted": round(float(sub["m3_cv_weighted_f1"].mean()), 4),
                "m4_hist_selection": round(float(sub["m4_hist_selection_f1"].mean()), 4),
                "m5_adaptive": round(float(sub["m5_adaptive_f1"].mean()), 4),
                "ref_oracle": round(float(sub["ref_oracle_f1"].mean()), 4),
                "ref_prior_only": round(float(sub["ref_prior_only_f1"].mean()), 4),
            })

    severity_summaries = []
    for s in [0.05, 0.20]:
        sub = df_runs[df_runs.severity == s]
        if len(sub) > 0:
            severity_summaries.append({
                "severity": s,
                "n_conditions": len(sub),
                "m1_best_single": round(float(sub["m1_best_single_f1"].mean()), 4),
                "m2_equal_weight": round(float(sub["m2_equal_weight_f1"].mean()), 4),
                "m3_cv_weighted": round(float(sub["m3_cv_weighted_f1"].mean()), 4),
                "m4_hist_selection": round(float(sub["m4_hist_selection_f1"].mean()), 4),
                "m5_adaptive": round(float(sub["m5_adaptive_f1"].mean()), 4),
                "ref_oracle": round(float(sub["ref_oracle_f1"].mean()), 4),
                "ref_prior_only": round(float(sub["ref_prior_only_f1"].mean()), 4),
            })

    elapsed_total = time.perf_counter() - t_start

    pilot_results = {
        "status": "completed",
        "title": "Phase 7 Pilot — Validation-Only; Not Final Evaluation",
        "mode": "validation_only",
        "plan_hash": frozen_plan_hash,
        "n_conditions_completed": len(df_runs),
        "test_reads_consumed": 0,
        "wall_time_sec": round(elapsed_total, 2),
        "dataset_summaries": dataset_summaries,
        "perturbation_summaries": perturbation_summaries,
        "severity_summaries": severity_summaries,
        "overall_kb": overall_kb,
        "overall_unseen": overall_unseen,
        "overall_all": overall_all,
        "limitations": [
            "Evaluated strictly on validation partitions (Phase 2 & Phase 5 unseen splits).",
            "Zero held-out test split reads performed; all 50 authorized test reads remain unspent.",
            "Sub-grid demonstration (56 conditions); does not constitute completion of the full 950-condition research plan.",
            "Descriptive validation demonstration only; does not claim out-of-sample test superiority.",
        ],
    }

    with open(PILOT_RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(pilot_results, f, indent=2)

    report_content = format_phase7_pilot_report(pilot_results)
    with open(PILOT_REPORT_MD, "w", encoding="utf-8") as f:
        f.write(report_content)

    logger.info(f"Phase 7 Pilot completed in {elapsed_total:.2f}s with 0 test reads.")
    return pilot_results


def format_phase7_pilot_report(res: dict[str, Any]) -> str:
    """Formats a comprehensive, clear text and markdown report for the Phase 7 Pilot."""
    lines = []
    lines.append("=" * 108)
    lines.append("PHASE 7 PILOT REPORT — VALIDATION-ONLY DEMONSTRATION")
    lines.append("=" * 108)
    lines.append("STATUS: COMPLETED (VALIDATION-ONLY PILOT)")
    lines.append("NOTE: This pilot evaluates a 56-condition representative sub-grid strictly on validation data.")
    lines.append("      Untouched test splits remain unread; zero test partition reads were spent.")
    lines.append("-" * 108)
    lines.append(f"Pre-Registered Frozen Plan Hash : {res.get('plan_hash')} (Verified Intact)")
    lines.append(f"Conditions Evaluated           : {res.get('n_conditions_completed')}/56 conditions")
    lines.append(f"Test Partition Reads Consumed  : {res.get('test_reads_consumed')} (0 of 50 spent)")
    lines.append(f"Total Execution Time           : {res.get('wall_time_sec', 0.0):.2f}s")
    lines.append("-" * 108)

    lines.append("\nDATASET-LEVEL VALIDATION MACRO-F1 PERFORMANCE:")
    lines.append(f"{'Dataset':<16} | {'Category':<14} | {'N':<4} | {'M1 (Best)':<9} | {'M2 (Equal)':<10} | {'M3 (CV-W)':<9} | {'M4 (Hist)':<9} | {'M5 (Adapt)':<10} | {'Oracle':<8}")
    lines.append("-" * 108)
    for r in res.get("dataset_summaries", []):
        lines.append(
            f"{r['dataset']:<16} | {r['category']:<14} | {r['n_conditions']:<4} | "
            f"{r['m1_best_single']:<9.4f} | {r['m2_equal_weight']:<10.4f} | {r['m3_cv_weighted']:<9.4f} | "
            f"{r['m4_hist_selection']:<9.4f} | {r['m5_adaptive']:<10.4f} | {r['ref_oracle']:<8.4f}"
        )
    lines.append("-" * 108)

    ov_kb = res.get("overall_kb", {})
    if ov_kb:
        lines.append(
            f"{'OVERALL KB (3)':<16} | {'KnowledgeBase':<14} | {sum(r['n_conditions'] for r in res.get('dataset_summaries', []) if r['category'] == 'knowledge_base'):<4} | "
            f"{ov_kb.get('m1_best_single', 0.0):<9.4f} | {ov_kb.get('m2_equal_weight', 0.0):<10.4f} | {ov_kb.get('m3_cv_weighted', 0.0):<9.4f} | "
            f"{ov_kb.get('m4_hist_selection', 0.0):<9.4f} | {ov_kb.get('m5_adaptive', 0.0):<10.4f} | {ov_kb.get('ref_oracle', 0.0):<8.4f}"
        )

    ov_un = res.get("overall_unseen", {})
    if ov_un:
        lines.append(
            f"{'OVERALL UNSEEN':<16} | {'Unseen':<14} | {sum(r['n_conditions'] for r in res.get('dataset_summaries', []) if r['category'] == 'unseen'):<4} | "
            f"{ov_un.get('m1_best_single', 0.0):<9.4f} | {ov_un.get('m2_equal_weight', 0.0):<10.4f} | {ov_un.get('m3_cv_weighted', 0.0):<9.4f} | "
            f"{ov_un.get('m4_hist_selection', 0.0):<9.4f} | {ov_un.get('m5_adaptive', 0.0):<10.4f} | {ov_un.get('ref_oracle', 0.0):<8.4f}"
        )

    ov_all = res.get("overall_all", {})
    if ov_all:
        lines.append(
            f"{'OVERALL PILOT':<16} | {'All 5 Datasets':<14} | {res.get('n_conditions_completed', 0):<4} | "
            f"{ov_all.get('m1_best_single', 0.0):<9.4f} | {ov_all.get('m2_equal_weight', 0.0):<10.4f} | {ov_all.get('m3_cv_weighted', 0.0):<9.4f} | "
            f"{ov_all.get('m4_hist_selection', 0.0):<9.4f} | {ov_all.get('m5_adaptive', 0.0):<10.4f} | {ov_all.get('ref_oracle', 0.0):<8.4f}"
        )
    lines.append("-" * 108)

    pert_sums = res.get("perturbation_summaries", [])
    if pert_sums:
        lines.append("\nPERTURBATION-LEVEL VALIDATION MACRO-F1 PERFORMANCE:")
        lines.append(f"{'Perturbation':<16} | {'N':<4} | {'M1 (Best)':<9} | {'M2 (Equal)':<10} | {'M3 (CV-W)':<9} | {'M4 (Hist)':<9} | {'M5 (Adapt)':<10} | {'Oracle':<8}")
        lines.append("-" * 108)
        for p in pert_sums:
            lines.append(
                f"{p['perturbation']:<16} | {p['n_conditions']:<4} | "
                f"{p['m1_best_single']:<9.4f} | {p['m2_equal_weight']:<10.4f} | {p['m3_cv_weighted']:<9.4f} | "
                f"{p['m4_hist_selection']:<9.4f} | {p['m5_adaptive']:<10.4f} | {p['ref_oracle']:<8.4f}"
            )
        lines.append("-" * 108)

    # Pre-registered decision rule check
    if ov_all:
        m5_score = ov_all.get("m5_adaptive", 0.0)
        m2_score = ov_all.get("m2_equal_weight", 0.0)
        m3_score = ov_all.get("m3_cv_weighted", 0.0)
        lines.append("\nPRE-REGISTERED DECISION RULE EVALUATION (PILOT VALIDATION DEMONSTRATION):")
        lines.append(f"  * M5 (Adaptive) vs M2 (Equal-Weight): {m5_score:.4f} vs {m2_score:.4f} (Diff: {m5_score - m2_score:+.4f})")
        lines.append(f"  * M5 (Adaptive) vs M3 (CV-Weighted):  {m5_score:.4f} vs {m3_score:.4f} (Diff: {m5_score - m3_score:+.4f})")
        if m5_score > m2_score and m5_score > m3_score:
            lines.append("  * Verdict on Validation Data: M5 outperforms both M2 and M3 on validation partitions.")
        elif m5_score <= m3_score:
            lines.append("  * Verdict on Validation Data: M3 (CV-Weighted) matches or exceeds M5; adaptive prior does not improve upon pure CV.")
        else:
            lines.append("  * Verdict on Validation Data: Mixed performance across baselines.")

    lines.append("=" * 108)
    lines.append("\nPILOT LIMITATIONS & RESEARCH INTEGRITY DISCLAIMERS:")
    for lim in res.get("limitations", []):
        lines.append(f"  * {lim}")
    lines.append("=" * 108)

    return "\n".join(lines)
