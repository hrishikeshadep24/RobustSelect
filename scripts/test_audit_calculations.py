import json
import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_parquet('results/phase7/test_runs.parquet')
with open('results/phase7/phase7_results.json') as f:
    p7 = json.load(f)

# KB main grid
kb_main = df[(~df['is_heldout_severity']) & (~df['is_unseen_dataset'])]
kb_datasets = ['wine-quality', 'mushroom', 'churn', 'glass', 'sonar', 'optdigits', 'banknote', 'car-evaluation']

print('--- Set 1 Recomputed vs Reported ---')
for d in kb_datasets:
    sub = kb_main[kb_main['dataset'] == d]
    rep = next(r for r in p7['kb_dataset_rows'] if r['dataset'] == d)
    m3_rec = round(float(sub['m3_cv_weighted_f1'].mean()), 4)
    m5_rec = round(float(sub['m5_adaptive_f1'].mean()), 4)
    m3_rep = rep['m3_cv_weighted']
    m5_rep = rep['m5_adaptive']
    diff_rec = m5_rec - m3_rec
    print(f"{d:15s} | M3 rec={m3_rec:.4f} rep={m3_rep:.4f} match={m3_rec==m3_rep} | M5 rec={m5_rec:.4f} rep={m5_rep:.4f} match={m5_rec==m5_rep} | diff={diff_rec:+.4f}")

# Overall dataset-level mean vs condition-weighted mean
m3_ds_mean = np.mean([round(float(kb_main[kb_main['dataset'] == d]['m3_cv_weighted_f1'].mean()), 4) for d in kb_datasets])
m5_ds_mean = np.mean([round(float(kb_main[kb_main['dataset'] == d]['m5_adaptive_f1'].mean()), 4) for d in kb_datasets])
m3_cond_mean = float(kb_main['m3_cv_weighted_f1'].mean())
m5_cond_mean = float(kb_main['m5_adaptive_f1'].mean())

print(f"\nDataset-weighted mean: M3={m3_ds_mean:.4f}, M5={m5_ds_mean:.4f}, diff={m5_ds_mean - m3_ds_mean:+.4f}")
print(f"Condition-weighted mean: M3={m3_cond_mean:.4f}, M5={m5_cond_mean:.4f}, diff={m5_cond_mean - m3_cond_mean:+.4f}")

# Check Set 2
print('\n--- Set 2 Recomputed vs Reported ---')
kb_heldout = df[df['is_heldout_severity']]
for d in kb_datasets:
    sub = kb_heldout[kb_heldout['dataset'] == d]
    rep = next(r for r in p7['heldout_dataset_rows'] if r['dataset'] == d)
    m3_rec = round(float(sub['m3_cv_weighted_f1'].mean()), 4)
    m5_rec = round(float(sub['m5_adaptive_f1'].mean()), 4)
    m3_rep = rep['m3_cv_weighted']
    m5_rep = rep['m5_adaptive']
    print(f"{d:15s} | M3 rec={m3_rec:.4f} rep={m3_rep:.4f} | M5 rec={m5_rec:.4f} rep={m5_rep:.4f}")

# Check Set 3
print('\n--- Set 3 Recomputed vs Reported ---')
unseen_df = df[df['is_unseen_dataset']]
for d in ['letter', 'adult']:
    sub = unseen_df[unseen_df['dataset'] == d]
    rep = next(r for r in p7['unseen_dataset_rows'] if r['dataset'] == d)
    m3_rec = round(float(sub['m3_cv_weighted_f1'].mean()), 4)
    m5_rec = round(float(sub['m5_adaptive_f1'].mean()), 4)
    m3_rep = rep['m3_cv_weighted']
    m5_rep = rep['m5_adaptive']
    print(f"{d:15s} | M3 rec={m3_rec:.4f} rep={m3_rep:.4f} | M5 rec={m5_rec:.4f} rep={m5_rep:.4f}")
