# scripts/builder/chapter7_8.py
"""Chapter 7 and Chapter 8 content."""

CHAPTER_7_AND_8 = """
<div style="page-break-after: always;"></div>

# Chapter 7 — Machine Learning Models and Adaptive Selection

This chapter inspects the machine learning algorithms evaluated in the benchmark, their theoretical characteristics, probability calibration, and the mathematical formulation of the Phase 6 Adaptive Hybrid Ensemble.

---

### 7.1 The Six Candidate Algorithms

Six representative classification algorithms spanning diverse mathematical paradigms were selected. All hyperparameters are fixed in `config/experiment.yaml` to ensure reproducibility.

```
                           ┌───────────────────────────┐
                           │   6 Candidate Classifiers │
                           └─────────────┬─────────────┘
                                         │
        ┌──────────────┬─────────────────┼────────────────┬──────────────┬──────────────┐
        ▼              ▼                 ▼                ▼              ▼              ▼
┌──────────────┐┌──────────────┐┌────────────────┐┌──────────────┐┌────────────┐┌──────────────┐
│  1. Logistic ││    2. KNN    ││  3. Decision   ││  4. Random   ││  5. SVM    ││  6. XGBoost  │
│  Regression  ││  (Instance) ││     Tree       ││    Forest    ││   (RBF)    ││  (Boosting)  │
└──────────────┘└──────────────┘└────────────────┘└──────────────┘└────────────┘└──────────────┘
```

#### 1. Logistic Regression (`sklearn.linear_model.LogisticRegression`)
* **Paradigm:** Linear parametric model with L2 regularization.
* **Hyperparameters:** `C=1.0`, `solver='lbfgs'`, `max_iter=500`, `random_state=42`. Needs standard scaling.
* **Theoretical Strengths:** Highly interpretable, convex loss function with guaranteed convergence, fast training, performs well on linearly separable data.
* **Empirical Vulnerabilities:** Fragile under non-linear class boundaries and high-leverage numerical outliers ($F1$ drop of $0.1122$).

#### 2. K-Nearest Neighbors (`sklearn.neighbors.KNeighborsClassifier`)
* **Paradigm:** Non-parametric, instance-based memory learner.
* **Hyperparameters:** `n_neighbors=5`, `metric='euclidean'`, `weights='uniform'`. Needs standard scaling.
* **Theoretical Strengths:** Makes zero assumptions about class boundary geometry; learns complex multimodal distributions given sufficient clean data.
* **Empirical Vulnerabilities:** Suffers from the curse of dimensionality; catastrophically collapses under extreme numerical outliers ($F1$ drop of $0.1470$) because a single corrupted feature distorts Euclidean distances.

#### 3. Decision Tree (`sklearn.tree.DecisionTreeClassifier`)
* **Paradigm:** Non-parametric recursive binary partitioning tree.
* **Hyperparameters:** `max_depth=10`, `min_samples_split=5`, `random_state=42`. No scaling required.
* **Theoretical Strengths:** Completely invariant to monotonic feature scaling and extreme outliers; highly interpretable logical rules.
* **Empirical Vulnerabilities:** High variance; catastrophic collapse under training label noise ($F1$ drop of $0.0618$) because unpruned leaves memorize mislabeled instances.

#### 4. Random Forest (`sklearn.ensemble.RandomForestClassifier`)
* **Paradigm:** Bagged ensemble of 100 decorrelated decision trees.
* **Hyperparameters:** `n_estimators=100`, `max_depth=None`, `min_samples_split=2`, `random_state=42`, `n_jobs=-1`. No scaling required.
* **Theoretical Strengths:** Combines bootstrapping and feature bagging to reduce variance without increasing bias. Averages out zero-mean Gaussian feature noise and resists label noise ($F1$ drop of only $0.0241$).
* **Empirical Vulnerabilities:** Computationally more expensive than single trees; outputs uncalibrated probability estimates near 0 and 1.

#### 5. Support Vector Machine (`sklearn.svm.SVC`)
* **Paradigm:** Maximum-margin hyperplane classifier with non-linear Radial Basis Function (RBF) kernel.
* **Hyperparameters:** `C=1.0`, `kernel='rbf'`, `gamma='scale'`, `probability=True`, `random_state=42`. Needs standard scaling.
* **Theoretical Strengths:** Effective in high-dimensional feature spaces; guaranteed global optimum via quadratic programming.
* **Empirical Vulnerabilities:** Severe degradation under extreme outliers ($F1$ drop of $0.1329$); high computational complexity $\mathcal{O}(N^3)$; uncalibrated margin distances require Platt scaling.

#### 6. XGBoost (`xgboost.XGBClassifier`)
* **Paradigm:** Regularized gradient boosted decision trees.
* **Hyperparameters:** `n_estimators=100`, `max_depth=6`, `learning_rate=0.1`, `subsample=0.8`, `colsample_bytree=0.8`, `eval_metric='mlogloss'`, `random_state=42`, `n_jobs=-1`. No scaling required.
* **Theoretical Strengths:** State-of-the-art tabular accuracy; incorporates L1 and L2 tree leaf regularization to resist overfitting; impervious to outliers. Clean baseline winner (mean rank 2.25).
* **Empirical Vulnerabilities:** Requires careful parameter management to avoid over-optimizing to corrupt training sets.

---

### 7.2 Probability Calibration via Platt Sigmoids

In Phase 6, the ensemble combines predictions by soft-voting posterior class probabilities $P(y = k \mid x)$. However, standard Support Vector Machines output uncalibrated margin distances rather than true probabilities.

To resolve this without data leakage, `backend/app/services/phase6_ensemble.py` applies **Platt Scaling**:
* Uses `CalibratedClassifierCV(method='sigmoid', cv=3)` fitted strictly on the perturbed **training split**.
* Fits a logistic sigmoid mapping margin distances to calibrated probabilities:
  $$P(y = 1 \mid f(x)) = \frac{1}{1 + \exp(A \cdot f(x) + B)}$$
* *Observation on Sonar:* The calibration table reveals that on small datasets like `sonar` ($N=208$), 3-fold Platt calibration can suffer from high estimation variance, dropping SVM macro-F1 from $0.7709$ to $0.5265$. This is documented in the project limitations.

---

### 7.3 Model Selection Strategies: M1 through M5

Phase 6 systematically compares five distinct decision and weighting mechanisms across 660 experimental conditions:

| Method ID | Method Name | Selection / Weighting Logic | Historical Robustness Role |
| :--- | :--- | :--- | :--- |
| **M1** | **Best Single (CV)** | Winner-takes-all: Selects the single algorithm with the highest cross-validation score $v$ on the training split. | None ($100\%$ local validation) |
| **M2** | **Equal Weight** | Uniform voting ensemble: $w_i = \frac{1}{K} = \frac{1}{6}$ for all models. | Agnostic benchmark |
| **M3** | **CV-Weighted ($\alpha=0$)** | Softmax-weighted ensemble based purely on local 3-fold CV scores: $w_i \propto \hat{v}_i$. | Local validation only |
| **M4** | **Historical Prior ($\alpha=1$)** | Ensemble weighted purely by pre-computed Bayesian robustness priors: $w_i \propto p_i$. | Historical prior only |
| **M5** | **Adaptive Hybrid Ensemble** | Linear shrinkage combining local CV weights and historical Bayesian priors: $w_i \propto (1 - \alpha) \hat{v}_i + \alpha p_i$. | Balanced Hybrid ($\alpha \in [0, 1]$) |

---

### 7.4 The Adaptive Hybrid Ensemble Formulation

The primary mathematical innovation of the project is the **Adaptive Hybrid Ensemble (Method 5)**, implemented in `backend/app/services/phase6_ensemble.py`:

#### 1. Validation Performance Vector ($v$)
For each candidate model $i \in \{1, \dots, K\}$, out-of-fold macro-F1 scores $v_i$ are computed via 3-fold Stratified Cross-Validation strictly within the corrupted training split:
$$v = [v_1, v_2, \dots, v_K]$$

#### 2. Min-Max Normalization & Temperature-Scaled Softmax
To sharpen the discriminative signal, $v$ is normalized to $[0, 1]$ and scaled by a temperature hyperparameter $\tau = 0.25$:
$$z_i = \frac{v_i - \min(v)}{\max(v) - \min(v) + \epsilon}$$
$$\hat{v}_i = \frac{\exp(z_i / \tau)}{\sum_{j=1}^K \exp(z_j / \tau)}$$
*Safety Fallback:* If score spread is negligible ($\max(v) - \min(v) < 0.01$), the system falls back to a uniform distribution $\hat{v}_i = \frac{1}{K}$ to prevent amplifying numerical noise.

#### 3. Linear Shrinkage Formulation
The final hybrid ensemble weight $w_i$ combines the validation weight $\hat{v}_i$ with the pre-computed historical Bayesian robustness prior $p_i$ via shrinkage parameter $\alpha \in [0, 1]$:
$$w_i = (1 - \alpha) \hat{v}_i + \alpha p_i$$
$$\sum_{i=1}^K w_i = 1.0, \quad w_i \ge 0$$
* **$\alpha = 0.0$:** Reverts exactly to Method 3 (local cross-validation only).
* **$\alpha = 1.0$:** Reverts exactly to Method 4 (historical robustness prior only).
* **$0 < \alpha < 1$:** Represents the Bayesian hybrid belief update.

#### 4. Soft Voting Inference
For any evaluation query instance $x$, the ensemble outputs a weighted posterior probability vector:
$$P(y = c \mid x) = \sum_{i=1}^K w_i \cdot P_i(y = c \mid x)$$
$$\hat{y} = \arg\max_{c} P(y = c \mid x)$$

---

### 7.5 Nested Leave-One-Dataset-Out (LODO) $\alpha^*$ Optimization

A vital question is: *"How is the shrinkage factor $\alpha$ selected without peeking at the test dataset?"*

The repository implements a **Nested Leave-One-Dataset-Out (LODO)** optimization protocol:
1. When evaluating held-out Dataset $D_{\text{eval}}$, it is completely removed from the knowledge base.
2. The candidate grid $\alpha \in \{0.0, 0.25, 0.5, 0.75, 1.0\}$ is evaluated across the remaining 7 datasets.
3. The optimal $\alpha^*$ that maximizes mean validation Macro-F1 across the other 7 datasets is selected.
4. That frozen $\alpha^*$ is applied to evaluate Dataset $D_{\text{eval}}$.

#### Empirical LODO $\alpha^*$ Choices:
Across the 8 outer LODO folds, the nested optimization selected:
* $\alpha^* = 0.00$ in **1 fold** (`glass`)
* $\alpha^* = 0.25$ in **5 folds** (`wine-quality`, `mushroom`, `sonar`, `optdigits`, `banknote`)
* $\alpha^* = 0.75$ in **2 folds** (`churn`, `car-evaluation`)

---

<div style="page-break-after: always;"></div>

# Chapter 8 — Evaluation Metrics and Statistical Analysis

This chapter documents all performance metrics, degradation formulas, and inferential statistical hypothesis tests implemented in the codebase.

---

### 8.1 Classification Performance Metrics

#### Why Macro-F1 is the Primary Metric
Standard accuracy is misleading in real-world benchmarks due to class imbalance. In `wine-quality`, the majority class represents $68\times$ more samples than minority classes. A trivial model predicting only the majority class would achieve high accuracy but zero utility.

Therefore, **Macro-Averaged F1-Score ($F1_{\text{macro}}$)** is pre-registered as the primary metric:
* For each class $k \in \{1, \dots, K\}$:
  $$\text{Precision}_k = \frac{\text{TP}_k}{\text{TP}_k + \text{FP}_k}, \quad \text{Recall}_k = \frac{\text{TP}_k}{\text{TP}_k + \text{FN}_k}$$
  $$F1_k = \frac{2 \cdot \text{Precision}_k \cdot \text{Recall}_k}{\text{Precision}_k + \text{Recall}_k}$$
* Macro-F1 gives equal weight to every class regardless of sample frequency:
  $$F1_{\text{macro}} = \frac{1}{K} \sum_{k=1}^K F1_k$$

---

### 8.2 Degradation and Robustness Metrics

In Phase 3 and Phase 4, algorithm stability is quantified using four formal robustness metrics:

#### 1. Absolute Performance Drop ($\Delta_{\text{abs}}$)
Measures raw degradation from the clean baseline:
$$\Delta_{\text{abs}} = F1_{\text{clean}} - F1_{\text{perturbed}}$$

#### 2. Relative Performance Drop ($\Delta_{\text{rel}}$)
Normalizes drop by baseline performance, enabling scale-free comparison across diverse datasets:
$$\Delta_{\text{rel}} = \frac{F1_{\text{clean}} - F1_{\text{perturbed}}}{F1_{\text{clean}}}$$

#### 3. Area Under the Degradation Curve ($\text{AUC}_{\text{deg}}$)
Integrates performance drop across the severity continuum $s \in [0.0, 0.30]$ using trapezoidal approximation:
$$\text{AUC}_{\text{deg}} = \frac{1}{s_{\max} \cdot \Delta_{\max}} \int_0^{s_{\max}} \Delta(s) \, ds$$
Higher values indicate greater cumulative vulnerability to increasing corruption.

#### 4. Stability ($\sigma_{\Delta}$)
The standard deviation of performance drops across severity levels:
$$\sigma_{\Delta} = \text{std}\left(\left[\Delta(s=0.05), \Delta(s=0.10), \Delta(s=0.20), \Delta(s=0.30)\right]\right)$$
Low stability values indicate an algorithm that degrades gracefully and predictably rather than suffering sudden catastrophic collapse.

---

### 8.3 Non-Parametric Statistical Inference: Friedman & Kendall's W

Parametric tests (such as paired $t$-tests or ANOVA) assume normal distributions and equal variances, assumptions routinely violated by machine learning benchmark metrics across heterogeneous datasets. Following Demšar's (2006) foundational benchmark recommendations, this project uses **non-parametric rank-based statistical tests**.

#### The Friedman Omnibus Test
Tests the null hypothesis that all $K=6$ candidate algorithms perform equivalently across $N$ independent dataset blocks:
* Average rank of algorithm $j$: $R_j = \frac{1}{N} \sum_{i=1}^N r_i^j$
* Test statistic:
  $$\chi_F^2 = \frac{12N}{K(K + 1)} \left[ \sum_{j=1}^K R_j^2 - \frac{K(K + 1)^2}{4} \right]$$
* **Dataset-Level Findings (Inferential, 1 block per dataset):**
  * *Outliers ($N=6$):* $\chi_F^2 = 15.62, p = 0.0080$ (Statistically significant differentiation).
  * *Label Noise ($N=8$):* $\chi_F^2 = 10.86, p = 0.0543$ (Inconclusive after correction).
  * *Feature Noise ($N=6$):* $\chi_F^2 = 5.71, p = 0.3350$ (Inconclusive).
  * *Missing MCAR ($N=8$):* $\chi_F^2 = 2.80, p = 0.7302$ (Inconclusive).

#### Kendall's Concordance Coefficient ($W$)
Measures the agreement of model rankings across datasets ($0 = \text{no agreement}, 1 = \text{unanimous agreement}$):
$$W = \frac{\chi_F^2}{N(K - 1)}$$
* Outlier concordance is moderate ($W = 0.5206$), while missing MCAR shows near-zero concordance ($W = 0.0701$).

---

### 8.4 Post-Hoc Paired Wilcoxon Tests with Holm-Bonferroni Correction

When an omnibus test rejects the null hypothesis, post-hoc paired comparisons identify which specific algorithms differ significantly.

#### The Wilcoxon Signed-Rank Test
For two matched algorithms across $N=8$ datasets, computes differences $d_i = \text{Score}_{A, i} - \text{Score}_{B, i}$, ranks absolute differences $|d_i|$, and sums the ranks of positive differences ($W^+$) and negative differences ($W^-$):
$$W = \min(W^+, W^-)$$

#### Holm-Bonferroni Step-Down Correction
Controls family-wise error rate across $M$ simultaneous hypothesis tests:
1. Sort raw $p$-values in ascending order: $p_{(1)} \le p_{(2)} \le \dots \le p_{(M)}$.
2. Compare each $p_{(k)}$ against adjusted threshold $\alpha_{\text{adj}} = \frac{\alpha}{M - k + 1}$.
3. Stop at the first index where $p_{(k)} > \alpha_{\text{adj}}$. Reject all previous null hypotheses.

#### Empirical Phase 6 Significance Table (Method 5 vs. Baselines):
```
Comparison             | M5 Mean | Base   | Diff    | Wilcoxon W | Raw p  | Holm p | Verdict
-----------------------|---------|--------|---------|------------|--------|--------|-------------
M5 vs M1 (Best Single) | 0.8096  | 0.7898 | +0.0198 |       6.00 | 0.1094 | 0.3281 | Inconclusive
M5 vs M2 (Equal Weight)| 0.8096  | 0.8023 | +0.0073 |       3.00 | 0.0391 | 0.1562 | Inconclusive
M5 vs M3 (CV-Weighted) | 0.8096  | 0.8117 | -0.0021 |       5.00 | 0.1562 | 0.3281 | Inconclusive
M5 vs M4 (Prior Only)  | 0.8096  | 0.7978 | +0.0117 |      16.00 | 0.8438 | 0.8438 | Inconclusive
```
*Conclusion:* While Method 5 beats Equal-Weight on 7 of 8 datasets and Best Single on 6 of 8 datasets, none of the pairwise differences survive Holm-Bonferroni correction ($p_{\text{Holm}} > 0.05$). Method 3 (CV-Weighted) achieves a marginally higher mean ($0.8117$ vs $0.8096$).

---

### 8.5 Spatial Correlation: The Mantel Test with 10,000 Permutations

In Phase 4, the **Mantel Test** tests the foundational meta-learning hypothesis: *"Do datasets with similar summary statistics exhibit similar algorithm degradation profiles?"*
* **Matrix A:** Pairwise Euclidean distances between standardized dataset meta-feature vectors.
* **Matrix B:** Pairwise Euclidean distances between algorithm degradation vectors.
* **Permutation Test:** Computes Pearson correlation $r$, then randomly permutes rows and columns of Matrix B across 10,000 iterations to generate an empirical null distribution.
* **Result:** $r = -0.2117$, two-tailed permutation $p = 0.4239$.
* **Scientific Interpretation:** $p \gg 0.05$. There is **no statistical evidence** that dataset similarity in summary statistics translates to similarity in algorithm degradation behavior.

---

### 8.6 Multiple Testing Corrections: Benjamini-Hochberg FDR

In Phase 4, 204 univariate Spearman correlation tests were performed across combinations of 6 algorithms, 4 perturbations, and 9 meta-features.

To prevent declaring false positive associations, `backend/app/services/phase4_analysis.py` imports `multipletests` from `statsmodels.stats.multitest` and applies **Benjamini-Hochberg False Discovery Rate (FDR)** at $q = 0.05$:
$$p_{(i)} \le \frac{i}{204} \cdot q$$
* **Result:** Exactly **1 of 204 tests** met nominal significance: Random Forest under label noise vs. class imbalance ratio ($\rho = 1.0000, p_{\text{adj}} = 0.0102$).
* **Academic Caveat:** In accordance with rigorous scientific reporting, this single hit is flagged as exploratory and correlational; 203 of 204 tests showed no relationship ($p_{\text{adj}} > 0.80$).

---
"""
print("Chapter 7 and 8 module ready.")
