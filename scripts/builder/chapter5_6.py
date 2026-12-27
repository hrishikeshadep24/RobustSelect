# scripts/builder/chapter5_6.py
"""Chapter 5 and Chapter 6 content."""

CHAPTER_5_AND_6 = """
<div style="page-break-after: always;"></div>

# Chapter 5 — Datasets and Data Preparation

This chapter details the data foundations of the project. It examines the 8 reference benchmark datasets, the 2 held-out unseen evaluation datasets, their provenance, and the strict leakage-prevention preprocessing pipeline implemented in the codebase.

---

### 5.1 Benchmark Datasets (The 8 Knowledge Base Datasets)

The experimental benchmark utilizes 8 standardized classification datasets acquired from the **OpenML** scientific repository and UCI Machine Learning Repository. They were selected to provide diverse sample sizes, feature dimensions, feature types, and class imbalance ratios.

| Dataset Name | OpenML ID | Task Type | Total Samples | Total Features | Numeric Feats | Categorical Feats | Target Classes | Class Imbalance Ratio | Description / Domain |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **wine-quality** | 287 | Multiclass | 1,599 | 11 | 11 (100%) | 0 (0%) | 6 (Scores 3–8) | 68.10 : 1 | Physicochemical red wine tests |
| **mushroom** | 24 | Binary | 8,124 | 22 | 0 (0%) | 22 (100%) | 2 (Edible/Poison) | 1.07 : 1 | Categorical fungal gill traits |
| **churn** | 40701 | Binary | 5,000 | 20 | 16 (80%) | 4 (20%) | 2 (Stay/Leave) | 6.07 : 1 | Customer telecommunication churn |
| **glass** | 41 | Multiclass | 214 | 9 | 9 (100%) | 0 (0%) | 6 (Glass types) | 8.44 : 1 | Forensic chemical oxide analysis |
| **sonar** | 40 | Binary | 208 | 60 | 60 (100%) | 0 (0%) | 2 (Rock/Mine) | 1.14 : 1 | Frequency sonar signals |
| **optdigits** | 28 | Multiclass | 5,620 | 64 | 64 (100%) | 0 (0%) | 10 (Digits 0–9) | 1.03 : 1 | Normalized 8x8 pixel matrices |
| **banknote** | 1462 | Binary | 1,372 | 4 | 4 (100%) | 0 (0%) | 2 (Real/Fake) | 1.25 : 1 | Wavelet transformed banknote images |
| **car-evaluation**| 40975 | Multiclass | 1,728 | 6 | 0 (0%) | 6 (100%) | 4 (Eval ratings) | 2.34 : 1 | Categorical vehicle attributes |

#### Critical Structural Observations:
1. **Dimensional Diversity:** Feature counts range from 4 (`banknote`) to 64 (`optdigits`), while instance counts range from 208 (`sonar`) to 8,124 (`mushroom`).
2. **Feature Modality Contrast:** 6 datasets are strictly numerical ($100\%$ numeric), while 2 datasets (`mushroom` and `car-evaluation`) are strictly categorical ($0\%$ numeric).
3. **Imbalance Spectrum:** Class imbalance ratios range from nearly balanced ($1.03 : 1$ for `optdigits`) to heavily skewed ($68.10 : 1$ for `wine-quality`).

---

### 5.2 Held-Out Unseen Datasets (Strict Isolation)

To evaluate whether meta-learning insights generalize to novel learning problems (Phase 7), two prominent OpenML datasets were designated as **unseen datasets**:

| Dataset Name | OpenML ID | Task Type | Total Samples | Total Features | Target Classes | Class Imbalance | Domain |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **adult** (Census Income)| 1590 | Binary | 48,842 | 14 | 2 ($\le$50K, >50K) | 3.18 : 1 | Demographic census records |
| **letter** (Recognition) | 6 | Multiclass | 20,000 | 16 | 26 (Letters A–Z) | 1.11 : 1 | Black-and-white pixel statistics |

#### Strict Isolation Protocol (Enforced in Code & Tests):
As mandated by `PROJECT_BRIEF.md` and verified by `scripts/verify_isolation_lifecycle.py`:
* The unseen datasets are **strictly prohibited** from entering the Phase 4 cross-dataset analysis or the Phase 5 Bayesian Knowledge Base.
* Zero models were trained on `adult` or `letter` during Phases 1 through 6.
* An automated test (`test_unseen_isolation()`) scans all results directories and fails the build if any artifact contains references to these datasets.

---

### 5.3 Provenance and Ingestion Pipeline

The dataset ingestion pipeline is implemented in `backend/app/services/dataset_loader.py`:
1. **Network Ingestion:** If a dataset is not present locally, `openml.datasets.get_dataset()` fetches the raw metadata and ARFF/Parquet payload from OpenML using its pre-registered ID.
2. **Local Caching:** The raw payload is immediately converted to an immutable Parquet archive in `data/raw/<dataset_name>.parquet`. Subsequent executions load from local disk with zero network overhead.
3. **Data Cleaning:** Target variables are validated and encoded into consecutive integers $0, 1, \dots, K-1$. Column names are stripped of non-alphanumeric whitespace. Missing values represented by strings (e.g., `"?"`, `"NA"`, `"None"`) are coerced to standard IEEE floating-point `NaN`.

---

### 5.4 Preprocessing Pipeline and Leakage Prevention

Data leakage is the most prevalent methodological flaw in published machine learning research. In this repository, data leakage is strictly eliminated through the `StrictPipeline` class in `backend/app/models/preprocessing.py`.

```python
# Conceptual excerpt from backend/app/models/preprocessing.py
class StrictPipeline:
    def __init__(self, numeric_features, categorical_features, needs_scaling):
        self.num_cols = numeric_features
        self.cat_cols = categorical_features
        self.needs_scaling = needs_scaling
        
        # Transformers
        self.num_imputer = SimpleImputer(strategy="median")
        self.cat_imputer = SimpleImputer(strategy="most_frequent")
        self.encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        self.scaler = StandardScaler() if needs_scaling else None

    def fit_transform(self, X_train):
        # 1. Fit imputers strictly on training data
        X_num = self.num_imputer.fit_transform(X_train[self.num_cols]) if self.num_cols else np.empty((len(X_train), 0))
        X_cat = self.cat_imputer.fit_transform(X_train[self.cat_cols]) if self.cat_cols else np.empty((len(X_train), 0))
        
        # 2. Fit encoder strictly on training data
        X_cat_enc = self.encoder.fit_transform(X_cat) if self.cat_cols else np.empty((len(X_train), 0))
        
        # 3. Concatenate
        X_comb = np.hstack([X_num, X_cat_enc])
        
        # 4. Fit scaler strictly on training data (if required)
        if self.scaler:
            X_comb = self.scaler.fit_transform(X_comb)
            
        return X_comb

    def transform(self, X_eval):
        # Transform evaluation data using FROZEN statistics from training data
        X_num = self.num_imputer.transform(X_eval[self.num_cols]) if self.num_cols else np.empty((len(X_eval), 0))
        X_cat = self.cat_imputer.transform(X_eval[self.cat_cols]) if self.cat_cols else np.empty((len(X_eval), 0))
        X_cat_enc = self.encoder.transform(X_cat) if self.cat_cols else np.empty((len(X_eval), 0))
        X_comb = np.hstack([X_num, X_cat_enc])
        if self.scaler:
            X_comb = self.scaler.transform(X_comb)
        return X_comb
```

#### Preprocessing Rules Applied:
* **Numerical Imputation:** Missing values are imputed with the column **median** calculated exclusively from the training split. The median is chosen over the mean because it is resistant to extreme outliers.
* **Categorical Imputation & Encoding:** Categorical values are imputed with the **most frequent** training category, then transformed using **One-Hot Encoding**. Unseen categories in validation/test are safely ignored (`handle_unknown="ignore"`).
* **Feature Scaling:** Scale-sensitive algorithms (Logistic Regression, KNN, and SVM) receive **StandardScaler** ($z$-score standardization: $\frac{x - \mu}{\sigma}$). Tree algorithms (Decision Tree, Random Forest, XGBoost) remain unscaled to preserve original feature thresholds.

---

### 5.5 Stratification and Repeated Random Seeds

To prevent partitioning bias, dataset splitting is governed by `backend/app/services/splits.py`:
* **Partition Ratios:** Each dataset is divided into **60% Train**, **20% Validation**, and **20% Test**.
* **Stratification:** Class label distributions are strictly preserved across all three partitions using scikit-learn's `StratifiedShuffleSplit`. This prevents rare minority classes from being excluded from validation or test splits.
* **Five Repeated Seeds:** To account for stochastic variance in dataset splitting, every experiment is repeated across five pre-registered random seeds:
  $$\text{Seed Grid} = [42, 123, 456, 789, 1001]$$
  All reported metrics represent averages across these 5 independent splits.

---

<div style="page-break-after: always;"></div>

# Chapter 6 — Data-Quality Variation Experiments

This chapter examines the synthetic perturbation engine. It explains how data degradation is mathematically formulated, how corruption severity is controlled, and how strict scientific reproducibility is preserved.

---

### 6.1 The Four Controlled Perturbation Types

The corruption engine (`backend/app/perturb/engine.py`) implements four distinct data quality flaws representing the most common real-world failure modes:

```
                      ┌────────────────────────────────────────┐
                      │    Controlled Perturbation Engine      │
                      └────────────────────────────────────────┘
                                           │
         ┌──────────────────┬──────────────┴─────┬──────────────────┐
         ▼                  ▼                    ▼                  ▼
┌──────────────────┐ ┌──────────────┐ ┌────────────────────┐ ┌──────────────────┐
│ 1. Missing MCAR  │ │ 2. Gaussian  │ │ 3. Extreme         │ │ 4. Label Noise   │
│    (Empty Cells) │ │    Noise     │ │    Outliers        │ │    (Class Flip)  │
└──────────────────┘ └──────────────┘ └────────────────────┘ └──────────────────┘
```

#### 1. Missing Completely at Random (MCAR)
* **Real-World Cause:** Network dropouts, sensor transmission failures, or user refusal to answer survey questions.
* **Mechanism:** A fraction $s$ of all feature cells (both numerical and categorical) across the training matrix is selected uniformly at random and replaced with `NaN`.
* **Formula:** For each cell $(i, j) \in X_{\text{train}}$:
  $$P(X_{i, j} = \text{NaN}) = s, \quad s \in \{0.05, 0.10, 0.20, 0.30\}$$

#### 2. Additive Gaussian Feature Noise
* **Real-World Cause:** Sensor hardware thermal noise, electromagnetic interference, or analogue-to-digital converter jitter.
* **Mechanism:** A fraction $s$ of all numerical cells in the training matrix is randomly selected. A zero-mean Gaussian perturbation is added, scaled by the empirical standard deviation of that specific feature column:
  $$X_{i, j}^{\text{perturbed}} = X_{i, j} + \epsilon, \quad \epsilon \sim \mathcal{N}\left(0, (\sigma_{\text{noise}} \cdot \text{std}(X_j))^2\right)$$
  where $\sigma_{\text{noise}} = 1.0$.

#### 3. Extreme Outlier Injection
* **Real-World Cause:** Sensor power surges, decimal point displacement during human entry, or instrumentation saturation.
* **Mechanism:** A fraction $s$ of numerical cells is replaced by high-leverage points positioned $5.0$ standard deviations from the feature mean, with a randomly chosen sign:
  $$X_{i, j}^{\text{perturbed}} = \text{mean}(X_j) \pm \left(k_{\text{outlier}} \cdot \text{std}(X_j)\right), \quad k_{\text{outlier}} = 5.0, \quad \text{sign} \in \{-1, +1\}$$

#### 4. Label Noise (Class Flipping)
* **Real-World Cause:** Annotator fatigue, subjective or ambiguous diagnostic guidelines, or malicious data poisoning.
* **Mechanism:** A fraction $s$ of target training labels $y_{\text{train}}$ is randomly selected. The true class $y_i$ is replaced with an alternative class chosen uniformly at random from the remaining classes:
  $$y_i^{\text{perturbed}} \sim \text{Uniform}(\mathcal{Y} \setminus \{y_i\}), \quad s \in \{0.05, 0.10, 0.20\}$$

---

### 6.2 Severity Grids and Pollution Modes

#### Active Severity Tiers:
* **Main Perturbations (Missing, Noise, Outliers):** $s \in \{0.05, 0.10, 0.20, 0.30\}$ ($5\%, 10\%, 20\%, 30\%$ corruption).
* **Label Noise:** $s \in \{0.05, 0.10, 0.20\}$ ($5\%, 10\%, 20\%$ class flipping). Severity $0.30$ is omitted because flipping $>20\%$ in multi-class datasets induces catastrophic label collapse.
* **Clean Baseline:** $s = 0.00$ results originate directly from Phase 2.
* **Held-Out Severities:** $s \in \{0.15, 0.25\}$ are strictly reserved for Phase 7 generalization testing.

#### Pollution Mode: Train-Only (`pollution_mode=train`)
A cornerstone of the experimental protocol is that **perturbations are applied exclusively to the training partition**. Validation and test partitions remain completely clean.
* **Scientific Rationale:** Models must learn from imperfect, corrupted training data, but their performance must be judged on clean ground truth. If test data were also corrupted, a model that simply predicted the corrupted noise pattern would appear falsely accurate.

---

### 6.3 The Categorical-Only Zero-Numeric Safety Guard

A critical engineering safeguard in `backend/app/services/phase3_robustness.py` is the **Zero-Numeric Guard**:
* Two benchmark datasets—`mushroom` and `car-evaluation`—consist entirely of discrete categorical features ($0$ numerical columns).
* Adding Gaussian noise or computing $\mu \pm 5\sigma$ on categorical text strings is mathematically undefined.
* Rather than silently failing or injecting invalid values, the runner detects `numeric_cols == 0`, logs a `zero_numeric_guard` notice, and marks those runs as `N/A`.
* Consequently:
  * Missing MCAR and Label Noise are evaluated on all **8 datasets**.
  * Feature Noise and Outlier Injection are evaluated on the **6 numerical datasets**.
* Verified by checklist: Exactly 0 invalid runs were executed, and ranks sum perfectly to theoretical expectations.

---

### 6.4 Synthetic Perturbations vs. Natural Quality Variations

During your project defense, examiners may ask: *"Why did you use synthetic noise instead of naturally noisy datasets?"* You must explain the methodological trade-offs:

| Attribute | Synthetic Perturbation (Used in This Project) | Natural Real-World Data Quality Flaws |
| :--- | :--- | :--- |
| **Control & Precision** | **Exact:** We control the precise percentage ($5\%, 10\%$, etc.) and noise distribution. | **Unknown:** We cannot measure exact real-world noise percentages without ground truth. |
| **Causal Attribution** | **High:** We isolate the single variable that changed (e.g., only outliers changed; sample size and features remained identical). | **Low:** Confounded by multiple simultaneous variables (imbalance, missingness, domain shifts). |
| **Baseline Reference** | **Perfect:** We have the exact clean baseline ($s=0.0$) from the identical data split to compute true degradation $\Delta$. | **None:** Real-world dirty data rarely has an identical, perfectly cleaned counterpart. |
| **Realism** | **Approximation:** Real-world noise may exhibit non-linear or feature-correlated patterns not captured by MCAR or Gaussian distributions. | **Complete:** Captures the full messy complexity of natural operational environments. |

---
"""
print("Chapter 5 and 6 module ready.")
