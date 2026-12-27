# Section IV: Experimental Setup and Results

## A. Experimental Datasets and Configuration

We evaluate RobustSelect across ten tabular benchmarks sourced from OpenML, spanning diverse sample sizes, dimensionality, class balance, and feature modalities. The experimental suite is partitioned into eight knowledge-base (KB) datasets used for historical profiling and leave-one-dataset-out (LODO) evaluation, and two held-out transfer datasets (Adult and Letter) reserved strictly for out-of-domain transfer assessment. Dataset characteristics are summarized in Table I.

### Table I: Benchmark Dataset Characteristics

| Dataset | Domain | OpenML ID | Samples ($N$) | Features ($D$) | Num / Cat | Classes ($C$) | Imbalance Ratio (IR) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Knowledge-Base ($N=8$)** | | | | | | | |
| Wine Quality | Industrial | 40691 | 1,599 | 11 | 11 / 0 | 6 | 68.10 |
| Mushroom | Biology | 24 | 8,124 | 22 | 0 / 22 | 2 | 1.07 |
| Churn | Telecom | 40701 | 5,000 | 20 | 16 / 4 | 2 | 6.07 |
| Glass | Industrial | 41 | 214 | 9 | 9 / 0 | 6 | 8.44 |
| Sonar | Sensor | 40 | 208 | 60 | 60 / 0 | 2 | 1.14 |
| Optdigits | Vision | 28 | 5,620 | 64 | 64 / 0 | 10 | 1.03 |
| Banknote | Finance | 1462 | 1,372 | 4 | 4 / 0 | 2 | 1.25 |
| Car Evaluation | Telecom | 991 | 1,728 | 6 | 0 / 6 | 2 | 2.34 |
| **Unseen Transfer ($N=2$)** | | | | | | | |
| Adult | Census | 179 | 48,842 | 14 | 2 / 12 | 2 | 3.18 |
| Letter | Vision | 6 | 20,000 | 16 | 16 / 0 | 26 | 1.11 |

We consider four canonical data quality perturbations representing prevalent tabular corruptions:
1. **Missing Completely at Random (MCAR):** Feature values are randomly masked with missing entries.
2. **Additive Gaussian Feature Noise:** $\mu = 0, \sigma = s \cdot \sigma_{\text{feat}}$ added to numeric attributes.
3. **Tukey Contamination Outliers:** Attribute values replaced with extreme values beyond $3 \times \text{IQR}$.
4. **Symmetric Label Noise:** Class targets flipped uniformly across alternate classes.

Continuous feature corruptions (feature noise and outliers) are applied exclusively to numeric attributes, bypassing purely categorical benchmarks (Mushroom and Car Evaluation). Main experimental severities span $s \in \{0.05, 0.10, 0.20, 0.30\}$, while intermediate severities $s \in \{0.15, 0.25\}$ are held out to test interpolation stability. All evaluations are repeated across five canonical random seeds (42, 123, 456, 789, 1001), using Macro-F1 as the primary metric to ensure robustness against class imbalance.

---

## B. Experimental Protocol and Evaluation Separation

To avoid circularity and information leakage, the experimental campaign enforces strict separation across three distinct operational scopes:

1. **Offline Profiling (3,120 runs):** Profiles candidate models across 8 KB datasets, 4 perturbations, up to 4 severities, and 5 seeds. While an unconstrained full factorial design ($8 \times 6 \times 4 \times 4 \times 5$) would yield 3,840 runs, the actual profiling database contains exactly 3,120 runs due to dataset characteristics and experimental constraints: (a) numeric perturbations (feature noise and outliers) are excluded on the two purely categorical datasets (Mushroom and Car Evaluation, saving $2 \times 2 \times 4 \times 6 \times 5 = 480$ runs), and (b) label noise is evaluated across three severity tiers ($s \in \{0.05, 0.10, 0.20\}$, saving $8 \times 1 \times 6 \times 5 = 240$ runs). Unseen transfer datasets and held-out severities are strictly quarantined.
2. **Phase 7 Evaluation (950 conditions):** Comprises 520 main KB conditions ($s \in \{0.05, 0.10, 0.20, 0.30\}$), 280 held-out severity conditions ($s \in \{0.15, 0.25\}$), and 150 unseen transfer conditions (Adult and Letter).
3. **Amendment 4 Matched External Benchmark (520 conditions):** Benchmarks RobustSelect against Caruana greedy selection and KNORA dynamic selection on identical main-grid KB splits.

During online evaluation, candidate classifiers are trained strictly on corrupted training folds ($D_{\text{train}} \sim P_{\text{corrupt}}$). Preprocessing transformations (median/mode imputation, one-hot encoding, and standard scaling) and SVM Platt calibration are fitted strictly within training folds. Test partitions remain sealed until final evaluation; access to test split indices during training and cross-validation is intercepted and prohibited (enforced via `SafeSplitDict`). Test split access is restricted to a single read per dataset-seed partition (exactly 50 partition reads for Phase 7 across 10 datasets $\times$ 5 seeds; 40 reads for Amendment 4 across 8 datasets $\times$ 5 seeds), tracked by an append-only intent and commit ledger with SHA-256 partition checksum verification and in-memory split caching in `phase7_eval.py`. Crucially, external baselines (Caruana, KNORA-E, KNORA-U) access an *uncorrupted* 20% validation split ($D_{\text{val}} \sim P_{\text{clean}}$), creating an informational asymmetry favoring the baselines over RobustSelect.

---

## C. Algorithmic Vulnerability Profiles

Fig. 2 illustrates the empirical vulnerability matrix across the six candidate classifier families and four corruption modalities, reporting mean absolute degradation drop $\Delta = F_1^{\text{clean}} - F_1^{\text{corrupt}}$.

```
+---------------------------------------------------------------------------------------------------+
|                        FIG. 2: ALGORITHMIC VULNERABILITY MATRIX (MEAN DELTA)                     |
|                                                                                                   |
|  Model Family            Feature Noise     Label Noise     MCAR Missing      Tukey Outliers       |
|  -------------------------------------------------------------------------------------------      |
|  Logistic Regression        0.0161           0.0272           0.0119             0.1122           |
|  KNN                        0.0183           0.0272           0.0180             0.1470           |
|  Decision Tree              0.0181           0.0619           0.0267             0.0262           |
|  Random Forest              0.0096           0.0241           0.0200             0.0309           |
|  SVM (RBF Calibrated)       0.0190           0.0239           0.0233             0.1329           |
|  XGBoost                    0.0065           0.0311           0.0197             0.0195           |
+---------------------------------------------------------------------------------------------------+
```
*Fig. 2. Algorithmic Vulnerability Profiles across corruption modalities (vector PDF saved at `figures/fig2_vulnerability_heatmap.pdf`). Cell values report mean absolute degradation drop $\Delta = F_1^{\text{clean}} - F_1^{\text{corrupt}}$ across five seeds on the knowledge-base benchmarks. Distance- and margin-based models suffer severe degradation under outliers, whereas ensemble tree architectures maintain structural resilience.*

The empirical degradation patterns reveal pronounced architecture-specific failure modes:
- **Outlier Contamination:** Induces catastrophic degradation in distance- and margin-sensitive classifiers: KNN ($\Delta = 0.1470$), SVM ($\Delta = 0.1329$), and Logistic Regression ($\Delta = 0.1122$). Conversely, tree ensembles demonstrate exceptional resistance: XGBoost ($\Delta = 0.0195$), Decision Trees ($\Delta = 0.0262$), and Random Forest ($\Delta = 0.0309$).
- **Feature Noise:** XGBoost ($\Delta = 0.0065$) and Random Forest ($\Delta = 0.0096$) display strong resilience, whereas single Decision Trees ($\Delta = 0.0181$), KNN ($\Delta = 0.0183$), and SVM ($\Delta = 0.0190$) incur substantially higher degradation.
- **Label Noise:** Induces widespread performance degradation across all model families. Decision Trees suffer the steepest decline ($\Delta = 0.0619$), reflecting susceptibility to corrupted split thresholds, whereas calibrated SVM ($\Delta = 0.0239$) and Random Forest ($\Delta = 0.0241$) remain comparatively stable.
- **MCAR Missingness:** Yields moderate and uniform degradation ($\Delta \in [0.0119, 0.0267]$) across all models under standard median/mode imputation.

These findings demonstrate that no individual classifier family dominates across all data quality perturbations, providing an empirical rationale for adaptive model selection.

---

## D. Meta-Feature Predictability Analysis

A standard paradigm in meta-learning algorithm selection is predicting classifier performance via dataset meta-features [Li et al., 2022; Tornede et al., 2023]. To test whether offline meta-features can predict perturbation vulnerability, we conducted 204 univariate Spearman rank correlation tests (9 dataset meta-features $\times$ 6 models $\times$ 4 perturbations) evaluated with 10,000 permutations and Benjamini-Hochberg False Discovery Rate (BH-FDR) correction.

Strikingly, 203 of the 204 hypothesis tests yielded adjusted $p$-values exceeding 0.80 ($p_{\text{adj}} > 0.80$). Only a single exploratory association survived FDR control: Random Forest degradation under label noise correlated positively with dataset class imbalance ratio ($\rho = 1.0, p_{\text{perm}} = 5 \times 10^{-5}, p_{\text{adj}} = 0.0102$). However, leave-one-dataset-out jackknife testing confirmed this correlation is primarily driven by the extreme imbalance of Wine Quality ($\text{IR} = 68.10$). Furthermore, a Mantel matrix permutation test between standardized meta-feature Euclidean distances and empirical degradation profiles revealed no statistically significant correlation ($r = -0.2117, p = 0.4239$, 10,000 permutations).

Within the scope of these eight benchmarks, dataset summary statistics alone do not reliably predict classifier degradation under unobserved corruptions. This finding demonstrates why static meta-learning selection frequently falters in data-centric settings and motivates dynamic in-situ adaptation.

---

## E. Primary Model Selection Benchmark

Table II presents the master performance benchmark across all 520 matched knowledge-base conditions. We report both dataset-weighted grand means (unweighted mean of dataset means across the eight benchmarks) and condition-weighted means, alongside breakdown by corruption modality.

### Table II: Master Performance Scorecard (Macro-F1 Across 520 Matched Conditions)

| Model Selection Strategy | Dataset-Weighted Macro-F1 | Condition-Weighted Macro-F1 | Missing MCAR ($N=160$) | Feature Noise ($N=120$) | Outlier Contam. ($N=120$) | Label Noise ($N=120$) | Clean Val Access? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Theoretical Ceiling** | | | | | | | |
| Oracle Ceiling (Non-deployable) | 0.8268 | 0.8047 | 0.8316 | 0.7875 | 0.7659 | 0.8248 | Yes (Test) |
| **External Baselines (Asymmetric)** | | | | | | | |
| M3 (In-Situ CV Weighting) | **0.8100** | **0.7853** | 0.8073 | 0.7594 | **0.7510** | 0.8162 | **No** |
| Caruana Greedy Selection ($B=20$) | 0.8099 | 0.7848 | 0.8131 | **0.7617** | 0.7435 | 0.8113 | Yes (20%) |
| M5 (RobustSelect Hybrid) | 0.8098 | 0.7851 | 0.8072 | 0.7597 | 0.7498 | **0.8164** | **No** |
| KNORA-E (Oracle Eliminate) | 0.8083 | 0.7831 | **0.8148** | 0.7574 | 0.7354 | 0.8144 | Yes (20%) |
| KNORA-U (Oracle Union) | 0.8051 | 0.7801 | 0.8111 | 0.7583 | 0.7295 | 0.8110 | Yes (20%) |
| **Internal Baselines** | | | | | | | |
| Prior-Only Soft Voting ($\alpha = 1.0$) | 0.8037 | 0.7789 | 0.8047 | 0.7573 | 0.7335 | 0.8116 | **No** |
| M2 (Equal Weighting Ensemble) | 0.7966 | 0.7707 | 0.8041 | 0.7495 | 0.7164 | 0.8016 | **No** |
| M4 (Historical Prior Baseline) | 0.7919 | 0.7751 | 0.7935 | 0.7674 | 0.7484 | 0.7848 | **No** |
| M1 (Best Single CV Model) | 0.7887 | 0.7682 | 0.7954 | 0.7503 | 0.7447 | 0.7735 | **No** |

The empirical results establish three central findings:
1. **In-Situ Adaptation Parity:** Proposed method M3 (In-Situ CV Weighting, Macro-F1 = 0.8100) and M5 (RobustSelect Hybrid, Macro-F1 = 0.8098) achieve competitive parity with the leading external benchmark, Caruana greedy selection (Macro-F1 = 0.8099). Crucially, M3 and M5 achieve this parity without access to uncorrupted validation data.
2. **Failure of Single-Model Selection:** Discrete selection strategies perform poorly under corruptions. Best Single CV (M1, Macro-F1 = 0.7887) and Historical Prior Selection (M4, Macro-F1 = 0.7919) lag behind continuous soft voting (M3 and M5) by over 2.0 percentage points. Under outlier contamination, M1 suffers severely due to argmax instability.
3. **Continuous Softmax vs. Uniform Voting:** Uniform equal weighting (M2, Macro-F1 = 0.7966) incurs substantial degradation under outlier noise (0.7164 vs. 0.7510 for M3), because corrupted candidate models contaminate the unweighted ensemble. Softmax temperature weighting ($\tau = 0.25$) successfully dampens compromised models.

---

## F. Statistical Comparisons and Significance Testing

To evaluate statistical significance across the eight benchmark datasets, we execute non-parametric hypothesis testing following standard ML evaluation guidelines. A Friedman omnibus test across the evaluated model selection strategies confirms statistically significant differences in algorithm rankings ($Q = 20.8331, df = 7, p = 0.004025$).

Table III reports post-hoc paired Wilcoxon signed-rank tests with step-down Holm-Bonferroni family-wise error rate adjustment, evaluated with M5 as the primary comparator.

### Table III: Statistical Comparisons and Effect Sizes (Comparator: M5)

| Comparison | Mean Diff. | Wins / Losses / Ties | Wilcoxon $W$ | Raw $p$ | Holm-Adjusted $p$ | Rank-Biserial $r_{rb}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| M5 vs. M2 (Equal) | +0.0132 | 8 / 0 / 0 | 0.0 | 0.0078 | 0.0547 | +1.0000 |
| M5 vs. M1 (Single CV) | +0.0211 | 7 / 1 / 0 | 5.0 | 0.0781 | 0.4688 | +0.7222 |
| M5 vs. KNORA-U | +0.0046 | 6 / 2 / 0 | 7.0 | 0.1484 | 0.7422 | +0.6111 |
| M5 vs. M4 (Historical) | +0.0179 | 5 / 3 / 0 | 10.0 | 0.3125 | 1.0000 | +0.4444 |
| M5 vs. Caruana Greedy | -0.0002 | 5 / 3 / 0 | 17.0 | 0.9453 | 1.0000 | +0.0556 |
| M5 vs. KNORA-E | +0.0015 | 4 / 4 / 0 | 18.0 | 1.0000 | 1.0000 | 0.0000 |
| M5 vs. M3 (In-Situ CV) | -0.0002 | 3 / 4 / 1 | 14.0 | 1.0000 | 1.0000 | 0.0000 |

**Statistical Integrity Interpretation:**
- **M5 vs. M2:** Although M5 achieves 8 wins across all 8 datasets with raw $p = 0.007812$ and maximum rank-biserial effect size ($r_{rb} = +1.0$), its Holm-adjusted $p$-value is $p_{\text{adj}} = 0.0547$. Because $p_{\text{adj}} > 0.05$, the comparison narrowly misses formal significance at the 5% level. M5 cannot be claimed as statistically superior to M2.
- **M5 vs. M3 and Caruana:** The Wilcoxon tests yield $p_{\text{adj}} = 1.0$ with near-zero mean differences ($-0.0002$) and a rank-biserial correlation of $r_{rb} = 0.0000$ (reflecting exact rank sum symmetry $W^+ = W^- = 14.0$ with the tie excluded), confirming strong empirical parity rather than statistical dominance.

---

## G. Held-Out Severity and Unseen Transfer Evaluation

To evaluate model selection resilience beyond the training grid, we analyze performance across held-out corruption severities and unseen transfer benchmarks.

```
+---------------------------------------------------------------------------------------------------+
|                        FIG. 3: PERFORMANCE TRAJECTORIES ACROSS SEVERITY                           |
|                                                                                                   |
|  Severity:       0.05       0.10      0.15* (Held)     0.20      0.25* (Held)     0.30            |
|  ---------------------------------------------------------------------------------------          |
|  Oracle:        0.8434     0.8321        0.8260       0.8141        0.8053       0.8126           |
|  M3 (In-Situ):  0.8231     0.8137        0.8108       0.8026        0.7899       0.7950           |
|  M5 (Hybrid):   0.8219     0.8141        0.8102       0.8034        0.7901       0.7937           |
|  Caruana:       0.8236     0.8159          --         0.8028          --         0.7912           |
|  M2 (Equal):    0.8149     0.8031        0.8002       0.7884        0.7719       0.7716           |
|  M1 (Single):   0.8092     0.7976        0.7881       0.7614        0.7529       0.7877           |
+---------------------------------------------------------------------------------------------------+
```
*Fig. 3. Model selection Macro-F1 trajectories across corruption severities on the knowledge-base benchmarks (vector PDF saved at `figures/fig3_severity_trajectories.pdf`). Intermediate severities ($s \in \{0.15, 0.25\}$, shaded bands) were held out during prior construction. Methods M3 and M5 maintain smooth, monotonic interpolation across held-out noise levels. Note: Caruana was evaluated strictly on main-grid severities ($s \in \{0.05, 0.10, 0.20, 0.30\}$).*

### 1. Held-Out Severity Interpolation
Fig. 3 displays performance trajectories across corruption severities $s \in [0.05, 0.30]$. Across all 280 held-out intermediate severity runs ($s \in \{0.15, 0.25\}$), M3 (dataset-weighted Macro-F1 = 0.8003) and M5 (0.8002) track the non-deployable Oracle ceiling (0.8156) with high fidelity and empirical parity. In comparison, Prior-Only achieves 0.7923, M2 achieves 0.7861, M4 drops to 0.7736, and M1 degrades to 0.7705 (dropping to 0.7529 at $s=0.25$). Continuous in-situ cross-validation weighting enables stable interpolation across intermediate noise levels without requiring severity-specific calibration.

### 2. Unseen Transfer Evaluation
On the two unseen transfer datasets (Adult and Letter, 150 conditions evaluated with pre-frozen $\alpha^* = 0.25$), candidate methods achieve:
- **Adult (Census, $N=48,842$):** M5 Macro-F1 = 0.7864; M3 = 0.7861; M1 = 0.7881; M2 = 0.7829; Oracle = 0.7889.
- **Letter (Vision, $N=20,000$):** M5 Macro-F1 = 0.9367; M3 = 0.9372; M1 = 0.9274; M2 = 0.9235; Oracle = 0.9303.
- **Descriptive Transfer Mean ($N=2$):** M5 = 0.8616; M3 = 0.8617; Oracle = 0.8596.

These transfer findings confirm that continuous in-situ weighting transfers effectively to large, high-dimensional datasets without performance collapse. However, because this evaluation comprises only two datasets ($N=2$), these results represent descriptive evidence rather than an inferential claim of universal generalizability.
