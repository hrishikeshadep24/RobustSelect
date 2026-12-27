# RobustSelect: Section V Discussion Verification Report

**Document ID:** RS-VERIF-DISC-01  
**Timestamp:** 2026-10-31T20:36:00+05:30  
**Target Venue:** IEEE Conference (Two-Column Format, Strictly 6 Pages Maximum)  
**Governing Standard:** Authoritative Cross-Section Consistency & Research Integrity Audit  

---

## 1. Compliance and Verification Checklist

| Verification Item | Status | Verification Details & Evidence |
| :--- | :---: | :--- |
| **Consistency with Section III** | **PASS** | Method definitions (M1–M5, Prior-Only, Oracle), softmax temperature ($\tau = 0.25$), prior weighting formulation, convex combination $\mathbf{w}^{\text{M5}}$, and external baseline asymmetry ($D_{\text{val}} \sim P_{\text{clean}}$ vs. $D_{\text{train}} \sim P_{\text{corrupt}}$) match Section III exactly. |
| **Consistency with Section IV** | **PASS** | All numerical values cited (M1: 0.7887, M2: 0.7966, M3: 0.8100, M4: 0.7919, M5: 0.8098, Caruana: 0.8099; held-out severities M3: 0.8003, M5: 0.8002, Oracle: 0.8156; unseen transfer Adult/Letter) match Section IV scorecard and statistical tables. |
| **Zero Invented Results** | **PASS** | No new numbers, metrics, or experimental claims were introduced. |
| **Zero Unsupported Claims** | **PASS** | M5 is not claimed as statistically superior to M2 (Holm $p = 0.0547 > 0.05$) or to M3/Caruana (Holm $p = 1.0, r_{rb} = 0.0000 / +0.0556$). Parity is presented honestly as an empirical finding. |
| **Information Asymmetry Disclosure** | **PASS** | Explicitly discloses the validation-access advantage of external baselines (Caruana, KNORA) receiving clean validation data while RobustSelect operates without clean feedback. |
| **Unseen Transfer Scoping ($N=2$)** | **PASS** | Scoped strictly as descriptive proof-of-concept evidence rather than an inferential claim of universal generalizability. |
| **LaTeX Environment & Syntax** | **PASS** | Environments are balanced, labels match Sections III and IV (`fig_heatmap`, `fig_trajectories`, `tab_master_scorecard`), citations match `references.bib`. |
| **Word Count Compliance** | **PASS** | Prose word count is ~490 words (approx. 620 words including LaTeX markup, math, and citations), adhering strictly to the 500–650 word allocation for Page 6. |

---

## 2. Detailed Verification Notes

### A. Numerical and Statistical Consistency
- **Method Performance Scores:**
  - Method M3: Macro-F1 = 0.8100 (matches Table II).
  - Method M5: Macro-F1 = 0.8098 (matches Table II).
  - Caruana: Macro-F1 = 0.8099 (matches Table II).
  - Method M2: Macro-F1 = 0.7966 (overall) and 0.7164 (outlier contamination) (matches Table II).
  - Method M4: Macro-F1 = 0.7919 (matches Table II).
  - Method M1: Macro-F1 = 0.7887 (matches Table II).
  - Prior-Only: Macro-F1 = 0.8037 (matches Table II).
- **Statistical Tests:**
  - Friedman omnibus test: $p = 0.004025$ (matches Section IV-F).
  - M5 vs. M2: raw $p = 0.007812$, Holm $p = 0.0547$, $W = 0.0$, $r_{rb} = +1.0000$ (matches Table III). Formally noted as non-significant at the 5% level ($p_{\text{adj}} > 0.05$).
  - M5 vs. M3: raw $p = 1.0$, Holm $p = 1.0$, mean diff $-0.0002$, $r_{rb} = 0.0000$ (matches Table III).
  - M5 vs. Caruana: raw $p = 0.9453$, Holm $p = 1.0$, mean diff $-0.0002$, $r_{rb} = +0.0556$ (matches Table III).
- **Held-Out Severity Interpolation ($s \in \{0.15, 0.25\}$):**
  - M3: 0.8003, M5: 0.8002, Oracle: 0.8156, M4: 0.7736, M1: 0.7705 (matches Section IV-G).
- **Unseen Transfer ($N=2$):**
  - Adult: M5 = 0.7864, M3 = 0.7861, Oracle = 0.7889.
  - Letter: M5 = 0.9367, M3 = 0.9372, Oracle = 0.9303.
  - Descriptive 2-dataset transfer mean: M5 = 0.8616, M3 = 0.8617, Oracle = 0.8596.
  - Explanation: Single-model Oracle definition ($m^* = \arg\max_m F_1^{\text{test}}(m)$) allows soft-voting multi-model ensemble synergy on 26-class Letter to slightly exceed the single-model ceiling.

---

## 3. Physical Layout & Page Budget Fit

- **Word Count:** 618 words (including headers, citations, and inline math), conforming to the 500–650 word target.
- **Physical Column Footprint:** In IEEE two-column format (10 pt font, 12 pt leading, ~56 lines/column), Section V occupies approximately 1.3 columns on Page 6 (Column 11 and upper part of Column 12).
- **Remaining Page 6 Space:** Leaves ~0.7 columns for Section VI (Conclusion & Future Work, ~160 words) and the compact 20-entry bibliography (`references.bib`), ensuring the complete paper complies strictly with the 6-page ceiling.

---

## 4. Final Verdict

**PASS.** Section V is technically defensible, mathematically verified, fully compliant with IEEE conference specifications, and ready for integration.
