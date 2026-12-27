# ROBUSTSELECT — CACHED PREDICTION FEASIBILITY & ARTIFACT AUDIT
**Document ID:** RS-EXT-06  
**Timestamp:** 2026-10-31T11:52:00+05:30  
**Phase:** External Research Benchmarking & Feasibility Audit  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Target Output Directory:** `results/external_benchmark/research/`  
**Supercedes:** None (New audit deliverable)

---

## 1. Executive Summary: Feasibility Gate Findings

In accordance with user instructions, an exhaustive audit of the actual saved Phase 7 experimental artifacts was conducted before attempting any baseline implementation.

### Critical Technical Findings:
1. **Phase 7 Saved Only Scalar Metrics, Not Prediction Matrices:**  
   The primary artifact, `results/phase7/test_runs.parquet`, contains only condition-level aggregated scalar metrics (`m1_best_single_f1`, `m2_equal_weight_f1`, `m3_cv_weighted_f1`, etc.). Raw individual model prediction probability arrays ($\hat{P}_m(y | X_{\text{test}})$ and $\hat{P}_m(y | X_{\text{val}})$) were held transiently in system memory during loop execution and were **not written to disk**.
2. **Dynamic Ensemble Selection (KNORA-E / KNORA-U) Requires Continuous Feature Vectors ($X$):**  
   Dynamic Ensemble Selection algorithms find local competence regions via $k$-Nearest Neighbors ($k$-NN) in the **feature space** ($X_{\text{test}}$ query points matched against $X_{\text{val}}$ DSEL points). By mathematical definition, KNORA-E and KNORA-U cannot operate on predicted probability matrices alone; they strictly require the feature coordinates $X$.
3. **The "Zero-Test-Read from Cached Predictions" Claim is Technically Invalid:**  
   Because neither raw prediction matrices nor feature vectors were serialized to disk in Phase 7, evaluating KNORA-E, KNORA-U, or Caruana on held-out test splits cannot be performed without reloading the dataset partitions.
4. **M4 is an Adapted Implementation, Not an Exact Reproduction:**  
   Code inspection of `phase6_ensemble.py` and `phase7_eval.py` reveals that M4 selects the single model with the highest dataset-agnostic global historical prior ($P_{\text{global}}$) across 7 historical LODO training datasets using 14 meta-features. It does not implement Li et al. (2022)'s exact 32-meta-feature 1-NN dataset matching. All documentation has been updated to reflect this distinction.

---

## 2. Item-by-Item Verification of Requirement B

| Audit Item | Artifact Checked | Result | Technical Explanation |
| :--- | :--- | :---: | :--- |
| **1. Are individual classifier predictions available?** | `results/phase7/test_runs.parquet` | **MISSING** | `test_runs.parquet` stores 950 rows with 16 columns of scalar metrics (`m1_best_single_f1` through `ref_prior_only_f1`). Individual classifier prediction arrays ($\hat{y}_{m}$ or $\hat{P}_m$) were not serialized. |
| **2. Are predictions available for every relevant validation fold?** | `results/phase7/` | **MISSING** | In Phase 7, 3-fold Stratified CV on perturbed training splits computed scalar $v_i$ scores. Out-of-fold validation probability arrays were discarded after metric computation. |
| **3. Are validation labels and sample ordering preserved?** | `results/phase7/recovery_cache/*.json` | **PARTIAL** | Recovery cache files store partition row indices (`train_indices`, `val_indices`, `test_indices`), but not the feature values or label arrays themselves. |
| **4. Is the data needed for dynamic selection available?** | Feature matrices $X_{\text{val}}, X_{\text{test}}$ | **MISSING** | KNORA-E and KNORA-U require $k$-NN distance computation in feature space ($X$). This requires raw feature columns, which are absent from prediction summaries. |
| **5. Can test predictions be generated without accessing test labels during selection?** | Algorithmic logic | **YES** | All candidate methods (KNORA, Caruana) use strictly validation data ($X_{\text{val}}, y_{\text{val}}$) for competence estimation and model weighting. Test labels $y_{\text{test}}$ are never seen during selection. |

---

## 3. Algorithmic Requirements of the Three Proposed Baselines

### 3.1 KNORA-E (Ko et al., 2008; Cruz et al., 2018)
- **Reference:** Ko, A. H. R., Sabourin, R., & Britto, A. S. (2008). *From dynamic classifier selection to dynamic ensemble selection.* Pattern Recognition, 41(5), 1718–1731. DOI: [10.1016/j.patcog.2007.10.001](https://doi.org/10.1016/j.patcog.2007.10.001).
- **Exact Algorithm:**
  1. For query test point $x_q$, find its $k$ nearest neighbors in validation set (DSEL): $\omega_q = \{x_{v,1}, \dots, x_{v,k}\}$ (default $k=7$).
  2. Identify subset of classifiers $C^* \subseteq \mathcal{C}$ that correctly classify **all** $k$ samples in $\omega_q$ (100% local accuracy).
  3. If $|C^*| > 0$, ensemble $C^*$ by majority voting or average predicted probabilities.
  4. If $|C^*| == 0$, decrease neighborhood size to $k-1$ and repeat.
  5. If $k=1$ and $|C^*| == 0$, fall back to uniform voting across the entire pool $\mathcal{C}$.
- **Data Dependency:** Strictly requires continuous feature coordinates $X_{\text{val}}$ and $X_{\text{test}}$, validation labels $y_{\text{val}}$, and test predictions $\hat{P}_m(y | x_q)$.

### 3.2 KNORA-U (Ko et al., 2008; Cruz et al., 2018)
- **Reference:** Same publication as above.
- **Exact Algorithm:**
  1. For query test point $x_q$, find its $k$ nearest neighbors in DSEL: $\omega_q$ ($k=7$).
  2. Identify all classifiers $C^* \subseteq \mathcal{C}$ that correctly classify **at least one** sample in $\omega_q$.
  3. Assign each classifier $c_j \in C^*$ a vote weight $w_j = \sum_{x_i \in \omega_q} \mathbb{I}(c_j(x_i) == y_i)$.
  4. Aggregate predictions via weighted voting: $P(y = c | x_q) \propto \sum_{c_j \in C^*} w_j \cdot P(y = c | x_q, c_j)$.
- **Data Dependency:** Strictly requires continuous feature coordinates $X_{\text{val}}$ and $X_{\text{test}}$, validation labels $y_{\text{val}}$, and test predictions $\hat{P}_m(y | x_q)$.

### 3.3 Caruana Greedy Ensemble Selection (Caruana et al., 2004)
- **Reference:** Caruana, R., Niculescu-Mizil, A., Crew, G., & Ksikes, A. (2004). *Ensemble selection from libraries of models.* Proceedings of ICML '04, pp. 18–25. DOI: [10.1145/1015330.1015432](https://doi.org/10.1145/1015330.1015432).
- **Exact Algorithm:**
  1. Initialize empty ensemble $E = \emptyset$.
  2. For $t = 1, \dots, B$ (iterations, default $B=20$):
     - For each candidate model $m \in \mathcal{C}$, evaluate ensemble candidate $E' = E \cup \{m\}$ on validation set: $\hat{P}_{E'}(y | X_{\text{val}}) = \frac{1}{|E'|} \sum_{e \in E'} \hat{P}_e(y | X_{\text{val}})$.
     - Compute validation Macro-F1 against $y_{\text{val}}$.
     - Select model $m^*$ that maximizes validation Macro-F1: $E \leftarrow E \cup \{m^*\}$.
  3. Compute final test prediction as uniform average over selected bag: $\hat{P}_E(y | X_{\text{test}}) = \frac{1}{B} \sum_{e \in E} \hat{P}_e(y | X_{\text{test}})$.
- **Data Dependency:** Operates entirely on predicted probability matrices $\hat{P}_m(y | X_{\text{val}})$, $\hat{P}_m(y | X_{\text{test}})$, and validation ground truth $y_{\text{val}}$. Does not require raw feature coordinates $X$.

---

## 4. Why Scientific Correctness Trumps the Zero-Read Claim

In accordance with user instructions:  
> *"If the zero-test-read approach is not technically valid, explain why before proceeding. Scientific correctness is more important than maintaining a zero-read claim."*

We report unequivocally:
1. **The claim that KNORA-E, KNORA-U, and Caruana could be executed without reading test partitions was based on the mistaken premise that Phase 7 had serialized the per-instance prediction matrices and feature vectors.**
2. **Because `test_runs.parquet` contains only scalar summary metrics, evaluating any new model or ensemble on the test split requires re-instantiating the test feature matrix $X_{\text{test}}$ from disk.**
3. **Improvising or attempting to approximate $k$-NN feature distances from summary metrics would violate scientific integrity and produce fabricated results.**

---

## 5. Three Concrete Options for the User to Authorize

To proceed with complete scientific honesty and zero ambiguity, the following three options are available:

### Option 1: Validation-Only External Benchmark (Zero Test Reads, 100% Safe)
- **Protocol:** Evaluate KNORA-E, KNORA-U, Caruana, and M1–M5 strictly on the **validation partitions** ($X_{\text{val}}, y_{\text{val}}$) across all 8 Knowledge Base datasets and all corruptions.
- **Test Partition Reads:** **Exactly 0.** Completely isolates the experiment from held-out test splits.
- **Scientific Deliverable:** Provides a direct, head-to-head experimental comparison table and statistical rank tests (Friedman and Wilcoxon) between local dynamic selection (KNORA), discrete ensembling (Caruana), and continuous weighting (M3/M5) under identical corrupted conditions.
- **Execution Location:** Isolated in `results/external_benchmark/`.

### Option 2: Formally Ratified External Test Benchmark (Dedicated Read Log)
- **Protocol:** Ratify an explicit **External Benchmark Protocol** with its own separate, append-only read log (`results/external_benchmark/eval_audit.log`).
- **Test Partition Reads:** Read the 50 test partitions into an isolated script, evaluate the base models, KNORA-E, KNORA-U, and Caruana, and compute test Macro-F1.
- **Protection of Phase 7:** Phase 7 files (`phase7_results.json`, `test_runs.parquet`, `read_log.jsonl`) remain permanently frozen and locked.
- **Scientific Deliverable:** Direct numerical comparison table on the exact Phase 7 test splits.

### Option 3: Literature & Contextual Analysis Alone (No New Code Execution)
- **Protocol:** Retain the verified documents in `results/external_benchmark/research/` (which already contain the adapted comparison against Li et al. / M4, and the contextual comparisons against Walmsley et al., Xu et al., and Caruana et al.).
- **Deliverable:** Sufficient for academic submission, highlighting the empirical ensembling win ($+1.31\%$) and explaining the theoretical bounds of meta-transfer.
