import json
import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_parquet('results/phase7/test_runs.parquet')
with open('results/phase7/phase7_results.json') as f:
    p7 = json.load(f)

kb_main = df[(~df['is_heldout_severity']) & (~df['is_unseen_dataset'])]
kb_datasets = ['wine-quality', 'mushroom', 'churn', 'glass', 'sonar', 'optdigits', 'banknote', 'car-evaluation']

# Dataset level rows
kb_rows = []
for d in kb_datasets:
    sub = kb_main[kb_main['dataset'] == d]
    kb_rows.append({
        'dataset': d,
        'm1': float(sub['m1_best_single_f1'].mean()),
        'm2': float(sub['m2_equal_weight_f1'].mean()),
        'm3': float(sub['m3_cv_weighted_f1'].mean()),
        'm4': float(sub['m4_hist_selection_f1'].mean()),
        'm5': float(sub['m5_adaptive_f1'].mean()),
    })

# Friedman omnibus test
matrix = np.array([[r['m1'], r['m2'], r['m3'], r['m4'], r['m5']] for r in kb_rows])
stat, p = stats.friedmanchisquare(*[matrix[:, i] for i in range(5)])
print(f"Friedman test: stat={stat:.4f} (reported: {p7['friedman_test']['statistic']}), p={p:.4f} (reported: {p7['friedman_test']['p_value']})")

# Wilcoxon tests with different zero methods
diffs_m3 = np.array([r['m5'] - r['m3'] for r in kb_rows])
print('\nM5 - M3 diffs (unrounded):', [float(f"{x:+.6f}") for x in diffs_m3])
print('Dataset diffs in p7:', p7['paired_tests'][1]['dataset_diffs'])

for zm in ['pratt', 'wilcox', 'zsplit']:
    try:
        res = stats.wilcoxon(diffs_m3, zero_method=zm, alternative='two-sided')
        print(f"Wilcoxon M5 vs M3 (zero_method={zm}): W={res.statistic}, p={res.pvalue}")
    except Exception as e:
        print(f"Wilcoxon M5 vs M3 (zero_method={zm}) error: {e}")

# Bootstrap CI variations
rng = np.random.default_rng(42)
boot_means_42 = [float(np.mean(rng.choice(diffs_m3, size=len(diffs_m3), replace=True))) for _ in range(2000)]
print(f"Bootstrap CI (seed=42): [{np.percentile(boot_means_42, 2.5):.4f}, {np.percentile(boot_means_42, 97.5):.4f}] (reported: [{p7['paired_tests'][1]['ci_low']}, {p7['paired_tests'][1]['ci_high']}])")

# Rank biserial effect size
n = len(diffs_m3)
tot_rank = n * (n + 1) / 2
print(f"Rank-biserial M5 vs M3: (2*16/36) - 1 = {2*16/tot_rank - 1:.4f} (reported: {p7['paired_tests'][1]['rank_biserial']})")
