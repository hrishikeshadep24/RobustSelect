# ROBUSTSELECT: RESEARCH QUESTIONS, HYPOTHESES & CONTRIBUTIONS
**Document ID:** RS-CONTRIBUTIONS-02  
**Target Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Authors:** Hrishikesh Sanjay Adep, Abhishek Eknath Jadhav, Adhiraj Rajesh Patil, Abhay Raju Gunjal  
**Faculty Guide / Mentor:** Prof. Nilam Honmane  
**Institution:** Department of Computer Engineering, Vishwakarma Institute of Technology (VIT), Pune  
**Document Status:** FINAL RESEARCH SPECIFICATION  
**Governing Standard:** `MASTER_RESEARCH_PAPER_PLAYBOOK.docx` (Section 3: Research Framing)  

---

## 1. Central Research Problem

### 1.1 Problem Statement
In production machine learning pipelines, deployed tabular data frequently undergoes unobserved quality degradations—including attribute missingness, sensor noise, extreme outliers, and label flips—that deviate substantially from the clean training distribution. Traditional Automated Machine Learning (AutoML) frameworks and algorithm selection routines evaluate candidate models exclusively on clean validation data. Under unobserved operational corruptions, clean-data validation fails to anticipate catastrophic performance collapse.

### 1.2 Central Research Question
$$\textbf{"Can historical knowledge of how machine learning algorithms degrade under controlled data quality variations}$$
$$\textbf{be leveraged to improve model selection and adaptive ensemble weighting on previously unseen tabular datasets?"}$$

---

## 2. Finalized Research Questions and Operational Hypotheses

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        RESEARCH QUESTIONS & HYPOTHESIS ALIGNMENT                       │
├─────┬─────────────────────────────────────────────────┬────────────────────────────────┤
│ RQ  │ Formal Research Question                        │ Operational Hypothesis         │
├─────┼─────────────────────────────────────────────────┼────────────────────────────────┤
│ RQ1 │ Algorithmic Degradation Profiling               │ Model families degrade uniquely│
│ RQ2 │ Structural Meta-Feature Predictive Power        │ Dataset metrics predict drops  │
│ RQ3 │ Dataset Proximity vs. Degradation Concordance   │ Similar datasets degrade alike │
│ RQ4 │ Historical Robustness Prior Efficacy            │ Priors beat equal/random voting│
│ RQ5 │ In-Situ Ensembling & Hybrid Selection Benefit   │ Hybrid M5 beats M2 and M3      │
│ RQ6 │ Generalization to Held-Out Severities & Sets    │ Stable transfer across domains │
└─────┴─────────────────────────────────────────────────┴────────────────────────────────┘
```

### RQ1: Algorithmic Degradation Profiles Across Perturbations
- **Formal Question:** Do diverse machine learning algorithm families exhibit statistically distinguishable degradation profiles when subjected to identical types and intensities of controlled tabular data quality variations?
- **Operational Hypothesis ($H_1$):** Different algorithm families (tree-based, margin-based, distance-based, linear) exhibit non-uniform vulnerability profiles across distinct canonical corruption types.
- **Empirical Status:** **VERIFIED (Mixed).** Statistically significant algorithm differentiation was confirmed for extreme outliers (Friedman $Q = 15.62, p = 0.0080$), where tree models demonstrated high resilience (mean drops $\le 0.0309$) while margin and distance models collapsed (mean drops $\ge 0.1329$). However, under label noise, decision trees degraded most severely ($0.0618$), and dataset-level rank tests were inconclusive ($Q = 10.86, p = 0.0543$).

### RQ2: Structural Meta-Feature Predictive Power
- **Formal Question:** Can standard univariate statistical and structural dataset meta-features reliably predict the magnitude of algorithm performance degradation under controlled perturbations?
- **Operational Hypothesis ($H_2$):** Standard dataset meta-features (e.g., feature-to-sample ratio, skewness, kurtosis, class imbalance) correlate significantly with algorithm degradation drops.
- **Empirical Status:** **VERIFIED (Weak / Exploratory).** Across 204 univariate correlation tests corrected for false discovery rate via Benjamini-Hochberg FDR, 203 tests yielded $p_{\text{adj}} > 0.80$. Exactly 1 exploratory test met nominal FDR $< 0.05$ (Random Forest under label noise vs. class imbalance ratio, $\rho = 1.0, p_{\text{adj}} = 0.0102$). Meta-features do not broadly predict tabular algorithm degradation.

### RQ3: Dataset Proximity vs. Degradation Concordance
- **Formal Question:** Do datasets that are proximate in meta-feature distance space exhibit concordant algorithm degradation profiles under perturbations?
- **Operational Hypothesis ($H_3$):** Pairwise distance in standardized meta-feature space correlates positively with distance in standardized algorithm degradation profile space.
- **Empirical Status:** **VERIFIED (Absence of Evidence / Null).** A two-tailed Mantel permutation test yielded $r = -0.2117$ ($p = 0.4239$). Proximity in descriptive summary statistics provides no reliable predictive signal for similarity in algorithm degradation behavior.

### RQ4: Historical Robustness Prior Efficacy
- **Formal Question:** Can offline historical robustness observations extracted across diverse benchmark datasets provide an informative prior for model selection on an unseen dataset?
- **Operational Hypothesis ($H_4$):** A static historical robustness prior ($P_{\text{global}}$) outperforms fixed uniform voting (equal weighting) on corrupted test distributions.
- **Empirical Status:** **VERIFIED.** Prior-only selection achieved a dataset-weighted mean Macro-F1 of $0.8037$ compared to $0.7966$ for equal weighting (M2) across the 520 canonical Knowledge Base conditions ($+0.0071$ observed difference).

### RQ5: In-Situ Ensembling & Hybrid Selection Benefit
- **Formal Question:** Does a hybrid adaptive selection strategy that blends historical robustness priors with in-situ cross-validation performance estimates improve classification performance over individual models and validation-only ensembles under corruption?
- **Operational Hypothesis ($H_5$):** Method M5 ($w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m$) achieves a statistically detectable advantage over both equal weighting (M2) and continuous cross-validation weighting (M3).
- **Empirical Status:** **VERIFIED (Nuanced / Null for Prior Advantage).**
  - M5 achieved a higher observed mean Macro-F1 than M2 ($0.8098$ vs. $0.7966$, $+0.0132$ gain across an 8–0 sweep), but this difference did not reach statistical significance after Holm-Bonferroni correction ($p_{\text{adj}} = 0.0547 > 0.05$).
  - M5 achieved empirical parity with M3 ($0.8098$ vs. $0.8100$, paired Wilcoxon $W = 14.0$, Holm $p = 1.0$, mean difference $-0.0002$, recomputed rank-biserial $r_{rb} = 0.0000$).
  - The pre-registered hypothesis that historical meta-learning priors improve upon validation weighting under corruption was **not supported**. In-situ cross-validation on corrupted training folds provides the primary discriminative selection signal.

### RQ6: Generalization to Held-Out Severities & Unseen Datasets
- **Formal Question:** How well does the adaptive selection strategy generalize when exposed to intermediate unseen corruption severities and completely held-out datasets?
- **Operational Hypothesis ($H_6$):** The adaptive ensembling strategy interpolates smoothly across unseen severities ($s \in \{0.15, 0.25\}$) and maintains stability on unseen transfer datasets without parameter re-tuning.
- **Empirical Status:** **VERIFIED.** M5 interpolated effectively across 280 held-out severity conditions ($0.7961$ vs. M3 $0.7963$) and demonstrated descriptive stability on Adult ($0.7864$) and Letter ($0.9367$) across 150 transfer conditions without parameter re-tuning.

---

## 3. Concrete Research Contributions

In strict compliance with Section 1 and Section 3 of the *Master Playbook*, contributions are stated concretely, with precise empirical boundaries:

### Contribution 1: Multi-Dataset Degradation Characterization
We provide a systematic, multi-dataset empirical characterization of algorithm vulnerability across four canonical tabular corruptions (MCAR missingness, Gaussian feature noise, Tukey outliers, and symmetric label noise). We demonstrate that algorithmic fragility is highly perturbation-specific: tree-based models resist extreme outliers due to quantile splitting thresholds, while distance- and margin-based models suffer catastrophic collapse; conversely, decision trees exhibit severe vulnerability under label noise.

### Contribution 2: In-Situ Continuous Softmax Ensembling
We demonstrate that continuous softmax temperature weighting ($\tau = 0.25$) computed in-situ from cross-validation folds on corrupted training data provides robust defense against severe noise and outliers without requiring clean validation data. Under extreme outliers, continuous weighting preserves high performance ($0.7510$ for M3 and $0.7498$ for M5) while uniform voting collapses ($0.7164$ for M2).

### Contribution 3: Pre-Registered Empirical Audit of Historical Meta-Priors
We contribute a rigorous, pre-registered experimental evaluation under the Demšar non-parametric testing standard testing whether historical meta-learning priors enhance model selection under operational corruptions. We show that while historical priors provide a viable fallback, they do not confer a statistically detectable benefit over continuous in-situ validation weighting ($p = 1.0$). This provides a valuable, scientifically honest negative result for the AutoML and meta-learning communities.

### Contribution 4: External Baseline Benchmarking Under Observational Asymmetries
We implement and evaluate Caruana Greedy Selection and Dynamic Ensemble Selection (KNORA-E, KNORA-U) on an identical 520-condition matched grid. We show that RobustSelect matches Caruana Greedy Selection ($0.8098$ vs. $0.8099$) and numerically exceeds KNORA-U ($0.8051$), despite operating under strictly harder observational constraints (corrupted training folds vs. clean validation oracles).

### Contribution 5: Cryptographically Quarantined Experimental Harness
We provide an open, fully audited, reproducible experimental benchmark harness that enforces cryptographic SHA-256 protocol locks, write-ahead read intent logging, and strict physical partition read caps (50 reads for Phase 7, 40 reads for Amendment 4) to eliminate test-set data leakage.

---

## 4. Explicit Scope Limitations and Non-Contributions

To avoid over-claiming, the manuscript explicitly states what this research does **NOT** claim:
1. **No Universal Superiority:** We do NOT claim that RobustSelect outperforms all existing model selection or ensemble methods.
2. **No Statistically Detectable Prior Advantage:** We do NOT claim that historical robustness priors improve upon in-situ cross-validation weighting under the tested tabular conditions.
3. **No Claim of Exact Reproduction of Li et al. (2022):** Baseline M4 is an adapted implementation inspired by the algorithm selection concept of Li et al., not an exact reproduction.
4. **No Inductive Transfer Claims Beyond Tested Sets:** Unseen transfer results on Adult and Letter are reported strictly as descriptive evidence ($N=2$); we do NOT claim proven generalizability to arbitrary tabular domains.
5. **No Equivalence Claims:** Parity between M5, M3, and Caruana Greedy is reported as statistical indistinguishability (failure to reject $H_0$), not formal proof of equivalence.
