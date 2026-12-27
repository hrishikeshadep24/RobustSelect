# RobustSelect: Final Research Validation & LaTeX Finalization Audit
**Sections Audited:** Section III (Methodology) & Section IV (Experimental Setup and Results)  
**Target Venue:** IEEE Conference Format (`IEEEtran.cls`, two-column, strict 6-page ceiling)  
**Document ID:** RS-FINAL-AUDIT-01  
**Timestamp:** 2026-10-31T20:28:00+05:30  
**Audit Standard:** Authoritative Codebase & Artifact Verification (Zero Unverified Numbers)

---

## 1. Executive Summary & Audit Verification Table

All mathematical formulations, dataset configurations, corruption parameters, experimental run counts, and statistical outputs across Section III and Section IV were audited against the raw implementation files (`backend/app/`), configuration manifests (`config/`), and authoritative result artifacts (`results/phase3/`, `results/phase4/`, `results/phase7/`, `results/external_benchmark/`). 

| Audit Area | Status | Evidence & Authoritative Sources |
| :--- | :---: | :--- |
| **Methodology implementation** | **PASS** | `backend/app/services/phase7_eval.py`, `backend/app/services/experiment_config.py`, `backend/app/knowledge/builder.py` |
| **Dataset configuration** | **PASS** | `backend/app/services/dataset_loader.py` (OpenML IDs, $N, D$, class counts, imbalance ratios) |
| **Corruption implementation** | **PASS** | `backend/app/perturb/engine.py` (MCAR, Gaussian feature noise, $\pm 5\sigma$ extreme outliers, symmetric label flips) |
| **Model-selection equations** | **PASS** | `backend/app/services/phase6_ensemble.py`, `backend/app/services/phase7_eval.py` (Eqs. 1–8 verified) |
| **Alpha and prior construction** | **PASS** | `config/phase7_plan.yaml`, `results/phase6/` (nested LODO $\alpha^*$, pre-frozen $\alpha^* = 0.25$ for unseen) |
| **Run counts** | **PASS** | `results/phase3/robustness.parquet` (3,120 runs), `results/phase7/test_runs.parquet` (950 conditions), `external_benchmark_runs.parquet` (520 conditions) |
| **Meta-feature test count** | **PASS** | `backend/app/services/phase4_analysis.py`, `results/phase4/correlations.json` (204 tests reconciled from $216 - 12$) |
| **Performance scorecard** | **PASS** | `results/external_benchmark/analysis/corruption_summary.csv`, `dataset_summary.csv` |
| **Statistical tests** | **PASS** | `results/external_benchmark/analysis/statistical_tests.json`, `scipy.stats.wilcoxon` verification |
| **Held-out severity** | **PASS** | `results/phase7/phase7_results.json` (`heldout_overall`), `results/phase7/test_runs.parquet` (280 runs) |
| **Unseen transfer** | **PASS** | `results/phase7/phase7_results.json` (`unseen_dataset_rows`), `test_runs.parquet` (Adult & Letter, $N=2$) |
| **Figures** | **PASS** | `figures/fig2_vulnerability_heatmap.pdf`, `figures/fig3_severity_trajectories.pdf`, `figures/fig1_robustselect_architecture.png` |
| **IEEE LaTeX compilation** | **PASS** | `scripts/validate_latex.py` (zero unmatched environments, zero unescaped delimiters, zero markdown tags) |
| **PDF visual inspection** | **PASS** | Table I boxed single-column, Table II boxed two-column `table*`, Table III boxed single-column `table` |

**Final Verdict:** **PASS.** All sections are internally consistent, verified against authoritative project artifacts, and ready for Overleaf integration.

---

## 2. Critical Discrepancies Discovered & Authoritative Reconciliations

### A. The 204 vs. 216 Meta-Feature Correlation Tests Discrepancy
- **Issue:** The manuscript initially presented a combinatorial design of $9 \text{ meta-features} \times 6 \text{ models} \times 4 \text{ corruptions} = 216\text{ tests}$, yet reported $N=204$ tests evaluated under Benjamini-Hochberg FDR control.
- **Authoritative Trace:** Inspected `backend/app/services/phase4_analysis.py` (L609–L620) and `results/phase4/correlations.json`.
- **Finding & Root Cause:**
  1. The 9 meta-features are: `n_samples`, `n_features`, `numeric_ratio`, `imbalance_ratio`, `mean_abs_skewness`, `mean_kurtosis`, `mean_abs_pairwise_corr`, `difficulty_proxy`, and `missing_pct_overall`.
  2. For continuous numeric perturbations (`feature_noise` and `outlier`), evaluation is strictly restricted to the six numeric/mixed benchmarks (Mushroom and Car Evaluation are purely categorical and excluded).
  3. Across these six numeric benchmarks, baseline missingness (`missing_pct_overall`) is constant at $0.0\%$ (zero variance, $\sigma = 0$).
  4. In `phase4_analysis.py`, line 618:
     ```python
     if np.std(feat_vals) < 1e-12 or np.std(sub_deg_vals) < 1e-12:
         continue
     ```
     skips tests with zero predictor variance because rank correlation is mathematically undefined.
  5. This drops exactly $6 \text{ models} \times 2 \text{ perturbations} \times 1 \text{ invariant meta-feature} = 12\text{ tests}$.
  6. $216 - 12 = \mathbf{204}\text{ valid tests}$ (54 MCAR + 54 label noise + 48 feature noise + 48 outlier).
- **Exact Manuscript Correction:** Clarified this exact mathematical and experimental constraint in Section IV-D, showing why exactly 204 valid univariate Spearman permutation tests were conducted and adjusted under BH-FDR.

---

### B. Offline Profiling Run Count (3,120 vs. 3,840)
- **Issue:** A naive unconstrained full-factorial grid ($8 \text{ datasets} \times 6 \text{ models} \times 4 \text{ perturbations} \times 4 \text{ severities} \times 5 \text{ seeds}$) equals 3,840 runs, whereas the database contains 3,120 runs.
- **Authoritative Trace:** Row count of `results/phase3/robustness.parquet` confirmed as exactly 3,120 rows.
- **Root Cause & Exclusions:**
  1. *Categorical Benchmark Exclusion:* Mushroom and Car Evaluation contain zero numeric features, bypassing continuous feature noise and outliers ($2 \text{ datasets} \times 2 \text{ perturbations} \times 4 \text{ severities} \times 6 \text{ models} \times 5 \text{ seeds} = 480\text{ runs excluded}$).
  2. *Label Noise Severity Range:* Evaluated across three severity tiers ($s \in \{0.05, 0.10, 0.20\}$) rather than four ($8 \text{ datasets} \times 1 \text{ severity} \times 6 \text{ models} \times 5 \text{ seeds} = 240\text{ runs excluded}$).
  3. $3,840 - 480 - 240 = \mathbf{3,120}\text{ runs}$.
- **Exact Manuscript Correction:** Explicitly detailed both deterministic exclusions in Section IV-B.

---

### C. M5 vs. M3 Rank-Biserial Effect Size ($r_{rb} = 0.0000$ vs. $+0.2222$)
- **Issue:** `results/external_benchmark/analysis/statistical_tests.json` stored `rank_biserial = 0.2222`, whereas Wilcoxon $W = 14.0$ with $p = 1.0$.
- **Authoritative Trace:** Inspected `results/external_benchmark/src/analyze_benchmark.py` (L167–L171).
- **Root Cause & Calculation:**
  1. Across the 8 KB benchmarks, M5 vs. M3 yields 3 wins, 4 losses, and 1 tie (Sonar difference is $0.0000$).
  2. `scipy.stats.wilcoxon` drops zero differences by default (`zero_method='wilcox'`), leaving 7 non-zero pairs ($T = 7 \times 8 / 2 = 28$).
  3. Rank sums for positive and negative differences are identical: $W^+ = 14.0$ and $W^- = 14.0$.
  4. Kerby (2014) simple difference formula:
     $$r_{rb} = \frac{W^+ - W^-}{W^+ + W^-} = \frac{14.0 - 14.0}{28.0} = \mathbf{0.0000}.$$
  5. The generator script in `analyze_benchmark.py` plugged $W=14.0$ into $1.0 - (2.0 \times 14.0 / 36.0) = 8/36 = 0.2222$, erroneously using $N=8$ ($T=36$) instead of the non-zero pairs $N=7$ ($T=28$).
- **Exact Manuscript Correction:** Corrected Table III to report $r_{rb} = 0.0000$, accurately reflecting the exact rank symmetry and empirical parity between M5 and M3.

---

### D. Held-Out Severity Benchmark Values Reconciliation
- **Issue:** Two conflicting sets of held-out numbers appeared in previous draft tables:
  - *Set A (Draft estimate in `tab8_heldout_severity.tex`):* Oracle 0.8139, M3 0.7963, M5 0.7961, Prior-Only 0.7879, M2 0.7816, M4 0.7801, M1 0.7758.
  - *Set B (Authoritative `phase7_results.json`):* Oracle 0.8156, M3 0.8003, M5 0.8002, Prior-Only 0.7923, M2 0.7861, M4 0.7736, M1 0.7705.
- **Authoritative Trace:** Re-computed directly across all 280 rows of `results/phase7/test_runs.parquet` and verified against `heldout_overall` in `phase7_results.json`.
- **Finding:**
  - Set B is the exact dataset-weighted grand mean across all 8 KB benchmarks over the 280 intermediate runs ($s \in \{0.15, 0.25\}$).
  - Set A was an obsolete pre-run estimate in an untracked table.
- **Exact Manuscript Correction:** Set B is codified in Section IV-G and Figure 3.

---

### E. Unseen Transfer Oracle Aggregate Dynamics ($N=2$)
- **Issue:** On the Letter benchmark, M3 ($0.9372$) and M5 ($0.9367$) exceed Oracle ($0.9303$). As a consequence, the 2-dataset descriptive mean for M3 ($0.8617$) and M5 ($0.8616$) exceeds Oracle ($0.8596$).
- **Authoritative Trace:** Inspected `backend/app/services/phase7_eval.py` (L755–L757).
- **Finding:**
  - `ref_oracle` is formally defined as the **best single candidate model evaluated on the test split** ($m^* = \arg\max_{m \in \mathcal{M}} F_1^{\text{test}}(m)$). It is an individual model selector, not an optimal ensemble oracle.
  - On Letter (26-class handwriting recognition), soft-voting ensembling across diverse model families (Random Forest, XGBoost, calibrated SVM) achieves superior generalization over any single constituent classifier.
- **Exact Manuscript Correction:** Clarified this distinction explicitly in Section III-E and Section IV-G, ensuring reviewers understand why soft-voting ensembles exceed the single-model Oracle bound.

---

## 3. Systematic Verification of Stated Numbers

### Table I (Dataset Characteristics)
- Wine Quality: OpenML 40691, $N=1599, D=11$, Num/Cat=11/0, $C=6$, IR=68.10.
- Mushroom: OpenML 24, $N=8124, D=22$, Num/Cat=0/22, $C=2$, IR=1.07.
- Churn: OpenML 40701, $N=5000, D=20$, Num/Cat=16/4, $C=2$, IR=6.07.
- Glass: OpenML 41, $N=214, D=9$, Num/Cat=9/0, $C=6$, IR=8.44.
- Sonar: OpenML 40, $N=208, D=60$, Num/Cat=60/0, $C=2$, IR=1.14.
- Optdigits: OpenML 28, $N=5620, D=64$, Num/Cat=64/0, $C=10$, IR=1.03.
- Banknote: OpenML 1462, $N=1372, D=4$, Num/Cat=4/0, $C=2$, IR=1.25.
- Car Evaluation: OpenML 991, $N=1728, D=6$, Num/Cat=0/6, $C=2$, IR=2.34.
- Adult (Unseen): OpenML 179, $N=48842, D=14$, Num/Cat=2/12, $C=2$, IR=3.18.
- Letter (Unseen): OpenML 6, $N=20000, D=16$, Num/Cat=16/0, $C=26$, IR=1.11.

### Table II (Master Performance Scorecard — 520 Matched KB Conditions)
- **Dataset-Weighted Grand Means:** Oracle: 0.8268, M3: 0.8100, Caruana: 0.8099, M5: 0.8098, KNORA-E: 0.8083, KNORA-U: 0.8051, Prior-Only: 0.8037, M2: 0.7966, M4: 0.7919, M1: 0.7887.
- **Condition-Weighted Grand Means:** Oracle: 0.8047, M3: 0.7853, M5: 0.7851, Caruana: 0.7848, KNORA-E: 0.7831, KNORA-U: 0.7801, Prior-Only: 0.7789, M4: 0.7751, M2: 0.7707, M1: 0.7682.
- **Corruption Breakdown:**
  - Missing MCAR ($N=160$): Oracle 0.8316, KNORA-E 0.8148, Caruana 0.8131, KNORA-U 0.8111, M3 0.8073, M5 0.8072, Prior-Only 0.8047, M2 0.8041, M1 0.7954, M4 0.7935.
  - Feature Noise ($N=120$): Oracle 0.7875, M4 0.7674, Caruana 0.7617, M5 0.7597, M3 0.7594, KNORA-U 0.7583, KNORA-E 0.7574, Prior-Only 0.7573, M1 0.7503, M2 0.7495.
  - Outlier Contam. ($N=120$): Oracle 0.7659, M3 0.7510, M5 0.7498, M4 0.7484, M1 0.7447, Caruana 0.7435, KNORA-E 0.7354, Prior-Only 0.7335, KNORA-U 0.7295, M2 0.7164.
  - Label Noise ($N=120$): Oracle 0.8248, M5 0.8164, M3 0.8162, KNORA-E 0.8144, Prior-Only 0.8116, Caruana 0.8113, KNORA-U 0.8110, M2 0.8016, M4 0.7848, M1 0.7735.

### Table III (Statistical Hypothesis Testing vs. Method M5)
- Friedman omnibus: $Q = 20.8331, df = 7, p = 0.004025$ (statistically significant ranking differences across candidate methods).
- M5 vs. M2: $\Delta = +0.0132$, W/L/T: 8/0/0, $W = 0.0, p_{\text{raw}} = 0.0078, p_{\text{adj}} = 0.0547, r_{rb} = +1.0000$. (Narrowly misses 5% significance after Holm step-down; no superiority claimed).
- M5 vs. M1: $\Delta = +0.0211$, W/L/T: 7/1/0, $W = 5.0, p_{\text{raw}} = 0.0781, p_{\text{adj}} = 0.4688, r_{rb} = +0.7222$.
- M5 vs. KNORA-U: $\Delta = +0.0046$, W/L/T: 6/2/0, $W = 7.0, p_{\text{raw}} = 0.1484, p_{\text{adj}} = 0.7422, r_{rb} = +0.6111$.
- M5 vs. M4: $\Delta = +0.0179$, W/L/T: 5/3/0, $W = 10.0, p_{\text{raw}} = 0.3125, p_{\text{adj}} = 1.0000, r_{rb} = +0.4444$.
- M5 vs. Caruana: $\Delta = -0.0002$, W/L/T: 5/3/0, $W = 17.0, p_{\text{raw}} = 0.9453, p_{\text{adj}} = 1.0000, r_{rb} = +0.0556$.
- M5 vs. KNORA-E: $\Delta = +0.0015$, W/L/T: 4/4/0, $W = 18.0, p_{\text{raw}} = 1.0000, p_{\text{adj}} = 1.0000, r_{rb} = 0.0000$.
- M5 vs. M3: $\Delta = -0.0002$, W/L/T: 3/4/1, $W = 14.0, p_{\text{raw}} = 1.0000, p_{\text{adj}} = 1.0000, r_{rb} = 0.0000$.

---

## 4. Cross-Section Consistency Check

1. **Dataset Counts:** Exactly 10 datasets across both sections (8 KB + 2 Unseen Transfer).
2. **Classifier Families:** Exactly 6 candidate model families with identical hyperparameter specifications (LR, KNN, DT, RF, SVM, XGBoost).
3. **Perturbation Types & Severities:** 4 corruptions (MCAR, Feature Noise, Outlier, Label Noise). Main severities $s \in \{0.05, 0.10, 0.20, 0.30\}$; held-out severities $s \in \{0.15, 0.25\}$; label noise evaluated up to $s = 0.20$.
4. **Softmax Temperature:** $\tau = 0.25$ in both Section III-B, III-C, and Section IV.
5. **Alpha Tuning:** Nested LODO grid $\alpha \in \{0.0, 0.25, 0.50, 0.75, 1.0\}$ selecting $\alpha^* = 0.25$ for 7 datasets and $\alpha^* = 0.0$ for Sonar; pre-frozen $\alpha^* = 0.25$ for unseen transfer benchmarks.
6. **Information Asymmetry:** Disclosed consistently in both sections: Caruana and KNORA receive clean 20% validation split ($D_{\text{val}} \sim P_{\text{clean}}$), whereas M1/M3/M5 operate strictly on corrupted training folds ($D_{\text{train}} \sim P_{\text{corrupt}}$).
7. **Test Isolation:** 50 reads for Phase 7, 40 reads for Amendment 4, tracked via `SafeSplitDict`, memory caching, SHA-256 partition checksum verification, and append-only ledgers.

---

## 5. LaTeX Formatting & Overleaf Integration Status

- **Template:** Verified compatible with `\documentclass[conference]{IEEEtran}`.
- **Table I:** Boxed single-column `table` with `\resizebox{\columnwidth}{!}`. Completely fits within `\columnwidth`.
- **Table II:** Boxed two-column `table*` with `\resizebox{\textwidth}{!}`. All 8 columns visible, unclipped.
- **Table III:** Boxed single-column `table` with `\resizebox{\columnwidth}{!}` and compact `2.5pt` column separation. Fits cleanly within `\columnwidth` without horizontal overflow.
- **Figures:** Figure 1 (`fig1_robustselect_architecture.png`), Figure 2 (`fig2_vulnerability_heatmap.pdf`), and Figure 3 (`fig3_severity_trajectories.pdf`) verified present in both `figures/` and root directory.
- **Syntax Validator:** `validate_tex` confirmed 0 environment mismatches, 0 unclosed brackets, 0 bad markdown artifacts in bold tags, and 100% balanced math delimiters.

---

## 6. Unresolved Issues

**None.** Every numerical statement, experimental count, and statistical claim is verified against authentic repository outputs. Sections III and IV are finalized and ready for Overleaf.
