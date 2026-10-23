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
    applied_to: str  # "train_and_val" | "train_val_test" | "train_only"
    seed_handling: str
    what_is_logged: list[str]


PERTURBATIONS = [
    PerturbationConfig(
        name="Missing Values (MCAR)",
        perturbation_type="missing_mcar",
        definition="Randomly set a fraction p of all feature values to NaN, completely at random (MCAR). The missing mechanism is ignorable.",
        formula_pseudocode="mask = random(shape=X.shape) < severity; X[mask] = NaN",
        columns_affected="All feature columns (numeric and categorical), independent per cell",
        applied_to="train_and_val",
        seed_handling="Unique seed per (dataset, perturbation, severity, repeat_seed) tuple",
        what_is_logged=["severity_level", "n_cells_missing_injected", "actual_missing_pct",
                        "seed", "dataset", "split"],
    ),
    PerturbationConfig(
        name="Feature Noise (Gaussian)",
        perturbation_type="feature_noise",
        definition="Add zero-mean Gaussian noise scaled by each numeric feature's training-set standard deviation. noise ~ N(0, severity * std_j) for feature j.",
        formula_pseudocode="X[:, j] += N(0, severity * std_train[j]) for each numeric j",
        columns_affected="Numeric feature columns only",
        applied_to="train_and_val",
        seed_handling="Unique seed per (dataset, perturbation, severity, repeat_seed) tuple",
        what_is_logged=["severity_level", "n_features_affected", "mean_noise_std",
                        "seed", "dataset", "split"],
    ),
    PerturbationConfig(
        name="Outliers (Extreme Injection)",
        perturbation_type="outlier",
        definition="Replace a fraction p of numeric feature values with extreme values: μ ± k*σ where k is drawn from Uniform(5, 10). Simulates sensor faults or data-entry errors.",
        formula_pseudocode="idx = random_sample(p fraction); X[idx, j] = mean_j ± Uniform(5,10)*std_j",
        columns_affected="Numeric feature columns only",
        applied_to="train_and_val",
        seed_handling="Unique seed per (dataset, perturbation, severity, repeat_seed) tuple",
        what_is_logged=["severity_level", "n_outliers_injected", "k_range",
                        "seed", "dataset", "split"],
    ),
    PerturbationConfig(
        name="Label Noise (Class Flip)",
        perturbation_type="label_noise",
        definition="Flip a fraction p of TRAINING labels uniformly to another class. Validation and test labels remain clean. Simulates annotation errors.",
        formula_pseudocode="idx = random_sample(p fraction of train); y_train[idx] = random_choice(classes - {y_true})",
        columns_affected="Target column (training split only)",
        applied_to="train_only",
        seed_handling="Unique seed per (dataset, perturbation, severity, repeat_seed) tuple",
        what_is_logged=["severity_level", "n_labels_flipped", "flip_distribution",
                        "seed", "dataset"],
    ),
]


# ── Severity grid ────────────────────────────────────────────────────────────
class SeverityGrid(BaseModel):
    # Main grid severities (used for knowledge base)
    main_severities: list[float] = [0.0, 0.05, 0.10, 0.20, 0.30]
    label_noise_severities: list[float] = [0.0, 0.05, 0.10, 0.20]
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
    test_set_rule: str = "NEVER used for tuning or model selection. Inspected only in Phase 6."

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
    version: str = "1.0.0"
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
        n_perturb = len(self.perturbations)
        n_sev = len(self.severities.main_severities)
        n_models = len(self.algorithms)
        n_seeds = self.protocol.n_seeds
        total = n_ds * n_perturb * n_sev * n_models * n_seeds
        return {
            "formula": "n_datasets × n_perturbations × n_severities × n_models × n_seeds",
            "n_datasets": n_ds,
            "n_perturbations": n_perturb,
            "n_severities": n_sev,
            "n_models": n_models,
            "n_seeds": n_seeds,
            "total_runs": total,
            "over_budget": total > self.run_budget,
            "budget": self.run_budget,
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
