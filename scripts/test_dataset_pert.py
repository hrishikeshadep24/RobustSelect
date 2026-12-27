import pandas as pd
import numpy as np

df = pd.read_parquet('results/phase7/test_runs.parquet')
kb_main = df[(~df['is_heldout_severity']) & (~df['is_unseen_dataset'])]

print("=== DATASET x PERTURBATION (SET 1: KB MAIN GRID) ===")
rows = []
for d in sorted(kb_main['dataset'].unique()):
    for p in sorted(kb_main[kb_main['dataset'] == d]['perturbation'].unique()):
        sub = kb_main[(kb_main['dataset'] == d) & (kb_main['perturbation'] == p)]
        m3 = sub['m3_cv_weighted_f1'].mean()
        m5 = sub['m5_adaptive_f1'].mean()
        diff = m5 - m3
        wins = int(np.sum(sub['m5_adaptive_f1'] > sub['m3_cv_weighted_f1']))
        losses = int(np.sum(sub['m5_adaptive_f1'] < sub['m3_cv_weighted_f1']))
        ties = int(np.sum(sub['m5_adaptive_f1'] == sub['m3_cv_weighted_f1']))
        rows.append({
            'dataset': d,
            'perturbation': p,
            'n': len(sub),
            'm3': round(m3, 4),
            'm5': round(m5, 4),
            'diff': round(diff, 4),
            'wlt': f"{wins}/{losses}/{ties}"
        })
df_dp = pd.DataFrame(rows)
print(df_dp.to_string(index=False))
