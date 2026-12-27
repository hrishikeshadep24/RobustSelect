"""Revision Experiments Part 1:
- Module A: 8 KB Datasets (520 main conditions) with:
  * All 6 individual base models (Always-LR, KNN, DT, RF, SVM, XGB)
  * M1-M5, Prior-Only, Oracle
  * Matched-Information External Baselines:
    - CleanVal (Caruana, KNORA-E, KNORA-U)
    - CorruptVal (Caruana, KNORA-E, KNORA-U on corrupted 20% val)
    - OOF (Caruana, KNORA-E, KNORA-U on corrupted 3-fold OOF train, zero extra val)
  * Simple & Weighting Ablations: Top-2 CV, Top-3 CV, Linear-CV, Raw-CV
  * Sensitivity sweeps: tau in {0.05, 0.10, 0.25, 0.50, 1.0, 2.0},
    alpha in {0.0, 0.10, 0.25, 0.50, 0.75, 1.0},
    spread_thresh in {0.0, 0.005, 0.01, 0.02, 0.05}
  * Multi-metric evaluation: Macro-F1, Accuracy, Macro-Precision, Macro-Recall
- Module B: CV Fold Count Sensitivity k_cv in {2, 3, 5, 10} across all 520 conditions
- Module C: Stress-Test Corruptions on 8 KB Datasets:
  * Extrapolation s=0.40 (MCAR, feature_noise, outlier)
  * Compound 4-way corruptions (s=0.10 each, s=0.15 each)
  * Asymmetric cyclic label noise (s=0.10, 0.20)
  * MNAR value-dependent missingness (s=0.10, 0.20, 0.30)
- Module E: Single-threaded wall-clock training, selection, inference latency, and peak memory
"""
from __future__ import annotations

import os
for _env_k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_env_k, "1")

import json
import sys
import time
import tracemalloc
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import KFold, StratifiedKFold
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.svm import SVC
import yaml

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))
sys.path.insert(0, str(PROJECT_ROOT / "results" / "external_benchmark" / "src"))

from app.core.config import settings
from app.knowledge.builder import KB_DATASETS, MODELS
from app.models.preprocessing import SCALE_SENSITIVE_MODELS, build_model_pipeline, detect_features
from app.perturb.engine import (
    apply_perturbation,
    derive_perturbation_seed,
    perturb_feature_noise,
    perturb_missing_mcar,
    perturb_outliers,
)
from app.services.dataset_loader import DATASET_REGISTRY, load_dataset
from app.services.phase3_robustness import CATEGORICAL_ONLY_DATASETS
from app.services.phase6_ensemble import (
    build_calibrated_svm_pipeline,
    compute_ensemble_weights,
    compute_outer_lodo_priors,
    convert_v_to_distribution,
)
from app.services.splits import DEFAULT_SEEDS, load_split
from external_baselines import (
    caruana_greedy_ensemble,
    knora_e_predict_proba,
    knora_u_predict_proba,
)

OUT_DIR = settings.results_dir / "revision_experiments"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MAIN_SEVS = {
    "missing_mcar": [0.05, 0.10, 0.20, 0.30],
    "feature_noise": [0.05, 0.10, 0.20, 0.30],
    "outlier": [0.05, 0.10, 0.20, 0.30],
    "label_noise": [0.05, 0.10, 0.20],
}

# Global worker cache
_W_RAW_DS: dict[str, dict[str, Any]] = {}
_W_PRIORS: dict[str, np.ndarray] = {}
_W_ALPHAS: dict[str, float] = {}


def _init_worker(priors_dict: dict[str, list[float]], alphas_dict: dict[str, float]) -> None:
    warnings.filterwarnings("ignore")
    global _W_RAW_DS, _W_PRIORS, _W_ALPHAS
    _W_PRIORS = {k: np.array(v, dtype=float) for k, v in priors_dict.items()}
    _W_ALPHAS = dict(alphas_dict)
    for d in KB_DATASETS:
        entry = next(r for r in DATASET_REGISTRY if r["name"] == d)
        _W_RAW_DS[d] = load_dataset(entry)


def _compute_all_metrics(y_true: np.ndarray, prob_matrix: np.ndarray) -> dict[str, float]:
    preds = np.argmax(prob_matrix, axis=1)
    return {
        "f1": float(f1_score(y_true, preds, average="macro", zero_division=0)),
        "acc": float(accuracy_score(y_true, preds)),
        "prec": float(precision_score(y_true, preds, average="macro", zero_division=0)),
        "rec": float(recall_score(y_true, preds, average="macro", zero_division=0)),
    }


def _pad_probs(pipe: Any, p_raw: np.ndarray, n_rows: int, n_classes: int) -> np.ndarray:
    if p_raw.shape[1] == n_classes and list(pipe.classes_) == list(range(n_classes)):
        return p_raw
    padded = np.zeros((n_rows, n_classes), dtype=float)
    for i_col, c_val in enumerate(pipe.classes_):
        if 0 <= int(c_val) < n_classes:
            padded[:, int(c_val)] = p_raw[:, i_col]
    row_sums = padded.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1.0
    return padded / row_sums


def _build_knora_preproc(num_cols: list[str], cat_cols: list[str]) -> ColumnTransformer:
    transformers = []
    if num_cols:
        transformers.append(("num", SimpleImputer(strategy="median"), num_cols))
    if cat_cols:
        transformers.append(
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols)
        )
    return ColumnTransformer(transformers=transformers, remainder="drop")


def _fit_and_eval_all_strategies(
    dataset_name: str,
    pert_label: str,
    severity_label: float,
    seed: int,
    df_pert_train: pd.DataFrame,
    df_clean_val: pd.DataFrame,
    df_corrupt_val: pd.DataFrame,
    df_test: pd.DataFrame,
    target_col: str,
    num_cols: list[str],
    cat_cols: list[str],
    prior_vec: np.ndarray,
    alpha_star: float,
    run_fold_ablation: bool = False,
    run_sensitivities: bool = False,
) -> dict[str, Any]:
    feat_cols = num_cols + cat_cols
    le = LabelEncoder()
    y_train_str = df_pert_train[target_col].astype(str)
    le.fit(y_train_str)
    all_classes = list(le.classes_)
    n_classes = len(all_classes)

    def _safe_transform(series: pd.Series) -> np.ndarray:
        known = set(all_classes)
        cleaned = series.astype(str).map(lambda c: c if c in known else all_classes[0])
        return le.transform(cleaned)

    y_train = le.transform(y_train_str)
    y_val_clean = _safe_transform(df_clean_val[target_col])
    y_val_corrupt = _safe_transform(df_corrupt_val[target_col])
    y_test = _safe_transform(df_test[target_col])

    X_train = df_pert_train[feat_cols]
    X_val_clean = df_clean_val[feat_cols]
    X_val_corrupt = df_corrupt_val[feat_cols]
    X_test = df_test[feat_cols]

    # Preprocessors for KNORA distance lookup
    preproc_val = _build_knora_preproc(num_cols, cat_cols)
    preproc_val.fit(X_train)
    X_train_proc = preproc_val.transform(X_train)
    X_val_clean_proc = preproc_val.transform(X_val_clean)
    X_val_corrupt_proc = preproc_val.transform(X_val_corrupt)
    X_test_proc = preproc_val.transform(X_test)

    clean_val_probs: dict[str, np.ndarray] = {}
    corrupt_val_probs: dict[str, np.ndarray] = {}
    test_probs: dict[str, np.ndarray] = {}
    oof_probs: dict[str, np.ndarray] = {}
    v_scores_k3: dict[str, float] = {}

    min_class_count = int(np.bincount(y_train).min())

    # Fit base models & 3-fold OOF probs
    skf3 = StratifiedKFold(n_splits=3, shuffle=True, random_state=42) if min_class_count >= 3 else KFold(n_splits=3, shuffle=True, random_state=42)
    splits3 = list(skf3.split(X_train, y_train))

    for m_name in MODELS:
        scale = SCALE_SENSITIVE_MODELS.get(m_name, False)
        hp = {"random_state": 42} if m_name not in ("KNN", "SVM (RBF)") else {}
        if m_name in ("Random Forest", "XGBoost", "KNN"):
            hp["n_jobs"] = 1

        if m_name == "SVM (RBF)":
            svm_cv = min(3, max(2, min_class_count))
            # Handle ultra-tiny class count cleanly
            if min_class_count < 2:
                pipe = build_model_pipeline(m_name, num_cols, cat_cols, {"C": 1.0, "kernel": "rbf", "probability": True, "random_state": 42}, scale=True)
            else:
                pipe = build_calibrated_svm_pipeline(num_cols, cat_cols, {"C": 1.0, "kernel": "rbf"})
                if svm_cv != 3:
                    pipe.steps[-1] = ("classifier", CalibratedClassifierCV(estimator=SVC(C=1.0, kernel="rbf", gamma="scale", random_state=42), method="sigmoid", cv=svm_cv))
        else:
            pipe = build_model_pipeline(m_name, num_cols, cat_cols, hp, scale=scale)

        pipe.fit(X_train, y_train)
        clean_val_probs[m_name] = _pad_probs(pipe, pipe.predict_proba(X_val_clean), len(X_val_clean), n_classes)
        corrupt_val_probs[m_name] = _pad_probs(pipe, pipe.predict_proba(X_val_corrupt), len(X_val_corrupt), n_classes)
        test_probs[m_name] = _pad_probs(pipe, pipe.predict_proba(X_test), len(X_test), n_classes)

        # 3-fold OOF predictions & probabilities
        oof_p = np.zeros((len(X_train), n_classes), dtype=float)
        oof_preds = np.zeros(len(X_train), dtype=int)
        for f_tr_idx, f_va_idx in splits3:
            X_f_tr, y_f_tr = X_train.iloc[f_tr_idx], y_train[f_tr_idx]
            X_f_va = X_train.iloc[f_va_idx]
            f_min_c = int(np.bincount(y_f_tr).min()) if len(np.unique(y_f_tr)) == n_classes else 1
            if m_name == "SVM (RBF)":
                if f_min_c >= 2:
                    f_pipe = build_calibrated_svm_pipeline(num_cols, cat_cols, {"C": 1.0, "kernel": "rbf"})
                    f_pipe.steps[-1] = ("classifier", CalibratedClassifierCV(estimator=SVC(C=1.0, kernel="rbf", gamma="scale", random_state=42), method="sigmoid", cv=2))
                else:
                    f_pipe = build_model_pipeline(m_name, num_cols, cat_cols, {"C": 1.0, "kernel": "rbf", "probability": True, "random_state": 42}, scale=True)
            else:
                f_pipe = build_model_pipeline(m_name, num_cols, cat_cols, dict(hp), scale=scale)

            f_pipe.fit(X_f_tr, y_f_tr)
            f_proba = _pad_probs(f_pipe, f_pipe.predict_proba(X_f_va), len(X_f_va), n_classes)
            oof_p[f_va_idx] = f_proba
            oof_preds[f_va_idx] = np.argmax(f_proba, axis=1)

        oof_probs[m_name] = oof_p
        v_scores_k3[m_name] = round(float(f1_score(y_train, oof_preds, average="macro", zero_division=0)), 4)

    v_list = [v_scores_k3[m] for m in MODELS]
    v_arr = np.array(v_list, dtype=float)
    v_hat, _ = convert_v_to_distribution(v_list, tau=0.25)

    # Core & ablation strategies
    strat_probs: dict[str, np.ndarray] = {}

    # 6 single models
    single_alias = {
        "Logistic Regression": "always_lr",
        "KNN": "always_knn",
        "Decision Tree": "always_dt",
        "Random Forest": "always_rf",
        "SVM (RBF)": "always_svm",
        "XGBoost": "always_xgb",
    }
    for m_name, alias in single_alias.items():
        strat_probs[alias] = test_probs[m_name]

    # M1-M5, Prior-Only, Oracle
    best_cv_m = max(MODELS, key=lambda m: v_scores_k3[m])
    strat_probs["m1_best_single"] = test_probs[best_cv_m]
    strat_probs["m2_equal_weight"] = sum((1.0 / len(MODELS)) * test_probs[m] for m in MODELS)
    strat_probs["m3_cv_weighted"] = sum(v_hat[i] * test_probs[m] for i, m in enumerate(MODELS))
    best_hist_m = MODELS[int(np.argmax(prior_vec))]
    strat_probs["m4_hist_selection"] = test_probs[best_hist_m]
    w_m5 = compute_ensemble_weights(prior_vec, v_hat, alpha_star, formula="linear")
    strat_probs["m5_adaptive"] = sum(w_m5[i] * test_probs[m] for i, m in enumerate(MODELS))
    strat_probs["ref_prior_only"] = sum(prior_vec[i] * test_probs[m] for i, m in enumerate(MODELS))

    single_f1s = {m: float(f1_score(y_test, np.argmax(test_probs[m], axis=1), average="macro", zero_division=0)) for m in MODELS}
    best_oracle_m = max(MODELS, key=lambda m: single_f1s[m])
    strat_probs["ref_oracle"] = test_probs[best_oracle_m]

    # Simple & weighting ablations: Top-2, Top-3, Linear-CV, Raw-CV
    ranked_models = sorted(MODELS, key=lambda m: v_scores_k3[m], reverse=True)
    strat_probs["top2_cv_uniform"] = 0.5 * test_probs[ranked_models[0]] + 0.5 * test_probs[ranked_models[1]]
    strat_probs["top3_cv_uniform"] = (1.0 / 3.0) * sum(test_probs[m] for m in ranked_models[:3])

    spread = float(np.max(v_arr) - np.min(v_arr))
    if spread < 0.01:
        w_lin = np.ones(len(MODELS)) / len(MODELS)
    else:
        v_mm = (v_arr - np.min(v_arr)) / spread
        w_lin = v_mm / np.sum(v_mm)
    strat_probs["linear_cv"] = sum(w_lin[i] * test_probs[m] for i, m in enumerate(MODELS))
    w_raw = v_arr / np.sum(v_arr) if np.sum(v_arr) > 0 else np.ones(len(MODELS)) / len(MODELS)
    strat_probs["raw_cv"] = sum(w_raw[i] * test_probs[m] for i, m in enumerate(MODELS))

    # External Baselines in 3 Information Regimes:
    # (1) CleanVal
    strat_probs["caruana_cleanval"], _ = caruana_greedy_ensemble(y_val_clean, clean_val_probs, test_probs, MODELS, iterations=20)
    strat_probs["knora_e_cleanval"] = knora_e_predict_proba(X_val_clean_proc, y_val_clean, clean_val_probs, X_test_proc, test_probs, MODELS, k=7)
    strat_probs["knora_u_cleanval"] = knora_u_predict_proba(X_val_clean_proc, y_val_clean, clean_val_probs, X_test_proc, test_probs, MODELS, k=7)

    # (2) CorruptVal
    strat_probs["caruana_corruptval"], _ = caruana_greedy_ensemble(y_val_corrupt, corrupt_val_probs, test_probs, MODELS, iterations=20)
    strat_probs["knora_e_corruptval"] = knora_e_predict_proba(X_val_corrupt_proc, y_val_corrupt, corrupt_val_probs, X_test_proc, test_probs, MODELS, k=7)
    strat_probs["knora_u_corruptval"] = knora_u_predict_proba(X_val_corrupt_proc, y_val_corrupt, corrupt_val_probs, X_test_proc, test_probs, MODELS, k=7)

    # (3) OOF (Matched Information: corrupted 3-fold OOF on X_train only)
    strat_probs["caruana_oof"], _ = caruana_greedy_ensemble(y_train, oof_probs, test_probs, MODELS, iterations=20)
    strat_probs["knora_e_oof"] = knora_e_predict_proba(X_train_proc, y_train, oof_probs, X_test_proc, test_probs, MODELS, k=7)
    strat_probs["knora_u_oof"] = knora_u_predict_proba(X_train_proc, y_train, oof_probs, X_test_proc, test_probs, MODELS, k=7)

    row: dict[str, Any] = {
        "dataset": dataset_name,
        "perturbation": pert_label,
        "severity": severity_label,
        "seed": seed,
    }
    for s_key, p_mat in strat_probs.items():
        m_dict = _compute_all_metrics(y_test, p_mat)
        for metric_k, metric_v in m_dict.items():
            row[f"{s_key}_{metric_k}"] = round(metric_v, 6)

    # Sensitivity sweeps (tau, alpha, spread_threshold)
    if run_sensitivities:
        for tau_val in [0.05, 0.10, 0.25, 0.50, 1.0, 2.0]:
            vh, _ = convert_v_to_distribution(v_list, tau=tau_val)
            p_m3_t = sum(vh[i] * test_probs[m] for i, m in enumerate(MODELS))
            w_m5_t = compute_ensemble_weights(prior_vec, vh, alpha_star, formula="linear")
            p_m5_t = sum(w_m5_t[i] * test_probs[m] for i, m in enumerate(MODELS))
            row[f"sens_tau_{tau_val}_m3_f1"] = round(float(f1_score(y_test, np.argmax(p_m3_t, axis=1), average="macro", zero_division=0)), 6)
            row[f"sens_tau_{tau_val}_m5_f1"] = round(float(f1_score(y_test, np.argmax(p_m5_t, axis=1), average="macro", zero_division=0)), 6)

        for alpha_val in [0.0, 0.10, 0.25, 0.50, 0.75, 1.0]:
            w_a = compute_ensemble_weights(prior_vec, v_hat, alpha_val, formula="linear")
            p_a = sum(w_a[i] * test_probs[m] for i, m in enumerate(MODELS))
            row[f"sens_alpha_{alpha_val}_f1"] = round(float(f1_score(y_test, np.argmax(p_a, axis=1), average="macro", zero_division=0)), 6)

        for thr_val in [0.0, 0.005, 0.01, 0.02, 0.05]:
            if spread < thr_val or spread <= 1e-12:
                vh_thr = np.ones(len(MODELS)) / len(MODELS)
            else:
                v_mm_t = (v_arr - np.min(v_arr)) / spread
                exps = np.exp((v_mm_t - np.max(v_mm_t)) / 0.25)
                vh_thr = exps / np.sum(exps)
            p_m3_thr = sum(vh_thr[i] * test_probs[m] for i, m in enumerate(MODELS))
            w_m5_thr = compute_ensemble_weights(prior_vec, vh_thr, alpha_star, formula="linear")
            p_m5_thr = sum(w_m5_thr[i] * test_probs[m] for i, m in enumerate(MODELS))
            row[f"sens_thr_{thr_val}_m3_f1"] = round(float(f1_score(y_test, np.argmax(p_m3_thr, axis=1), average="macro", zero_division=0)), 6)
            row[f"sens_thr_{thr_val}_m5_f1"] = round(float(f1_score(y_test, np.argmax(p_m5_thr, axis=1), average="macro", zero_division=0)), 6)

    # Fold-count ablation k_cv in {2, 3, 5, 10}
    if run_fold_ablation:
        row["fold_3_m3_f1"] = row["m3_cv_weighted_f1"]
        row["fold_3_m5_f1"] = row["m5_adaptive_f1"]
        row["fold_3_m1_f1"] = row["m1_best_single_f1"]
        for k_cv in [2, 5, 10]:
            if min_class_count >= k_cv:
                splitter = StratifiedKFold(n_splits=k_cv, shuffle=True, random_state=42)
            else:
                splitter = KFold(n_splits=k_cv, shuffle=True, random_state=42)
            fold_splits = list(splitter.split(X_train, y_train))
            v_k: list[float] = []
            for m_name in MODELS:
                scale = SCALE_SENSITIVE_MODELS.get(m_name, False)
                f_hp = {"probability": False, "random_state": 42} if m_name == "SVM (RBF)" else ({"random_state": 42} if m_name != "KNN" else {})
                if m_name in ("Random Forest", "XGBoost", "KNN"):
                    f_hp["n_jobs"] = 1
                oof_pred_k = np.zeros(len(X_train), dtype=int)
                for f_tr_idx, f_va_idx in fold_splits:
                    fp = build_model_pipeline(m_name, num_cols, cat_cols, dict(f_hp), scale=scale)
                    fp.fit(X_train.iloc[f_tr_idx], y_train[f_tr_idx])
                    oof_pred_k[f_va_idx] = fp.predict(X_train.iloc[f_va_idx])
                v_k.append(round(float(f1_score(y_train, oof_pred_k, average="macro", zero_division=0)), 4))
            vh_k, _ = convert_v_to_distribution(v_k, tau=0.25)
            p_m3_k = sum(vh_k[i] * test_probs[m] for i, m in enumerate(MODELS))
            w_m5_k = compute_ensemble_weights(prior_vec, vh_k, alpha_star, formula="linear")
            p_m5_k = sum(w_m5_k[i] * test_probs[m] for i, m in enumerate(MODELS))
            best_m_k = MODELS[int(np.argmax(v_k))]
            row[f"fold_{k_cv}_m1_f1"] = round(float(f1_score(y_test, np.argmax(test_probs[best_m_k], axis=1), average="macro", zero_division=0)), 6)
            row[f"fold_{k_cv}_m3_f1"] = round(float(f1_score(y_test, np.argmax(p_m3_k, axis=1), average="macro", zero_division=0)), 6)
            row[f"fold_{k_cv}_m5_f1"] = round(float(f1_score(y_test, np.argmax(p_m5_k, axis=1), average="macro", zero_division=0)), 6)

    return row


def _worker_main_task(task: tuple[str, str, float, int]) -> dict[str, Any]:
    d_name, p_type, sev, seed = task
    ds = _W_RAW_DS[d_name]
    df_raw, target_col = ds["df"], ds["target_col"]
    split = load_split(d_name, seed)
    train_idx = split["train_indices"]
    val_idx = split["val_indices"]
    test_idx = split["test_indices"]

    pert_train_df, _ = apply_perturbation(
        df=df_raw, train_indices=train_idx, target_col=target_col,
        perturbation_type=p_type, severity=sev, split_seed=seed, dataset_name=d_name,
    )
    pert_val_df, _ = apply_perturbation(
        df=df_raw, train_indices=val_idx, target_col=target_col,
        perturbation_type=p_type, severity=sev, split_seed=seed + 99991, dataset_name=d_name,
    )

    num_cols, cat_cols = detect_features(df_raw, target_col)
    return _fit_and_eval_all_strategies(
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
        prior_vec=_W_PRIORS[d_name],
        alpha_star=_W_ALPHAS[d_name],
        run_fold_ablation=(sev in (0.10, 0.20)),
        run_sensitivities=True,
    )


def _apply_stress_perturbation(
    df_raw: pd.DataFrame,
    indices: np.ndarray | list[int],
    target_col: str,
    stress_type: str,
    sev: float,
    seed: int,
    dataset_name: str,
) -> pd.DataFrame:
    is_cat = dataset_name in CATEGORICAL_ONLY_DATASETS
    if stress_type == "extrap_mcar":
        out, _ = apply_perturbation(df_raw, indices, target_col, "missing_mcar", sev, seed, dataset_name)
        return out
    elif stress_type == "extrap_feature_noise":
        out, _ = apply_perturbation(df_raw, indices, target_col, "feature_noise", sev, seed, dataset_name)
        return out
    elif stress_type == "extrap_outlier":
        out, _ = apply_perturbation(df_raw, indices, target_col, "outlier", sev, seed, dataset_name)
        return out
    elif stress_type == "compound":
        # Sequential deterministic composition on the same split
        s1 = derive_perturbation_seed(seed, dataset_name, "compound_1", sev)
        s2 = derive_perturbation_seed(seed, dataset_name, "compound_2", sev)
        s3 = derive_perturbation_seed(seed, dataset_name, "compound_3", sev)
        s4 = derive_perturbation_seed(seed, dataset_name, "compound_4", sev)
        df_cur = df_raw.copy()
        if not is_cat:
            df_cur, _ = perturb_feature_noise(df_cur, indices, target_col, sev, s1, noise_sigma=1.0)
            df_cur, _ = perturb_outliers(df_cur, indices, target_col, sev, s2, outlier_k=5.0)
        df_cur, _ = perturb_missing_mcar(df_cur, indices, target_col, sev, s3)
        # Asymmetric or symmetric label flip component
        from app.perturb.engine import perturb_label_noise
        df_cur, _ = perturb_label_noise(df_cur, indices, target_col, sev, s4)
        return df_cur
    elif stress_type == "asymmetric_label":
        # Class-conditional cyclic shift y -> (y + 1) mod C on fraction sev
        df_out = df_raw.copy()
        n_sub = len(indices)
        n_change = int(round(sev * n_sub))
        rng = np.random.default_rng(derive_perturbation_seed(seed, dataset_name, "asym_label", sev))
        chosen = rng.choice(n_sub, size=n_change, replace=False)
        classes = sorted(df_raw.iloc[indices][target_col].unique().tolist(), key=str)
        if len(classes) >= 2:
            next_map = {classes[i]: classes[(i + 1) % len(classes)] for i in range(len(classes))}
            for idx_pos in chosen:
                r = indices[idx_pos]
                df_out.loc[r, target_col] = next_map[df_out.loc[r, target_col]]
        return df_out
    elif stress_type == "mnar_missing":
        # Missing Not At Random: upper-half values have 3x higher missingness prob than lower-half
        df_out = df_raw.copy()
        num_cols, cat_cols = detect_features(df_raw, target_col)
        feat_cols = num_cols + cat_cols
        rng = np.random.default_rng(derive_perturbation_seed(seed, dataset_name, "mnar_missing", sev))
        p_low = sev / 2.0
        p_high = min(0.95, 1.5 * sev)
        for col in feat_cols:
            vals = df_out.iloc[indices][col]
            if col in num_cols:
                med = float(vals.median())
                is_high = (vals.values > med)
                probs = np.where(is_high, p_high, p_low)
                if pd.api.types.is_integer_dtype(df_out[col]):
                    df_out[col] = df_out[col].astype(float)
            else:
                # For categorical: mode gets p_high, non-mode gets p_low
                mode_v = vals.mode().iloc[0] if len(vals.mode()) > 0 else vals.iloc[0]
                is_mode = (vals.values == mode_v)
                probs = np.where(is_mode, p_high, p_low)
                if pd.api.types.is_bool_dtype(df_out[col]):
                    df_out[col] = df_out[col].astype(object)
            mask = rng.random(len(indices)) < probs
            drop_rows = [indices[i] for i in range(len(indices)) if mask[i]]
            if drop_rows:
                df_out.loc[drop_rows, col] = np.nan
        return df_out
    else:
        raise ValueError(f"Unknown stress_type {stress_type}")


def _worker_stress_task(task: tuple[str, str, float, int]) -> dict[str, Any]:
    d_name, stress_type, sev, seed = task
    ds = _W_RAW_DS[d_name]
    df_raw, target_col = ds["df"], ds["target_col"]
    split = load_split(d_name, seed)
    train_idx = split["train_indices"]
    val_idx = split["val_indices"]
    test_idx = split["test_indices"]

    pert_train_df = _apply_stress_perturbation(df_raw, train_idx, target_col, stress_type, sev, seed, d_name)
    pert_val_df = _apply_stress_perturbation(df_raw, val_idx, target_col, stress_type, sev, seed + 99991, d_name)

    num_cols, cat_cols = detect_features(df_raw, target_col)
    return _fit_and_eval_all_strategies(
        dataset_name=d_name,
        pert_label=stress_type,
        severity_label=sev,
        seed=seed,
        df_pert_train=pert_train_df.iloc[train_idx],
        df_clean_val=df_raw.iloc[val_idx],
        df_corrupt_val=pert_val_df.iloc[val_idx],
        df_test=df_raw.iloc[test_idx],
        target_col=target_col,
        num_cols=num_cols,
        cat_cols=cat_cols,
        prior_vec=_W_PRIORS[d_name],
        alpha_star=_W_ALPHAS[d_name],
        run_fold_ablation=False,
        run_sensitivities=False,
    )


def run_complexity_profile() -> pd.DataFrame:
    """Single-threaded wall-clock training, selection, inference latency, and peak memory."""
    print("[Module E] Running single-threaded complexity & latency benchmark...", flush=True)
    records = []
    for d_name, n_rep in [("sonar", 5), ("churn", 3), ("adult", 1)]:
        ds = load_dataset(next(r for r in DATASET_REGISTRY if r["name"] == d_name))
        df_raw, target_col = ds["df"], ds["target_col"]
        if d_name == "adult":
            sp_path = settings.results_dir / "phase5" / "unseen_splits" / f"{d_name}_seed_42.json"
            split = json.loads(sp_path.read_text(encoding="utf-8"))
        else:
            split = load_split(d_name, 42)
        train_idx, val_idx, test_idx = split["train_indices"], split["val_indices"], split["test_indices"]
        pert_df, _ = apply_perturbation(df_raw, train_idx, target_col, "missing_mcar", 0.10, 42, d_name)
        num_cols, cat_cols = detect_features(df_raw, target_col)
        feat_cols = num_cols + cat_cols
        le = LabelEncoder()
        y_tr_str = pert_df.iloc[train_idx][target_col].astype(str)
        le.fit(y_tr_str)
        n_classes = len(le.classes_)
        y_tr = le.transform(y_tr_str)
        y_va = le.transform(df_raw.iloc[val_idx][target_col].astype(str))
        X_tr = pert_df.iloc[train_idx][feat_cols]
        X_va = df_raw.iloc[val_idx][feat_cols]
        X_te = df_raw.iloc[test_idx][feat_cols]

        preproc_val = _build_knora_preproc(num_cols, cat_cols)
        preproc_val.fit(X_tr)
        X_va_proc = preproc_val.transform(X_va)
        X_te_proc = preproc_val.transform(X_te)

        # Base model fit + predict timing + memory
        t_fit_all = 0.0
        t_pred_all = 0.0
        t_cv_all = 0.0
        val_probs, test_probs = {}, {}

        tracemalloc.start()
        t_total_0 = time.perf_counter()
        pipes = {}
        for m_name in MODELS:
            scale = SCALE_SENSITIVE_MODELS.get(m_name, False)
            hp = {"random_state": 42} if m_name not in ("KNN", "SVM (RBF)") else {}
            if m_name in ("Random Forest", "XGBoost", "KNN"):
                hp["n_jobs"] = 1
            pipe = build_calibrated_svm_pipeline(num_cols, cat_cols, {"C": 1.0, "kernel": "rbf"}) if m_name == "SVM (RBF)" else build_model_pipeline(m_name, num_cols, cat_cols, hp, scale=scale)

            t0 = time.perf_counter()
            pipe.fit(X_tr, y_tr)
            t_fit_all += time.perf_counter() - t0
            pipes[m_name] = pipe

            val_probs[m_name] = _pad_probs(pipe, pipe.predict_proba(X_va), len(X_va), n_classes)
            t0 = time.perf_counter()
            test_probs[m_name] = _pad_probs(pipe, pipe.predict_proba(X_te), len(X_te), n_classes)
            t_pred_all += time.perf_counter() - t0

            # 3-fold CV timing
            t0 = time.perf_counter()
            skf = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
            for ftr, fva in skf.split(X_tr, y_tr):
                f_hp = {"probability": False, "random_state": 42} if m_name == "SVM (RBF)" else dict(hp)
                fp = build_model_pipeline(m_name, num_cols, cat_cols, f_hp, scale=scale)
                fp.fit(X_tr.iloc[ftr], y_tr[ftr])
                _ = fp.predict(X_tr.iloc[fva])
            t_cv_all += time.perf_counter() - t0

        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        # Always-RF and Always-XGB timings
        t0 = time.perf_counter()
        rf_p = build_model_pipeline("Random Forest", num_cols, cat_cols, {"n_jobs": 1, "random_state": 42}, scale=False)
        rf_p.fit(X_tr, y_tr)
        t_fit_rf = time.perf_counter() - t0
        t0 = time.perf_counter()
        _ = rf_p.predict_proba(X_te)
        t_pred_rf = time.perf_counter() - t0

        t0 = time.perf_counter()
        xgb_p = build_model_pipeline("XGBoost", num_cols, cat_cols, {"n_jobs": 1, "random_state": 42}, scale=False)
        xgb_p.fit(X_tr, y_tr)
        t_fit_xgb = time.perf_counter() - t0
        t0 = time.perf_counter()
        _ = xgb_p.predict_proba(X_te)
        t_pred_xgb = time.perf_counter() - t0

        # Selection / query overhead
        t0 = time.perf_counter()
        for _ in range(n_rep):
            _ = caruana_greedy_ensemble(y_va, val_probs, test_probs, MODELS, iterations=20)
        t_caruana_sel = (time.perf_counter() - t0) / n_rep

        t0 = time.perf_counter()
        for _ in range(n_rep):
            _ = knora_e_predict_proba(X_va_proc, y_va, val_probs, X_te_proc, test_probs, MODELS, k=7)
        t_knora_e = (time.perf_counter() - t0) / n_rep

        t0 = time.perf_counter()
        for _ in range(n_rep):
            _ = knora_u_predict_proba(X_va_proc, y_va, val_probs, X_te_proc, test_probs, MODELS, k=7)
        t_knora_u = (time.perf_counter() - t0) / n_rep

        n_test = len(X_te)
        records.append({
            "dataset": d_name,
            "n_samples": len(df_raw),
            "n_features": len(feat_cols),
            "n_test": n_test,
            "fit_all6_s": round(t_fit_all, 4),
            "cv3_all6_s": round(t_cv_all, 4),
            "m3_m5_total_train_s": round(t_fit_all + t_cv_all, 4),
            "m3_m5_inf_ms_per_1k": round((t_pred_all / n_test) * 1000.0 * 1000.0, 2),
            "always_rf_train_s": round(t_fit_rf, 4),
            "always_rf_inf_ms_per_1k": round((t_pred_rf / n_test) * 1000.0 * 1000.0, 2),
            "always_xgb_train_s": round(t_fit_xgb, 4),
            "always_xgb_inf_ms_per_1k": round((t_pred_xgb / n_test) * 1000.0 * 1000.0, 2),
            "caruana_sel_s": round(t_caruana_sel, 4),
            "caruana_inf_ms_per_1k": round((t_pred_all / n_test) * 1000.0 * 1000.0, 2),
            "knora_e_query_s": round(t_knora_e, 4),
            "knora_e_inf_ms_per_1k": round(((t_pred_all + t_knora_e) / n_test) * 1000.0 * 1000.0, 2),
            "knora_u_query_s": round(t_knora_u, 4),
            "knora_u_inf_ms_per_1k": round(((t_pred_all + t_knora_u) / n_test) * 1000.0 * 1000.0, 2),
            "peak_mem_mb": round(peak_bytes / (1024 * 1024), 2),
        })
        print(f"  Profiled {d_name}: M3/M5 train={t_fit_all + t_cv_all:.2f}s, KNORA-E query={t_knora_e:.3f}s, peak_mem={peak_bytes/(1024*1024):.1f}MB", flush=True)

    df_prof = pd.DataFrame(records)
    df_prof.to_csv(OUT_DIR / "complexity_profile.csv", index=False)
    return df_prof


def main() -> None:
    t0 = time.perf_counter()
    if not (OUT_DIR / "complexity_profile.csv").exists():
        run_complexity_profile()

    priors_raw = compute_outer_lodo_priors(KB_DATASETS)
    priors_dict = {d: [float(x) for x in priors_raw[d]["agnostic"]["P_global"]] for d in KB_DATASETS}

    with open(settings.config_dir / "phase7_plan.yaml", "r", encoding="utf-8") as f:
        plan = yaml.safe_load(f)
    alphas_dict = {d: float(plan["hyperparameters_and_priors"]["knowledge_base_datasets"]["alpha_stars"].get(d, 0.25)) for d in KB_DATASETS}

    main_parquet = OUT_DIR / "kb_main_revision.parquet"
    stress_parquet = OUT_DIR / "kb_stress_revision.parquet"

    main_rows = []
    done_main = set()
    if main_parquet.exists():
        df_ex_m = pd.read_parquet(main_parquet)
        main_rows = df_ex_m.to_dict(orient="records")
        done_main = {(r["dataset"], r["perturbation"], round(float(r["severity"]), 4), int(r["seed"])) for r in main_rows}

    stress_rows = []
    done_stress = set()
    if stress_parquet.exists():
        df_ex_s = pd.read_parquet(stress_parquet)
        stress_rows = df_ex_s.to_dict(orient="records")
        done_stress = {(r["dataset"], r["perturbation"], round(float(r["severity"]), 4), int(r["seed"])) for r in stress_rows}

    # Build Main 520 Tasks
    main_tasks = []
    for d in KB_DATASETS:
        is_cat = d in CATEGORICAL_ONLY_DATASETS
        perts = ["missing_mcar", "label_noise"] if is_cat else ["missing_mcar", "feature_noise", "outlier", "label_noise"]
        for p in perts:
            for sev in MAIN_SEVS[p]:
                for seed in DEFAULT_SEEDS:
                    key = (d, p, round(float(sev), 4), int(seed))
                    if key not in done_main:
                        main_tasks.append((d, p, sev, seed))

    # Build Stress Tasks
    stress_tasks = []
    for d in KB_DATASETS:
        is_cat = d in CATEGORICAL_ONLY_DATASETS
        for seed in DEFAULT_SEEDS:
            cand = [
                (d, "extrap_mcar", 0.40, seed),
                (d, "compound", 0.10, seed),
                (d, "compound", 0.15, seed),
                (d, "asymmetric_label", 0.10, seed),
                (d, "asymmetric_label", 0.20, seed),
                (d, "mnar_missing", 0.10, seed),
                (d, "mnar_missing", 0.20, seed),
                (d, "mnar_missing", 0.30, seed),
            ]
            if not is_cat:
                cand.extend([
                    (d, "extrap_feature_noise", 0.40, seed),
                    (d, "extrap_outlier", 0.40, seed),
                ])
            for t in cand:
                key = (t[0], t[1], round(float(t[2]), 4), int(t[3]))
                if key not in done_stress:
                    stress_tasks.append(t)

    # Sort main tasks so fast datasets (sonar, banknote, car-evaluation) finish immediately before optdigits
    fast_order = {"sonar": 0, "banknote": 1, "car-evaluation": 2, "glass": 3, "wine-quality": 4, "churn": 5, "mushroom": 6, "optdigits": 7}
    main_tasks.sort(key=lambda t: (fast_order.get(t[0], 9), t[2], t[1], t[3]))
    stress_tasks.sort(key=lambda t: (fast_order.get(t[0], 9), t[1], t[2], t[3]))

    print(f"Launching Part 1: {len(main_tasks)} main KB tasks + {len(stress_tasks)} stress tasks remaining across 8 workers (single-thread BLAS)...", flush=True)

    if main_tasks or stress_tasks:
        with ProcessPoolExecutor(max_workers=8, initializer=_init_worker, initargs=(priors_dict, alphas_dict)) as ex:
            if main_tasks:
                futs_main = [ex.submit(_worker_main_task, t) for t in main_tasks]
                done = 0
                for f in as_completed(futs_main):
                    main_rows.append(f.result())
                    done += 1
                    if done % 5 == 0 or done == len(futs_main):
                        df_tmp = pd.DataFrame(main_rows).drop_duplicates(subset=["dataset", "perturbation", "severity", "seed"])
                        df_tmp.to_parquet(main_parquet, index=False)
                        print(f"  [Main KB] {done}/{len(futs_main)} completed (total={len(df_tmp)}, {time.perf_counter()-t0:.1f}s)", flush=True)

            if stress_tasks:
                futs_stress = [ex.submit(_worker_stress_task, t) for t in stress_tasks]
                done_s = 0
                for f in as_completed(futs_stress):
                    stress_rows.append(f.result())
                    done_s += 1
                    if done_s % 5 == 0 or done_s == len(futs_stress):
                        df_tmp_s = pd.DataFrame(stress_rows).drop_duplicates(subset=["dataset", "perturbation", "severity", "seed"])
                        df_tmp_s.to_parquet(stress_parquet, index=False)
                        print(f"  [Stress] {done_s}/{len(futs_stress)} completed (total={len(df_tmp_s)}, {time.perf_counter()-t0:.1f}s)", flush=True)

    print(f"Part 1 completed cleanly in {time.perf_counter()-t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
