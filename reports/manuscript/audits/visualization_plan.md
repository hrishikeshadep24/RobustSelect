# ROBUSTSELECT: VISUALIZATION AND FIGURE PRODUCTION PLAN

**Document ID:** RS-VIS-PLAN-01  
**Target Venue:** IEEE Conference (Two-Column Format, Strict 6-Page Limit)  
**Date:** 2026-10-31  
**Status:** COMPLETE & FROZEN  

---

## 1. Visual Strategy and Design Principles

To maximize information density while respecting the strict 6-page ceiling, the visual layout follows five core principles:
1. **Zero Decorative Clutter:** Every figure and table answers a specific research question and communicates empirical data that would otherwise require multiple paragraphs of text.
2. **Compact IEEE Column Compliance:** Figures and tables are designed primarily for single-column width ($3.5\text{ in} \approx 88.9\text{ mm}$), avoiding oversized two-column floats unless strictly necessary for structural clarity.
3. **Consistent Visual Language:** Color-coding across figures is strictly synchronized:
   - Method M5 (RobustSelect Hybrid): Distinct bold color (e.g., `#1f77b4` deep blue).
   - Method M3 (In-Situ CV-Weighted): Teal/Cyan (`#17becf`).
   - Method M1 (Best Single CV): Crimson/Coral (`#d62728`).
   - Method M2 (Equal Weight): Gray/Charcoal (`#7f7f7f`).
   - Method M4 (Historical Prior Baseline): Orange (`#ff7f0e`).
   - External Baselines (Caruana, KNORA): Dashed lines or distinct muted markers.
4. **Vector Format Standards:** All diagrams and plots must be compiled as vector PDFs (`.pdf`) using 8 pt font for axis tick labels and 9 pt bold for axis titles, ensuring crisp readability at $100\%$ scale.
5. **Pre-Citation in Text:** In compliance with IEEE formatting, every visual is referenced in the narrative (`Fig.~\ref{...}` or `Table~\ref{...}`) prior to its appearance.

---

## 2. Recommended Figures & Production Specifications

We select exactly **three informative figures** that collectively convey the framework architecture, empirical vulnerability landscape, and multi-severity degradation dynamics.

---

### Figure 1: RobustSelect Architecture and Operational Workflow
- **Figure Identifier:** `fig_architecture`
- **Suggested Caption:** `RobustSelect operational workflow: Phase 3 offline profiling constructs the global robustness prior $P_{\text{global}}$; in operational deployment, candidate models are evaluated via 3-fold cross-validation on corrupted training folds to derive temperature-scaled weights $\hat{v}_m$ ($\tau = 0.25$); convex combination yields adaptive weights $w_m$ for test inference without clean validation data.`
- **Diagram Type:** Vector Architectural Flowchart (TikZ / Vector PDF).
- **Core Research Question Answered:** How does the proposed framework combine offline knowledge with online in-situ empirical signals without access to a clean validation oracle?
- **Key Visual Components:**
  1. *Offline Profiling Block:* Base model library $\mathcal{M}$ (6 families) $\times$ 4 perturbations $\to$ degradation drop mapping $\Delta(m, p, s) \to P_{\text{global}}(m)$.
  2. *In-Situ Cross-Validation Block:* Corrupted training folds $D_{\text{train}} \to$ 3-fold CV Macro-F1 vector $v \to$ MinMax scaling $\to$ Softmax ($\tau = 0.25$) $\to \hat{v}_m$.
  3. *Hybrid Combination Junction:* Convex combination $w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m$.
  4. *Inference & Prediction:* Weighted soft-voting aggregation $\hat{y} = \arg\max_c \sum_{m=1}^K w_m P_m(y=c \mid \mathbf{x})$.
  5. *Boundary Contrast Callout:* Explicit visual box noting that external baselines (Caruana, KNORA) query a clean 20% validation split, whereas RobustSelect operates strictly on corrupted training folds.
- **Data Required:** Architectural pipeline definitions from `backend/app/services/phase6_ensemble.py` and `methodology.md`.
- **Target Filename:** `figures/fig1_robustselect_architecture.pdf`
- **LaTeX Environment:** `\begin{figure}[t]` (Single column, width = `0.98\columnwidth`, height $\approx 2.4\text{ in}$).
- **Target Location:** Section IV (Methodology), top of Column 2 or top of Page 3.
- **Priority:** **ESSENTIAL.**

---

### Figure 2: Algorithmic Vulnerability Heatmap Across Perturbations
- **Figure Identifier:** `fig_vulnerability_heatmap`
- **Suggested Caption:** `Empirical degradation drops ($\Delta = F_1^{\text{clean}} - F_1^{\text{corrupt}}$) across six base classifier families and four corruption classes (averaged across canonical severities $s \in [0.05, 0.30]$ and five random seeds). Tree-based ensembles maintain resilience against Tukey outliers, whereas distance/margin models fail; decision trees suffer the highest penalty under label noise.`
- **Diagram Type:** Annotated 2D Heatmap ($6 \times 4$ grid with cell values and color gradient from green [resilient] to dark red [severe drop]).
- **Core Research Question Answered (SRQ1):** Are classifier families differentially vulnerable to specific data quality corruptions?
- **Data Required:** Phase 3/4 profiling outputs from `results/phase4/profiles.json` and `results/report_all.md`:
  - Outliers: XGBoost ($0.0195$), DT ($0.0262$), RF ($0.0309$), LR ($0.0924$), SVM ($0.1329$), KNN ($0.1470$).
  - Label Noise: DT ($0.0618$), LR ($0.0384$), KNN ($0.0354$), RF ($0.0325$), SVM ($0.0298$), XGBoost ($0.0310$).
  - Missingness (MCAR): DT ($0.0399$), XGBoost ($0.0335$), LR ($0.0310$), RF ($0.0270$), KNN ($0.0255$), SVM ($0.0245$).
  - Gaussian Noise: DT ($0.0410$), KNN ($0.0380$), SVM ($0.0350$), LR ($0.0330$), XGBoost ($0.0280$), RF ($0.0250$).
- **Target Filename:** `figures/fig2_vulnerability_heatmap.pdf`
- **LaTeX Environment:** `\begin{figure}[t]` (Single column, width = `0.98\columnwidth`, height $\approx 2.0\text{ in}$).
- **Target Location:** Section V (Experimental Setup and Results), Subsection V-B.
- **Priority:** **ESSENTIAL.** Replaces extensive numerical narrative and establishes the core empirical motivation for adaptive selection.

---

### Figure 3: Macro-F1 Trajectories Across Corruption Severities
- **Figure Identifier:** `fig_severity_trajectories`
- **Suggested Caption:** `Mean test Macro-F1 across operational corruption severities $s \in \{0.05, 0.10, 0.15, 0.20, 0.25, 0.30\}$ (including canonical and held-out severities). In-situ continuous ensembling (M3, M5) maintains stability across severities and tracks clean-validation Caruana selection, while single-model selection (M1) and uniform voting (M2) exhibit steep degradation.`
- **Diagram Type:** Multi-Line Plot with error bounds / confidence ribbons.
  - X-axis: Corruption Severity $s$ ($0.05$ to $0.30$, with vertical dashed markers highlighting held-out severities $s=0.15$ and $s=0.25$).
  - Y-axis: Macro-F1 ($0.70$ to $0.85$).
  - Series Plotted: Oracle ceiling, Caruana Greedy Selection (clean validation), RobustSelect M5 (in-situ), CV-Weighted M3 (in-situ), Equal-Weight M2, and Single-Model M1.
- **Core Research Question Answered (SRQ5 & SRQ6):** How do model selection strategies respond as operational corruption intensifies, and does selection maintain stability at held-out intermediate severities?
- **Data Required:** `results/phase7/phase7_results.json` (`severity_breakdown` and `heldout_overall`) and `results/external_benchmark/research/02_numerical_comparison_tables.md`.
- **Target Filename:** `figures/fig3_severity_trajectories.pdf`
- **LaTeX Environment:** `\begin{figure}[t]` (Single column, width = `0.98\columnwidth`, height $\approx 2.1\text{ in}$).
- **Target Location:** Section V (Experimental Setup and Results), Subsection V-E.
- **Priority:** **ESSENTIAL.** Directly visualizes the comparison between in-situ methods and external baselines across the full degradation spectrum.

---

## 3. Evaluated & Excluded Visuals

To prevent page-budget overflow and avoid redundant presentation, the following candidates were evaluated and excluded:

| Visual Candidate | Type | Exclusion Rationale |
| :--- | :--- | :--- |
| **Critical Difference (CD) Diagram** | Graph | While popular, a CD diagram with $N=8$ datasets and $k=7$ comparison groups provides low visual differentiation after Holm adjustment ($p_{\text{adj}} > 0.05$ for all pairwise contrasts except raw M2). A compact statistical table communicates exact ranks, W-statistics, raw p-values, and Holm p-values with far greater precision. |
| **Confusion Matrices** | Matrix | Tabular classification over 8 multi-class datasets cannot be represented by a single confusion matrix without arbitrarily cherry-picking one dataset and seed. |
| **PCA Dataset Projection Plot** | Scatter | Phase 4 established that meta-feature similarity does not predict algorithm degradation (Mantel $r = -0.2117, p = 0.4239$). A PCA plot would occupy half a column merely to display a non-correlating scatter. |
| **Per-Seed Boxplots** | Boxplot | Variability across 5 seeds is already compactly reported via confidence intervals $[ \text{CI}_{95} ]$ in the performance tables; separate boxplots consume excessive vertical space. |

---

## 4. Master Visual-to-Text Mapping

```
┌──────┬──────────────────────────────────────────┬───────┬────────────┬─────────────────────────────┐
│ Fig# │ Title / Objective                        │ Width │ Height     │ Section Placement           │
├──────┼──────────────────────────────────────────┼───────┼────────────┼─────────────────────────────┤
│ 1    │ RobustSelect System Architecture         │ 1 col │ 2.4 inches │ Section IV (Methodology)    │
│ 2    │ Algorithmic Vulnerability Heatmap        │ 1 col │ 2.0 inches │ Section V-B (Vulnerability) │
│ 3    │ Macro-F1 Trajectories Across Severities  │ 1 col │ 2.1 inches │ Section V-E (Benchmark)    │
└──────┴──────────────────────────────────────────┴───────┴────────────┴─────────────────────────────┘
```
