"""Experiment configuration schema (Pydantic) with validator."""
from __future__ import annotations

from typing import Annotated, Any, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


# ── Algorithm definitions ───────────────────────────────────────────────────
class AlgorithmConfig(BaseModel):
    name: str
    library_class: str
    default_hyperparameters: dict[str, Any]
    needs_scaling: bool
    rationale: str


ALGORITHMS = [
    AlgorithmConfig(
        name="Logistic Regression",
        library_class="sklearn.linear_model.LogisticRegression",
        default_hyperparameters={"C": 1.0, "max_iter": 500, "solver": "lbfgs", "random_state": 42},
        needs_scaling=True,
        rationale="Linear baseline; sensitive to feature scale and noise; interpretable coefficients.",
    ),
    AlgorithmConfig(
        name="KNN",
        library_class="sklearn.neighbors.KNeighborsClassifier",
        default_hyperparameters={"n_neighbors": 5, "weights": "uniform", "metric": "euclidean"},
        needs_scaling=True,
        rationale="Instance-based; highly sensitive to feature noise and scale; no training phase.",
    ),
    AlgorithmConfig(
        name="Decision Tree",
        library_class="sklearn.tree.DecisionTreeClassifier",
        default_hyperparameters={"max_depth": 10, "min_samples_split": 5, "random_state": 42},
        needs_scaling=False,
        rationale="Interpretable tree; moderately robust to outliers; benchmark for XGBoost comparison.",
    ),
    AlgorithmConfig(
        name="Random Forest",
        library_class="sklearn.ensemble.RandomForestClassifier",
        default_hyperparameters={"n_estimators": 100, "max_depth": None,
                                 "min_samples_split": 2, "random_state": 42, "n_jobs": -1},
        needs_scaling=False,
        rationale="Strong ensemble baseline; expected high robustness via averaging over trees.",
    ),
    AlgorithmConfig(
        name="SVM (RBF)",
        library_class="sklearn.svm.SVC",
        default_hyperparameters={"C": 1.0, "kernel": "rbf", "gamma": "scale",
                                 "probability": True, "random_state": 42},
        needs_scaling=True,
        rationale="Non-linear, margin-based; sensitive to outliers; represents kernel methods.",
    ),
    AlgorithmConfig(
        name="XGBoost",
        library_class="xgboost.XGBClassifier",
        default_hyperparameters={"n_estimators": 100, "max_depth": 6, "learning_rate": 0.1,
                                 "subsample": 0.8, "colsample_bytree": 0.8,
                                 "use_label_encoder": False, "eval_metric": "mlogloss",
                                 "random_state": 42, "n_jobs": -1},
        needs_scaling=False,
        rationale="State-of-the-art gradient boosting; expected robust via regularization.",
    ),
]


# ── Perturbation definitions ─────────────────────────────────────────────────
class PerturbationConfig(BaseModel):
    name: str
    perturbation_type: str  # "missing_mcar" | "feature_noise" | "outlier" | "label_noise"
    definition: str
    formula_pseudocode: str
    columns_affected: str
    applied_to: str = "train_only"  # "train_only" | "train_and_val"
    pollution_mode: str = "train"
    noise_sigma: Optional[float] = None
    outlier_k: Optional[float] = None
    seed_handling: str
    what_is_logged: list[str]


PERTURBATIONS = [
    PerturbationConfig(
        name="Missing Values (MCAR)",
        perturbation_type="missing_mcar",
        definition="MCAR: severity s = fraction of feature cells set to NaN. Applied to TRAIN only; validation and test remain clean.",
        formula_pseudocode="mask = random_sample(s fraction of train feature cells); X_train[mask] = NaN",
        columns_affected="All feature columns (numeric and categorical), independent per cell",
        applied_to="train_only",
        pollution_mode="train",
        seed_handling="Deterministic RNG seed derived from (split_seed, dataset, perturbation, severity)",
        what_is_logged=["severity_level", "n_cells_missing_injected", "actual_missing_pct",
                        "seed", "dataset", "split", "indices_hash", "before_after_stats"],
    ),
    PerturbationConfig(
        name="Feature Noise (Gaussian)",
        perturbation_type="feature_noise",
        definition="Noise: s = fraction of NUMERIC cells given additive Gaussian noise N(0,(noise_sigma*std_j)^2), noise_sigma = 1.0. Applied to TRAIN only.",
        formula_pseudocode="idx = random_sample(s fraction of numeric train cells); X_train[idx, j] += N(0, (noise_sigma * std_j)^2)",
        columns_affected="Numeric feature columns only",
        applied_to="train_only",
        pollution_mode="train",
        noise_sigma=1.0,
        seed_handling="Deterministic RNG seed derived from (split_seed, dataset, perturbation, severity)",
        what_is_logged=["severity_level", "n_cells_affected", "noise_sigma",
                        "seed", "dataset", "split", "indices_hash", "before_after_stats"],
    ),
    PerturbationConfig(
        name="Outliers (Extreme Injection)",
        perturbation_type="outlier",
        definition="Outliers: s = fraction of NUMERIC cells replaced by mean_j +/- outlier_k * std_j with random sign, outlier_k = 5.0. Applied to TRAIN only.",
        formula_pseudocode="idx = random_sample(s fraction of numeric train cells); X_train[idx, j] = mean_j +/- (outlier_k * std_j)",
        columns_affected="Numeric feature columns only",
        applied_to="train_only",
        pollution_mode="train",
        outlier_k=5.0,
        seed_handling="Deterministic RNG seed derived from (split_seed, dataset, perturbation, severity)",
        what_is_logged=["severity_level", "n_outliers_injected", "outlier_k",
                        "seed", "dataset", "split", "indices_hash", "before_after_stats"],
    ),
    PerturbationConfig(
        name="Label Noise (Class Flip)",
        perturbation_type="label_noise",
        definition="Label noise: s = fraction of TRAIN labels flipped to a different random class. Validation and test stay clean.",
        formula_pseudocode="idx = random_sample(s fraction of train); y_train[idx] = random_choice(classes - {y_true})",
        columns_affected="Target column (training split only)",
        applied_to="train_only",
        pollution_mode="train",
        seed_handling="Deterministic RNG seed derived from (split_seed, dataset, perturbation, severity)",
        what_is_logged=["severity_level", "n_labels_flipped", "flip_distribution",
                        "seed", "dataset", "indices_hash", "before_after_stats"],
    ),
]


# ── Severity grid ────────────────────────────────────────────────────────────
class SeverityGrid(BaseModel):
    # Main grid severities (used for knowledge base)
    main_severities: list[float] = [0.0, 0.05, 0.10, 0.20, 0.30]
    label_noise_severities: list[float] = [0.0, 0.05, 0.10, 0.20]
    active_main_severities: list[float] = [0.05, 0.10, 0.20, 0.30]
    active_label_noise_severities: list[float] = [0.05, 0.10, 0.20]
    # Held-out severities (Phase 7 ONLY, NOT in knowledge base)
    heldout_severities: list[float] = [0.15, 0.25]
    heldout_note: str = "RESERVED for Phase 7 generalization test. DO NOT USE when building knowledge base."


# ── Metrics ──────────────────────────────────────────────────────────────────
class MetricDefinition(BaseModel):
    name: str
    formula: str
    formula_latex: str
    description: str
    is_primary: bool = False


METRICS = [
    MetricDefinition(
        name="Accuracy",
        formula="accuracy = correct / total",
        formula_latex=r"\text{Acc} = \frac{\text{TP}+\text{TN}}{N}",
        description="Fraction of correctly classified instances.",
        is_primary=False,
    ),
    MetricDefinition(
        name="Precision (macro)",
        formula="precision_macro = mean(TP_k / (TP_k + FP_k)) over classes k",
        formula_latex=r"\text{Prec}_{\text{macro}} = \frac{1}{K}\sum_k \frac{TP_k}{TP_k+FP_k}",
        description="Average precision across all classes (equal weight).",
        is_primary=False,
    ),
    MetricDefinition(
        name="Recall (macro)",
        formula="recall_macro = mean(TP_k / (TP_k + FN_k)) over classes k",
        formula_latex=r"\text{Rec}_{\text{macro}} = \frac{1}{K}\sum_k \frac{TP_k}{TP_k+FN_k}",
        description="Average recall across all classes (equal weight).",
        is_primary=False,
    ),
    MetricDefinition(
        name="F1 macro (primary)",
        formula="F1_macro = 2 * precision_macro * recall_macro / (precision_macro + recall_macro)",
        formula_latex=r"F1_{\text{macro}} = \frac{2 \cdot \text{Prec}_{\text{macro}} \cdot \text{Rec}_{\text{macro}}}{\text{Prec}_{\text{macro}} + \text{Rec}_{\text{macro}}}",
        description="Harmonic mean of macro precision and recall. PRIMARY metric.",
        is_primary=True,
    ),
    MetricDefinition(
        name="Absolute Drop",
        formula="abs_drop = score_clean - score_perturbed",
        formula_latex=r"\Delta_{\text{abs}} = s_{\text{clean}} - s_{\text{perturbed}}",
        description="Absolute performance degradation due to perturbation.",
        is_primary=False,
    ),
    MetricDefinition(
        name="Relative Drop",
        formula="rel_drop = (score_clean - score_perturbed) / score_clean",
        formula_latex=r"\Delta_{\text{rel}} = \frac{s_{\text{clean}} - s_{\text{perturbed}}}{s_{\text{clean}}}",
        description="Relative performance degradation (scale-free).",
        is_primary=False,
    ),
    MetricDefinition(
        name="Stability (Std of Drop)",
        formula="stability = std(drop[severity=0.05, 0.10, 0.20, 0.30])",
        formula_latex=r"\sigma_{\Delta} = \text{std}(\Delta_{\text{sev}})",
        description="Standard deviation of drop across severity levels; low = stable.",
        is_primary=False,
    ),
    MetricDefinition(
        name="AUC Degradation",
        formula="auc_deg = trapz(drop_curve) / (max_severity * max_drop)",
        formula_latex=r"\text{AUC}_{\text{deg}} = \frac{\int_0^{s_{\max}} \Delta(s) \, ds}{s_{\max} \cdot \Delta_{\max}}",
        description="Area under the degradation curve normalized to [0,1]; higher = more degradation.",
        is_primary=False,
    ),
    MetricDefinition(
        name="Seed Variance",
        formula="seed_var = std(score_over_seeds)",
        formula_latex=r"\sigma_{\text{seed}} = \text{std}(s_{\text{seed}_1}, \ldots, s_{\text{seed}_N})",
        description="Standard deviation of performance across repeated seeds; measures run-to-run variance.",
        is_primary=False,
    ),
]


# ── Protocol ──────────────────────────────────────────────────────────────────
class ExperimentProtocol(BaseModel):
    train_ratio: float = 0.6
    val_ratio: float = 0.2
    test_ratio: float = 0.2
    n_seeds: int = 5
    seed_list: list[int] = [42, 123, 456, 789, 1001]
    preprocessing: dict[str, Any] = {
        "imputation_numeric": "median",
        "imputation_categorical": "most_frequent",
        "encoding_categorical": "one_hot",
        "scaling_scale_sensitive_models": "standard",
        "fit_on": "train_only",
        "note": "Preprocessing fitted on TRAIN split only; applied to val/test",
    }
    protocol_summary: str = (
        "Single stratified Train/Validation/Test split 60/20/20 repeated over seeds [42, 123, 456, 789, 1001]."
    )
    cross_validation_policy: str = (
        "If 10-fold cross-validation is used for model tuning or calibration, it is performed strictly within "
        "the 60% Train partition and NEVER touches the Test partition."
    )
    test_set_rule: str = "NEVER used for tuning or model selection. Inspected only in Phase 6/7."

    @field_validator("train_ratio", "val_ratio", "test_ratio")
    @classmethod
    def valid_ratio(cls, v: float) -> float:
        if not 0 < v < 1:
            raise ValueError("Ratios must be between 0 and 1")
        return v

    @model_validator(mode="after")
    def ratios_sum_to_one(self) -> "ExperimentProtocol":
        total = self.train_ratio + self.val_ratio + self.test_ratio
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"train+val+test ratios must sum to 1.0, got {total}")
        return self


# ── Full experiment config validator ─────────────────────────────────────────
class ExperimentConfig(BaseModel):
    version: str = "1.2.0"
    supersedes: str = "1.1.0"
    experiment_content_identical_to_1_0_0: bool = False
    compatibility_note: str = (
        "Phase 3A perturbation specification: pollution_mode=train, "
        "noise_sigma=1.0, outlier_k=5.0, exact cell counts, train-only label flips. "
        "Severity 0.0 results come directly from Phase 2 benchmark."
    )
    locked: bool = False
    knowledge_base_datasets: list[str] = []
    unseen_datasets: list[str] = []
    algorithms: list[AlgorithmConfig] = ALGORITHMS
    perturbations: list[PerturbationConfig] = PERTURBATIONS
    severities: SeverityGrid = SeverityGrid()
    metrics: list[MetricDefinition] = METRICS
    protocol: ExperimentProtocol = ExperimentProtocol()
    run_budget: int = 10_000
    feasibility: dict[str, Any] = {}
    phase6: Optional[dict[str, Any]] = None

    @model_validator(mode="after")
    def validate_config(self) -> "ExperimentConfig":
        errors = []

        # Unseen datasets must NOT be in knowledge base
        overlap = set(self.unseen_datasets) & set(self.knowledge_base_datasets)
        if overlap:
            errors.append(f"Unseen datasets appear in knowledge base: {overlap}")

        # Held-out severities must NOT appear in main grid
        main_set = set(self.severities.main_severities)
        heldout_set = set(self.severities.heldout_severities)
        sev_overlap = main_set & heldout_set
        if sev_overlap:
            errors.append(f"Held-out severities overlap with main grid: {sev_overlap}")

        # Must have >= 2 unseen datasets
        if self.locked and len(self.unseen_datasets) < 2:
            errors.append(f"Must have >= 2 unseen datasets, got {len(self.unseen_datasets)}")

        # Must have 8-12 total datasets
        total_ds = len(self.knowledge_base_datasets) + len(self.unseen_datasets)
        if self.locked and not (8 <= total_ds <= 12):
            errors.append(f"Total datasets must be 8-12, got {total_ds}")

        if errors:
            raise ValueError("; ".join(errors))
        return self

    def compute_feasibility(self) -> dict:
        n_ds = len(self.knowledge_base_datasets)
        n_models = len(self.algorithms)
        n_seeds = self.protocol.n_seeds

        cat_only = {"mushroom", "car-evaluation"}
        n_cat_ds = len([d for d in self.knowledge_base_datasets if d in cat_only])
        n_num_ds = n_ds - n_cat_ds

        n_main_act = len(self.severities.active_main_severities)
        n_label_act = len(self.severities.active_label_noise_severities)
        cond_num = (3 * n_main_act) + (1 * n_label_act)  # 3*4 + 3 = 15
        cond_cat = (1 * n_main_act) + (1 * n_label_act)  # 4 + 3 = 7

        total_active = (n_num_ds * cond_num + n_cat_ds * cond_cat) * n_models * n_seeds
        clean_runs = n_ds * n_models * n_seeds

        return {
            "formula": "n_numeric_datasets × 15 conditions × 30 runs + n_categorical_datasets × 7 conditions × 30 runs = 3,120 runs",
            "n_datasets": n_ds,
            "n_numeric_datasets": n_num_ds,
            "n_categorical_only_datasets": n_cat_ds,
            "n_perturbations": len(self.perturbations),
            "n_severities_main": n_main_act,
            "n_severities_label_noise": n_label_act,
            "conditions_numeric_datasets": cond_num,
            "conditions_categorical_datasets": cond_cat,
            "n_models": n_models,
            "n_seeds": n_seeds,
            "total_runs": total_active,
            "total_with_baseline": total_active + clean_runs,
            "over_budget": total_active > self.run_budget,
            "budget": self.run_budget,
            "clean_baseline_runs": clean_runs,
            "clean_runs_note": "Clean baseline (severity 0.0) results come directly from Phase 2 benchmark.",
        }


def compute_metric_formulas(clean_f1: float, perturbed_f1: float) -> dict:
    """Unit-testable metric formula computation."""
    abs_drop = round(clean_f1 - perturbed_f1, 4)
    rel_drop = round((clean_f1 - perturbed_f1) / clean_f1, 4) if clean_f1 != 0 else 0.0
    return {
        "clean_f1": clean_f1,
        "perturbed_f1": perturbed_f1,
        "absolute_drop": abs_drop,
        "relative_drop": rel_drop,
        "relative_drop_pct": round(rel_drop * 100, 2),
    }
