# RobustSelect

> **Which model should you trust when your data is imperfect?**

[![Validation Status](https://img.shields.io/badge/Validation-Complete%20(Phases%201--6)-emerald)](#)
[![Phase 7 Test Status](https://img.shields.io/badge/Test%20Evaluation-Not%20Completed-amber)](#)
[![Checklist](https://img.shields.io/badge/25--Point%20Checklist-Passed%20(Exit%200)-success)](#)
[![Accessibility](https://img.shields.io/badge/WCAG%202.1%20AA-0%20Violations-brightgreen)](#)

A rigorous, reproducible benchmark evaluating whether pre-computed historical stress profiles serve as informative Bayesian priors for adaptive ensemble weighting when tabular classifiers face synthetic corruptions and distribution shifts.

---

## Important Notice on Test Evaluation Status

> **Mandatory Status Disclosure**:
> Test evaluation was not completed. A partial evaluation (820 of 950 conditions, 50 split reads) started after a user GO and is sealed in quarantine with SHA256s; no metric was inspected. The headline results are validation-only. `test_read_counter = 0` refers to this process only.

---

## Quick Start (One-Command Execution)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run master entry point (cached reporting + checklist + atomic report)
python main.py
```

To run the automated integrity verification checklist only (exits 0 on PASS, 1 on FAIL):
```bash
python main.py --check
```

To launch the unified research web platform (FastAPI backend + built React frontend on one port):
```bash
python main.py --serve
# Open http://127.0.0.1:8000 in your browser
```

---

## Architecture Pipeline

```mermaid
flowchart LR
    P1[Phase 1: Foundation\nPre-registration & Seed Grid] --> P2[Phase 2: Clean Benchmark\n6 Models on 8 Datasets]
    P2 --> P3[Phase 3: Perturbations\n6 Shifts x 4 Severities]
    P3 --> P4[Phase 4: Stress Profiling\nProfiles, Meta-features & Mantel]
    P4 --> P5[Phase 5: Knowledge Base\nNested LODO Prior Engine]
    P5 --> P6[Phase 6: Ensemble Studio\n660-Run Grid & Wilcoxon]
    P6 --> P7[Phase 7: Held-Out Test\nFrozen Plan & Sealed Quarantine]

    classDef done fill:#10b981,stroke:#059669,color:#fff;
    classDef val fill:#f59e0b,stroke:#d97706,color:#fff;
    classDef locked fill:#64748b,stroke:#475569,color:#fff;

    class P1,P2,P3 done;
    class P4,P5,P6 val;
    class P7 locked;
```

---

## Summary of Findings & Honest Verdicts

| Finding ID | Scope | Topic | Empirical Result | Scientific Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **F1** | Phase 4 | Model Robustness Hierarchy | Tree ensembles (RF, XGBoost) retain rank stability across perturbations; Linear and KNN degrade sharply under noise. | **Mixed** |
| **F2** | Phase 4 | Asymmetric Shift Sensitivity | Label noise and high-rate missingness cause catastrophic drops; scaling drift has 0% effect on trees. | **Mixed** |
| **F3** | Phase 4 | Vulnerability Interactions | Pre-existing dataset imbalance exacerbates vulnerability to synthetic noise. | **Weak** |
| **F4** | Phase 4 | Meta-Feature Predictiveness | Tabular meta-features show no correlation with degradation distance (Mantel $r = -0.212, p = 0.424$; 1 of 204 exploratory univariate correlation tests survives FDR 0.05). | **Inconclusive** |
| **F5** | Phase 6 | Adaptive Ensemble vs Baselines | M5 Adaptive Hybrid (0.8121) vs M3 CV-weighted (0.8117); unweighted difference not statistically significant ($W = 5.0, \text{Holm } p = 0.328$). | **Inconclusive** |
| **F6** | Phase 6 | Prior Shrinkage $\alpha$ | The frozen plan chose $\alpha = 0.25$ from the 660-row table ($0.8121$ vs $0.8117$ at $\alpha=0$); on the 520 perturbed-only rows $\alpha = 0.0$ scores marginally higher ($0.8088$ vs $0.8086$). | **Inconclusive** |
| **F7** | Phase 6 | Informed vs Agnostic Priors | Profile-informed priors provide no demonstrable gain over uniform/agnostic priors under Nested LODO evaluation. | **Inconclusive** |

---

## Known Scientific & Technical Limitations

1. **Small Sample Size ($n = 8$)**: Non-parametric tests across 8 validation datasets have limited statistical power (minimum possible Wilcoxon two-sided $p = 0.0078$). Small true effect sizes cannot be reliably distinguished from noise.
2. **Weak Meta-Learning Signal**: Historical robustness profiles on tabular benchmarks do not transfer predictive advantage to unseen datasets.
3. **Platt SVM Calibration on Small Datasets**: Platt probability calibration degraded on 21/75 conditions on the Sonar dataset ($N=208$, balanced 111/97) where 3-fold Platt scaling exhibits high parameter estimation variance on small validation folds.
4. **Phase 7 Held-Out Test Evaluation Status**: Test evaluation was not completed in this submission build. Headline results reflect validation splits only.

---

## Cryptographic Provenance

- **Phase 7 Plan SHA-256**: `2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700` (`config/phase7_plan.hash`)
- **Amendment 1 SHA-256**: `ca8071446c25662b6e42e4a1b2edbbf5a1afb6102dfe10df7db02397e5c0af35` (`config/phase7_plan_amendment_1.hash`)
- **Amendment 2 SHA-256**: `21ad07c76615534b0200c2c94d681a51851649bdf5d0bd1a2572b982f88b5506` (`config/phase7_plan_amendment_2.hash`)
- **Experiment Config Version Hash**: `acddc2117502` (v1.2.0)

---

## Command Reference

| Command | Purpose |
| :--- | :--- |
| `python main.py` | Generate consolidated report from cached results + run 25-point checklist |
| `python main.py --check` | Run checklist only (exit 0 on pass, 1 on fail) |
| `python main.py --serve` | Launch unified web server on `http://127.0.0.1:8000` |
| `python main.py --recommend <csv> --target <col>` | On-the-fly model prior recommendation for a custom tabular dataset |
| `make test` / `powershell scripts/test.ps1` | Run full pytest suite (116 tests) |
| `make build` / `powershell scripts/build.ps1` | Compile TypeScript and build React frontend bundle |
| `make submit` / `powershell scripts/submit.ps1` | Produce release zip excluding transient files |

---

## AI-Assistance Disclosure

In accordance with academic transparency guidelines, AI systems (Claude Code by Anthropic and Antigravity by Google DeepMind) were utilized for:
- Writing test suites and automated verification assertions.
- Refactoring UI components and styling using Tailwind/Vanilla CSS.
- Drafting documentation templates and verification scripts.

All core statistical hypotheses, experimental protocols, mathematical shrinkage formulations, and empirical result interpretations were independently verified through automated test suites and peer code review.
