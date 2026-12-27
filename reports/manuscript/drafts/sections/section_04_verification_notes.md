# RobustSelect: Section IV Numerical Verification Notes (Final Audit)

**Document ID:** RS-VERIF-RES-02  
**Timestamp:** 2026-10-31T19:32:00+05:30  
**Phase:** Section IV Final Technical Verification & Discrepancy Reconciliation  
**Author:** Research Paper Editor & System Reviewer  

---

## 1. Systematic Numerical Verification Table

| Item / Claim | Value in Paper | Source File & Location | Verified Status | Final Resolution & Reconciliation |
| :--- | :--- | :--- | :---: | :--- |
| **Offline Profiling Run Count** | 3,120 runs | `results/phase3/robustness.parquet` | **Verified & Reconciled** | An unconstrained full factorial design ($8 \text{ datasets} \times 6 \text{ models} \times 4 \text{ corruptions} \times 4 \text{ severities} \times 5 \text{ seeds}$) equals 3,840 runs. The database contains exactly **3,120 runs** because: (1) numeric corruptions (feature noise and outliers) cannot be applied to purely categorical datasets (Mushroom and Car Evaluation, saving $2 \times 2 \times 4 \times 6 \times 5 = 480$ runs), and (2) label noise is evaluated across 3 severity levels ($s \in \{0.05, 0.10, 0.20\}$, saving $8 \times 1 \times 6 \times 5 = 240$ runs). $3,840 - 480 - 240 = \mathbf{3,120}$ runs. |
| **Phase 7 Condition Count** | 950 conditions | `results/phase7/test_runs.parquet` | **Verified** | 520 main KB conditions ($s \in \{0.05, 0.10, 0.20, 0.30\}$) + 280 held-out severity conditions ($s \in \{0.15, 0.25\}$) + 150 unseen transfer conditions (Adult and Letter) = 950 runs. |
| **Amendment 4 Benchmark** | 520 matched KB conditions | `results/external_benchmark/data/external_benchmark_runs.parquet` | **Verified** | Exactly 520 matched runs on identical main-grid KB splits. |
| **M5 vs. M3 Rank-Biserial Effect Size** | $r_{rb} = 0.0000$ | `results/external_benchmark/analysis/statistical_tests.json`, `statistical_audit.md` | **Corrected** | Updated from outdated $+0.2222$ to **$0.0000$**. Positive rank sum $W^+ = 14.0$ and negative rank sum $W^- = 14.0$ with 1 tie excluded yield exact directional rank symmetry and zero effect size ($r_{rb} = (14.0 - 14.0) / 28.0 = 0.0000$), matching $p = 1.0$. |
| **M5 vs. M2 Wilcoxon Comparison** | $\Delta = +0.0132, 8\text{W}/0\text{L}/0\text{T}, W = 0.0, p_{\text{raw}} = 0.0078, p_{\text{adj}} = 0.0547, r_{rb} = +1.0$ | `results/external_benchmark/analysis/statistical_tests.json` | **Verified** | Holm-adjusted $p$-value is $0.0547 > 0.05$, confirming that M5 does not achieve statistically significant superiority over M2 at $\alpha = 0.05$. |
| **M5 vs. Caruana Wilcoxon Comparison** | $\Delta = -0.0002, 5\text{W}/3\text{L}/0\text{T}, W = 17.0, p_{\text{raw}} = 0.9453, p_{\text{adj}} = 1.0, r_{rb} = +0.0556$ | `results/external_benchmark/analysis/statistical_tests.json` | **Verified** | Confirms strong empirical parity between M5 and Caruana forward selection. |
| **Held-Out Severity Overall Performance** | Oracle (0.8156), M3 (0.8003), M5 (0.8002), Prior-Only (0.7923), M2 (0.7861), M4 (0.7736), M1 (0.7705) | `results/phase7/phase7_results.json` (`heldout_overall`) | **Verified & Synchronized** | Synchronized directly with `heldout_overall` across all 280 held-out severity runs ($s \in \{0.15, 0.25\}$). Confirms smooth interpolation for M3 and M5. |
| **Unseen Transfer Benchmark ($N=2$)** | Adult: M5 (0.7864), M3 (0.7861). Letter: M5 (0.9367), M3 (0.9372). Descriptive mean: M5 (0.8616), M3 (0.8617). | `results/phase7/test_runs.parquet`, `phase7_results.json` | **Verified** | Scoped strictly as descriptive evidence ($N=2$). |
| **Meta-Feature Univariate Tests** | 204 tests, 203 with $p_{\text{adj}} > 0.80$, 1 exploratory hit ($\rho = 1.0, p_{\text{adj}} = 0.0102$) | `results/phase4/correlations.json` | **Verified** | Scoped as an exploratory finding across 8 KB datasets. |
| **Mantel Matrix Permutation Test** | $r = -0.2117, p = 0.4239$ | `results/phase4/similarity.json` | **Verified** | 10,000 permutations; two-tailed permutation test confirms no significant distance preservation. |
| **Test Split Isolation & Caching** | 50 reads (Phase 7), 40 reads (Amendment 4), `SafeSplitDict` | `backend/app/services/phase7_eval.py` (L35–L140) | **Verified** | Supported by code implementation in `phase7_eval.py`: append-only intent/commit logging (`read_intent.jsonl`, `read_log.jsonl`), SHA-256 partition checksum verification, `_TEST_SPLIT_CACHE`, and `_GLOBAL_TEST_READ_COUNTER`. |
| **LaTeX Table & Syntax Formatting** | Zero unclosed environments, zero unescaped `%`, zero bad asterisks | `scripts/validate_latex.py` | **Verified** | All 3 tables and 2 figures validated. Environments are properly closed and column counts match. |

---

## 2. Unresolved Technical Questions

**None.** All values, formulas, and experimental counts are verified against authentic repository outputs.
