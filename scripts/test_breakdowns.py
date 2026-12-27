import json
import pandas as pd
import numpy as np

df = pd.read_parquet('results/phase7/test_runs.parquet')

# A. Perturbation analysis (across all 950 runs and separately on Set 1 520 runs)
print("=== PERTURBATION ANALYSIS (ALL 950 RUNS) ===")
perts = sorted(df['perturbation'].unique())
for p in perts:
    sub = df[df['perturbation'] == p]
    m3 = sub['m3_cv_weighted_f1'].mean()
    m5 = sub['m5_adaptive_f1'].mean()
    diff = m5 - m3
    wins = int(np.sum(sub['m5_adaptive_f1'] > sub['m3_cv_weighted_f1']))
    losses = int(np.sum(sub['m5_adaptive_f1'] < sub['m3_cv_weighted_f1']))
    ties = int(np.sum(sub['m5_adaptive_f1'] == sub['m3_cv_weighted_f1']))
    print(f"{p:15s} | N={len(sub):3d} | M3={m3:.4f} | M5={m5:.4f} | Diff={diff:+.4f} | W/L/T={wins}/{losses}/{ties}")

print("\n=== PERTURBATION ANALYSIS (SET 1: 520 KB MAIN GRID RUNS) ===")
kb_main = df[(~df['is_heldout_severity']) & (~df['is_unseen_dataset'])]
for p in perts:
    sub = kb_main[kb_main['perturbation'] == p]
    m3 = sub['m3_cv_weighted_f1'].mean()
    m5 = sub['m5_adaptive_f1'].mean()
    diff = m5 - m3
    wins = int(np.sum(sub['m5_adaptive_f1'] > sub['m3_cv_weighted_f1']))
    losses = int(np.sum(sub['m5_adaptive_f1'] < sub['m3_cv_weighted_f1']))
    ties = int(np.sum(sub['m5_adaptive_f1'] == sub['m3_cv_weighted_f1']))
    print(f"{p:15s} | N={len(sub):3d} | M3={m3:.4f} | M5={m5:.4f} | Diff={diff:+.4f} | W/L/T={wins}/{losses}/{ties}")

print("\n=== SEVERITY ANALYSIS (SET 1: 520 KB MAIN GRID RUNS) ===")
sevs = sorted(kb_main['severity'].unique())
for s in sevs:
    sub = kb_main[kb_main['severity'] == s]
    m3 = sub['m3_cv_weighted_f1'].mean()
    m5 = sub['m5_adaptive_f1'].mean()
    diff = m5 - m3
    wins = int(np.sum(sub['m5_adaptive_f1'] > sub['m3_cv_weighted_f1']))
    losses = int(np.sum(sub['m5_adaptive_f1'] < sub['m3_cv_weighted_f1']))
    ties = int(np.sum(sub['m5_adaptive_f1'] == sub['m3_cv_weighted_f1']))
    print(f"Sev {s:.2f} | N={len(sub):3d} | M3={m3:.4f} | M5={m5:.4f} | Diff={diff:+.4f} | W/L/T={wins}/{losses}/{ties}")

print("\n=== SEVERITY ANALYSIS (ALL 950 RUNS) ===")
all_sevs = sorted(df['severity'].unique())
for s in all_sevs:
    sub = df[df['severity'] == s]
    m3 = sub['m3_cv_weighted_f1'].mean()
    m5 = sub['m5_adaptive_f1'].mean()
    diff = m5 - m3
    wins = int(np.sum(sub['m5_adaptive_f1'] > sub['m3_cv_weighted_f1']))
    losses = int(np.sum(sub['m5_adaptive_f1'] < sub['m3_cv_weighted_f1']))
    ties = int(np.sum(sub['m5_adaptive_f1'] == sub['m3_cv_weighted_f1']))
    print(f"Sev {s:.2f} | N={len(sub):3d} | M3={m3:.4f} | M5={m5:.4f} | Diff={diff:+.4f} | W/L/T={wins}/{losses}/{ties}")

print("\n=== SEED ANALYSIS (ALL 950 RUNS) ===")
seeds = sorted(df['seed'].unique())
for s in seeds:
    sub = df[df['seed'] == s]
    m3 = sub['m3_cv_weighted_f1'].mean()
    m5 = sub['m5_adaptive_f1'].mean()
    diff = m5 - m3
    wins = int(np.sum(sub['m5_adaptive_f1'] > sub['m3_cv_weighted_f1']))
    losses = int(np.sum(sub['m5_adaptive_f1'] < sub['m3_cv_weighted_f1']))
    ties = int(np.sum(sub['m5_adaptive_f1'] == sub['m3_cv_weighted_f1']))
    print(f"Seed {s:5d} | N={len(sub):3d} | M3={m3:.4f} | M5={m5:.4f} | Diff={diff:+.4f} | W/L/T={wins}/{losses}/{ties}")
