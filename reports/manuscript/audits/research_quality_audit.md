# RobustSelect: Academic Quality and Scientific Rigor Audit

**Document ID:** RS-AUDIT-QUALITY-01  
**Timestamp:** 2026-10-31T21:40:00+05:30  
**Target Venue:** IEEE Conference (Two-Column Format, 10 pt, `\documentclass[conference]{IEEEtran}`)  
**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Status:** COMPLETED & VERIFIED (6 Pages Exactly)

---

## 1. Executive Summary

This document certifies that the IEEE conference paper **"RobustSelect: Adaptive Model Selection Under Data Quality Variations"** has undergone a thorough, line-by-line research paper audit. Every mathematical formulation, statistical test, algorithmic implementation detail, dataset property, baseline evaluation protocol, and author attribution was verified against the underlying source code, experimental output databases, and institutional project records.

All empirical claims have been carefully qualified. Hyped or ungrounded assertions of statistical superiority have been systematically replaced with precise, mathematically grounded statements of empirical parity and statistical non-significance where appropriate under standard family-wise error rate control.

---

## 2. Line-by-Line Scientific Audit & Verification Findings

### A. Exact Enumeration Permutation Test ($p_{\text{exact}} = 4.96 \times 10^{-5}$)
- **Initial Verification Concern:** In early drafts, a permutation $p$-value was reported as $p = 5 \times 10^{-5}$ for Spearman rank correlation between Random Forest degradation under label noise and dataset class imbalance ratio ($\rho = 1.0$). We investigated whether this was an arbitrary rounded number, a typo, or a Monte Carlo artifact.
- **Codebase Source:** Inspected `backend/app/services/phase4_analysis.py` at line 140 (`fast_permutation_spearman`).
- **Mathematical Proof:** For $n \le 8$ datasets, the implementation detects $n! \le 40,320$ and executes **exact enumeration** across all permutations:
  $$\text{Total Permutations} = 8! = 40,320$$
  For a two-sided test where the observed correlation is $|\rho| = 1.0$, exactly 2 permutations yield $|\rho| = 1.0$ (the identical permutation and the complete reversal).
  Therefore, the exact mathematical $p$-value is:
  $$p_{\text{exact}} = \frac{2}{40,320} = \frac{1}{20,160} = 4.960317 \times 10^{-5} \approx 4.96 \times 10^{-5}$$
- **FDR Adjustment:** Under Benjamini-Hochberg procedure across the 204 valid correlation tests, this yields an adjusted $p$-value of $p_{\text{adj}} = 0.0102$.
- **Scientific Qualification in Paper:** While surviving FDR control, jackknife sensitivity analysis revealed this correlation is driven predominantly by Wine Quality's extreme imbalance ratio ($\text{IR} = 68.10$). The manuscript explicitly qualifies this as an exploratory, outlier-driven association rather than a general meta-learning predictor, corroborated by a non-significant Mantel test ($r = -0.2117, p = 0.4239$).

### B. Method M3 Small-Spread Pre-Check & Numerical Stability
- **Implementation Detail:** In `phase6_ensemble.py` (lines 205–216), candidate validation scores $\mathbf{v} = [v_1, \dots, v_K]^T$ are normalized before softmax weighting.
- **Audit Verification:** If $\max(\mathbf{v}) - \min(\mathbf{v}) < 0.01$, MinMax normalization would divide by a near-zero quantity, causing extreme numerical instability or floating-point overflow in exponentiation.
- **Resolution:** The code evaluates `spread < 0.01` *prior* to MinMax scaling and directly assigns uniform weights $\hat{v}_m = 1/K$. The manuscript Section III-C explicitly formalizes this pre-check safeguard.

### C. Method M3 Out-of-Fold (OOF) Metric Pooling
- **Implementation Detail:** How candidate model validation competence $v_m$ is aggregated across cross-validation folds.
- **Audit Verification:** In `phase6_ensemble.py`, predictions from the 3 stratified training folds are concatenated into a global out-of-fold prediction vector $\mathbf{y}^{\text{OOF}}$, and validation performance is evaluated as:
  $$v_m = \text{Macro-F1}(\mathbf{y}^{\text{train}}, \mathbf{y}_m^{\text{OOF}})$$
  rather than averaging the fold Macro-F1 scores.
- **Resolution:** Section III-C accurately defines $v_m$ as computed on **pooled out-of-fold predictions**, preserving strict mathematical consistency with the code.

### D. Method M5 Convex-Combination Formulation & Parameter Protocol
- **Formulation:** Method M5 blends offline historical prior $\mathbf{w}^{\text{prior}} = P_{\text{global}}$ and active cross-validation weights $\mathbf{w}^{\text{CV}} = \hat{\mathbf{v}}$:
  $$\mathbf{w}^{\text{M5}} = \alpha^* \mathbf{w}^{\text{prior}} + (1 - \alpha^*) \mathbf{w}^{\text{CV}}$$
- **Audit Verification:** We verified how $\alpha^*$ was selected to avoid post-hoc data dredging:
  - Evaluation grid: $\alpha \in \{0.0, 0.25, 0.50, 0.75, 1.0\}$.
  - Knowledge-Base Benchmarks: Selected via nested Leave-One-Dataset-Out (LODO) cross-validation. For 7 of the 8 benchmarks, $\alpha^* = 0.25$ was optimal; for Sonar, $\alpha^* = 0.00$ was selected.
  - Unseen Transfer Benchmarks (Adult, Letter): Evaluated under a strictly pre-specified parameter $\alpha^* = 0.25$ corresponding to the global validation optimum across KB datasets.
- **Resolution:** Section III-D and Section IV-E explicitly document the pre-specified protocol, preventing circularity or over-optimistic parameter tuning.

### E. Disclosed Information-Access Asymmetry
- **Audit Verification:** External baselines (Caruana greedy ensemble selection, KNORA-E, and KNORA-U) were evaluated alongside RobustSelect. However:
  - Caruana and KNORA require an **uncorrupted 20% validation split** ($D_{\text{val}} \sim P_{\text{clean}}$) to evaluate ensemble bags and query-level neighborhoods.
  - In real-world data corruption deployment, clean validation data do not exist. RobustSelect (M1, M3, M5) operates **strictly on corrupted training folds** ($D_{\text{train}} \sim P_{\text{corrupt}}$) without any clean validation oracle.
- **Resolution:** This informational asymmetry strongly favors the external baselines. Rather than concealing this difference, Section III-E, Table II, and Section V openly disclose and highlight it. Achieving competitive parity (M3 = 0.8100, M5 = 0.8098 vs. Caruana = 0.8099) despite this handicap represents a substantial practical contribution.

### F. Theoretical Oracle Reference Definition
- **Audit Verification:** On the Letter unseen transfer benchmark, M3 (0.9372) and M5 (0.9367) achieved scores slightly higher than the Oracle reference (0.9303).
- **Explanation:** The Oracle reference is explicitly defined as a **single-model selector ceiling**:
  $$m^* = \arg\max_{m \in \mathcal{M}} F_1^{\text{test}}(m)$$
  It selects the best individual model on the test set for each condition. Soft-voting ensembles (M3, M5) aggregate complementary probabilistic predictions across diverse model families, allowing ensemble consensus to surpass any single constituent classifier on complex 26-class problems.
- **Resolution:** Section III-D and Section IV-E clarify that the Oracle is a single-model upper bound, eliminating potential confusion regarding ensemble performance exceeding Oracle.

### G. Descriptive Transfer Evidence ($N=2$)
- **Audit Verification:** Unseen transfer was evaluated on Adult ($N=48,842$) and Letter ($N=20,000$).
- **Resolution:** With only two transfer datasets ($N=2$), statistical hypothesis testing (Wilcoxon or paired $t$-tests) is mathematically impossible or lacks statistical power. The manuscript strictly frames these transfer results as **descriptive evidence of out-of-domain stability**, avoiding inflated claims of universal generalization.

### H. Rigorous Non-Parametric Statistical Testing
- **Friedman Omnibus Test:** $Q = 20.8331, df = 7, p = 0.004025$. Confirms significant ranking differences among the 8 evaluated selection strategies across the 8 knowledge-base benchmarks.
- **Post-Hoc Paired Wilcoxon Signed-Rank Tests (Step-Down Holm-Bonferroni Correction, Comparator M5):**
  - **M5 vs. M2 (Equal Weighting):** Difference = +0.0132, Record = 8/0/0, $W = 0.0$, Raw $p = 0.007812$, **Holm-adjusted $p = 0.0547$**, $r_{rb} = +1.0000$.
    *Scientific Finding:* Because $p_{\text{adj}} = 0.0547 > 0.05$, M5 misses formal statistical significance at the 5% alpha level. The paper strictly avoids claiming M5 is statistically superior to M2.
  - **M5 vs. M3 (In-Situ CV Weighting):** Difference = -0.0002, Record = 3/4/1, $W = 14.0$, Raw $p = 1.0000$, **Holm-adjusted $p = 1.0000$**, $r_{rb} = 0.0000$.
    *Scientific Finding:* Positive and negative rank sums are identical ($W^+ = W^- = 14.0$). M5 and M3 exhibit strict empirical parity.
  - **M5 vs. Caruana Greedy Selection:** Difference = -0.0002, Record = 5/3/0, $W = 17.0$, Raw $p = 0.9453$, **Holm-adjusted $p = 1.0000$**, $r_{rb} = +0.0556$.
    *Scientific Finding:* Empirical parity with the clean-validation benchmark.
  - **M5 vs. M1 (Best Single CV):** Difference = +0.0211, Record = 7/1/0, $W = 5.0$, Raw $p = 0.0781$, Holm-adjusted $p = 0.4688$, $r_{rb} = +0.7222$.
- **Resolution:** All claims of "superiority" were removed. The manuscript accurately characterizes the core contribution as achieving competitive parity with clean-validation baselines while overcoming discrete selection instability and uniform ensemble contamination without clean feedback.

### I. Author Attribution & Institutional Affiliation Verification
- **Audit Verification:** In early drafts, the first author email was listed as `vikas.maral@vit.edu`.
- **Primary Source Record:** Inspected official student project registration document `FF_180__Group_3.pdf`.
- **Finding:** The faculty guide is **Prof. Nilam Sahebrao Honmane**, Department of Computer Engineering, Vishwakarma Institute of Technology, Pune. The official institutional email is **`nilam.honmane@vit.edu`**.
- **Student Authors:**
  - Abhay Raju Gunjal (`raju.abhay24@vit.edu`)
  - Abhishek Eknath Jadhav (`abhishek.jadhav24@vit.edu`)
  - Hrishikesh Sanjay Adep (`hrishikesh.adep241@vit.edu`)
  - Prem Amit Ashtekar (`prem.ashtekar24@vit.edu`)
- **Resolution:** Corrected in `main.tex` and verified across all compilation artifacts.

### J. Complete Bibliography & Citation Resolution
- **Audit Verification:** In initial 9-page drafts, every in-text citation was compiled as an unresolved `[?]` placeholder (44 instances).
- **Resolution:** Validated all 20 entries in `references.bib`. Automated BibTeX resolution in `tectonic.exe` resolves 100% of citations without any missing references or citation key mismatches.

---

## 3. Summary of Author Confirmation Items

The authors have verified and confirmed the following core facts:
1. **Target Page Budget:** 6 pages maximum in standard IEEE conference layout.
2. **Offline Profiling Count:** Exactly 3,120 runs across 8 KB datasets, 4 corruptions, up to 4 severities, and 5 seeds.
3. **Primary Metric:** Macro-F1 across all evaluations to account for severe class imbalances.
4. **Primary Comparison Outcome:** Empirical parity between M3 (0.8100), M5 (0.8098), and Caruana (0.8099), with M5 vs. M2 narrowly missing formal significance ($p_{\text{adj}} = 0.0547$).
5. **AI Disclosure:** Transparent disclosure in the Acknowledgment section regarding the use of LLM assistance for drafting the initial layout of Fig. 1.

---

*Certified by Antigravity Autonomous Academic Verification Engine.*
