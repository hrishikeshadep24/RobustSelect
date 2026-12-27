# Phase E Correction Audit: Methodological Qualification of Five-Seed Bootstrap Confidence Intervals

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Document:** `phase_e_seed_ci_qualification.md`  
**Date:** October 31, 2026  
**Audit Purpose:** Provide rigorous statistical qualification of seed-level observations, bootstrap mechanics, and inferential boundaries for `wine-quality` and `glass`.

---

## 1. Executive Summary

In the Phase E dataset audit, paired performance differences on `wine-quality` and `glass` were evaluated across the 5 pre-registered random split seeds:
- `wine-quality`: 5/5 wins, mean diff $+0.0035$, 95% bootstrap CI $[+0.0009, +0.0066]$.
- `glass`: 0/5 wins (5/5 losses), mean diff $-0.0059$, 95% bootstrap CI $[-0.0129, -0.0017]$.

While these intervals empirically exclude zero and demonstrate remarkable split-to-split consistency, **using standard bootstrap resampling on $N = 5$ observations carries severe mathematical and theoretical limitations**.

This document clarifies:
1. What a "seed-level observation" actually measures (partition variance, not population variance).
2. The discrete combinatorial limits of bootstrapping $N = 5$ items.
3. Why small-$N$ bootstrap intervals must not be interpreted as asymptotic population confidence bounds.
4. How to describe these findings in the research paper with pristine academic precision.

---

## 2. What Constitutes an Independent Seed-Level Observation?

In the experimental pipeline:
1. Each seed ($s \in \{42, 123, 456, 789, 1001\}$) initializes a deterministic stratified split of the physical dataset into:
   - 60% Training split ($D_{\text{train}, s}$)
   - 20% Validation split ($D_{\text{val}, s}$)
   - 20% Test split ($D_{\text{test}, s}$)
2. Under that seed, all applicable perturbation conditions (15 for numeric datasets) are applied to $D_{\text{train}, s}$, models are fitted, CV scores $v$ are computed on $D_{\text{train}, s}$, and predictions are generated on $D_{\text{test}, s}$.
3. Averaging the paired differences $\Delta = M5 - M3$ across all 15 conditions for seed $s$ yields a single scalar: $\bar{\Delta}_s$.

### Crucial Methodological Distinction: Partition Independence vs Population Sampling
- **What is Independent:** The pseudo-random assignment of instances into train, validation, and test subsets is mathematically independent across seeds.
- **What is NOT Independent:** The physical instances themselves are **identical**. Seed 42 and Seed 123 draw from the **exact same sample of 1,599 red wines or 214 glass fragments**.
- **Conclusion:** Seed-level observations quantify **stability against partition noise (split robustness)**. They do **NOT** quantify sampling variance from the broader real-world population of all wines or glasses.

---

## 3. Mathematical Mechanics & Discrete Limits of $N = 5$ Bootstrapping

### Combinatorial Support
When bootstrapping a sample of size $N = 5$ with replacement, the number of distinct multisets of size 5 that can be drawn from 5 distinct items is given by the stars-and-bars formula:
$$\binom{N + k - 1}{k} = \binom{5 + 5 - 1}{5} = \binom{9}{5} = \frac{9 \times 8 \times 7 \times 6}{4 \times 3 \times 2 \times 1} = \mathbf{126 \text{ unique combinations}}$$

- Drawing $B = 2,000$ bootstrap replicates does **not** generate 2,000 unique values; it repeatedly samples from only **126 discrete possible mean values**.
- The probability that any single bootstrap draw completely omits a specific observation (such as the minimum or maximum) is:
  $$\left(1 - \frac{1}{5}\right)^5 = \left(\frac{4}{5}\right)^5 = \left(\frac{1024}{3125}\right) \approx \mathbf{32.77\%}$$
- Consequently, nearly one-third of all bootstrap resamples completely omit the most extreme observation.

### Under-Coverage Bias in Small-$N$ Percentile Intervals
In small samples ($N < 15$), empirical percentile bootstrap intervals suffer from substantial under-coverage:
- The true population tails cannot be reliably estimated from the 2.5th and 97.5th percentiles of 126 discrete points.
- The minimum and maximum of the 5 observations strictly bound the support of the bootstrap distribution: a percentile bootstrap interval can **never** extend beyond the sample minimum and maximum ($\min(\bar{\Delta}_s) \le \text{CI}_{\text{low}} \le \text{CI}_{\text{high}} \le \max(\bar{\Delta}_s)$).
- For `wine-quality`, the 5 observed seed differences are:
  $$\{+0.0072, +0.0045, +0.0046, +0.0007, +0.0007\}$$
  All 5 values are strictly positive ($\min = +0.0007$). Because every observed value is positive, every possible bootstrap resample mean is strictly positive, forcing the percentile bootstrap interval $[+0.0009, +0.0066]$ to strictly exclude zero.
- For `glass`, the 5 observed seed differences are:
  $$\{-0.0083, -0.0025, -0.0025, -0.0158, -0.0003\}$$
  All 5 values are strictly negative ($\max = -0.0003$). Again, every possible bootstrap resample mean is negative, forcing the interval $[-0.0129, -0.0017]$ to strictly exclude zero.

---

## 4. Academic Rigor: How to Report These Findings

Because 5 observations from the same dataset cannot sustain asymptotic population inferences, **the seed-level confidence intervals must not be presented as proof of universal population-level statistical significance.**

### Acceptable & Defensible Research Phrasing:
> *"To assess stability against data partitioning, we evaluated performance across all five pre-registered random train/val/test splits. For wine-quality, M5 achieved a higher mean Macro-F1 than M3 on all 5 splits (differences ranging from +0.0007 to +0.0072; mean +0.0035). For glass, M5 achieved a lower mean Macro-F1 than M3 on all 5 splits (differences ranging from -0.0003 to -0.0158; mean -0.0059). While bootstrap resampling over these five splits yields empirical intervals that exclude zero ([+0.0009, +0.0066] and [-0.0129, -0.0017], respectively), these intervals reflect partition-level consistency on the benchmark instances rather than population-level statistical significance across unseen problem domains."*

### Prohibited / Overstated Phrasing:
- Do NOT claim: *"M5 proves statistically significant generalizable superiority on wine classification (p < 0.05)."*
- Do NOT claim: *"Bootstrapping proves that M5 will beat M3 on any new wine dataset."*

---

## 5. Summary Audit Matrix

| Metric / Attribute | What was Done | Rigorous Interpretation | Permissible Academic Claim |
| :--- | :--- | :--- | :--- |
| **Resampling Unit** | 5 seed partition averages | Measures sensitivity to train/test split allocation | *"Consistent across 5 independent random splits"* |
| **Bootstrap Draws** | 2,000 draws over 5 items | Resamples from 126 discrete combinatorial means | *"Empirical split-stability bounds"* |
| **Coverage Quality** | Percentile interval bounded by sample extrema | Reflects strictly positive/negative sample values | *"Partition-level consistency; not population inference"* |
| **Statistical Status** | Confirmatory split check | High internal validity; bounded external validity | Descriptive case study of high vs low noise datasets |
