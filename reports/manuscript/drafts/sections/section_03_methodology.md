# Section III: Methodology

## A. Overall RobustSelect Framework

The RobustSelect framework decouples model selection into two operational regimes: offline profiling across historical benchmarks, and online in-situ adaptation on target datasets subject to unobserved corruptions.

As depicted in Fig. 1, offline profiling evaluates candidate classifiers across canonical corruption types and severities to construct a dataset-agnostic robustness prior, $P_{\text{global}}$. During operational deployment, candidate models are trained on available, potentially degraded training data. To adapt to the active corruption without assuming an uncorrupted validation oracle, RobustSelect computes validation scores via stratified cross-validation (CV) on corrupted training folds. These empirical scores are converted to temperature-scaled softmax weights and combined with the historical prior via a convex combination. The blended weights parameterize a soft-voting ensemble for test inference.

```
+---------------------------------------------------------------------------------------------------+
|                                     OFFLINE PROFILING STAGE                                       |
|  Knowledge-Base Datasets (N=8)                                                                    |
|  [D_1, ..., D_8] ---> Corruptions (4 types x 4 severities x 5 seeds) ---> Train & Eval (K=6)      |
|                                                                     |                             |
|                                                                     v                             |
|                                     Relative Degradation delta & MinMax Robustness Score R        |
|                                                                     |                             |
|                                                                     v                             |
|                                     Perturbation-conditioned Priors P(m|p) (tau = 0.25)           |
|                                                                     |                             |
|                                                                     v                             |
|                                     Agnostic Historical Prior P_global                            |
|                                     (LODO isolated: N-1=7 datasets)                               |
+---------------------------------------------------------------------------------------------------+
                                                                      |
                                                                      v [Prior Weights w_prior]
+---------------------------------------------------------------------------------------------------+
|                                    ONLINE ADAPTATION STAGE                                        |
|  Target Dataset (Corrupted Training Data D_train)                                                 |
|                                                                                                   |
|  [Fold 1] [Fold 2] [Fold 3]                                                                       |
|       |                                                                                           |
|       v                                                                                           |
|  3-Fold Stratified CV on Corrupted Folds ---> Macro-F1 v_m                                        |
|                                                     |                                             |
|                                                     v                                             |
|                                         MinMax Scaling v~_m                                       |
|                                                     |                                             |
|                                                     v                                             |
|                                         Softmax (tau = 0.25) ---> Empirical Weights v^_m          |
+---------------------------------------------------------------------------------------------------+
                                                                      |
                                                                      v [Empirical Weights w_CV]
+---------------------------------------------------------------------------------------------------+
|                                      CONVEX WEIGHT COMBINATION                                    |
|                                                                                                   |
|                       w_m = alpha * P_global(m) + (1 - alpha) * v^_m                              |
|                       (alpha* = 0.25 tuned via nested LODO; alpha* = 0.00 for Sonar)              |
+---------------------------------------------------------------------------------------------------+
                                                                      |
                                                                      v
+---------------------------------------------------------------------------------------------------+
|                                      SOFT-VOTING INFERENCE                                        |
|                                                                                                   |
|                       y^ = argmax_c sum_{m=1}^K w_m * p_{m,c}(x)                                  |
|                       Sealed Test Partition D_test (Physical Read Caps Enforced)                  |
+---------------------------------------------------------------------------------------------------+
```
*Fig. 1. RobustSelect operational workflow: Offline profiling on knowledge-base datasets constructs historical robustness prior $P_{\text{global}}$; in operational deployment, candidate models are evaluated via 3-fold cross-validation on corrupted training folds to yield temperature-scaled weights $\hat{\mathbf{v}}$ ($\tau = 0.25$); convex combination yields adaptive weights $\mathbf{w}$ for soft-voting inference without requiring clean validation data.*

---

## B. Candidate Models and Historical Robustness Priors

We evaluate a portfolio $\mathcal{M} = \{m_1, \dots, m_K\}$ of $K = 6$ diverse classifier families: 
1. **Logistic Regression (LR):** $L_2$ regularization, $C=1.0$, lbfgs solver, maximum 500 iterations.
2. **$k$-Nearest Neighbors (KNN):** $k=5$, uniform weights, Euclidean distance metric.
3. **Decision Tree (DT):** Maximum tree depth $\le 10$, minimum samples per split 5.
4. **Random Forest (RF):** 100 decision trees, minimum samples per split 2, default feature subsampling.
5. **Support Vector Machine (SVM):** Radial Basis Function (RBF) kernel, $C=1.0$, with internal 3-fold Platt sigmoid calibration (`CalibratedClassifierCV`) fitted strictly within the training fold.
6. **XGBoost:** Gradient boosted trees, 100 estimators, maximum depth 6, learning rate 0.1, feature subsample 0.8.

Preprocessing imputes missing values (median for continuous numeric attributes, mode for discrete categorical attributes) and applies one-hot encoding for categorical variables (`sparse_output=False`, `handle_unknown="ignore"`). Standard feature scaling (zero mean, unit variance) is fitted strictly on training partitions for scale-sensitive models (LR, KNN, SVM). For calibrated SVM, Platt scaling folds are partitioned strictly within training data, preserving complete data isolation.

Offline profiling evaluates model degradation under perturbation $p$ at severity $s$ across five random seeds. Let $F_1^{\text{clean}}(m)$ and $F_1^{\text{corrupt}}(m, p, s)$ denote clean and corrupted validation Macro-F1 scores, respectively. The absolute drop $\Delta_{\text{abs}} = F_1^{\text{clean}} - F_1^{\text{corrupt}}$ yields relative degradation:
$$\delta(m, p, s) = \frac{F_1^{\text{clean}}(m) - F_1^{\text{corrupt}}(m, p, s)}{F_1^{\text{clean}}(m)}$$
(for $F_1^{\text{clean}} \ge 0.05$). For dataset $d$ and perturbation $p$, the mean relative degradation across evaluated severities and seeds, $\bar{\delta}(m, d, p)$, is normalized via MinMax scaling across candidate models:
$$R(m, d, p) = 1 - \frac{\bar{\delta}(m, d, p) - \min_{j \in \mathcal{M}} \bar{\delta}(j, d, p)}{\max_{j \in \mathcal{M}} \bar{\delta}(j, d, p) - \min_{j \in \mathcal{M}} \bar{\delta}(j, d, p)}$$
yielding normalized robustness scores $R(m, d, p) \in [0, 1]$. Under Leave-One-Dataset-Out (LODO) isolation, when evaluating target dataset $D$, the perturbation-conditioned prior is computed exclusively from the remaining $N - 1 = 7$ knowledge-base datasets $\mathcal{D}_{\text{train}}$:
$$P(m \mid p) = \frac{\exp(\bar{R}(m, p) / \tau)}{\sum_{j=1}^K \exp(\bar{R}(j, p) / \tau)}, \quad \tau = 0.25$$
where $\bar{R}(m, p)$ is the mean robustness score across $\mathcal{D}_{\text{train}}$. Because active corruptions are unobserved during deployment, the global prior $P_{\text{global}}(m)$ represents the unweighted expectation averaged across all applicable perturbations $\mathcal{P}$:
$$P_{\text{global}}(m) = \frac{1}{|\mathcal{P}|} \sum_{p \in \mathcal{P}} P(m \mid p)$$
re-normalized to sum to one. Baseline M4 adapts this prior by selecting the single classifier family maximizing the historical distribution: $m^* = \arg\max_m P_{\text{global}}(m)$, outputting single-model predictions. While inspired by meta-learning algorithm selection [Li et al., 2022], M4 relies on global historical robustness rather than local meta-feature retrieval, as dataset meta-features did not exhibit statistically significant correlation with degradation after FDR adjustment.

---

## C. In-Situ Cross-Validation Weighting (Method M3)

In operational deployment, test labels are unavailable. Method M3 estimates candidate model competence directly on the target dataset using 3-fold stratified cross-validation on corrupted training folds. Let $\mathbf{v} = [v_1, \dots, v_K]^T$ denote out-of-fold validation Macro-F1 scores. To standardize performance spreads across diverse classification tasks, raw scores are normalized via MinMax scaling:
$$\tilde{v}_m = \frac{v_m - \min(\mathbf{v})}{\max(\mathbf{v}) - \min(\mathbf{v})}$$
Continuous empirical weights $\hat{\mathbf{v}} = [\hat{v}_1, \dots, \hat{v}_K]^T$ are computed via temperature-scaled softmax:
$$\hat{v}_m = \frac{\exp(\tilde{v}_m / \tau)}{\sum_{j=1}^K \exp(\tilde{v}_j / \tau)}, \quad \tau = 0.25$$
If the validation spread is negligible ($\max(\mathbf{v}) - \min(\mathbf{v}) < 0.01$), $\hat{v}_m$ reverts to a uniform distribution ($1/K$). The resulting weights define a soft-voting ensemble: with model predicted probabilities $\mathbf{p}_m(\mathbf{x}) \in \Delta^{C-1}$, final predictions are generated via:
$$\hat{y} = \arg\max_{c \in \{1, \dots, C\}} \sum_{m=1}^K \hat{v}_m p_{m, c}(\mathbf{x})$$

---

## D. Hybrid Historical and Empirical Weighting (Method M5)

Method M5 synthesizes historical prior knowledge with in-situ cross-validation via a convex combination:
$$\mathbf{w}^{\text{M5}} = \alpha^* \mathbf{w}^{\text{prior}} + (1 - \alpha^*) \mathbf{w}^{\text{CV}}$$
where $\mathbf{w}^{\text{prior}} = P_{\text{global}}$ and $\mathbf{w}^{\text{CV}} = \hat{\mathbf{v}}$. The parameter $\alpha^* \in [0, 1]$ governs the trade-off between offline experience and active empirical signals [Tornede et al., 2023]. Method M5 is formulated strictly as a linear convex weighting heuristic rather than a formal Bayesian posterior.

The parameter $\alpha^*$ is evaluated over a discrete grid $\alpha \in \{0.0, 0.25, 0.50, 0.75, 1.0\}$. In the pre-registered evaluation protocol, $\alpha^*$ was pre-frozen: for knowledge-base datasets under nested LODO, maximizing validation Macro-F1 across the other seven datasets selected $\alpha^* = 0.25$ for seven datasets and $\alpha^* = 0.00$ for Sonar. For unseen transfer evaluations (Adult, Letter), $\alpha^* = 0.25$ was pre-frozen prior to test execution, corresponding to the global validation optimum across all knowledge-base conditions.

---

## E. Baselines and Prediction Strategy

We benchmark ten model selection paradigms (comprising five internal methods, two reference bounds, and three external baselines):
- **M1 (Best Single CV):** Discrete argmax selection based on in-situ validation performance: $m^* = \arg\max_m v_m$.
- **M2 (Equal Weighting):** Uniform soft voting across all candidate classifiers ($w_m = 1/K$).
- **M3 (In-Situ CV Weighting):** Continuous validation softmax weighting ($\alpha = 0.0$ in Eq. 7).
- **M4 (Historical Prior Baseline):** Discrete selection of the historically most robust model family: $m^* = \arg\max_m P_{\text{global}}(m)$ [Li et al., 2022].
- **M5 (RobustSelect Hybrid):** Convex combination of $P_{\text{global}}$ and $\hat{\mathbf{v}}$ with tuned $\alpha^*$.
- **Prior-Only Reference:** Static soft voting parameterized directly by prior weights: $w_m = P_{\text{global}}(m)$ ($\alpha = 1.0$).
- **Oracle Reference:** Theoretical upper bound selecting the best test-performing model for each condition (non-deployable).
- **Caruana Greedy Selection:** Post-hoc forward selection with replacement ($B=20$ bags) optimizing validation Macro-F1 [Caruana et al., 2004].
- **KNORA-E (Oracle Eliminate):** Dynamic selection over $k=7$ nearest validation neighbors requiring 100% local accuracy, with dynamic relaxation down to $k=1$ and uniform fallback [Ko et al., 2008; Cruz et al., 2018].
- **KNORA-U (Oracle Union):** Dynamic selection over $k=7$ nearest validation neighbors, weighting base models by the number of correct neighbor predictions [Ko et al., 2008; Cruz et al., 2018].

---

## F. Information Constraints and Evaluation Separation

A rigorous comparative evaluation requires transparent disclosure of asymmetric information constraints:

1. **Validation Access Asymmetry:** External baselines (Caruana, KNORA-E, KNORA-U) access an *uncorrupted* 20% validation split ($D_{\text{val}} \sim P_{\text{clean}}$). In contrast, proposed in-situ methods (M1, M3, M5) operate strictly on corrupted training folds ($D_{\text{train}} \sim P_{\text{corrupt}}$) via 3-fold cross-validation without clean validation feedback.
2. **Selection Granularity:** KNORA performs query-level dynamic selection for each test query $\mathbf{x} \in \tilde{D}_{\text{test}}$, whereas RobustSelect (M3, M5) and Caruana produce static corpus-level ensemble weights $\mathbf{w}$.
3. **Test Partition Isolation:** Test splits $\tilde{D}_{\text{test}}$ remain sealed until final evaluation; unauthorized access during training or CV weighting is intercepted and prohibited. Test execution is constrained by physical read caps (exactly 50 partition reads for Phase 7 across 10 datasets $\times$ 5 seeds, and 40 for Amendment 4 across 8 datasets $\times$ 5 seeds) verified by an append-only audit ledger and persistent partition caching.
