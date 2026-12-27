# GAMMA AI PROMPT 2: SLIDES 11 TO 15
**Target Generation:** Slides 11 to 15 of 15 (Part 2 of Final College Project Presentation)  
**Project:** RobustSelect – Adaptive Model Selection Under Data Quality Variations  
**Institute:** Vishwakarma Institute of Technology (VIT), Pune  
**Department:** Department of Computer Engineering (Academic Year 2026–27)  

---

```text
Create a highly professional, academic, 16:9 widescreen engineering presentation containing EXACTLY 5 SLIDES (Slides 11 to 15 of a 15-slide final B.Tech project presentation).

CRITICAL CONTINUATION & DESIGN INSTRUCTIONS:
- CONTINUATION RULE: This deck is the SEAMLESS SECOND HALF of the 15-slide presentation generated in Part 1.
  * DO NOT generate a new Title Slide, Agenda, or Overview.
  * START DIRECTLY with Slide 11: Experimental Protocol & Cryptographic Quarantine Design.
  * Number the slides strictly from "Slide 11 of 15" to "Slide 15 of 15".
- Exact Theme & Visual Parity with Part 1:
  * Primary / Dominant: Deep VIT Navy (#002147) for headers, title banners, and primary structural elements.
  * Secondary Accent: Academic Warm Gold (#C5A059) for callouts, key metrics, and emphasis lines.
  * Tertiary Alert Accent: Academic Crimson Maroon (#800000) for failure cases, outlier breakdowns, and limitations.
  * Canvas Background: Clean Crisp Minimalist Canvas (#F8FAFC).
  * Card Containers: Crisp White (#FFFFFF) with subtle 1px border (#E2E8F0) and soft shadow.
  * Text Colors: Deep Charcoal (#0F172A) for body text; Muted Slate (#475569) for subtitles and metadata.
- Typography: Clean, high-legibility sans-serif (Inter / Plus Jakarta Sans / Arial), bold titles (26-30pt), card headers (14-16pt), body text (12-14pt).
- Framing: Every slide MUST feature:
  * Top Institutional Header: "Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering"
  * Top Right: Official VIT institutional logo placement.
  * Bottom Footer: Left: "B.Tech Final Year Project — Group 2 (2026–27) | Guide: Prof. Nilam Honmane" | Center: "RobustSelect: Adaptive Model Selection Under Data Quality Variations" | Right: "Slide X of 15" (Numbered Slide 11 of 15 through Slide 15 of 15).
- Scientific Integrity: Follow the exact numerical tables, statistical test results, and objective conclusions detailed below. Do not claim M5 is statistically superior to M3 or Caruana.

================================================================================
SLIDE 11: EXPERIMENTAL PROTOCOL & CRYPTOGRAPHIC QUARANTINE DESIGN
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 11 of 15
- Slide Title: Experimental Protocol & Cryptographic Quarantine Design
- Layout: 3-column structured technical card layout (Phase 7 Grid, Anti-Leakage Quarantine, Amendment 4 Benchmark).
- Card 1: Phase 7 Full Evaluation Grid (950 Conditions)
  * Datasets: 8 Knowledge-Base Datasets and 2 Unseen Transfer Datasets: Adult and Letter.
  * Canonical Random Seeds: [42, 123, 456, 789, 1001] (5-fold replication across all splits).
  * Main KB Grid: 520 conditions across canonical severities {0.05, 0.10, 0.20, 0.30}.
  * Held-Out Severity Evaluation: 280 conditions across unseen severities {0.15, 0.25} to test interpolation.
  * Unseen Transfer Evaluation: 150 conditions on completely held-out datasets (Adult, Letter).
  * Total Phase 7 Executions: Exactly 950 conditions (Pre-registered Plan Hash: 2fa074f41d84...).
- Card 2: Cryptographic Anti-Leakage Firewall
  * Physical Isolation: Stratified split across 60% train, 20% validation, and 20% test partitions.
  * Partition Access Guard: Test split access strictly capped at exactly 50 physical reads (10 datasets x 5 seeds), logged with write-ahead intent transactions.
  * Metric Definition: Unweighted Macro-F1 (macro average across classes, zero_division=0) to handle class imbalance rigorously.
- Card 3: Amendment 4 External Test Benchmark
  * External Baselines: Caruana Greedy Selection (B=20), KNORA-E (k=7), and KNORA-U (k=7) evaluated across all 520 KB conditions.
  * Audit Quarantine: Separate protocol lock hash 87db2b45a2d3... with exactly 40 physical reads (8 datasets x 5 seeds).
  * Integrity: Pre-registered execution; frozen Phase 7 results (950 conditions, 50 reads) remain entirely unmodified and separate.

================================================================================
SLIDE 12: RESULTS AND VISUALIZATIONS
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 12 of 15
- Slide Title: Final Phase 7 Empirical Results & Visualizations
- Layout: Split layout — Left: Authoritative Dataset-Weighted Performance Table; Right: Comparative Bar Chart & Perturbation Breakdown.
- Mandatory Results Table (Phase 7 Test Split — Dataset-Weighted Mean Macro-F1 across 8 KB Datasets):
  -------------------------------------------------------------------------
  Method Key | Method Name                     | Selection Paradigm       | Mean Macro-F1
  -------------------------------------------------------------------------
  Ref        | Oracle Upper Bound (Ceiling)*   | Test Split Best Model    | 0.8268
  M3         | CV-Weighted Ensemble            | In-situ Continuous       | 0.8100
  M5         | RobustSelect Hybrid Adaptive    | Prior + In-situ CV Blend | 0.8098
  Ref        | Prior-Only Ensemble             | Historical Meta-Prior    | 0.8037
  M2         | Equal-Weight Uniform Ensemble   | Fixed Uniform (1/6)      | 0.7966
  M4         | Historical Prior Selection      | Discrete Global Prior    | 0.7919
  M1         | Best Single Model (CV)          | In-situ Discrete CV      | 0.7887
  -------------------------------------------------------------------------
  *Oracle is a theoretical test-set ceiling, not a deployable selection method.
- Comparative Bar Chart (Clean Horizontal Bars with exact scores):
  * CHART AXIS FORMATTING REQUIREMENT: Set horizontal X-axis range strictly from 0.0 to 1.0 (or 0.0 to 0.90) with ticks at [0.0, 0.2, 0.4, 0.6, 0.8, 1.0].
  * CRITICAL: The bar lengths must scale proportionally so that the Oracle bar (0.8268) has comfortable breathing room and is NOT visually clipped at the chart border or card edge.
  * Every bar must display its exact value label to the right of the bar:
    - Oracle: 0.8268 (Hatched Maroon / Accent #800000 - Theoretical Ceiling)
    - M3 (CV-Weighted): 0.8100 (Deep Navy #002147)
    - M5 (Hybrid Adaptive): 0.8098 (Academic Gold #C5A059)
    - Prior-Only: 0.8037 (Muted Slate #475569)
    - M2 (Equal Weight): 0.7966 (Muted Slate #64748B)
    - M4 (Historical): 0.7919 (Muted Slate #64748B)
    - M1 (Best Single): 0.7887 (Muted Slate #94A3B8)
- Key Performance Insights & Perturbation Verification:
  * Parity of M3 & M5: M3 (0.8100) and M5 (0.8098) achieve virtually indistinguishable performance (diff = -0.0002; paired Wilcoxon p = 1.0).
  * Observed Advantage over Uniform Voting: M5 outperforms M2 (0.7966) by +0.0132 in dataset-level means (8-0-0 sweep across all datasets, raw p = 0.0078, Holm p = 0.0547).
  * Perturbation Breakdown (Empirically verified against frozen Phase 7 test runs; 120 canonical conditions per perturbation):
    - Outliers (n=120): M3 (0.7510) and M5 (0.7498) substantially outperform M2 (0.7164), demonstrating that uniform voting suffers severe penalties when distance/margin models fail under unscaled outliers.
    - Label Noise (n=120): M5 (0.8164) achieves top stability, outperforming single model selection (M1: 0.7735) by +0.0429 Macro-F1.

================================================================================
SLIDE 13: EXTERNAL BASELINE BENCHMARK – AMENDMENT 4
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 13 of 15
- Slide Title: External Baseline Benchmark – Amendment 4
- Mandatory Subtitle / Notice: Experimentally obtained results for implementations of published baseline methods across the 520 matched conditions; not numerical figures copied from external papers.
- Layout: 2-column comparison layout — Left: Full Numerical Scorecard Table (All 10 Methods); Right: Statistical Hypothesis Testing & Methodological Limitations.
- Comprehensive Benchmark Table (Dataset-Weighted Mean Macro-F1 across 520 Conditions):
  ------------------------------------------------------------------------------------------
  Method Name                   | Paradigm               | Validation Data Split | Mean Macro-F1
  ------------------------------------------------------------------------------------------
  Ref: Oracle Upper Bound       | Theoretical Ceiling    | Test Split (Cheating) | 0.8268
  M3 CV-Weighted Ensemble       | In-situ Softmax Ensem. | Corrupted Train (3-CV)| 0.8100
  Caruana Greedy (ICML 2004)    | Forward Stepwise Ensem.| Clean Validation (20%)| 0.8099
  M5 RobustSelect Hybrid        | Adaptive Prior + CV    | Corrupted Train + Pri.| 0.8098
  KNORA-E (Ko et al., 2008)     | Dynamic Selection (DES)| Clean Validation (20%)| 0.8083
  KNORA-U (Ko et al., 2008)     | Dynamic Selection (DES)| Clean Validation (20%)| 0.8051
  Ref: Prior-Only               | Historical Meta-Prior  | Historical KB         | 0.8037
  M2 Equal-Weight Uniform       | Fixed Voting (w=1/6)   | None                  | 0.7966
  M4 Historical (Li et al. insp)| Discrete Global Prior  | Historical KB         | 0.7919
  M1 Best Single Model          | Discrete In-situ CV    | Corrupted Train (3-CV)| 0.7887
  ------------------------------------------------------------------------------------------
- External Baseline Implementation Details:
  * Caruana Greedy: Stepwise forward selection with replacement (B=20) directly optimizing validation Macro-F1.
  * KNORA-E: Dynamic Oracle Eliminate; selects base models with 100% accuracy on k=7 validation neighbors.
  * KNORA-U: Dynamic Oracle Union; selects models with >=1 correct neighbor, weighting votes by correct count.
- Demšar Statistical Hypothesis Testing Summary:
  * Omnibus Friedman Rank Test: Q = 20.8331, df = 7, p = 0.004025 (Statistically significant at p < 0.01; rejects null hypothesis of equal performance across methods).
  * M5 vs Caruana: Mean diff = -0.0002, 5 wins / 3 losses, Wilcoxon W = 17.0, raw p = 0.9453, Holm p = 1.0 (Statistically equivalent).
  * M5 vs KNORA-U: Mean diff = +0.0046, 6 wins / 2 losses, rank-biserial r = +0.6111, raw p = 0.1484, Holm p = 0.7422 (Inconclusive after Holm correction).
  * M5 vs M2: Raw p = 0.0078, but Holm-adjusted p = 0.0547 (> 0.05; not statistically significant at 0.05 level).
  * M5 vs M3: Mean diff = -0.0002, Wilcoxon W = 14.0, raw p = 1.0, Holm p = 1.0 (No statistically detectable difference).
- Critical Methodological Caveat (In-Situ vs Clean Validation Access):
  * Caruana and KNORA baselines require access to an uncorrupted validation partition for ensemble construction and local competence estimation.
  * RobustSelect (M5) and M3 operate strictly in-situ using cross-validation on corrupted training data.
  * Matching Caruana (0.8098 vs 0.8099) without an uncorrupted validation set is an empirical strength, but differing validation access remains an essential methodological distinction.

================================================================================
SLIDE 14: RESEARCH CONTRIBUTIONS, LIMITATIONS & FUTURE SCOPE
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 14 of 15
- Slide Title: Research Contributions, Limitations & Future Scope
- Layout: 3 distinct, vertically balanced cards (Gold Accent: Contributions; Crimson Accent: Limitations; Navy Accent: Future Scope).
- Card 1: Key Research Contributions (Academic Gold Accent)
  * Empirical Vulnerability Mapping: Systematically mapped algorithm fragility across 4 canonical tabular corruptions.
  * In-Situ Continuous CV Ensembling: Demonstrated that continuous softmax CV weighting (M3/M5) provides robust defense against severe noise and outliers without requiring clean validation data.
  * Empirical Audit of Robustness Priors: Pre-registered evaluation of whether historical meta-learning priors improve upon validation weighting under corruption.
  * External Benchmark Parity: Demonstrated empirical near-parity to Caruana Greedy Selection (0.8098 vs 0.8099) under strictly harder observational conditions (corrupted training CV vs clean validation).
  * Cryptographic Reproducibility: Fully audited framework with write-ahead intent logs, strict partition read caps (50 for Phase 7, 40 for Amendment 4), and SHA-256 protocol locks (2fa074f41d84... and 87db2b45a2d3...).
- Card 2: Methodological Limitations (Academic Crimson Accent)
  * Knowledge Base Constraints: Dataset-level inferential statistics are restricted to N=8 knowledge-base datasets across 950 Phase 7 online evaluation conditions (derived from 3,120 offline profiling runs in Phase 3).
  * Limited Unseen Transfer: Transfer evaluated on 2 completely unseen datasets (Adult, Letter; 150 conditions); broader cross-domain transfer remains descriptive.
  * Absence of Prior Advantage: The hybrid method (M5) does not demonstrate a statistically detectable advantage over continuous CV weighting (M3) (paired Wilcoxon p = 1.0).
  * Observational Asymmetry: External baselines utilize clean validation data, whereas M1/M3/M5 operate strictly on corrupted training data.
- Card 3: Future Research Roadmap (VIT Navy Accent)
  * Scaling to 50+ Datasets: Expand the historical knowledge base to large-scale OpenML benchmarking suites across specialized domains.
  * Instance-Level Dynamic Alpha: Investigate sample-specific adaptive blending alpha(x) dynamically weighted by local validation uncertainty.
  * Real-World Distribution Shifts: Extend beyond synthetic corruptions to temporal covariate shifts, streaming concept drift, and adversarial attacks.
  * Foundation Models: Incorporate modern tabular architectures (TabNet, FT-Transformer, TabPFN) into the base model candidate pool.

================================================================================
SLIDE 15: CONCLUSION, KEY REFERENCES & ACKNOWLEDGEMENTS
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 15 of 15
- Slide Title: Conclusion, Key References & Acknowledgements
- Layout: Split layout — Left: Summary Conclusions & Institutional Acknowledgements; Right: Formally Formatted Academic Bibliography.
- Core Scientific Conclusions:
  * Fragility and algorithm rankings are strictly perturbation- and dataset-dependent: tree models demonstrate high resilience specifically under outliers and Gaussian feature noise, whereas distance and margin models collapse under unscaled outliers, and ranking concordance fails to transfer universally across all corruption types.
  * In-situ cross-validation provides the dominant selection signal: historical robustness priors achieve near-parity (0.8098 vs 0.8100) but provide no statistically detectable improvement over continuous CV weighting.
  * RobustSelect matches published state-of-the-art ensembling (Caruana Greedy: 0.8099) and numerically exceeds dynamic selection (KNORA-U: 0.8051) under realistic scenarios where no clean validation set is available.
- Academic Bibliography (Exact Peer-Reviewed Citations):
  * Caruana, R., Niculescu-Mizil, A., Crew, G., & Ksikes, A. (2004). Ensemble selection from libraries of models. In Proc. 21st ICML, pp. 18–25. DOI: 10.1145/1015330.1015432.
  * Ko, A. H., Sabourin, R., & Britto, A. S. (2008). From dynamic classifier selection to dynamic ensemble selection. Pattern Recognition, 41(5), pp. 1718–1731. DOI: 10.1016/j.patcog.2007.10.005.
  * Cruz, R. M. O., Hafemann, L. G., Sabourin, R., & Cavalcanti, G. D. C. (2018). DES-lib: A dynamic ensemble selection library in Python. Journal of Machine Learning Research (JMLR), 19(8), pp. 1–5.
  * Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. Journal of Machine Learning Research (JMLR), 7, pp. 1–30.
  * Feurer, M., Eggensperger, K., Falkner, S., Lindauer, M., & Hutter, F. (2022). Auto-sklearn 2.0: Hands-free AutoML via meta-learning. Journal of Machine Learning Research (JMLR), 23(261), pp. 1–61.
  * Whang, S. E., Roh, Y., Song, H., & Lee, J.-G. (2021). Data collection and quality challenges in deep learning: A data-centric AI perspective. IEEE Data Engineering Bulletin, 44(1), pp. 11–23. (Expanded in The VLDB Journal, 32, pp. 791–813, 2023, DOI: 10.1007/s00778-022-00775-9).
- Institutional Acknowledgements & Provenance:
  * Department of Computer Engineering, Vishwakarma Institute of Technology (VIT), Pune.
  * Sincere gratitude to Project Guide Prof. Nilam Honmane for invaluable guidance, academic mentorship, and critical evaluation throughout this research.
  * Project Repository: RobustSelect Internal Capstone Workspace, Group 2 (Academic Year 2026–27).
```
