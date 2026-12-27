# ROBUSTSELECT: RESEARCH PAPER BLUEPRINT & SECTION PLAN
**Document ID:** RS-MANUSCRIPT-BLUEPRINT-01  
**Target Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Authors:** Hrishikesh Sanjay Adep, Abhishek Eknath Jadhav, Adhiraj Rajesh Patil, Abhay Raju Gunjal  
**Faculty Guide / Mentor:** Prof. Nilam Honmane  
**Institution:** Department of Computer Engineering, Vishwakarma Institute of Technology (VIT), Pune  
**Document Status:** MASTER ARCHITECTURAL BLUEPRINT (PRE-DRAFTING STAGE)  
**Governing Playbook:** `MASTER_RESEARCH_PAPER_PLAYBOOK.docx`  

---

## 1. Paper Title & Structural Overview

### 1.1 Proposed Paper Title
$$\textbf{"RobustSelect: Evaluating Historical Robustness Priors and In-Situ Ensembling Under Tabular Data Quality Variations"}$$

- **Primary Working Subtitle:** *An Empirical Benchmark of Cross-Validation Weighting, Dynamic Selection, and Greedy Ensembling under Controlled Operational Corruptions*
- **Alternative Title Option A:** *Adaptive Model Selection Under Tabular Data Quality Variations: An Empirical Benchmark of In-Situ Ensembling and Robustness Priors*
- **Alternative Title Option B:** *Benchmarking Tabular Model Selection Under Controlled Corruptions: An Empirical Study of In-Situ Cross-Validation and Historical Priors*
- **Rationale for Recommended Title:**
  - Accurately conveys both core mechanisms investigated: **historical robustness meta-priors** and **in-situ continuous ensembling**.
  - Restricts the empirical scope precisely to **tabular data quality variations**.
  - Avoids unsupported superlatives or claims of universal optimality.

### 1.2 Target Article Profile
- **Document Type:** Full Empirical Research Paper (Standard 10–14 pages double-column or 20–25 pages single-column).
- **Target Venue Tracks:** IEEE TKDE / IEEE Access / ACM TKDD / Springer Machine Learning / Leading AI Conferences (ECML-PKDD, KDD, ICML Data-Centric AI tracks).
- **Primary Source of Truth:** `results/manuscript_audit/` (Intake, Reference Audit Rev 2, Results Audit Rev 3, Statistical Audit Rev 3, Readiness Assessment Rev 3).

---

## 2. Section-by-Section Content & Evidence Plan

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                          MANUSCRIPT ARCHITECTURAL ROADMAP                              │
├─────┬─────────────────────────────────┬────────────────────────────────────────────────┤
│ Sec │ Section Title                   │ Primary Purpose & Core Scientific Evidence     │
├─────┼─────────────────────────────────┼────────────────────────────────────────────────┤
│ 1   │ Abstract & Keywords             │ Concise synthesis of problem, gap, and findings│
│ 2   │ Introduction                    │ Real-world data decay, limitations of clean CV │
│ 3   │ Related Work                    │ Thematic synthesis of 4 areas & verified gaps  │
│ 4   │ Problem Formulation             │ Mathematical framework for tabular corruptions │
│ 5   │ Proposed Methodology            │ RobustSelect: 7-stage pipeline, M1–M5, baselines│
│ 6   │ Experimental Setup              │ 10 OpenML datasets, 6 models, read firewalls   │
│ 7   │ Empirical Results & Analysis    │ RQs 1–6: Scorecards, Demšar battery, transfers │
│ 8   │ Discussion                      │ Mechanistic insights & validation asymmetries │
│ 9   │ Threats to Validity             │ Construct, internal, external, statistical     │
│ 10  │ Conclusion & Future Scope       │ Verified conclusions & realistic research path │
│ 11  │ References                      │ 14 verified primary citations with DOIs        │
└─────┴─────────────────────────────────┴────────────────────────────────────────────────┘
```

---

### Section 1: Abstract & Keywords

#### Content Plan:
- **Context & Motivation:** Supervised learning algorithms are deployed in operational environments where tabular data suffers from unobserved degradations (missing attributes, sensor noise, extreme outliers, mislabeled records).
- **The Core Problem:** Conventional automated model selection algorithms benchmark candidate models on clean validation data, failing to anticipate catastrophic performance degradation under distribution shift.
- **Proposed Framework & Experimental Design:** We present **RobustSelect**, an empirical framework investigating whether historical meta-learning priors of algorithm robustness improve in-situ model selection across controlled tabular corruptions. Evaluated across 950 online testing conditions under strict cryptographic read caps (50 physical test reads).
- **Key Empirical Findings:**
  - Continuous in-situ cross-validation weighting achieves robust defense ($0.8100$ Macro-F1).
  - Historical meta-learning priors achieve empirical parity ($0.8098$), but provide no statistically detectable gain over in-situ CV alone (paired Wilcoxon $p = 1.0$, mean diff $-0.0002$).
  - External baseline benchmarking (520 matched conditions; 40 physical reads) demonstrates that RobustSelect achieves parity with Caruana Greedy Selection ($0.8099$) and numerically exceeds Dynamic Selection (KNORA-U: $0.8051$), despite operating strictly on corrupted training folds without access to clean validation data.
- **Methodological Scope:** Transfer evaluation across Adult and Letter demonstrates descriptive stability ($0.7864$ and $0.9367$), but broader generalization remains an open empirical question.

#### Supporting Artifacts:
- `results/manuscript_audit/research_intake.md` (Section 2)
- `results/manuscript_audit/results_audit.md` (Table 1, Table 5)
- `results/manuscript_audit/statistical_audit.md` (Section 3, Section 4)

#### Keywords:
Data-Centric AI; Automated Machine Learning (AutoML); Algorithm Robustness; Tabular Data Corruptions; Ensemble Selection; In-Situ Cross-Validation; Meta-Learning.

---

### Section 2: Introduction

#### Content Plan:
1. **The Operational Reality of Tabular Data:** Modern data pipelines operate on imperfect inputs. Unlike controlled academic benchmarks, production data experiences sensor degradation, transmission dropouts, anomalous spikes, and annotation inaccuracies.
2. **The Failure of Clean-Validation Model Selection:** Traditional AutoML frameworks (Auto-sklearn, TPOT) and standard model selection routines select models that maximize performance on pristine validation distributions. When incoming data degrades, clean-data winners often fail catastrophically.
3. **The Core Question:** Can historical knowledge of algorithm robustness under controlled perturbations guide model selection on an unseen dataset without ground-truth clean test labels?
4. **Overview of RobustSelect:**
   - Offline profiling of base classifier families across canonical corruptions to construct robustness priors ($P_{\text{global}}$).
   - In-situ continuous cross-validation on corrupted training partitions ($\tau = 0.25$).
   - Adaptive hybrid ensembling blending historical priors with in-situ validation signals ($w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m$).
   - Rigorous anti-leakage firewall: Stratified 60/20/20 partitioning governed by write-ahead intent logging and strict hardware read caps (50 for Phase 7, 40 for Amendment 4).
5. **Concrete Research Contributions (Narrowly Scoped):**
   - Comprehensive multi-dataset vulnerability mapping across 4 tabular corruptions.
   - Demonstration of continuous softmax CV weighting as an in-situ defense.
   - Pre-registered empirical audit of historical robustness priors under Demšar testing standards.
   - Independent benchmark against Caruana Greedy Selection and Dynamic Ensemble Selection (KNORA-E, KNORA-U) on matched tabular conditions.
   - Open, fully audited experimental harness with cryptographic protocol locks.
6. **Paper Organization Roadmap:** Outline of Sections 3 through 10.

#### Supporting Artifacts:
- `results/manuscript_audit/research_intake.md` (Section 2, Section 4)
- `results/manuscript_audit/research_contributions.md`

#### Claims to Avoid / Qualify:
- *Do NOT claim:* "First ever system for robust model selection."
- *Do NOT claim:* "M5 outperforms all existing methods."
- *Qualify:* M5 achieves numerical parity with Caruana under strictly harder data access constraints.

---

### Section 3: Related Work

#### Content Plan (Thematic Synthesis):
1. **Data-Centric AI and Perturbation Robustness:**
   - Foundational framing of data quality as a first-order determinant of ML reliability (Whang et al., 2021, *IEEE DEB*; Whang et al., 2023, *VLDBJ*).
   - Adaptation of computer vision corruption benchmarks (Hendrycks & Dietterich, 2019, *ICLR*) to tabular domain structures.
2. **Automated Machine Learning & Meta-Learning:**
   - Meta-learning for algorithm recommendation and warm-starting in AutoML (Feurer et al., 2022, *JMLR* [Auto-sklearn 2.0]; Garouani et al., 2022, *J. Big Data*).
   - Meta-feature extraction and algorithm selection on tabular datasets (Parmezan et al., 2021, *ESWA*; Uddin & Lu, 2024, *Sci Rep*; Shao et al., 2023, *Info Sci* [EFFECT]).
   - Discussion of Li et al. (2022, *J. Manuf. Syst.*) as inspiration for baseline M4, qualifying that our implementation adapts their global selection concept rather than replicating their 16-feature Euclidean distance matching.
3. **Dynamic Ensemble Selection (DES) Under Noise:**
   - Dynamic classifier selection and ensemble selection principles (Ko et al., 2008, *Pattern Recognit.*; Cruz et al., 2018, *JMLR* [DES-lib]).
   - Vulnerability of local neighborhood competence estimation under label noise (Walmsley et al., 2022, *Info Fusion*; Xu et al., 2024, *KBS*).
4. **Post-Hoc Greedy Ensemble Selection:**
   - Stepwise forward selection with replacement directly optimizing validation metrics (Caruana et al., 2004, *ICML*).
   - Critical analysis of the clean-validation assumption in post-hoc ensembling.
5. **Statistical Evaluation Standards:**
   - Demšar (2006, *JMLR*) non-parametric evaluation framework for multi-dataset algorithmic comparisons.

#### Supporting Artifacts:
- `results/manuscript_audit/reference_audit.md` (Complete matrix, 14 entries)
- `results/manuscript/reference_mapping.md`

---

### Section 4: Problem Formulation & Preliminaries

#### Content Plan:
1. **Mathematical Definitions:**
   - Tabular dataset $D = \{(x_i, y_i)\}_{i=1}^N$ with feature vector $x_i \in \mathcal{X}$ and discrete label $y_i \in \mathcal{Y} = \{1, \dots, C\}$.
   - Feature space $\mathcal{X} = \mathcal{X}_{\text{num}} \times \mathcal{X}_{\text{cat}}$.
2. **Perturbation Transformation Operators:**
   - Formal definition of perturbation function $T: \mathcal{X} \times [0, 1] \to \tilde{\mathcal{X}}$:
     - MCAR Missingness: $x_{ij} \to \text{NaN}$ with probability $s$.
     - Gaussian Feature Noise: $\tilde{x}_{ij} = x_{ij} + \epsilon, \epsilon \sim \mathcal{N}(0, (s \cdot \sigma_j)^2)$.
     - Tukey Outliers: Extreme value injection beyond $Q_3 + 1.5 \cdot \text{IQR}$ or $Q_1 - 1.5 \cdot \text{IQR}$ at rate $s$.
     - Symmetric Label Noise: $\tilde{y}_i \sim \text{Uniform}(\mathcal{Y} \setminus \{y_i\})$ with probability $s$.
3. **Candidate Algorithm Library:**
   - Candidate pool $\mathcal{M} = \{m_1, \dots, m_6\}$ representing 6 classifier families: Logistic Regression, KNN, Decision Tree, Random Forest, SVM (RBF), and XGBoost.
4. **The In-Situ Operational Constraint:**
   - Clean partition assumption: $D_{\text{train}}, D_{\text{val}}, D_{\text{test}} \sim P_{\text{clean}}(X, Y)$.
   - Operational reality (In-Situ): $D_{\text{train}} \sim P_{\text{clean}}$ or $P_{\text{corrupt}}$, but deployed test data $D_{\text{test}} \sim P_{\text{corrupt}}(X, Y)$ without ground-truth labels.
   - Absence of an uncorrupted validation oracle.
5. **Evaluation Metric Formulation:**
   - Unweighted Macro-F1 across classes with strict `zero_division=0`:
     $$\text{Macro-F1} = \frac{1}{C} \sum_{c=1}^C \frac{2 \cdot \text{TP}_c}{2 \cdot \text{TP}_c + \text{FP}_c + \text{FN}_c}$$

#### Supporting Artifacts:
- `docs/methodology.md`
- `results/manuscript_audit/research_intake.md` (Section 5)

---

### Section 5: Proposed Methodology (RobustSelect)

#### Content Plan:
1. **Architectural Pipeline Overview:**
   - 7-stage workflow diagram (Figure 1).
2. **Phase 3 Offline Profiling Grid:**
   - 3,120 active runs across 6 base models × 520 perturbation conditions to map degradation drops $\Delta(m, p, s) = F_1^{\text{clean}}(m) - F_1^{\text{corrupt}}(m, p, s)$.
   - Categorical zero-numeric guard (strictly skipping continuous noise/outliers on Mushroom and Car Evaluation).
3. **Phase 5 Knowledge Base Construction:**
   - Agnostic global robustness prior:
     $$P_{\text{global}}(m) = \text{softmax}\left(\frac{\bar{R}(m)}{\tau}\right), \quad \tau = 0.25$$
   - Profile-informed conditional prior $P(m \mid p)$.
4. **Phase 6 In-Situ Continuous Validation Weighting:**
   - Candidate models evaluated via 3-fold cross-validation on corrupted training data, yielding validation scores $v = [v_1, \dots, v_6]$.
   - Softmax transformation with temperature scaling $\tau = 0.25$:
     $$\hat{v}_m = \text{softmax}\left(\frac{\text{minmax}(v_m)}{\tau}\right)$$
     with uniform fallback ($1/6$) when spread $\max(v) - \min(v) < 0.01$.
5. **Hybrid Adaptive Weight Formulation (Method M5):**
   $$w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m, \quad \sum_{m=1}^6 w_m = 1.0$$
   - Nested Leave-One-Dataset-Out (LODO) tuning of $\alpha^* \in \{0.0, 0.25, 0.50, 0.75, 1.0\}$.
   - Delineation between Knowledge Base LODO tuning ($\alpha^* = 0.25$ in 5 folds, $0.0$ in 1 fold, $0.75$ in 2 folds) and Unseen Transfer testing (pre-frozen global $\alpha^* = 0.25$).
6. **Selection Paradigms M1–M5, Prior-Only, and Oracle:**
   - M1: Discrete Argmax CV (`best_single`).
   - M2: Static Equal Weighting ($w = 1/6$).
   - M3: Continuous In-Situ CV Softmax ($\alpha = 0.0$).
   - M4: Historical Discrete Selection (Argmax $P_{\text{global}}$, Li et al. inspired).
   - M5: Hybrid Adaptive Blend.
   - Prior-Only: Static historical prior ensemble ($\alpha = 1.0$).
   - Oracle: Theoretical upper bound ceiling (best test model).
7. **External Baselines (Amendment 4):**
   - Caruana Greedy Selection ($B=20$ bags, forward selection with replacement optimizing validation Macro-F1).
   - KNORA-E ($k=7$ nearest validation neighbors; 100% accuracy requirement with dynamic relaxation).
   - KNORA-U ($k=7$ nearest validation neighbors; vote weighting proportional to correct neighbor count).
8. **Methodological Asymmetry Analysis:**
   - Table detailing Data Access Privilege (Clean 20% validation split for Caruana/KNORA vs. corrupted training folds for M1/M3/M5).
   - Query-level dynamic vs. corpus-level global weighting.
   - Continuous softmax weighting vs. discrete subset elimination.

#### Supporting Artifacts:
- `backend/app/services/phase6_ensemble.py`
- `backend/app/services/phase7_eval.py`
- `results/external_benchmark/src/external_baselines.py`
- `results/manuscript_audit/statistical_audit.md` (Section 5)

---

### Section 6: Experimental Setup

#### Content Plan:
1. **Benchmark Datasets ($N=10$ OpenML Datasets):**
   - 8 Knowledge Base datasets: `wine-quality` (40691), `mushroom` (24), `churn` (40701), `glass` (41), `sonar` (40), `optdigits` (28), `banknote` (1462), `car-evaluation` (991; binarized `binaryClass`).
   - 2 Unseen Transfer datasets: `adult` (179), `letter` (6).
   - Table detailing rows, numeric/categorical features, target classes, OpenML IDs, and categorical guard enforcement.
2. **Preprocessing Pipeline:**
   - Standard scaling fit strictly on training partitions (restricted to SVM, KNN, Logistic Regression).
   - Median imputation for missing numeric values; most frequent for categorical.
   - One-hot encoding for categorical variables.
3. **Perturbation Grid Parameters:**
   - Severities: Canonical $s \in \{0.05, 0.10, 0.20, 0.30\}$; Held-out $s \in \{0.15, 0.25\}$.
   - Seeds: 5 canonical random seeds (`[42, 123, 456, 789, 1001]`).
   - Stratified partition: 60% Train, 20% Validation, 20% Test.
4. **Execution Grids & Cryptographic Quarantines:**
   - Delineation: Phase 3 (3,120 offline runs), Phase 7 (950 online conditions), Amendment 4 (520 matched baseline conditions).
   - Hardware read caps: Exactly 50 physical reads for Phase 7 (Plan hash `2fa074f41d84...`); exactly 40 physical reads for Amendment 4 (Plan hash `87db2b45a2d3...`).
   - Write-ahead intent transaction logs (`read_intent.jsonl`, `read_log.jsonl`).
5. **Statistical Testing Protocol:**
   - Non-parametric framework (Demšar, 2006). Unit of analysis: $N=8$ KB datasets.
   - Friedman omnibus rank test on dataset-level means.
   - Post-hoc pairwise Wilcoxon signed-rank tests with step-down Holm-Bonferroni correction ($k=7$ family comparisons).

#### Supporting Artifacts:
- `config/phase7_plan.yaml`
- `results/external_benchmark/config/amendment_4_protocol.yaml`
- `results/manuscript_audit/results_audit.md` (Section 3, Section 4)

---

### Section 7: Empirical Results & Analysis

#### Content Plan:
1. **RQ1: Algorithmic Vulnerability Profiles (Phase 4):**
   - Table of base classifier degradation drops per perturbation.
   - Friedman test on outliers ($Q = 15.62, p = 0.0080$): tree models maintain stability (XGBoost drop 0.0195, Decision Tree 0.0262, RF 0.0309); distance/margin models fail (KNN 0.1470, SVM 0.1329).
   - Label noise degradation: Decision Tree suffers largest drop ($0.0618$). Omnibus dataset-level test inconclusive ($Q = 10.86, p = 0.0543$).
   - Feature noise and missingness show no statistically significant algorithm differentiation ($p \ge 0.3350$).
2. **RQ2 & RQ3: Meta-Feature Predictability and Dataset Similarity (Phase 4):**
   - Univariate meta-feature correlations: 204 tests, Benjamini-Hochberg FDR. 203/204 tests yield $p_{\text{adj}} > 0.80$; 1 exploratory test met FDR (RF vs imbalance ratio, $\rho = 1.0, p_{\text{adj}} = 0.0102$).
   - Mantel test of meta-feature distance vs. degradation distance: $r = -0.2117, p = 0.4239$. Proximity in meta-features does not predict similarity in degradation profiles.
3. **RQ4 & RQ5: Online Model Selection Benchmark (520 Matched KB Conditions):**
   - Master Scorecard Table (Table 4) presenting dataset-weighted means vs. condition-weighted means.
   - Omnibus Friedman rank test: $Q = 20.8331, df = 7, p = 0.004025$ (Significant at $p < 0.01$).
   - Pairwise Wilcoxon Battery:
     - M5 vs. Caruana Greedy: Diff $-0.0002$, 5W–3L, $W=17.0$, raw $p=0.9453$, rank-biserial $r_{rb}=+0.0556$, Holm $p = \mathbf{1.0}$. Statistically indistinguishable.
     - M5 vs. KNORA-U: Diff $+0.0046$, 6W–2L, $W=7.0$, raw $p=0.1484$, rank-biserial $r_{rb}=+0.6111$, Holm $p = \mathbf{0.7422}$. Inconclusive after correction.
     - M5 vs. KNORA-E: Diff $+0.0015$, 4W–4L, $W=18.0$, raw $p=1.0$, Holm $p = \mathbf{1.0}$. Statistically indistinguishable.
     - M5 vs. M2 Equal Weight: Diff $+0.0132$, 8W–0L, $W=0.0$, raw $p=0.007812$, rank-biserial $r_{rb}=+1.0$, Holm $p = \mathbf{0.0547} > 0.05$. **Not statistically significant at $\alpha = 0.05$.**
     - M5 vs. M3 CV-Weighted: Diff $-0.0002$, 3W–4L–1T, $W=14.0$, raw $p=1.0$, recomputed rank-biserial $r_{rb}=\mathbf{0.0000}$, Holm $p = \mathbf{1.0}$. Statistically indistinguishable.
   - Perturbation Breakdown: Outliers (M3 0.7510, M5 0.7498 vs M2 0.7164); Label noise (M5 0.8164 vs M1 0.7735, diff $+0.0429$).
4. **RQ6: Generalization to Held-Out Severities and Unseen Datasets:**
   - Held-Out Severities ($s \in \{0.15, 0.25\}$; 280 conditions): M5 ($0.7961$) tracks continuous CV M3 ($0.7963$) smoothly, proving stable interpolation.
   - Unseen Transfer Sets ($N=2$; 150 conditions):
     - `adult`: M5 = $0.7864$, M3 = $0.7861$.
     - `letter`: M5 = $0.9367$, M3 = $0.9372$.
     - Descriptive grand mean: M5 = $0.8616$, M3 = $0.8617$.
     - Explicit qualification: Descriptive evidence of cross-domain stability across 2 benchmarks without retraining; no inferential generalization claimed.

#### Supporting Artifacts:
- `results/manuscript_audit/results_audit.md` (Tables 1–5, Lineage Table)
- `results/manuscript_audit/statistical_audit.md` (Sections 3, 4)

---

### Section 8: Discussion

#### Content Plan:
1. **Why Does In-Situ Cross-Validation Dominate Historical Priors?**
   - Corrupted training folds still reflect the underlying geometry and feature relationships of the corrupted distribution.
   - Historical meta-learning priors represent average offline rankings across diverse datasets, which cannot adapt to instance-specific noise structures as dynamically as in-situ cross-validation.
2. **The Mechanics of Continuous vs. Discrete Ensembling:**
   - Why M2 (equal voting) collapses under extreme outliers ($0.7164$ vs $0.7498$): unscaled distance models output arbitrary probabilities that corrupt uniform voting.
   - Softmax temperature scaling ($\tau = 0.25$) down-weights severely degraded models without discarding them entirely, preserving margin diversity while mitigating failure modes.
3. **Implications of the Caruana Parity Finding:**
   - Achieving parity with Caruana ($0.8098$ vs $0.8099$) without a clean validation set demonstrates that in-situ continuous CV weighting is a viable, practical deployment strategy when uncorrupted validation data cannot be guaranteed.
4. **Computational Trade-Offs:**
   - Offline profiling cost (3,120 runs) vs. zero-cost in-situ CV ensembling.

#### Supporting Artifacts:
- `results/manuscript_audit/statistical_audit.md` (Section 5)
- `results/report_all.md`

---

### Section 9: Threats to Validity and Limitations

#### Content Plan:
1. **Construct Validity:**
   - Synthetic canonical corruptions (MCAR, Gaussian, Tukey, symmetric flips) may not capture complex multi-modal compound drift encountered in production systems.
2. **Internal Validity (Validation Access Asymmetry):**
   - External baselines (Caruana, KNORA) access uncorrupted validation partitions ($20\%$). While this highlights the strength of RobustSelect operating on corrupted training data, it prevents claiming exact architectural equivalence.
3. **External Validity:**
   - Benchmark scope is restricted to $N=8$ Knowledge Base datasets and $N=2$ unseen datasets from OpenML.
   - Scope limited to tabular classification; regression and time-series distributions are not evaluated.
4. **Statistical Validity:**
   - Small dataset-level sample size ($N=8$) limits the power of non-parametric tests after family-wise error rate control (e.g., M5 vs M2 Holm $p = 0.0547$).
   - Proper interpretation of null results: Failure to reject $H_0$ between M5 and M3 ($p = 1.0$) demonstrates absence of detectable prior advantage under evaluated conditions, not proof that meta-priors can never aid model selection.

#### Supporting Artifacts:
- `results/manuscript_audit/statistical_audit.md` (Section 6)
- `results/manuscript_audit/manuscript_readiness_assessment.md`

---

### Section 10: Conclusion and Future Work

#### Content Plan:
1. **Summary of Verified Scientific Findings:**
   - Tabular model vulnerability is perturbation-specific.
   - In-situ continuous cross-validation weighting provides the dominant selection signal.
   - Historical robustness priors achieve empirical parity but do not confer a statistically detectable benefit over continuous CV alone under tested conditions.
   - In-situ ensembling matches clean-validation greedy selection without requiring pristine data.
2. **Future Research Directions:**
   - Instance-Level Dynamic Weighting ($\alpha(x)$): Dynamically modulating prior weight based on local validation uncertainty.
   - Scaling Knowledge Bases to 50+ Datasets across specialized domains.
   - Real-world streaming drift and adversarial shift benchmarks.
   - Incorporating modern tabular deep architectures (TabNet, FT-Transformer, TabPFN).

#### Supporting Artifacts:
- `results/manuscript_audit/research_contributions.md`

---

### Section 11: References

#### Content Plan:
- Formatted BibTeX bibliography containing all 14 primary verified citations with verified DOIs and stable URLs.

#### Supporting Artifacts:
- `results/manuscript_audit/reference_audit.md`
- `results/manuscript/reference_mapping.md`
