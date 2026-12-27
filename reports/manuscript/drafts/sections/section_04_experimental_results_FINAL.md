# Section IV: Experimental Setup and Results

### A. Experimental Datasets and Configuration
We evaluate RobustSelect across ten OpenML tabular benchmarks spanning diverse sample sizes, dimensionality, and class balance (Table I). The suite comprises eight knowledge-base (KB) datasets used for historical profiling and LODO evaluation, and two held-out transfer datasets (Adult and Letter) reserved for out-of-domain assessment.

#### Table I: Benchmark Dataset Characteristics
| Dataset | Domain | OpenML | Samples | Features | Num/Cat | Classes | Imbalance |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Knowledge-Base Benchmarks (=8$)** | | | | | | | |
| Wine Quality | Industrial | 40691 | 1,599 | 11 | 11 / 0 | 6 | 68.10 |
| Mushroom | Biology | 24 | 8,124 | 22 | 0 / 22 | 2 | 1.07 |
| Churn | Telecom | 40701 | 5,000 | 20 | 16 / 4 | 2 | 6.07 |
| Glass | Industrial | 41 | 214 | 9 | 9 / 0 | 6 | 8.44 |
| Sonar | Sensor | 40 | 208 | 60 | 60 / 0 | 2 | 1.14 |
| Optdigits | Vision | 28 | 5,620 | 64 | 64 / 0 | 10 | 1.03 |
| Banknote | Finance | 1462 | 1,372 | 4 | 4 / 0 | 2 | 1.25 |
| Car Evaluation | Telecom | 991 | 1,728 | 6 | 0 / 6 | 2 | 2.34 |
| **Unseen Transfer Benchmarks (=2$)** | | | | | | | |
| Adult | Census | 179 | 48,842 | 14 | 2 / 12 | 2 | 3.18 |
| Letter | Vision | 6 | 20,000 | 16 | 16 / 0 | 26 | 1.11 |

We consider four canonical data quality perturbations: (1) Missing Completely at Random (MCAR); (2) Additive Gaussian feature noise ($\mu = 0, \sigma = \sigma_{\\text{feat}}$) applied to fraction $ of numeric cells; (3) Outlier contamination, injecting extreme values ($\mu \pm 5 \sigma_{\\text{feat}}$) into fraction $ of numeric cells; and (4) Symmetric label noise, uniformly flipping true targets on fraction $ of training instances. Numeric perturbations bypass purely categorical benchmarks (Mushroom, Car Evaluation). Main experimental severities span  \in \{0.05, 0.10, 0.20, 0.30\}$, while intermediate severities  \in \{0.15, 0.25\}$ are held out to test interpolation. All evaluations repeat across five random seeds (42, 123, 456, 789, 1001) using Macro-F1.

### B. Experimental Protocol and Scope Separation
The experimental campaign enforces strict separation across three scopes: (1) **Offline Profiling (3,120 runs):** profiles candidate models across 8 KB datasets, 4 perturbations, up to 4 severities, and 5 seeds. From an unconstrained full factorial design ( 	imes 6 	imes 4 	imes 4 	imes 5 = 3,840$), the actual database contains exactly 3,120 runs because numeric corruptions are excluded on categorical datasets (saving 480 runs) and label noise evaluates three severity tiers ( \le 0.20$, saving 240 runs); (2) **Phase 7 Evaluation (950 conditions):** comprises 520 main KB conditions ( \in \{0.05, 0.10, 0.20, 0.30\}$), 280 held-out severity conditions ( \in \{0.15, 0.25\}$), and 150 unseen transfer conditions (Adult, Letter); and (3) **Amendment 4 Matched Benchmark (520 conditions):** evaluates external baselines (Caruana, KNORA) against RobustSelect on identical main KB splits. During deployment, models train strictly on corrupted folds ({\\text{train}} \sim P_{\\text{corrupt}}$) with preprocessing fitted in-fold. External baselines access an uncorrupted 20% validation split ({\\text{val}} \sim P_{\\text{clean}}$), introducing an informational asymmetry favoring the baselines.

### C. Algorithmic Vulnerabilities and Meta-Features
Fig. 2 illustrates empirical degradation across classifier families and corruptions. Under outlier contamination, distance- and margin-sensitive classifiers suffer catastrophic degradation: KNN ($\Delta = 0.1470$), SVM ($\Delta = 0.1329$), and LR ($\Delta = 0.1122$). Conversely, tree ensembles display strong resistance: XGBoost ($\Delta = 0.0195$), DT ($\Delta = 0.0262$), and RF ($\Delta = 0.0309$), as recursive partitioning is invariant to extreme monotonic scaling. Under label noise, Decision Trees incur the steepest decline ($\Delta = 0.0619$), whereas calibrated SVM ($\Delta = 0.0239$) and RF ($\Delta = 0.0241$) remain comparatively stable. MCAR missingness induces modest, uniform degradation ($\Delta \in [0.0119, 0.0267]$) across models under median/mode imputation. Because no single classifier family dominates across perturbations, model selection must adapt dynamically to active noise.

To assess whether static dataset meta-features predict corruption vulnerability, we executed 204 valid univariate Spearman rank correlation tests (excluding 12 zero-variance continuous tests on purely categorical data) with Benjamini-Hochberg FDR control. Strikingly, 203 of 204 tests yielded {\\text{adj}} > 0.80$. Only a single exploratory association survived FDR control: RF degradation under label noise correlated with class imbalance ratio ($ho = 1.0$). For  = 8$ datasets, exact enumeration over all ! = 40,320$ permutations yields {\\text{exact}} = 2 / 40,320 = 4.96 	imes 10^{-5}$ ({\\text{adj}} = 0.0102$). However, jackknife testing confirmed this association is driven by Wine Quality\'s extreme imbalance ($\\text{IR} = 68.10$). A Mantel matrix permutation test between meta-feature distances and empirical degradation revealed no significant correlation ( = -0.2117, p = 0.4239$). Within these eight benchmarks, dataset summary statistics do not reliably predict degradation, motivating active in-situ adaptation.

#### Table II: Master Performance Scorecard: Macro-F1 Across 520 Matched Knowledge-Base Conditions
| Model Selection Strategy | Dataset-Weighted Macro-F1 (Grand) | Condition-Weighted Macro-F1 (Grand) | Missing MCAR (=160$) | Feature Noise (=120$) | Outlier Contam. (=120$) | Label Noise (=120$) | Clean Val Access? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Theoretical Upper Bound** | | | | | | | |
| Oracle Ceiling (Non-deployable) | 0.8268 | 0.8047 | 0.8316 | 0.7875 | 0.7659 | 0.8248 | Yes (Test) |
| **External Baselines (Methodological Asymmetry)** | | | | | | | |
| M3 (In-Situ CV Weighting) | **0.8100** | **0.7853** | 0.8073 | 0.7594 | **0.7510** | 0.8162 | **No** |
| Caruana Greedy Selection (=20$) [8] | 0.8099 | 0.7848 | 0.8131 | **0.7617** | 0.7435 | 0.8113 | Yes (20%) |
| M5 (RobustSelect Hybrid) | 0.8098 | 0.7851 | 0.8072 | 0.7597 | 0.7498 | **0.8164** | **No** |
| KNORA-E (Oracle Eliminate) [17], [16] | 0.8083 | 0.7831 | **0.8148** | 0.7574 | 0.7354 | 0.8144 | Yes (20%) |
| KNORA-U (Oracle Union) [17], [16] | 0.8051 | 0.7801 | 0.8111 | 0.7583 | 0.7295 | 0.8110 | Yes (20%) |
| **Internal Baselines** | | | | | | | |
| Prior-Only Soft Voting ($\\alpha = 1.0$) | 0.8037 | 0.7789 | 0.8047 | 0.7573 | 0.7335 | 0.8116 | **No** |
| M2 (Equal Weighting Ensemble) | 0.7966 | 0.7707 | 0.8041 | 0.7495 | 0.7164 | 0.8016 | **No** |
| M4 (Historical Prior Baseline) [20] | 0.7919 | 0.7751 | 0.7935 | 0.7674 | 0.7484 | 0.7848 | **No** |
| M1 (Best Single CV Model) | 0.7887 | 0.7682 | 0.7954 | 0.7503 | 0.7447 | 0.7735 | **No** |

### D. Primary Benchmark and Statistical Analysis
Table II reports performance across 520 matched knowledge-base conditions. In-situ cross-validation weighting (M3, Macro-F1 = 0.8100) and hybrid weighting (M5, Macro-F1 = 0.8098) achieve competitive parity with the leading external benchmark, Caruana selection (0.8099), despite lacking clean validation data. Discrete selection strategies degrade markedly: Best Single CV (M1: 0.7887) and Historical Prior Selection (M4: 0.7919) lag behind continuous soft voting by over 1.8 percentage points due to ranking instability. Uniform equal weighting (M2: 0.7966) incurs severe degradation under outliers (0.7164 vs. 0.7510 for M3) because corrupted models contaminate the unweighted consensus. Softmax temperature weighting ($\\tau = 0.25$) dampens compromised candidates effectively.

#### Table III: Statistical Comparisons and Effect Sizes (Comparator: Method M5)
| Comparison (vs. M5) | Diff. | W/L/T | $ | Raw $ | Holm $ | {rb}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| M5 vs. M2 (Equal Weighting) | +0.0132 | 8 / 0 / 0 | 0.0 | 0.0078 | 0.0547 | +1.0000 |
| M5 vs. M1 (Best Single CV) | +0.0211 | 7 / 1 / 0 | 5.0 | 0.0781 | 0.4688 | +0.7222 |
| M5 vs. KNORA-U | +0.0046 | 6 / 2 / 0 | 7.0 | 0.1484 | 0.7422 | +0.6111 |
| M5 vs. M4 (Historical Prior) | +0.0179 | 5 / 3 / 0 | 10.0 | 0.3125 | 1.0000 | +0.4444 |
| M5 vs. Caruana Greedy Selection | -0.0002 | 5 / 3 / 0 | 17.0 | 0.9453 | 1.0000 | +0.0556 |
| M5 vs. KNORA-E | +0.0015 | 4 / 4 / 0 | 18.0 | 1.0000 | 1.0000 | 0.0000 |
| M5 vs. M3 (In-Situ CV Weighting) | -0.0002 | 3 / 4 / 1 | 14.0 | 1.0000 | 1.0000 | 0.0000 |

A Friedman omnibus test confirms significant ranking variance across paradigms ( = 20.8331, df = 7, p = 0.004025$). Post-hoc paired Wilcoxon signed-rank tests under step-down Holm-Bonferroni correction (Table III) mandate cautious interpretation. Although M5 achieves 8 wins across all 8 datasets against M2 (raw  = 0.007812, r_{rb} = +1.0$), its Holm-adjusted $-value ({\\text{adj}} = 0.0547$) narrowly misses formal significance at the 5% level. Furthermore, M5 exhibits empirical parity with M3 ({\\text{adj}} = 1.0, r_{rb} = 0.0000$) and Caruana ({\\text{adj}} = 1.0, r_{rb} = +0.0556$). These results confirm competitive parity rather than statistical superiority over in-situ weighting or external selection.

### E. Held-Out Severity and Unseen Transfer Evaluation
Across 280 held-out intermediate severity runs ( \in \{0.15, 0.25\}$, Fig. 3), M3 (0.8003) and M5 (0.8002) track the theoretical Oracle ceiling (0.8156) with high fidelity and empirical parity, outperforming M1 (0.7705) and M4 (0.7736). Continuous in-situ weighting provides stable interpolation without requiring severity-specific calibration.

On the two unseen transfer datasets (150 conditions with pre-specified $\\alpha^* = 0.25$), candidate methods achieve: Adult (=48,842$): M5 = 0.7864, M3 = 0.7861, M1 = 0.7881, Oracle = 0.7889; Letter (=20,000$): M5 = 0.9367, M3 = 0.9372, M1 = 0.9274, Oracle = 0.9303; Descriptive Transfer Mean (=2$): M5 = 0.8616, M3 = 0.8617, Oracle = 0.8596. Continuous soft voting transfers effectively without performance collapse. Because the Oracle reference is a single-model ceiling (^* = rg\\max_m F_1^{\\text{test}}(m)$), soft-voting ensembles (M3, M5) can slightly exceed it on complex multi-class tasks like Letter (0.9372 vs. 0.9303). Because this evaluation comprises only two datasets (=2$), these results represent descriptive evidence rather than an inferential claim of universal generalizability.
