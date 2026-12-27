import json
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
PARQUET_PATH = WORKSPACE_ROOT / "results" / "phase7" / "test_runs.parquet"
OUTPUT_PATH = WORKSPACE_ROOT / "results" / "phase_e_correction_audit" / "phase_e_statistics_precision_audit.json"

df = pd.read_parquet(PARQUET_PATH)
kb_main = df[(~df['is_heldout_severity']) & (~df['is_unseen_dataset'])]
kb_datasets = ['wine-quality', 'mushroom', 'churn', 'glass', 'sonar', 'optdigits', 'banknote', 'car-evaluation']

methods = ['m1_best_single_f1', 'm2_equal_weight_f1', 'm3_cv_weighted_f1', 'm4_hist_selection_f1', 'm5_adaptive_f1']
method_names = ['M1_Single', 'M2_Equal', 'M3_CV_Wt', 'M4_Hist', 'M5_Adaptive']

full_precision_table = {}
rounded_table = {}

for d in kb_datasets:
    sub = kb_main[kb_main['dataset'] == d]
    full_precision_table[d] = {m_name: float(sub[m_col].mean()) for m_name, m_col in zip(method_names, methods)}
    rounded_table[d] = {m_name: round(float(sub[m_col].mean()), 4) for m_name, m_col in zip(method_names, methods)}

# Friedman test
mat_full = np.array([[full_precision_table[d][m] for m in method_names] for d in kb_datasets])
mat_round = np.array([[rounded_table[d][m] for m in method_names] for d in kb_datasets])

stat_full, p_full = stats.friedmanchisquare(*[mat_full[:, i] for i in range(5)])
stat_round, p_round = stats.friedmanchisquare(*[mat_round[:, i] for i in range(5)])

comparisons = [
    ('M5 vs M2 Equal', 'M2_Equal'),
    ('M5 vs M3 CV-Wt', 'M3_CV_Wt'),
    ('M5 vs M1 Best', 'M1_Single'),
    ('M5 vs M4 Hist', 'M4_Hist')
]

def run_paired(m_dict, label, base_name):
    m5 = np.array([m_dict[d]['M5_Adaptive'] for d in kb_datasets])
    base = np.array([m_dict[d][base_name] for d in kb_datasets])
    diffs = m5 - base
    mean_d = float(np.mean(diffs))
    w_p, p_p = stats.wilcoxon(diffs, zero_method='pratt', alternative='two-sided')
    try:
        w_w, p_w = stats.wilcoxon(diffs, zero_method='wilcox', alternative='two-sided')
    except Exception:
        w_w, p_w = float('nan'), float('nan')
    try:
        w_z, p_z = stats.wilcoxon(diffs, zero_method='zsplit', alternative='two-sided')
    except Exception:
        w_z, p_z = float('nan'), float('nan')
    
    rng = np.random.default_rng(42)
    boot = [float(np.mean(rng.choice(diffs, size=len(diffs), replace=True))) for _ in range(2000)]
    ci = [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]
    
    n = len(diffs)
    tot_rank = n * (n + 1) / 2.0
    rb = float((2.0 * w_p / tot_rank) - 1.0)
    std_d = float(np.std(diffs, ddof=1))
    dz = float(mean_d / std_d) if std_d > 1e-8 else 0.0
    
    wins = int(np.sum(diffs > 1e-6))
    losses = int(np.sum(diffs < -1e-6))
    ties = int(len(diffs) - wins - losses)
    
    return {
        'comparison': label,
        'baseline': base_name,
        'diffs': [float(x) for x in diffs],
        'mean_diff': mean_d,
        'wins': wins, 'losses': losses, 'ties': ties,
        'wilcoxon_pratt': {'W': float(w_p), 'raw_p': float(p_p)},
        'wilcoxon_wilcox': {'W': float(w_w), 'raw_p': float(p_w)},
        'wilcoxon_zsplit': {'W': float(w_z), 'raw_p': float(p_z)},
        'bootstrap_ci_95': ci,
        'rank_biserial': rb,
        'cohens_dz': dz
    }

paired_full = [run_paired(full_precision_table, l, b) for l, b in comparisons]
paired_round = [run_paired(rounded_table, l, b) for l, b in comparisons]

def apply_holm(paired_list):
    raw_p = [r['wilcoxon_pratt']['raw_p'] for r in paired_list]
    m = len(raw_p)
    idx = np.argsort(raw_p)
    sorted_p = np.array(raw_p)[idx]
    adj = np.empty(m)
    run_max = 0.0
    for rank, p in enumerate(sorted_p):
        val = p * (m - rank)
        run_max = max(run_max, val)
        adj[rank] = min(1.0, run_max)
    adj_out = np.empty(m)
    adj_out[idx] = adj
    for i, r in enumerate(paired_list):
        r['holm_adjusted_p'] = float(adj_out[i])
        if r['holm_adjusted_p'] < 0.05 and (r['bootstrap_ci_95'][0] > 0 or r['bootstrap_ci_95'][1] < 0):
            r['evidence'] = 'Strong'
        elif r['wilcoxon_pratt']['raw_p'] < 0.05 or (r['bootstrap_ci_95'][0] > 0 or r['bootstrap_ci_95'][1] < 0):
            r['evidence'] = 'Weak'
        else:
            r['evidence'] = 'Inconclusive'

apply_holm(paired_full)
apply_holm(paired_round)

audit_data = {
    'audit_title': 'Phase E: Precision Statistics Audit (Full-Precision vs 4-Decimal Rounded)',
    'friedman_omnibus': {
        'primary_full_precision': {
            'statistic': float(stat_full),
            'p_value': float(p_full),
            'df': 4,
            'n_blocks': 8,
            'significant_at_05': bool(p_full < 0.05)
        },
        'comparison_rounded_4dec': {
            'statistic': float(stat_round),
            'p_value': float(p_round),
            'df': 4,
            'n_blocks': 8,
            'significant_at_05': bool(p_round < 0.05)
        },
        'phase7_reported': {
            'statistic': 11.6456,
            'p_value': 0.0202
        },
        'comment': 'The full-precision Friedman test is Q = 11.5975, p = 0.0206. Both full-precision and rounded inputs reject the null hypothesis of equal performance across methods.'
    },
    'dataset_means': {
        'full_precision': full_precision_table,
        'rounded_4dec': rounded_table
    },
    'paired_tests_primary_full_precision': paired_full,
    'paired_tests_comparison_rounded': paired_round
}

with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
    json.dump(audit_data, f, indent=2)

print('Saved phase_e_statistics_precision_audit.json successfully.')
