# ROBUSTSELECT: SECTION WRITING & QUALITY AUDIT CHECKLIST

**Document ID:** RS-CHECKLIST-01  
**Target Standard:** IEEE Conference (Two-Column Format, Strictly 6 Pages Maximum)  
**Date:** 2026-10-31  
**Status:** ACTIVE GOVERNING CHECKLIST FOR SECTION-BY-SECTION DRAFTING  

---

## 1. Section Drafting Protocol & Sequence

To ensure that the Introduction and Abstract accurately reflect the final empirical findings, drafting must proceed in the following strict order:
- [ ] **Stage 1:** Section III — Methodology (`section_03_methodology.tex`)
- [ ] **Stage 2:** Section IV — Experimental Setup and Results (`section_04_results.tex`)
- [ ] **Stage 3:** Section V — Discussion and Threats to Validity (`section_05_discussion.tex`)
- [ ] **Stage 4:** Section VI — Conclusion and Future Work (`section_06_conclusion.tex`)
- [ ] **Stage 5:** Section II — Related Work (`section_02_related_work.tex`)
- [ ] **Stage 6:** Section I — Introduction (`section_01_introduction.tex`)
- [ ] **Stage 7:** Abstract and Keywords (`section_00_abstract.tex`)
- [ ] **Stage 8:** Final Assembly, Reference Order Audit, and Overleaf Synchronization (`main.tex`, `references.bib`)

> **Rule:** Every section draft must be delivered as a standalone `.tex` file with an accompanying Markdown preview, accompanied by a checklist confirmation. Do not begin the next section until the previous section is approved.

---

## 2. Technical & Empirical Safeguards Checklist

Before any section draft is submitted for review, verify every item below:

### Empirical Precision & Fact Verification:
- [ ] **M5 vs. M3 Parity:** M5 is explicitly reported as achieving empirical parity with M3 (Macro-F1 $0.8098$ vs. $0.8100$, Wilcoxon $p = 1.0$, recomputed rank-biserial $r_{rb} = 0.0000$). No claim of statistically significant superiority over M3 or Caruana is permitted.
- [ ] **M5 vs. M2 Non-Significance:** M5 vs. M2 achieves raw $p = 0.007812$, but after step-down Holm-Bonferroni correction over $k=7$ comparisons, $p_{\text{adj}} = \mathbf{0.0547} > 0.05$. It must be explicitly reported as **not statistically significant at $\alpha = 0.05$**.
- [ ] **M4 Baseline Adaptation:** M4 must be explicitly disclosed as an **adapted baseline inspired by Li et al. (2022)** using pre-computed global rankings ($P_{\text{global}}$), not an exact replication of their 16-meta-feature Euclidean distance framework.
- [ ] **Validation Access Asymmetry:** External baselines (Caruana Greedy Selection, KNORA-E, KNORA-U) must be explicitly noted as having privileged access to an uncorrupted 20% validation split, whereas proposed in-situ methods operate strictly on corrupted training folds without ground-truth clean validation data.
- [ ] **Selection Granularity Distinction:** KNORA must be explicitly distinguished as an instance-level dynamic selector, whereas RobustSelect and Caruana produce corpus-level ensemble weights.
- [ ] **Meta-Feature Scope:** Findings showing that statistical meta-features do not reliably correlate with degradation rates (203/204 BH-FDR tests $p_{\text{adj}} > 0.80$; Mantel $r = -0.2117, p = 0.4239$) must be strictly scoped to the eight Knowledge Base datasets.
- [ ] **Descriptive Transfer Scope:** Evaluation on Adult ($0.7864$) and Letter ($0.9367$) across 150 conditions must be strictly bounded as descriptive empirical stability across two benchmarks, not inferential proof of universal generalization.
- [ ] **Separation of Experimental Phases:** Phase 3 profiling (3,120 runs), Phase 7 online testing (950 conditions), and Amendment 4 external baselines (520 conditions) must remain clearly differentiated.
- [ ] **Mean Reporting Distinction:** Dataset-weighted means must be clearly distinguished from condition-weighted means.
- [ ] **Accurate Terminology:** Do not use unsupported buzzwords ("hardware-quarantined", "absolute protection", "cryptographic anti-leakage"). Use precise technical language: *"strict physical test-read caps (50 reads for Phase 7, 40 reads for Amendment 4) with write-ahead transaction logging"*.

---

## 3. IEEE Formatting & LaTeX Compliance Checklist

- [ ] **Document Class Integrity:** Use standard `\documentclass[conference]{IEEEtran}`. Do not alter text heights, margins, column separations, or baselines to force content into six pages.
- [ ] **Section Hierarchy:** Use standard IEEE section commands: `\section{...}`, `\subsection{...}`, `\subsubsection{...}`.
- [ ] **Figure Captions:** Caption placed strictly **below** the figure using `\caption{...}`.
- [ ] **Table Titles:** Title placed strictly **above** the table using `\caption{...}`.
- [ ] **Cross-Referencing Standards:**
  - Figures referenced in text as `Fig.~\ref{fig_label}` (including at the start of sentences).
  - Tables referenced in text as `Table~\ref{tab_label}`.
  - Equations referenced in text as `\eqref{eq_label}`.
  - Sections referenced in text as `Section~\ref{sec_label}`.
- [ ] **Text-First Ordering:** All figures and tables must be cited in the narrative text **before** they appear physically in the document.
- [ ] **Equation Numbering & Formatting:** Number all displayed equations consecutively. Define all variables immediately before or after the equation. Punctuate equations with commas or periods as natural parts of the sentence.
- [ ] **Acronym Definition:** Define all acronyms on first appearance in the text (e.g., *Cross-Validation (CV)*, *Automated Machine Learning (AutoML)*, *Dynamic Ensemble Selection (DES)*).
- [ ] **Footnote Discipline:** Avoid footnotes. Integrate technical remarks directly into the narrative.
- [ ] **Template Sanitization:** Remove all placeholder instructions, sample text, and author guidance from the IEEE conference template.

---

## 4. Bibliographic & Citation Order Checklist

- [ ] **Frozen 20-Reference Constraint:** Strictly cite only from the 20 frozen entries in `references.bib`. Do not add new citations or cite excluded exploratory references.
- [ ] **Stable Citation Keys:** Use semantic keys (`\cite{Caruana2004Ensemble}`, `\cite{Ko2008KNORA}`). Never use hardcoded numbers.
- [ ] **Deduplication:** Verify that repeated citations across multiple sections cite the identical key, generating no redundant entries.
- [ ] **Dynamic Order Plan:** Final numerical reference ordering (`[1]`, `[2]`, ...) will be determined by `IEEEtran.bst` based on sequential text appearance upon full assembly.

---

## 5. Academic Style & Anti-AI-Cliché Checklist

- [ ] **Concise, Active Phrasing:** Prefer direct, evidence-backed sentences over verbose constructions.
- [ ] **Elimination of Clichés:** Zero instances of generic filler phrases:
  - *"In today's rapidly evolving world..."*
  - *"It is important to note that..."*
  - *"Crucially, it should be emphasized that..."*
  - *"This paper aims to..."*
  - *"Testament to the fact that..."*
- [ ] **Distinction Between Fact and Interpretation:** Clearly separate empirical observations (e.g., *"Method M5 achieved a dataset-weighted Macro-F1 of $0.8098$"*) from mechanistic explanations (e.g., *"This parity suggests that cross-validation on corrupted training folds provides a sufficiently informative selection signal"*).
- [ ] **Tone:** Natural, human-written academic tone suitable for an IEEE conference paper prepared by university researchers.
