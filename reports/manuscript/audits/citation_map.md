# ROBUSTSELECT: FROZEN CITATION MAP (STAGE 1 FINAL)

**Document ID:** RS-CITATION-MAP-02-FROZEN  
**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Date:** 2026-10-31  
**Status:** **FROZEN & SYNCHRONIZED (EXACTLY 20 REFERENCES)**  
**Target Venue Standard:** 6-Page Empirical Research Paper  
**Governing Standard:** Master Research Paper Instructions (Stage 1 Reference Library Freeze)

---

## 1. Overview & Citation Governance

This document establishes the frozen mapping between every specific empirical or theoretical claim in the RobustSelect manuscript and the **exactly 20 references** authorized in `references.bib` and `reference_matrix.md`.

### Mandatory Technical Safeguards Enforced:
1. **Convex Combination Formulation:** Method M5 is defined strictly as a convex combination of historical-prior weights and in-situ cross-validation performance ($w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m$); it is not claimed to be Bayesian without rigorous theoretical justification.
2. **M4 Adapted Baseline Disclosure:** M4 is explicitly described as an *adapted historical-prior baseline inspired by Li et al. (2022)*, using pre-computed global rankings ($P_{\text{global}}$) rather than an exact replication of their 16-meta-feature Euclidean matching.
3. **No False Claims of Statistical Superiority:** M5 has **not** demonstrated statistically significant superiority over M3 or Caruana; the manuscript explicitly reports empirical parity between M5 and M3 (Wilcoxon $p = 1.0$) and statistical equivalence between M5 and Caruana (Wilcoxon $p = 1.0$).
4. **Holm-Adjusted Thresholds:** While M5 vs. M2 yields raw $p = 0.0078$, step-down Holm-Bonferroni correction over $k=7$ comparisons yields $p_{\text{adj}} = 0.0547$. This is strictly reported as **not statistically significant at $\alpha = 0.05$**.
5. **Transfer Scope Bound:** Adult and Letter provide *descriptive empirical evidence* of cross-domain stability across two unseen benchmarks without retraining, not proof of universal generalization.
6. **Validation Access Asymmetry:** External baselines (Caruana Greedy Selection, KNORA-E, KNORA-U) had access to an uncorrupted 20% validation split, whereas RobustSelect operated strictly in-situ on corrupted training cross-validation folds.
7. **Contrasted Meta-Feature Findings:** Classical meta-features (Parmezan et al., Uddin & Lu) are cited to document prevailing literature hypotheses, but our empirical audit proves they fail under active corruptions (authoritative project output `results/phase4/correlations.json`: 203 of 204 Benjamini-Hochberg FDR tests yielded $p_{\text{adj}} > 0.80$; Mantel test `results/phase4/similarity.json`: $r = -0.2117, p = 0.4239$).

---

## 2. Master Section Allocation Overview (20 References)

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        MANUSCRIPT SECTION CITATION ALLOCATION                          │
├─────┬─────────────────────────────────┬────────────────────────────────────────────────┤
│ Sec │ Manuscript Section              │ Citations Allocated (Strictly from 20 Frozen)  │
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 1   │ Introduction & Problem Context  │ Whang et al., Jarrahi et al., Fu et al.,       │
│     │                                 │ Feurer et al., Caruana et al., Rice            │
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 2   │ Related Work                    │ All 20 Frozen References                       │
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 3   │ Proposed Methodology            │ Rice, Dietterich, Caruana et al., Li et al.,   │
│     │                                 │ Tornede et al., Feurer et al.                  │
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 4   │ Experimental Setup              │ Hendrycks & Dietterich, Demšar, Garcia &       │
│     │                                 │ Herrera, Cruz et al., Ko et al., Caruana et al.│
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 5   │ Results & Empirical Analysis    │ Demšar, Garcia & Herrera, Caruana et al.,      │
│     │                                 │ Ko et al., Parmezan et al., Uddin & Lu         │
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 6   │ Discussion & Limitations        │ Walmsley et al., Xu et al., Dietterich,        │
│     │                                 │ Parmezan et al., Uddin & Lu, Caruana et al.,   │
│     │                                 │ Ko et al., Demsar, Garcia & Herrera            │
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 7   │ Conclusion & Future Work        │ Whang et al., Zha et al., Fu et al.,           │
│     │                                 │ Feurer et al., Erichson et al.                 │
└─────┴─────────────────────────────────┴────────────────────────────────────────────────┘
```

---

## 3. Granular Claim-by-Claim Verification Ledger

### Section 1: Introduction & Problem Context

| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 1.1:** Real-world machine learning systems frequently deploy on data suffering from quality degradation (missing values, noise, sensor faults, label corruption). | `Whang2021DataCentric`, `Jarrahi2023Principles`, `Zha2025DataCentricSurvey` | Establishes the data-centric perspective and catalogs common real-world data quality defects. | General data-quality grounding; does not provide tabular-specific algorithm degradation rates. |
| **Claim 1.2:** Tabular data represents the vast majority of operational industrial workflows, yet tabular data quality challenges remain systematically under-benchmarked compared to vision/NLP. | `Fu2024TabularDataCentric` | Motivates the specific focus on tabular benchmarks and highlights the research gap in tabular data-centric AI. | Domain-specific authority for tabular data challenges. |
| **Claim 1.3:** Standard AutoML and algorithm selection frameworks benchmark candidate models on pristine validation data, assuming training and deployment distributions match. | `Feurer2022AutoSklearn`, `Caruana2004Ensemble` | Documents the standard clean-validation paradigm in state-of-the-art AutoML. | Identifies the architectural vulnerability that RobustSelect investigates. |
| **Claim 1.4:** Algorithm selection can be formalized as mapping problem characteristics and historical knowledge to an optimal model choice from a portfolio. | `Rice1976AlgorithmSelection` | Foundational formalization of the algorithm selection problem. | Extended in this paper to problem spaces subject to operational corruption. |

---

### Section 2: Related Work (Thematic Synthesis Across 4 Pillars)

#### Pillar 2.1: Data-Centric AI & Perturbation Robustness
| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 2.1.1:** Data-Centric AI prioritizes systematic data engineering, quality profiling, and robustness over purely model-centric hyperparameter tuning. | `Whang2021DataCentric`, `Jarrahi2023Principles`, `Zha2025DataCentricSurvey` | Theoretical grounding for the paradigm shift to data quality. | Explains the conceptual motivation for RobustSelect. |
| **Claim 2.1.2:** Tabular data presents distinct data-centric challenges (heterogeneous types, unstandardized noise, absence of spatial locality) requiring dedicated robustness benchmarks. | `Fu2024TabularDataCentric` | Validates tabular-specific focus of our benchmark. | Contrasts tabular data properties with image/text domains. |
| **Claim 2.1.3:** Discrete multi-severity corruption grids ($s \in \{0.05, \dots, 0.30\}$) provide a standardized method for stress-testing model degradation across perturbation types. | `Hendrycks2019Benchmarking`, `Erichson2024NoisyMix` | Adapts established corruption benchmarking methodology to tabular data. | Hendrycks and Erichson focused on computer vision; our benchmark adapts the framework to tabular structures. |

#### Pillar 2.2: Automated Machine Learning & Meta-Learning
| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 2.2.1:** Meta-learning leverages historical dataset evaluations to warm-start algorithm selection and configuration on novel tasks. | `Feurer2022AutoSklearn` | Establishes the utility of cross-dataset knowledge transfer. | Notes that standard meta-learning evaluates pristine datasets. |
| **Claim 2.2.2:** Statistical and information-theoretic meta-features are widely proposed to capture dataset properties and guide algorithm configuration. | `Parmezan2021MetaFeature`, `Uddin2024MetaFeatures` | Documents literature hypothesis that dataset meta-features correlate with algorithm suitability. | **Contrasted with our findings:** Phase 4 proved that standard meta-features fail to correlate with perturbation degradation (`correlations.json`: 203/204 FDR tests $p_{\text{adj}} > 0.80$). |
| **Claim 2.2.3:** Historical performance priors can guide algorithm selection on industrial datasets with limited tuning budgets. | `Li2022FeatureNearest` | Precedent for historical-prior algorithm recommendation. | **Explicit Adaptation:** Baseline M4 is an adapted implementation inspired by Li et al., using global rankings ($P_{\text{global}}$) rather than 16-meta-feature matching. |
| **Claim 2.2.4:** Ensembling multiple algorithm selectors or combining distinct selection heuristics yields more robust algorithm choices than relying on a single selector. | `Tornede2023AlgorithmSelection` | Justifies combining historical meta-level priors with empirical performance signals. | Aligns directly with M5's hybrid blending of prior knowledge and in-situ validation. |

#### Pillar 2.3: Dynamic & Post-Hoc Ensemble Selection
| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 2.3.1:** Post-hoc greedy forward selection with replacement iteratively constructs ensembles by optimizing validation metrics. | `Caruana2004Ensemble` | Canonical baseline formulation for post-hoc ensembling. | Relies on an uncorrupted validation partition; contrasted with in-situ CV ensembling. |
| **Claim 2.3.2:** Dynamic ensemble selection estimates model competence within the local query neighborhood ($k$-nearest neighbors). | `Ko2008KNORA`, `Cruz2018DESlib` | Explains the principles of dynamic selection (KNORA-E, KNORA-U) and its reference library. | Evaluated as external baselines with clean validation access. |
| **Claim 2.3.3:** Dynamic ensemble selection is highly sensitive to noise; label corruptions in the validation set corrupt neighborhood graphs and severely degrade selection accuracy. | `Walmsley2022LabelNoise` | Documents the fundamental vulnerability of local neighborhood competence under noise. | Confirms our motivation for using global in-situ cross-validation rather than local instance graphs. |
| **Claim 2.3.4:** Recent approaches attempt to mitigate noise in dynamic selection via sample discrimination meta-learners. | `Xu2024MetaDiscrimination` | Surveys recent attempts to harden dynamic selection against noisy data. | Highlights the complexity of local sample filtering compared to our simpler continuous fold-level CV weighting. |

#### Pillar 2.4: Ensemble Principles & Variance Reduction
| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 2.4.1:** Combining diverse model hypotheses reduces variance and mitigates the risk of catastrophic single-model failure under operational uncertainty. | `Dietterich2000Ensemble` | Foundational theoretical justification for soft ensembling over single-model argmax selection. | Explains why M3 and M5 maintain robustness across noise and outliers. |

---

### Section 3: Proposed Methodology (RobustSelect Framework)

| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 3.1:** Model selection under corruption maps problem features and base models to a predicted performance distribution across operational severities. | `Rice1976AlgorithmSelection` | Grounds the mathematical formulation of the algorithm portfolio $\mathcal{M}$ and corruption space $\mathcal{C}$. | Formal problem specification. |
| **Claim 3.2:** Softmax temperature scaling ($\tau = 0.25$) on cross-validation scores produces continuous weights that down-weight failing models while preserving ensemble diversity. | `Dietterich2000Ensemble` | Justifies continuous soft-voting ensembling to maintain hypothesis diversity without discrete exclusion. | Method M3 formulation. |
| **Claim 3.3:** Hybrid selection (Method M5) blends historical robustness priors with in-situ cross-validation performance via a convex combination ($w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m$). | `Tornede2023AlgorithmSelection` | Justifies combining offline meta-level knowledge with online empirical evidence. | **Safeguard:** Do not label M5 as Bayesian without formal prior-likelihood proof; define strictly as a convex combination. |
| **Claim 3.4:** Baseline M4 selects models using historical prior performance alone, adapting the principle of historical recommendation. | `Li2022FeatureNearest` | Provides the conceptual basis for historical-prior baseline M4. | **Safeguard:** Disclose that M4 uses global robustness rankings ($P_{\text{global}}$) rather than Li et al.'s distance formula. |
| **Claim 3.5:** External baselines Caruana Greedy Selection, KNORA-E, and KNORA-U represent leading post-hoc and dynamic ensemble selection strategies. | `Caruana2004Ensemble`, `Ko2008KNORA`, `Cruz2018DESlib` | Governs the exact algorithmic implementations of external baselines. | Parameterized as $B=20$ (Caruana) and $k=7$ (KNORA) in matched experimental runs. |

---

### Section 4: Experimental Setup & Cryptographic Firewalls

| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 4.1:** Controlled perturbation grids evaluate four canonical corruptions (MCAR missingness, Gaussian feature noise, Tukey outliers, symmetric label flips) across four severities $s \in \{0.05, 0.10, 0.20, 0.30\}$. | `Hendrycks2019Benchmarking` | Documents the standard multi-severity evaluation protocol adapted from Hendrycks & Dietterich. | Total of 520 matched conditions across 8 Knowledge Base datasets. |
| **Claim 4.2:** Algorithmic comparisons across multiple datasets require non-parametric omnibus tests followed by pairwise rank tests with family-wise error rate control. | `Demsar2006Statistical`, `Garcia2008Pairwise` | Governs the experimental testing protocol (Friedman test + Wilcoxon signed-rank battery). | Enforces that the dataset ($N=8$) is the independent unit of analysis, preventing Type I error inflation. |
| **Claim 4.3:** Post-hoc pairwise comparisons between M5 and comparison methods are adjusted using the step-down Holm-Bonferroni correction over $k=7$ hypotheses. | `Garcia2008Pairwise` | Authoritative standard for post-hoc multiple comparison corrections in machine learning. | Explicitly applied to all Wilcoxon p-values in Table 5. |
| **Claim 4.4:** Baseline implementations for dynamic selection follow standardized open-source specifications. | `Cruz2018DESlib` | Ensures reproducibility and comparability of KNORA-E and KNORA-U. | Implemented via standardized distance and voting logic. |

---

### Section 5: Empirical Results & Analysis

| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 5.1:** Tree-based models (XGBoost, Decision Tree, Random Forest) exhibit superior resilience to extreme Tukey outliers compared to distance/margin-based models (KNN, SVM). | `Hendrycks2019Benchmarking` | Verifies perturbation-specific vulnerability profiles (Friedman $Q=15.62, p=0.0080$). | Grounded in Phase 3/4 empirical degradation profiling. |
| **Claim 5.2:** Tabular dataset meta-features show no statistically significant correlation with algorithm perturbation response profiles. | `Parmezan2021MetaFeature`, `Uddin2024MetaFeatures` | Contextualizes our negative empirical finding: across 204 Benjamini-Hochberg FDR tests, 203/204 yielded $p_{\text{adj}} > 0.80$ (`correlations.json`); Mantel test yielded $r = -0.2117, p = 0.4239$ (`similarity.json`). | Contrasts with published literature showing meta-feature correlations on clean datasets. |
| **Claim 5.3:** The omnibus Friedman test confirms statistically significant differences among evaluated selection methods across benchmark datasets ($Q = 20.8331, df = 7, p = 0.004025$). | `Demsar2006Statistical` | Primary non-parametric omnibus test demonstrating that choice of selection method impacts performance. | Rejects the null hypothesis of algorithmic equivalence at $p < 0.01$. |
| **Claim 5.4:** RobustSelect (M5, Macro-F1 = $0.8098$) achieves numerical parity with Caruana Greedy Selection ($0.8099$), with paired Wilcoxon test confirming no detectable difference ($W=17.0, \text{raw } p = 0.9453, \text{Holm } p = 1.0$). | `Caruana2004Ensemble`, `Garcia2008Pairwise` | Verifies that in-situ continuous ensembling matches state-of-the-art greedy selection. | **Safeguard:** Highlight that Caruana had access to an uncorrupted validation split ($20\%$). |
| **Claim 5.5:** RobustSelect (M5, Macro-F1 = $0.8098$) numerically exceeds Dynamic Ensemble Selection baselines (KNORA-E: $0.8083$; KNORA-U: $0.8051$), though differences are not statistically significant after Holm correction (KNORA-U Holm $p = 0.7422$). | `Ko2008KNORA`, `Garcia2008Pairwise` | Evaluates M5 against dynamic neighborhood selection baselines. | **Safeguard:** Do not claim statistically significant superiority; report exact p-values transparently. |
| **Claim 5.6:** M5 achieves higher dataset-weighted Macro-F1 than M2 (Equal Weighting, $0.7966$, raw $p=0.0078$), but after step-down Holm correction over $k=7$ comparisons, $p_{\text{adj}} = 0.0547$. | `Demsar2006Statistical`, `Garcia2008Pairwise` | Reports the pairwise contrast between adaptive ensembling and uniform equal weighting. | **Safeguard:** Explicitly state that $p_{\text{adj}} = 0.0547 > 0.05$, so this comparison is **not statistically significant at $\alpha = 0.05$**. |
| **Claim 5.7:** M5 ($0.8098$) and M3 ($0.8100$) achieve empirical parity (mean difference $-0.0002$, Wilcoxon $W=14.0$, raw $p=1.0$, Holm $p = 1.0$). | `Garcia2008Pairwise` | Documents that historical robustness priors provide no statistically detectable gain over in-situ continuous CV alone. | **Safeguard:** Absence of evidence of prior superiority; highlights in-situ CV as the dominant selection signal. |

---

### Section 6: Discussion, Threats to Validity & Limitations

| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 6.1:** Why does in-situ continuous cross-validation dominate historical priors? Corrupted training folds preserve true operational feature relationships, providing an active local signal that offline priors cannot replicate. | `Dietterich2000Ensemble`, `Tornede2023AlgorithmSelection` | Explains the underlying mechanics of in-situ soft ensembling under distribution shift. | Theoretical insight into empirical findings. |
| **Claim 6.2:** Why does uniform equal weighting (M2) fail under extreme outliers? Unscaled distance models produce erratic decision probabilities that degrade uniform averages, whereas softmax scaling ($\tau=0.25$) down-weights degraded models. | `Dietterich2000Ensemble` | Mechanistic explanation for M2 failure ($0.7164$ vs $0.7498$ on Tukey outliers). | Highlights the importance of temperature scaling. |
| **Claim 6.3:** Why does in-situ ensembling match or outperform dynamic selection? Dynamic selection relies on local neighborhood graphs that degrade under label corruption, whereas global CV ensembling aggregates fold-level stability. | `Walmsley2022LabelNoise`, `Xu2024MetaDiscrimination` | Corroborates literature findings that local neighborhood selection is fragile under noise. | Explains why global in-situ ensembling provides a superior practical trade-off. |
| **Claim 6.4:** Methodological Asymmetry: External baselines (Caruana, KNORA) enjoyed privileged access to clean validation instances, whereas RobustSelect operated entirely in-situ on corrupted training folds. | `Caruana2004Ensemble`, `Ko2008KNORA` | Transparently discloses the evaluation asymmetry as both a limitation and a practical strength. | Essential threat to validity disclosure. |
| **Claim 6.5:** Statistical power is constrained by $N=8$ benchmark datasets, meaning small true effect sizes ($|\Delta| < 0.01$) cannot achieve significance under non-parametric tests with FWER control. | `Demsar2006Statistical`, `Garcia2008Pairwise` | Transparently acknowledges statistical power constraints in multi-dataset benchmarking. | Guards against over-interpreting inconclusive null results. |
| **Claim 6.6:** Unseen transfer evaluation on Adult ($0.7864$) and Letter ($0.9367$) provides descriptive evidence of stability across 150 conditions, but does not constitute inferential proof of universal generalization. | `Demsar2006Statistical` | Bounds the claims regarding cross-dataset generalization. | Restricts claims strictly to descriptive empirical stability. |

---

### Section 7: Conclusion & Future Scope

| Claim in Manuscript | Supporting Citation(s) | Evidentiary Purpose | Epistemic Qualification / Constraint |
| :--- | :--- | :--- | :--- |
| **Claim 7.1:** Data-Centric AI requires benchmarking model selection routines under operational corruptions rather than assuming pristine data environments. | `Whang2021DataCentric`, `Jarrahi2023Principles`, `Zha2025DataCentricSurvey` | Summarizes the overarching paradigm contribution of the study. | Reasserts the need for data-centric robustness benchmarks. |
| **Claim 7.2:** Future work should explore instance-adaptive prior weighting $\alpha(x)$ and extend benchmarks to tabular foundation models and streaming nonstationary environments. | `Fu2024TabularDataCentric`, `Feurer2022AutoSklearn`, `Erichson2024NoisyMix` | Outlines concrete, realistic future research directions. | Anchored in emerging 2024–2025 literature gaps. |
