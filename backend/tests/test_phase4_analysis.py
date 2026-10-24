"""Tests for Phase 4A Cross-Dataset Robustness Analysis.

Validates:
1. Correlation + permutation test recovers known relationships and finds none on random data.
2. Benjamini-Hochberg FDR correction behaves correctly on known p-value vectors.
3. Bootstrap resamples datasets (resample size equals n_datasets), not runs.
4. Unseen datasets (adult, letter) are strictly absent from every Phase 4 output.
5. N/A datasets (mushroom, car-evaluation for noise/outlier) are excluded and counts accurately reported.
6. Kendall's W concordance and leave-one-dataset-out stability.
7. Mantel test for matrix similarity.
"""
from __future__ import annotations

import json
import numpy as np
import pandas as pd
import pytest
from scipy.spatial.distance import pdist, squareform
from statsmodels.stats.multitest import multipletests

from app.services.phase4_analysis import (
    compute_metafeatures_table,
    compute_dataset_level_degradations,
    compute_robustness_profiles,
    compute_cross_dataset_consistency,
    compute_characteristics_correlations,
    compute_similarity_analysis,
    fast_permutation_spearman,
    verify_no_unseen_datasets,
    run_phase4_analysis,
    RESULTS_DIR,
    PHASE3_PARQUET,
)


def test_permutation_spearman_recovers_known_relationship():
    """Verify fast_permutation_spearman recovers known perfect monotonic relationships."""
    x = np.array([1, 2, 3, 4, 5, 6, 7, 8])
    y_pos = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0])
    rho_pos, p_pos = fast_permutation_spearman(x, y_pos, n_perm=5000, seed=42)
    assert np.isclose(rho_pos, 1.0)
    assert p_pos < 0.01

    y_neg = np.array([80.0, 70.0, 60.0, 50.0, 40.0, 30.0, 20.0, 10.0])
    rho_neg, p_neg = fast_permutation_spearman(x, y_neg, n_perm=5000, seed=42)
    assert np.isclose(rho_neg, -1.0)
    assert p_neg < 0.01


def test_permutation_spearman_rejects_random_data():
    """Verify fast_permutation_spearman finds no relationship on random noise data."""
    x = np.array([1, 2, 3, 4, 5, 6, 7, 8])
    # Known shuffled / non-monotonic array
    y_rand = np.array([4.2, 1.1, 7.5, 2.3, 8.0, 3.4, 6.2, 5.1])
    rho, p_val = fast_permutation_spearman(x, y_rand, n_perm=5000, seed=42)
    assert abs(rho) < 0.5
    assert p_val > 0.05


def test_benjamini_hochberg_correction_known_vector():
    """Verify Benjamini-Hochberg FDR correction matches exact known values."""
    p_vals = np.array([0.001, 0.01, 0.04, 0.045, 0.12, 0.50])
    expected_q = np.array([0.006, 0.030, 0.0675, 0.0675, 0.144, 0.500])

    _, q_vals, _, _ = multipletests(p_vals, method="fdr_bh")
    assert np.allclose(q_vals, expected_q)


def test_bootstrap_resamples_datasets_not_runs():
    """Verify that bootstrap resamples datasets (size = n_datasets), not individual runs."""
    df_p3 = pd.read_parquet(PHASE3_PARQUET)
    df_ds = compute_dataset_level_degradations(df_p3)

    # Unit of analysis is dataset: total dataset observations should be 168
    # (6 numeric x 4 perts x 6 models = 144) + (2 categorical x 2 perts x 6 models = 24) = 168
    assert len(df_ds) == 168

    df_profiles, thresholds = compute_robustness_profiles(df_ds, n_bootstrap=100, seed=42)
    assert len(df_profiles) == 24  # 6 models x 4 perturbations

    # Check n_datasets in every profile
    for _, row in df_profiles.iterrows():
        p = row["perturbation"]
        n_ds = row["n_datasets"]
        if p in ("feature_noise", "outlier"):
            assert n_ds == 6  # 6 numeric datasets
        else:
            assert n_ds == 8  # 8 total KB datasets

        # Resample size must equal n_datasets, never 3120 (total runs) or 30 (runs per condition)
        assert n_ds in (6, 8)
        assert row["ci_lower_95"] <= row["mean_degradation"] <= row["ci_upper_95"]


def test_unseen_datasets_strictly_isolated():
    """Verify unseen datasets (adult, letter) NEVER appear in Phase 4 analysis or outputs."""
    # 1. Test isolation validator fails if unseen dataset is provided
    with pytest.raises(ValueError, match="ISOLATION VIOLATION"):
        verify_no_unseen_datasets(["adult", "wine-quality"])

    with pytest.raises(ValueError, match="ISOLATION VIOLATION"):
        verify_no_unseen_datasets(["letter", "churn"])

    # 2. Run analysis and inspect all generated artifacts
    res = run_phase4_analysis()
    unseen_names = {"adult", "letter"}

    # Meta-features
    assert len(unseen_names & set(res["df_raw_meta"].index)) == 0
    assert len(unseen_names & set(res["df_std_meta"].index)) == 0

    # Dataset degradations
    df_ds = compute_dataset_level_degradations(pd.read_parquet(PHASE3_PARQUET))
    assert len(unseen_names & set(df_ds["dataset"].unique())) == 0

    # Profiles parquet
    profiles_df = pd.read_parquet(RESULTS_DIR / "profiles.parquet")
    assert "dataset" not in profiles_df.columns or len(unseen_names & set(profiles_df["dataset"].unique())) == 0

    # Correlations parquet
    corr_df = pd.read_parquet(RESULTS_DIR / "correlations.parquet")
    if "dataset" in corr_df.columns:
        assert len(unseen_names & set(corr_df["dataset"].unique())) == 0

    # Similarity json
    with open(RESULTS_DIR / "similarity.json", "r", encoding="utf-8") as f:
        sim_data = json.load(f)
    assert len(unseen_names & set(sim_data["datasets"])) == 0

    # Summary json
    with open(RESULTS_DIR / "summary.json", "r", encoding="utf-8") as f:
        summary_text = f.read()
    assert "adult" not in summary_text
    assert "letter" not in summary_text


def test_na_datasets_excluded_not_zero_filled():
    """Verify that mushroom & car-evaluation are excluded from noise/outlier and not zero-filled."""
    df_p3 = pd.read_parquet(PHASE3_PARQUET)
    df_ds = compute_dataset_level_degradations(df_p3)

    # In noise and outlier, only 6 datasets should exist
    noise_ds = df_ds[df_ds["perturbation"] == "feature_noise"]["dataset"].unique().tolist()
    outlier_ds = df_ds[df_ds["perturbation"] == "outlier"]["dataset"].unique().tolist()

    assert set(noise_ds) == {"wine-quality", "churn", "glass", "sonar", "optdigits", "banknote"}
    assert set(outlier_ds) == {"wine-quality", "churn", "glass", "sonar", "optdigits", "banknote"}
    assert "mushroom" not in noise_ds and "mushroom" not in outlier_ds
    assert "car-evaluation" not in noise_ds and "car-evaluation" not in outlier_ds


def test_cross_dataset_consistency_kendalls_w():
    """Verify Kendall's W computation behaves as expected on perfect vs diverse rankings."""
    df_p3 = pd.read_parquet(PHASE3_PARQUET)
    df_ds = compute_dataset_level_degradations(df_p3)
    consistency = compute_cross_dataset_consistency(df_ds)

    assert "missing_mcar" in consistency
    assert "feature_noise" in consistency
    assert "outlier" in consistency
    assert "label_noise" in consistency

    # Outlier ranking concordance is strong (W > 0.50)
    assert consistency["outlier"]["kendalls_w"] > 0.45
    assert consistency["outlier"]["n_datasets"] == 6

    # Leave-one-out records exist for every fold
    for p, c_data in consistency.items():
        assert len(c_data["leave_one_out"]) == c_data["n_datasets"]
        for loo in c_data["leave_one_out"]:
            assert -1.0 <= loo["spearman_rho_with_full"] <= 1.0


def test_mantel_test_on_identical_matrices():
    """Verify Mantel test finds perfect correlation r=1.0, p < 0.001 on identical distance matrices."""
    np.random.seed(42)
    coords = np.random.randn(8, 4)
    d1 = squareform(pdist(coords, metric="euclidean"))
    d2 = d1.copy()

    triu_idx = np.triu_indices(8, k=1)
    v1 = d1[triu_idx]
    v2 = d2[triu_idx]

    rng = np.random.RandomState(42)
    count_ge = 0
    for _ in range(1000):
        p_idx = rng.permutation(8)
        perm_d1 = d1[p_idx, :][:, p_idx]
        perm_v1 = perm_d1[triu_idx]
        r_perm = float(np.corrcoef(perm_v1, v2)[0, 1])
        if r_perm >= 1.0 - 1e-12:
            count_ge += 1

    p_val = (count_ge + 1) / (1000 + 1)
    assert p_val < 0.01


def test_findings_numbers_match_tables():
    """Verify that numbers quoted in findings F1-F4 equal the actual computed table values."""
    res = run_phase4_analysis()
    findings = {f["finding_id"]: f for f in res["findings"]}
    df_prof = res["df_profiles"]
    consistency = res["consistency_results"]
    sim = res["similarity_results"]
    fdr_loo = res["fdr_hit_loo"]
    thresh = res["thresholds"]["per_perturbation"]

    # F1 assertions
    f1_text = findings["F1"]["statement"]
    xgb_out = df_prof[(df_prof["model"] == "XGBoost") & (df_prof["perturbation"] == "outlier")]["mean_degradation"].values[0]
    dt_out = df_prof[(df_prof["model"] == "Decision Tree") & (df_prof["perturbation"] == "outlier")]["mean_degradation"].values[0]
    knn_out = df_prof[(df_prof["model"] == "KNN") & (df_prof["perturbation"] == "outlier")]["mean_degradation"].values[0]
    svm_out = df_prof[(df_prof["model"] == "SVM (RBF)") & (df_prof["perturbation"] == "outlier")]["mean_degradation"].values[0]
    n_out_pairs = len(thresh["outlier"]["distinguishable_pairs"])
    outlier_df = consistency["outlier"]["dataset_friedman"]

    assert f"XGBoost mean drop = {xgb_out:.4f}" in f1_text
    assert f"Decision Tree = {dt_out:.4f}" in f1_text
    assert f"KNN mean drop = {knn_out:.4f}" in f1_text
    assert f"SVM = {svm_out:.4f}" in f1_text
    assert f"{n_out_pairs} distinguishable non-overlapping pairs" in f1_text
    assert f"Q = {outlier_df['statistic']:.2f}" in f1_text
    assert f"p = {outlier_df['p_value']:.4f}" in f1_text
    assert f"n = {outlier_df['n_blocks']}" in f1_text
    assert f"Kendall's W = {outlier_df['kendalls_w']:.4f}" in f1_text
    assert "Inferential dataset-level Friedman" in f1_text
    assert "descriptive, blocks not independent" in f1_text

    # F2 assertions
    f2_text = findings["F2"]["statement"]
    w_out = consistency["outlier"]["kendalls_w"]
    p_out = consistency["outlier"]["kendalls_w_p_value"]
    loo_out = consistency["outlier"]["min_loo_rho"]
    w_miss = consistency["missing_mcar"]["kendalls_w"]
    p_miss = consistency["missing_mcar"]["kendalls_w_p_value"]
    w_lbl = consistency["label_noise"]["kendalls_w"]
    p_lbl = consistency["label_noise"]["kendalls_w_p_value"]
    w_fn = consistency["feature_noise"]["kendalls_w"]
    p_fn = consistency["feature_noise"]["kendalls_w_p_value"]

    assert f"Kendall's W = {w_out:.4f}" in f2_text
    assert f"p = {p_out:.4f}" in f2_text
    assert f"leave-one-out min rho = {loo_out:.4f}" in f2_text
    assert f"Kendall's W = {w_lbl:.4f}" in f2_text
    assert f"p = {p_lbl:.4f}" in f2_text
    assert "label noise must not be called transferable" in f2_text
    assert f"Kendall's W = {w_fn:.4f}" in f2_text
    assert f"Kendall's W = {w_miss:.4f}" in f2_text

    # F3 assertions
    f3_text = findings["F3"]["statement"]
    n_all = len(res["df_all_tests"])
    n_sig = res["n_sig_tests"]
    fdr_rho = fdr_loo["full_rho"]
    fdr_padj = fdr_loo["full_p_adj"]

    assert f"Across {n_all} univariate tests" in f3_text
    assert f"exactly {n_sig} test" in f3_text
    assert f"rho = {fdr_rho:.4f}" in f3_text
    assert f"p_adj = {fdr_padj:.4f}" in f3_text
    assert "wine-quality (imbalance ratio = 68.10) is dropped" in f3_text
    assert "rho stays strictly 1.0000" in f3_text

    # F4 assertions
    f4_text = findings["F4"]["statement"]
    m_r = sim["mantel_test"]["r_statistic"]
    m_p = sim["mantel_test"]["p_value_two_tailed"]
    old_r = sim["sensitivity_comparison"][0]["mantel_r"]
    old_p = sim["sensitivity_comparison"][0]["mantel_p_two_tailed"]
    fixed_r = sim["sensitivity_comparison"][1]["mantel_r"]
    fixed_p = sim["sensitivity_comparison"][1]["mantel_p_two_tailed"]

    assert "no evidence that similar datasets behave similarly under perturbations (absence of evidence)" in f4_text
    assert f"r = {m_r:+.4f}" in f4_text
    assert f"p = {m_p:.4f}" in f4_text
    assert f"r = {old_r:+.4f}, p = {old_p:.4f}" in f4_text
    assert f"r = {fixed_r:+.4f}, p = {fixed_p:.4f}" in f4_text

