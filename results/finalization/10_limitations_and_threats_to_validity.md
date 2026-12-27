# ROBUSTSELECT — LIMITATIONS & THREATS TO VALIDITY
**Document ID:** RS-AUDIT-10  
**Timestamp:** 2026-10-31T11:02:00+05:30  
**Phase:** Project Finalization & Research Readiness  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  

---

## 1. Executive Summary

Transparent disclosure of methodological boundaries, statistical power constraints, and experimental scope is essential for research credibility. This audit catalogs all threats to internal, external, construct, and statistical conclusion validity inherent to the **RobustSelect** study.

---

## 2. Threats to Statistical Conclusion Validity

### 2.1 Sample Size & Statistical Power Constraints
- **Number of Benchmark Datasets ($N=8$ Knowledge Base):**
  - Demšar (2006) notes that the two-tailed Wilcoxon signed-rank test has a minimum achievable $p$-value of $\frac{1}{2^{N-1}} = \frac{1}{128} \approx 0.0078125$ when $N=8$.
  - Consequently, after applying Holm-Bonferroni correction across 4 comparisons, the lowest achievable adjusted $p$-value is $0.0078125 \times 4 = 0.03125$.
  - While sufficient to detect the large effect size between M5 and M2 ($W=0, p_{\text{adj}}=0.0312$), statistical power is limited for detecting subtle differences ($\Delta < 0.005$) between M5 and M3.
- **Unseen Generalization Datasets ($N=2$):**
  - With only two unseen datasets (`adult` and `letter`), inferential hypothesis testing is statistically invalid. Results on unseen datasets are reported strictly as descriptive case studies.

### 2.2 Correlational Nature of Meta-Feature Relationships
- Findings F1 through F4 (linking dataset meta-features to model rankings) are strictly observational Spearman correlations and Mantel distance tests.
- We cannot infer causal mechanisms determining why specific models degrade on particular datasets based on meta-feature distances alone.

---

## 3. Threats to Internal Validity

### 3.1 Small-Sample Variance on Forensic & Biological Datasets
- `glass` ($N=214$) and `sonar` ($N=208$) feature small total observation counts.
- Under a 60/20/20 split, test partitions contain $\approx 42$ observations. Stratified sampling preserves class ratios, but individual misclassifications exert high leverage on Macro-F1 scores ($\approx \pm 2.4\%$).
- Averaging across 5 independent random seeds mitigates, but does not entirely eliminate, partition variance.

### 3.2 Probability Calibration Approximations
- Support Vector Classifiers (`SVC`) do not natively emit calibrated posterior probabilities.
- While Platt calibration (`CalibratedClassifierCV(method='sigmoid')`) was fitted strictly on training folds, sigmoid scaling can produce overconfident probabilities in extreme outliers.

---

## 4. Threats to External Validity (Generalizability)

### 4.1 Scope of Candidate Model Library ($K=6$)
- Candidate algorithms encompass the six primary classical tabular architectures:
  $$\{\text{Logistic Regression}, \text{KNN}, \text{Decision Tree}, \text{Random Forest}, \text{SVM (RBF)}, \text{XGBoost}\}$$
- The study did not include modern deep tabular architectures (e.g., TabNet, FT-Transformer, SAINT) or Bayesian Neural Networks. Whether deep tabular models exhibit distinct transferability under corruption remains an open research question.

### 4.2 Artificial vs Natural Data Degradation
- Perturbations were generated using controlled mathematical processes:
  - Missingness: Missing Completely at Random (MCAR)
  - Feature Noise: Additive zero-mean Gaussian ($\mathcal{N}(0, \sigma^2)$)
  - Outliers: Heavy-tailed uniform extreme values outside $k \cdot \text{IQR}$
  - Label Noise: Uniform symmetric random label corruption
- In enterprise applications, corruptions are frequently **Missing Not at Random (MNAR)**, covariate shifts, or non-stationary temporal drift.

---

## 5. Summary of Mitigations & Integrity Declarations

| Identified Threat | Category | Methodological Mitigation Implemented |
| :--- | :---: | :--- |
| Low $N=8$ statistical power | Statistical | Evaluated 2,000-resample bootstrap CIs and reported exact rank-biserial effect sizes. |
| Small dataset variance | Internal | Aggregated over 5 fixed replication seeds and 950 individual conditions. |
| Over-claiming generalizability | External | Explicitly qualified findings as applicable to classical tabular models under synthetic MCAR/Gaussian/outlier corruptions. |
| Reporting bias | Construct | Ratified pre-registered protocol before execution; published honest null result for M5 vs M3. |

---

## 6. Audit Conclusion

The documented threats to validity do not undermine the core conclusions of the study, provided that findings are reported within their defined operational boundaries.
