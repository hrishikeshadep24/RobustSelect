# Point-by-Point Response to Reviewers — Paper #314

**Title:** *RobustSelect: Adaptive Model Selection Under Data Quality Variations*  
**Authors:** Hrishikesh Sanjay Adep and Nilam Sahebrao Honmane  
**Revised Deliverable:** Single-Column AIP Camera-Ready Manuscript (`main.tex` / `main.pdf`, 6 pages, no headers/footers/page numbers, sequential IEEE citations [1]–[20]).

We thank the Program Committee and Reviewers #2, #3, #4, and #6 for their constructive, thorough, and candid evaluations. Every substantive concern has been addressed with new full-scale experiments across all 20 OpenML datasets (expanded from $N=8+2=10$ to $N=8+12=20$, covering 1,240 main conditions + 380 new stress-test runs + 280 CV fold-count runs), formal equivalence and bootstrap testing, matched-information external baselines, complexity profiling, hyperparameter sensitivity sweeps, and manuscript/figure cleanup.

---

## Summary of Major Revisions

1. **Matched-Information External Baselines (Corrupted Validation & Corrupted 3-Fold OOF):** Alongside the privileged `CleanVal` upper bound, we implemented and evaluated `Caruana`, `KNORA-E`, and `KNORA-U` under both `CorruptVal` (20% validation corrupted at the target training severity) and matched `OOF` (3-fold out-of-fold predictions on corrupted $D_{\text{train}}$ only, matching M3/M5's exact information budget).
2. **Dataset Expansion ($N=8+2 \to N=8+12=20$ Benchmarks, 1,240 Main Conditions):** Expanded out-of-domain unseen evaluation from 2 datasets to 12 diverse OpenML benchmarks (Table II lists characteristics and per-dataset Macro-F1 for all 20 datasets).
3. **Formal Equivalence (TOST), Bootstrap CIs, and Complete Ablations:** Added Two One-Sided Tests (TOST, $\Delta_{\text{eq}} = \pm 0.005$), 2,000-bootstrap 95% CIs, rank-biserial correlations ($r_{rb}$), `Always-XGBoost`, `Always-Random Forest`, `Top-2/3 Uniform CV`, `Linear-CV` (No Softmax), `Raw-CV`, and `Prior-Only` ($\alpha=1.0$).
4. **Honest Reframing of Novelty & Prior Parity (M3 vs. M5):** Abstract, Introduction, Methodology, Discussion, and Conclusion now state upfront that temperature-scaled in-situ CV soft voting (**M3**, 0.8243 Macro-F1) supplies the primary adaptive mechanism, while the offline LODO global prior (**M5**, 0.8232) achieves formal statistical equivalence rather than improvement over M3 ($p_{\text{TOST}, W} = 5\times 10^{-6}$).
5. **Stress-Test Corruptions & Sensitivity Sweeps:** Added 380 KB stress-test runs covering $s=0.40$ severity extrapolation, 4-way simultaneous compound corruption ($s \in \{0.10, 0.15\}$), cyclic asymmetric label noise ($y \to (y+1)\bmod C$), and MNAR upper-quantile missingness, plus sweeps over $\tau \in [0.05, 2.0]$, $\alpha \in [0, 1]$, $\delta_{\min} \in [0, 0.05]$, and $k_{\text{CV}} \in \{2, 3, 5, 10\}$.
6. **Computational Complexity & Multi-Metric Evaluation:** Added analytical bounds, single-threaded (`n_jobs=1`) train time, inference latency (ms/1k), and peak memory (`tracemalloc` MB) in Table I, plus Accuracy, Precision, and Recall in Table III.
7. **$N=20$ Meta-Feature Validation:** Re-ran all 216 Spearman BH-FDR meta-feature correlation tests across the full $N=20$ corpus (confirming 215/216 remain non-significant).
8. **Presentation Cleanup & AIP Camera-Ready Formatting:** Removed all internal project-log terminology, regenerated Fig. 1, Fig. 2, and Fig. 3 cleanly, unified the calibrated-CV pipeline across all strategies, and formatted the full manuscript into the strict **6-page** single-column AIP Conference Proceedings camera-ready template (Times New Roman embedded, 20 sequential IEEE references, zero headers/footers/page numbers).

---

## Response to Reviewer #2

> **W1.1:** *"The historical prior adds nothing (M5 ≈ M3), yet the title and abstract present the hybrid as the contribution; CV-weighted soft voting itself is not novel."*

**Response:** We appreciate this critical observation and have reframed the Abstract, Section I (Contributions), Section III-C, Section V, and Section VI to state transparently that **in-situ temperature-scaled CV weighting (M3) is the primary adaptive driver**, whereas blending the offline LODO historical prior (**M5**) yields statistical equivalence rather than gain ($p_{\text{TOST}} < 10^{-5}$). Specifically, we now characterize our contribution as: (i) empirically isolating why temperature-scaled soft voting over corrupted OOF scores (M3, 0.8243) significantly beats both unweighted ensembles (M2, 0.8097, $p_{\text{adj}} < 10^{-4}$) and linear CV weighting without temperature scaling (0.8220, $p_{\text{adj}} = 0.0029$) while matching privileged clean-validation Caruana selection; (ii) providing a rigorous negative result explaining why target OOF scores supersede dataset-agnostic robustness priors; and (iii) isolating the exact failure modes of local DES methods when validation data are corrupted.

> **W1.2:** *"Baselines receive a clean validation set, and the paper never tests them with corrupted validation or out-of-fold predictions, so its premise is unverified."*

**Response:** We added both **`CorruptVal`** (20% validation partition subjected to the active training corruption) and **`OOF`** (matched 3-fold corrupted $D_{\text{train}}$ out-of-fold probabilities with zero extra validation data) variants for `Caruana`, `KNORA-E`, and `KNORA-U` across all 20 datasets (Table III and Table IV). The results directly verify our premise:
- Under matched information, `KNORA-E` drops sharply from **0.8143** (`CleanVal`) to **0.8064** (`CorruptVal`) and **0.8039** (`OOF`); `M3` outperforms `KNORA-E-OOF` on **20/20** datasets ($p_{\text{adj}} < 10^{-4}$) and `KNORA-E-CorruptVal` on **20/20** datasets ($p_{\text{adj}} < 10^{-4}$).
- `Caruana` loses ground under `CorruptVal` (**0.8215** vs. M3 **0.8243**) and on KB `OOF` (**0.8092** vs. M3 **0.8121**), while recovering on larger unseen sets when pooling 60% OOF folds (**0.8336** vs. M3 **0.8324**, statistically indistinguishable, $p_{\text{adj}} = 0.8609$).

> **W1.3:** *"With N = 8 datasets and seven Holm comparisons, no p-value can fall below 0.0547; 'parity' is inferred from non-significance. Add many more datasets, equivalence tests or CIs, and per-dataset results."*

**Response:** Resolved completely in three ways:
1. **Expanded to $N=20$ datasets** (8 KB + 12 unseen, 1,240 main conditions). All per-dataset characteristics and mean Macro-F1 scores are reported in **Table II**.
2. **Resolved rank-power bottleneck:** Across $N=20$, Friedman confirms $Q = 128.3523$ ($p < 10^{-19}$), and on unseen datasets alone ($N=12$), $Q = 60.7962$ ($p < 10^{-8}$). Pairwise Holm-Wilcoxon tests (Table IV) now reach strong statistical significance ($p_{\text{adj}} < 0.0001$ vs. M2, KNORA-E-OOF, KNORA-E-CorruptVal; $p_{\text{adj}} = 0.0005$ vs. KNORA-E-CleanVal; $p_{\text{adj}} = 0.0006$ vs. Always-RF; $p_{\text{adj}} = 0.0029$ vs. Linear-CV).
3. **Formal TOST equivalence tests and 2,000-bootstrap 95% CIs:** At $\Delta_{\text{eq}} = \pm 0.005$ Macro-F1 (Section IV-C), TOST confirms formal statistical equivalence between M5 and M3 ($p_{\text{TOST},t} < 10^{-4}, p_{\text{TOST},W} = 5\times 10^{-6}$), M3 and Caruana-CleanVal ($p_{\text{TOST},t} = 0.0114, p_{\text{TOST},W} = 0.0042$), and M5 and Caruana-CleanVal ($p_{\text{TOST},t} = 0.0041, p_{\text{TOST},W} = 0.0010$).

> **W1.4:** *"Transfer (N = 2) and 'held-out severity' evidence is weak; test extrapolation and combined, asymmetric, or MNAR corruptions."*

**Response:**
- Expanded unseen transfer from $N=2$ to **$N=12$ diverse OpenML benchmarks** (720 conditions, Table II).
- Added **380 KB stress-test runs** (Section IV-D, Table V, and Fig. 3a) evaluating: (i) severity extrapolation beyond training bounds ($s=0.40$); (ii) simultaneous 4-way compound corruption ($s \in \{0.10, 0.15\}$); (iii) asymmetric cyclic label noise ($y \to (y+1)\bmod C$ at $s \in \{0.10, 0.20\}$); and (iv) MNAR upper-quantile missingness ($3\times$ missing rate above feature medians at $s \in \{0.10, 0.20, 0.30\}$). M3/M5 outperform uniform and local-selection baselines throughout (e.g., 0.7206/0.7214 vs. 0.6664 KNORA-E-OOF at $40\%$ outliers; 0.7592/0.7596 vs. 0.7550 Always-XGB in Compound-0.15; 0.7865 vs. 0.7586 Always-XGB under $20\%$ asymmetric label flips).

> **W1.5:** *"No sensitivity analysis for $\tau$, $\alpha$, or the 0.01 threshold; missing simple baselines (always RF/XGBoost, top-k) and an ensembling-vs-weighting ablation."*

**Response:**
- **Hyperparameter sweeps** (Section IV-D & Fig. 3b–c): Evaluated $\tau \in \{0.05, 0.10, 0.25, 0.50, 1.0, 2.0\}$ (peaking smoothly at $[0.10, 0.25]$: $0.8124, 0.8121$), $\alpha \in \{0.0, 0.10, 0.25, 0.50, 0.75, 1.0\}$ (monotonic decay from $0.8121$ to $0.8035$), $\delta_{\min} \in \{0.0, 0.005, 0.01, 0.02, 0.05\}$ (invariant on $[0, 0.02]$ at $0.8121$, $0.8116$ at $0.05$), and $k_{\text{CV}} \in \{2, 3, 5, 10\}$ on 280 matched runs ($k_{\text{CV}}=3$ achieves $0.8095$, highest at lowest CV cost).
- **Simple baselines & weighting ablations** (Table III & Table IV): Added `Always-XGBoost` (0.8185), `Always-Random Forest` (0.8135; M3 wins $17/20, p_{\text{adj}} = 0.0006$), `Top-2 Uniform CV` (0.8228), `Linear-CV (No Softmax)` (0.8220; M3 wins $16/20, p_{\text{adj}} = 0.0029$, isolating temperature-scaled softmax's contribution over unscaled linear weighting), and `Prior-Only` ($\alpha=1.0$: 0.8161).

> **W1.6:** *"The meta-feature 'no predictive power' claim rests on n = 8."*

**Response:** Re-tested across **all $N=20$ datasets** (216 Spearman BH-FDR tests, Section IV-B): **215 of 216 tests remain non-significant** ($p_{\text{adj}} \ge 0.1980$), with only `n_samples` vs. XGBoost label-noise drop surviving ($\rho = -0.7669, p_{\text{adj}} = 0.0172$). Thus the $N=20$ analysis confirms static descriptors do not reliably predict corruption vulnerability.

> **W1.7:** *"Presentation: project-log terms, mislabeled tables, inconsistent counts, citation mismatches, and no code release."*

**Response:** Removed all internal project-log phrasing (`Phase`, etc.) from text and figures, regenerated Fig. 1 cleanly, unified the calibrated-CV pipeline across every baseline (eliminating the prior calibration discrepancy noted transparently in Section IV-A), separated `Proposed In-Situ` vs. `Matched-Information External` vs. `Privileged Clean-Validation` vs. `Simple & Ablation` subheaders in Table III, verified all 20 dataset names and condition counts, verified citation accuracy (e.g., citing Ko et al. [17] specifically for KNORA-E/U and Li et al. [20] accurately for M4), and included complete reproducible experiment/analysis scripts (`scripts/run_revision_part1.py`, `scripts/run_revision_part2.py`, `scripts/analyze_revision_results.py`, `scripts/generate_fig1_clean.py`, `scripts/generate_fig3_revision.py`) in the repository.

---

## Response to Reviewer #3

> **W3.1:** *"Limited methodological novelty... clearly explain the distinctive theoretical or algorithmic contribution compared with existing approaches."*

**Response:** We revised Sections I, III-C, and V to frame the contribution with full precision: rather than claiming historical priors improve accuracy over in-situ CV, we formalize and empirically prove why **continuous, non-pruning temperature-scaled OOF soft voting ($\tau=0.25$)** preserves model diversity better than discrete top-1/greedy pruning under noisy folds while down-weighting failing distance/margin models significantly better than linear normalization ($+0.0023$, Holm $p=0.0029$) or uniform ensembles ($+0.0146$, $p < 10^{-4}$). Furthermore, our controlled comparison against `KNORA-E/U` in corrupted-validation and OOF settings explains why corpus-level OOF soft voting avoids local $O(N_{\text{val}}d)$ corrupted-neighbor fragility.

> **W3.2:** *"Lack of computational complexity analysis (training time, inference latency, memory consumption, overhead of profiling and CV)."*

**Response:** Added **Section III-E and Table I**, reporting analytical bounds and single-threaded (`n_jobs=1`, Python `tracemalloc`) measurements across small (`Sonar`, $N=208$), medium (`Churn`, $N=5\text{k}$), and large (`Adult`, $N=48.8\text{k}$) benchmarks: M3/M5 takes $(k_{\text{CV}}+1)\sum_k T_k$ at train time ($18.68\text{ s}, 28.69\text{ s}, 513.38\text{ s}$), zero $O(N_{\text{val}}d)$ validation-lookup cost at query time ($8086.4\text{ ms/1k}$ on Sonar, $1122.0\text{ ms/1k}$ on Churn, and $6826.6\text{ ms/1k}$ on Adult), and peak memory of $116.23\text{ MB}$ on `Adult`. We explicitly note in Section V that RBF-SVM calibration dominates runtime at $N \ge 20\text{k}$.

> **W3.3:** *"Insufficient parameter sensitivity analysis ($\tau = 0.25$, $\alpha$, CV fold count)."*

**Response:** Added systematic sensitivity analysis in **Section IV-D, Fig. 3(b)–(c), and Table V** across $\tau \in [0.05, 2.0]$, $\alpha \in [0, 1]$, $\delta_{\min} \in [0, 0.05]$, and $k_{\text{CV}} \in \{2, 3, 5, 10\}$ on 280 matched conditions ($k_{\text{CV}}=3$ achieves top score $0.8095$ while minimizing CV passes).

> **W3.4 (Confidential Comment):** *"Reliance on synthetic corruption scenarios."*

**Response:** To move beyond simple uniform i.i.d. single-factor perturbations, **Section IV-D and Table V** now evaluate **MNAR feature-dependent missingness** (upper-quantile $3\times$ bias), **asymmetric cyclic class-dependent label flips**, **4-way simultaneous compound corruptions**, and **$40\%$ out-of-range severity extrapolation**.

---

## Response to Reviewer #4

> **W4.1:** *"Provide more detailed information about knowledge-base datasets (sources, characteristics, selection criteria)."*

**Response:** **Section III-B** specifies farthest-first diversity sampling across seven quantitative meta-feature axes achieving 100% range coverage over the OpenML pool, and **Table II** now presents OpenML IDs, domains, sample sizes, numeric/categorical feature counts, class counts, imbalance ratios (IR), condition counts, and per-dataset performance for all 20 datasets.

> **W4.2 & W4.3:** *"Clarify corrupted training fold generation (probabilities, independent vs. joint) and mathematical differences between M3 and M5."*

**Response:** **Section IV-A** defines the exact cell counts (`round(s * N_tr * d)`), Gaussian variance ($\mathcal{N}(0,\sigma_j^2)$), Tukey replacement ($\mu_j \pm 5\sigma_j$), independent vs. 4-way compound protocols, categorical exclusions, and MNAR/asymmetric rules. **Section III-C** Equations (3)–(4) explicitly formalize M3 ($\alpha^*=0$) vs. M5 ($\alpha^* \in [0, 1]$ via nested LODO) and explain conceptually why M5 converges statistically to M3 when 3-fold OOF already observes the active corruption.

> **W4.4 & W4.5:** *"Include additional evaluation metrics (accuracy, precision, recall, computational overhead) and confidence intervals / repeated-run variability."*

**Response:** **Table III** now reports Macro-F1 alongside Accuracy (`0.8715`), Precision (`0.8412`), and Recall (`0.8179`) plus per-corruption breakdowns. **Section IV-C** reports 5-seed standard deviations on KB ($\pm 0.0092$ M3, $\pm 0.0100$ M5, $\pm 0.0104$ Caruana), and **Table IV** includes 2,000-bootstrap 95% confidence intervals alongside rank-biserial effect sizes ($r_{rb}$).

> **W4.6 & W4.7:** *"Interpret post-hoc results carefully without overstating superiority; expand unseen transfer beyond two datasets."*

**Response:** Unseen transfer is expanded from **2 to 12 datasets** (720 conditions; Friedman $Q=60.7962, p < 10^{-8}$), and statistical claims strictly separate significant gains (vs. M2, KNORA-E, Always-RF, Linear-CV) from formal TOST equivalence (vs. Caruana and M5).

> **W4.8 & W4.9:** *"Discuss computational complexity/scalability and $\tau$/$\alpha$ sensitivity."*

**Response:** Addressed completely in **Section III-E / Table I** and **Section IV-D / Fig. 3(b)–(c)**.

---

## Response to Reviewer #6

We sincerely thank Reviewer #6 for recognizing our leak-free LODO methodology, statistical rigor, and scientific candor. Every minor formatting defect noted by Reviewer #6 has been corrected:
- Untruncated dataset names, OpenML IDs, domains, and per-dataset scores now appear cleanly in **Table II**.
- Fig. 2 was verified for zero x-axis label overlap, and Fig. 1 and Fig. 3 were freshly generated at 300 DPI with zero clipping or overlap.
- All LaTeX formatting warnings, equation box widths, and sequential IEEE citation mappings [1]–[20] were resolved cleanly, compiling to a verified 6-page single-column AIP camera-ready PDF (`main.pdf`).
