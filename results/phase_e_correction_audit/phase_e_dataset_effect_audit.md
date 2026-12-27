# Phase E Correction Audit: Validation of Dataset-Specific Win/Loss Claims

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Document:** `phase_e_dataset_effect_audit.md`  
**Date:** October 31, 2026  
**Audit Target:** Win/loss claims and effect size assertions for `wine-quality` and `glass`  

---

## 1. Executive Summary & Audit Purpose

In the initial Phase E audit, dataset-level summaries presented condition-level win/loss counts (e.g. *"Wine Quality: 52 wins, 20 losses, 3 ties, diff = +0.0036"* and *"Glass: 18 wins, 18 losses, 39 ties, diff = -0.0059"*).

This targeted audit investigates:
1. What exact threshold and unit of analysis generated these win/loss counts?
2. Are condition-level comparisons being inappropriately interpreted as independent replications?
3. How do the results look when analyzed at the seed level ($N=5$) and perturbation level ($N=4$)?
4. What are the properly calculated bootstrap confidence intervals under appropriate resampling units?

---

## 2. Definitions & Threshold Rules

Across all comparisons, a condition $j$ with difference $\Delta_j = M5_j - M3_j$ is classified as:
- **Win ($W$):** $\Delta_j > +1.0 \times 10^{-4}$ ($+0.0001$)
- **Loss ($L$):** $\Delta_j < -1.0 \times 10^{-4}$ ($-0.0001$)
- **Tie ($T$):** $|\Delta_j| \le 1.0 \times 10^{-4}$

---

## 3. Detailed Audit: `wine-quality` ($N=75$ Main Grid Conditions)

### Level A: Condition-Level Evaluation (Exploratory / Fine-Grained Unit)
- **Observations:** $N = 75$ conditions (4 perturbations $\times$ severities $\times$ 5 seeds: 15 conditions $\times$ 5 seeds).
- **Mean Macro-F1:** M3 = `0.312029`, M5 = `0.315564`.
- **Mean Difference:** $+0.003535$ ($+0.0036$ rounded).
- **Condition-Level Win / Loss / Tie:** **52 Wins / 20 Losses / 3 Ties** (Win rate: $69.3\%$).
- **Statistical Tests (Treating conditions as independent):**
  - Paired $t$-test: $t(74) = 3.0039, \quad p = 0.0036$.
  - Wilcoxon signed-rank test (Pratt): $W = 548.0, \quad p = 0.00003$.
  - 95% Bootstrap CI (resampling 75 conditions): $[+0.0015, +0.0060]$.
- **Critical Methodological Limitation:** These 75 conditions share the same training and test instances from `wine-quality`. They are **not independent statistical trials**. Presenting $p = 0.00003$ as a conclusive inferential result is an error of pseudo-replication.

### Level B: Seed-Level Evaluation ($N = 5$ Independent Split Replications)
Each seed partitions the data into an independent 60% train / 20% val / 20% test split. Averaging the 15 conditions within each seed gives 5 independent observations of the split:

| Seed | Applicable Conditions | M3 Mean | M5 Mean | Paired Difference ($M5 - M3$) | Outcome |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | 15 | 0.3204 | 0.3276 | **+0.0072** | Win |
| **123** | 15 | 0.3015 | 0.3060 | **+0.0045** | Win |
| **456** | 15 | 0.3069 | 0.3115 | **+0.0046** | Win |
| **789** | 15 | 0.3168 | 0.3175 | **+0.0007** | Win |
| **1001** | 15 | 0.3146 | 0.3153 | **+0.0007** | Win |

- **Seed-Level Win / Loss / Tie:** **5 Wins / 0 Losses / 0 Ties** (100% win rate across random splits).
- **Mean Difference:** $+0.003535$
- **Standard Error ($SE_D$):** $0.001228$
- **Paired $t$-test ($N=5$):** $t(4) = 2.8787, \quad p = 0.0451$.
- **Wilcoxon Signed-Rank Test ($N=5$):** $W = 0.00, \quad p = 0.0625$ (Wilcoxon $p$-value lower bound for $N=5$ is $1/2^4 = 0.0625$).
- **95% Bootstrap CI (resampling 5 seeds):** $[+0.0009, +0.0066]$ (excludes zero).

### Level C: Perturbation Family Evaluation ($N = 4$ Families)
Averaging across the 5 seeds and severities within each perturbation:
- `feature_noise` ($N=20$): M3 = `0.2991`, M5 = `0.3064`, Diff = **$+0.0073$** (17 wins, 3 losses)
- `label_noise` ($N=15$): M3 = `0.3359`, M5 = `0.3388`, Diff = **$+0.0030$** (11 wins, 3 losses, 1 tie)
- `missing_mcar` ($N=20$): M3 = `0.3129`, M5 = `0.3155`, Diff = **$+0.0026$** (13 wins, 7 losses)
- `outlier` ($N=20$): M3 = `0.3062`, M5 = `0.3074`, Diff = **$+0.0012$** (11 wins, 7 losses, 2 ties)
- **Perturbation-Level Win / Loss / Tie:** **4 Wins / 0 Losses / 0 Ties**.

### Audit Verdict for `wine-quality`:
The performance advantage of M5 over M3 on `wine-quality` is **empirically robust across all 4 perturbation types and all 5 split seeds**. However, it should be reported as:
- Descriptive condition wins: 52/75.
- Replicated split wins: 5/5 seeds (paired $t$-test $p = 0.0451$, 95% seed-bootstrap CI $[+0.0009, +0.0066]$).

---

## 4. Detailed Audit: `glass` ($N=75$ Main Grid Conditions)

### Level A: Condition-Level Evaluation (Exploratory / Fine-Grained Unit)
- **Observations:** $N = 75$ conditions.
- **Mean Macro-F1:** M3 = `0.624107`, M5 = `0.618216`.
- **Mean Difference:** $-0.005891$ ($-0.0059$ rounded).
- **Condition-Level Win / Loss / Tie:** **18 Wins / 18 Losses / 39 Ties** (Tie rate: $52.0\%$).
- **Statistical Tests (Treating conditions as independent):**
  - Paired $t$-test: $t(74) = -1.7518, \quad p = 0.0838$ (Not significant).
  - Wilcoxon signed-rank test (Pratt): $W = 312.0, \quad p = 0.7193$.
  - 95% Bootstrap CI (resampling 75 conditions): $[-0.0128, +0.0007]$ (spans zero).
- **Critical Insight on Condition Ties:** In 39 of 75 conditions ($52\%$), M5 and M3 produced identical test Macro-F1. When M5 lost (18 conditions), the average loss magnitude was $-0.0264$, whereas when M5 won (18 conditions), the average win magnitude was only $+0.0028$. The negative mean is driven by severe asymmetric downside on specific conditions.

### Level B: Seed-Level Evaluation ($N = 5$ Independent Split Replications)

| Seed | Applicable Conditions | M3 Mean | M5 Mean | Paired Difference ($M5 - M3$) | Outcome |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | 15 | 0.6558 | 0.6475 | **-0.0083** | Loss |
| **123** | 15 | 0.6120 | 0.6095 | **-0.0025** | Loss |
| **456** | 15 | 0.6185 | 0.6160 | **-0.0025** | Loss |
| **789** | 15 | 0.6278 | 0.6120 | **-0.0158** | Loss |
| **1001** | 15 | 0.6064 | 0.6061 | **-0.0003** | Loss |

- **Seed-Level Win / Loss / Tie:** **0 Wins / 5 Losses / 0 Ties** (100% loss rate across random splits).
- **Mean Difference:** $-0.005891$
- **Standard Error ($SE_D$):** $0.002824$
- **Paired $t$-test ($N=5$):** $t(4) = -2.0858, \quad p = 0.1054$.
- **Wilcoxon Signed-Rank Test ($N=5$):** $W = 0.00, \quad p = 0.0625$.
- **95% Bootstrap CI (resampling 5 seeds):** $[-0.0129, -0.0017]$ (excludes zero).

### Level C: Perturbation Family Evaluation ($N = 4$ Families)
- `feature_noise` ($N=20$): M3 = `0.6226`, M5 = `0.6160`, Diff = **$-0.0066$** (4 wins, 5 losses, 11 ties)
- `label_noise` ($N=15$): M3 = `0.6766`, M5 = `0.6722`, Diff = **$-0.0043$** (6 wins, 4 losses, 5 ties)
- `missing_mcar` ($N=20$): M3 = `0.6048`, M5 = `0.6014`, Diff = **$-0.0034$** (5 wins, 4 losses, 11 ties)
- `outlier` ($N=20$): M3 = `0.6056`, M5 = `0.5967`, Diff = **$-0.0088$** (3 wins, 5 losses, 12 ties)
- **Perturbation-Level Win / Loss / Tie:** **0 Wins / 4 Losses / 0 Ties**.

---

## 5. Comparative Synthesis: Condition vs Seed Replications

| Metric / Level | `wine-quality` (Advantage M5) | `glass` (Advantage M3) | Methodological Rule |
| :--- | :--- | :--- | :--- |
| **Condition-level Win / Loss / Tie** | 52 W / 20 L / 3 T ($N=75$) | 18 W / 18 L / 39 T ($N=75$) | Descriptive condition tally only |
| **Seed-level Win / Loss / Tie** | **5 W / 0 L / 0 T** ($N=5$) | **0 W / 5 L / 0 T** ($N=5$) | Replicated split validation |
| **Perturbation-level Win / Loss / Tie** | **4 W / 0 L / 0 T** ($N=4$) | **0 W / 4 L / 0 T** ($N=4$) | Cross-corruption consistency |
| **Proper Seed 95% Bootstrap CI** | $[+0.0009, +0.0066]$ | $[-0.0129, -0.0017]$ | Reliable effect estimate |

### Formal Corrective Guidance:
1. Do not cite "52 wins" as "52 independent replications."
2. Report the result clearly: *"Across all 5 independent data partition splits, M5 consistently outperformed M3 on wine-quality (mean diff +0.0035, 95% seed-bootstrap CI [+0.0009, +0.0066]) and consistently underperformed M3 on glass (mean diff -0.0059, 95% seed-bootstrap CI [-0.0129, -0.0017])."*
