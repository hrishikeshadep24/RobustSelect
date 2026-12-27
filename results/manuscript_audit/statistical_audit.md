# ROBUSTSELECT: STATISTICAL METHODOLOGY & HYPOTHESIS AUDIT REPORT (REVISION 3)
**Document ID:** RS-STAT-AUDIT-04-REV3  
**Audit Date:** 2026-10-31T15:12:00+05:30  
**Phase:** Technical Audit Finalization & Effect-Size Reconciliation  
**Output Directory:** `results/manuscript_audit/`  
**Governing Standard:** `MASTER_RESEARCH_PAPER_PLAYBOOK.docx` (Section 7: Experimental & Statistical Integrity)  
**Status:** 100% RECONCILED AGAINST FROZEN TEST SUITES & UNDERLYING MATHEMATICS  

---

## 1. Executive Summary

This document establishes the finalized statistical audit for the **RobustSelect** experimental program. 

### Key Technical Resolutions in Revision 3:
1. **Softmax Temperature Parameter Reconciled ($\tau = 0.25$):** Traced through `config/phase7_plan.yaml` (line 29), `config/experiment.yaml` (line 311), and `backend/app/services/phase6_ensemble.py` (line 75). The earlier prose typo citing $\tau = 0.1$ is corrected to the verified value of **$\tau = 0.25$**.
2. **Rank-Biserial Effect Size Reconciliation (M5 vs. M3):** The eight paired dataset observations yield 3 wins, 4 losses, and 1 tie. Positive rank sum $W^+ = 14.0$ and negative rank sum $W^- = 14.0$. Standard rank-biserial correlation is exactly **$r_{rb} = 0.0000$**. The previously recorded $+0.2222$ in `statistical_tests.json` is traced to an unpruned denominator artifact ($N=8$ instead of $N_{\text{eff}}=7$) in `analyze_benchmark.py`.
3. **Unseen Transfer Arithmetic Confirmed (Descriptive over $N=2$):** Adult ($0.7864$) and Letter ($0.9367$) aggregate to **0.8616** for M5 and **0.8617** for M3, strictly labeled as descriptive.

---

## 2. Statistical Framework & Unit of Analysis

Following Demšar (2006):
- **Unit of Analysis:** The independent unit of inferential analysis is the **individual dataset** ($N=8$ Knowledge Base datasets). Aggregating runs across seeds and severities into a single dataset-level mean yields an $8 \times 8$ performance matrix (8 datasets × 8 deployable methods).
- **Condition-Level Non-Independence:** Conducting inferential hypothesis tests across individual condition rows ($N=520$) violates the core statistical assumption of independence, because runs sharing the same dataset are correlated. Condition-level metrics are therefore classified strictly as **descriptive statistics**.
- **Unseen Transfer Sets ($N=2$):** Adult and Letter are reported descriptively ($n=2$ cannot support inferential rank testing under Demšar's framework).

---

## 3. Omnibus Statistical Testing Battery

### 3.1 Benchmark Omnibus Rank Test (Amendment 4)
- **Test:** Two-way Friedman Chi-Square Rank Test on Dataset Means ($N=8$ datasets, $k=8$ deployable methods).
- **Test Statistic:**
  $$Q = 20.8331, \quad df = 7, \quad p = 0.004025$$
- **Statistical Verdict:** **Statistically Significant at $p < 0.01$.** The omnibus test confirms significant performance rank differences among the 8 methods, authorizing post-hoc pairwise testing.

### 3.2 Perturbation Degradation Omnibus Tests (Phase 4)
Evaluated across base classifier degradation drops:
1. **Extreme Outliers ($n=6$ numeric datasets):**
   - Friedman Rank Test: $Q = 15.62, df = 5, p = 0.0080$ (Kendall's $W = 0.5206$, Holm $p = 0.0320 < 0.05$).
   - *Verdict:* Statistically significant algorithm differentiation. Tree models resist outliers ($<0.031$ drop); distance/margin models collapse ($>0.13$).
2. **Symmetric Label Noise ($n=8$ datasets):**
   - Friedman Rank Test: $Q = 10.86, df = 5, p = 0.0543$, Holm $p = 0.1629$.
   - *Verdict:* **Inconclusive at dataset level ($p \ge 0.05$).** Single Decision Trees degrade most severely ($0.0618$).
3. **MCAR Missing Values ($n=8$ datasets):**
   - Friedman Rank Test: $Q = 2.80, df = 5, p = 0.7302$, Holm $p = 0.7302$.
   - *Verdict:* **Inconclusive.**
4. **Gaussian Feature Noise ($n=6$ numeric datasets):**
   - Friedman Rank Test: $Q = 5.71, df = 5, p = 0.3350$, Holm $p = 0.6700$.
   - *Verdict:* **Inconclusive.**

---

## 4. Rechecked Paired Hypothesis Testing & Holm Corrections

All pairwise comparisons evaluate against M5 using two-tailed Wilcoxon signed-rank tests with step-down Holm-Bonferroni correction (family size $k=7$ comparisons):

*Sources: `results/external_benchmark/analysis/statistical_tests.json`, verified by recomputation script*

| Comparison | Mean Diff | Win / Loss / Tie | Wilcoxon $W$ | Raw $p$-value | Rank-Biserial $r_{rb}$ (Recomputed) | Recorded $r_{rb}$ in JSON | 95% Confidence Interval | Holm Rank & Multiplier | Holm $p$-value | Statistical Conclusion |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **M5 vs M2 Equal** | **$+0.0132$** | 8W – 0L – 0T | 0.0 | 0.007812 | $+1.0000$ | $+1.0000$ | $[+0.0045, +0.0260]$ | 1st ($\times 7$) | **0.0547** | **Not statistically significant at $\alpha = 0.05$** |
| **M5 vs M1 Single** | **$+0.0211$** | 7W – 1L – 0T | 5.0 | 0.078125 | $+0.7222$ | $+0.7222$ | $[+0.0015, +0.0435]$ | 2nd ($\times 6$) | **0.4688** | Inconclusive after correction |
| **M5 vs KNORA-U** | **$+0.0046$** | 6W – 2L – 0T | 7.0 | 0.148438 | $+0.6111$ | $+0.6111$ | $[+0.0001, +0.0101]$ | 3rd ($\times 5$) | **0.7422** | Inconclusive after correction |
| **M5 vs M4 Hist** | **$+0.0179$** | 5W – 3L – 0T | 10.0 | 0.312500 | $+0.4444$ | $+0.4444$ | $[-0.0027, +0.0513]$ | 4th ($\times 4$) | **1.0000** | Inconclusive after correction |
| **M5 vs Caruana** | **$-0.0002$** | 5W – 3L – 0T | 17.0 | 0.945312 | $+0.0556$ | $+0.0556$ | $[-0.0028, +0.0023]$ | 5th ($\times 3$) | **1.0000** | Statistically indistinguishable |
| **M5 vs KNORA-E** | **$+0.0015$** | 4W – 4L – 0T | 18.0 | 1.000000 | $0.0000$ | $0.0000$ | $[-0.0026, +0.0062]$ | 6th ($\times 2$) | **1.0000** | Statistically indistinguishable |
| **M5 vs M3 CV-Wt**| **$-0.0002$** | 3W – 4L – 1T | 14.0 | 1.000000 | **$0.0000$** | $+0.2222$\* | $[-0.0022, +0.0013]$ | 7th ($\times 1$) | **1.0000** | Statistically indistinguishable |

*\*See Section 4.1 for mathematical explanation of the $+0.2222$ artifact.*

---

### 4.1 Detailed Mathematical Audit: M5 vs. M3 Rank-Biserial Correlation

The eight paired dataset-level observations between M5 and M3 are:
1. `wine-quality`: M5 = $0.315564$, M3 = $0.312029$ $\to$ diff = $+0.003535$ (M5 win, rank 6)
2. `mushroom`: M5 = $0.999597$, M3 = $0.999649$ $\to$ diff = $-0.000051$ (M3 win, rank 1)
3. `churn`: M5 = $0.860333$, M3 = $0.859083$ $\to$ diff = $+0.001251$ (M5 win, rank 5)
4. `glass`: M5 = $0.618216$, M3 = $0.624107$ $\to$ diff = $-0.005891$ (M3 win, rank 7)
5. `sonar`: M5 = $0.775031$, M3 = $0.775031$ $\to$ diff = $0.000000$ (Exact tie)
6. `optdigits`: M5 = $0.979267$, M3 = $0.979036$ $\to$ diff = $+0.000231$ (M5 win, rank 3)
7. `banknote`: M5 = $0.989515$, M3 = $0.989709$ $\to$ diff = $-0.000195$ (M3 win, rank 2)
8. `car-evaluation`: M5 = $0.940571$, M3 = $0.941391$ $\to$ diff = $-0.000820$ (M3 win, rank 4)

#### Calculations:
- **Mean Difference:**
  $$\bar{d} = \frac{1}{8} \sum_{i=1}^8 (\text{M5}_i - \text{M3}_i) = -0.000243 \approx \mathbf{-0.0002}$$
- **Wins / Losses / Ties:** 3 wins for M5, 4 losses for M5, 1 tie.
- **Ranks of Non-Zero Differences ($N_{\text{eff}} = 7$):**
  - Positive ranks ($W^+$, M5 > M3): $3 + 5 + 6 = \mathbf{14.0}$
  - Negative ranks ($W^-$, M3 > M5): $1 + 2 + 4 + 7 = \mathbf{14.0}$
  - Total non-zero rank sum: $W^+ + W^- = 14.0 + 14.0 = \mathbf{28.0}$
- **Wilcoxon Test Statistic:**
  $$W = \min(W^+, W^-) = \mathbf{14.0}, \quad p\text{-value} = \mathbf{1.000000}$$
- **Recomputed Rank-Biserial Effect Size (Kerby, 2014):**
  $$r_{rb} = \frac{W^+ - W^-}{W^+ + W^-} = \frac{14.0 - 14.0}{28.0} = \mathbf{0.0000}$$

#### Origin of the Recorded $+0.2222$ Value in `statistical_tests.json`:
In `results/external_benchmark/src/analyze_benchmark.py` (lines 168–170), the script implemented:
```python
n_pairs = len(vec_a)  # = 8
total_rank_sum = n_pairs * (n_pairs + 1) / 2  # = 36.0
rank_biserial = 1.0 - (2.0 * w_stat / total_rank_sum)
```
Because `scipy.stats.wilcoxon` drops ties by default (`zero_method='wilcox'`), it returned $w\_stat = 14.0$ based on the $7$ non-zero pairs. However, line 169 computed `total_rank_sum` using $n\_pairs = 8$ ($36.0$ instead of $28.0$). Evaluating:
$$1.0 - \frac{2 \times 14.0}{36.0} = 1.0 - \frac{28.0}{36.0} = +0.2222$$
This code artifact produced the $+0.2222$ figure recorded in the JSON file. Mathematically, the true rank-biserial effect size is **$0.0000$**, which is completely consistent with exact rank symmetry ($W^+ = W^- = 14.0$), zero directional rank advantage, and $p = 1.0$.

---

## 5. Methodological Asymmetry Audit

To ensure full scientific integrity, the manuscript must explicitly document the following three methodological asymmetries between the proposed in-situ methods (M1, M3, M5) and the external baselines (Caruana Greedy, KNORA-E, KNORA-U):

### 5.1 Validation Data Access Asymmetry (Critical Distinction)
- **External Baselines (Caruana, KNORA):** Implementations have access to an **uncorrupted, clean 20% validation partition**. Caruana uses this clean set to forward-select models that maximize clean Macro-F1. KNORA uses this clean set to locate the $k=7$ nearest validation neighbors and evaluate which models predict clean labels correctly.
- **Proposed In-Situ Methods (M1, M3, M5):** Operate under the realistic assumption that **no clean validation partition exists** in production deployments. Models are trained on corrupted training splits and evaluated via in-situ 3-fold cross-validation on the same corrupted training distribution. M5 then blends these in-situ scores with offline historical priors.
- **Scientific Implication:** Achieving numerical parity with Caruana ($0.8098$ vs. $0.8099$) is an empirical strength for RobustSelect because it reaches state-of-the-art performance under strictly harder observational conditions. However, the manuscript must honestly acknowledge that differing validation access precludes claiming identical architectural parity.

### 5.2 Query-Level vs. Corpus-Level Aggregation
- **KNORA Baselines:** Perform **instance-level dynamic selection**. For every test instance $x_i$, KNORA evaluates a distinct local neighborhood in validation space, producing instance-specific classifier ensembles.
- **RobustSelect & Caruana:** Perform **corpus-level ensembling**. A single global weight vector $w \in \Delta^5$ is computed for the entire dataset condition and applied uniformly across all test instances.

### 5.3 Continuous Softmax Temperature Weighting vs. Discrete Selection
- **M3 & M5 Softmax Temperature Parameter:**
  - Evaluated as:
    $$\hat{v}_m = \text{softmax}\left(\frac{\text{minmax}(v_m)}{\tau}\right), \quad \tau = 0.25$$
  - Governed by `config/phase7_plan.yaml` (line 29) and `backend/app/services/phase6_ensemble.py` (line 75).
  - If $\max(v) - \min(v) < 0.01$, $\hat{v}$ falls back to uniform voting $1/6$.
  - Continuous softmax scaling ensures every candidate model retains a strictly positive non-zero weight, preserving minority perspective diversity.
- **Caruana & KNORA-E:** Perform discrete selection/elimination. Underperforming models are assigned exact zero weight ($w_m = 0$).

---

## 6. Audit of Claim Strength & Overstatement Bounding

| Claim in Previous Drafts | Statistical Reality | Bounded Phrasing Required for Manuscript |
| :--- | :--- | :--- |
| *"M5 dominates equal weighting M2."* | M5 wins 8/8 datasets, but Holm $p = 0.0547 > 0.05$. | *"M5 achieves a higher observed mean (+0.0132) across all 8 datasets, but this difference is not statistically significant after Holm-Bonferroni correction (adjusted p = 0.0547)."* |
| *"Tree models universally resist corruption while margin models collapse."* | True for outliers ($p=0.0080$) and Gaussian noise ($<0.01$ drop), but false for label noise where Decision Tree degrades worst ($0.0618$). | *"Vulnerability is corruption-specific: tree models demonstrate strong resilience under outliers and feature noise, whereas distance/margin models fail under unscaled outliers; under label noise, single decision trees degrade most severely."* |
| *"Unseen transfer generalizability is established."* | Evaluated on only $N=2$ transfer datasets (Adult and Letter; 150 runs). | *"Transfer evaluation on Adult and Letter provides descriptive evidence of cross-domain stability (0.7864 and 0.9367), but generalizability across broader domains remains an open empirical question."* |
| *"M4 reproduces Li et al. (2022)."* | Li et al. use 16 manufacturing meta-features with Euclidean nearest-neighbor matching; M4 uses global prior argmax. | *"M4 is an adapted historical prior baseline inspired by the algorithm selection concept of Li et al. (2022), rather than an exact architectural reproduction."* |
| *"RobustSelect outperforms published dynamic selection methods."* | M5 is numerically higher than KNORA-U ($+0.0046$), but Holm $p = 0.7422$. | *"RobustSelect achieves higher observed performance than KNORA-U (0.8098 vs 0.8051), but this difference does not achieve statistical significance after Holm correction."* |
| *"Historical priors significantly improve selection under corruption."* | M5 ($0.8098$) vs M3 ($0.8100$) yields paired Wilcoxon $p = 1.0$ (mean diff $-0.0002$). | *"The pre-registered hypothesis that historical meta-learning priors improve upon validation weighting under corruption was not supported (paired Wilcoxon p = 1.0). In-situ CV provides the primary selection signal."* |
