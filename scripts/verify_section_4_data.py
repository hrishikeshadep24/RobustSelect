import json
import pandas as pd
import numpy as np
import sys
sys.path.insert(0, 'backend')

from app.services.dataset_loader import load_dataset, DATASET_REGISTRY
from app.models.preprocessing import detect_features

datasets = ['wine-quality', 'mushroom', 'churn', 'glass', 'sonar', 'optdigits', 'banknote', 'car-evaluation', 'adult', 'letter']

print('=== 1. VERIFYING TABLE I (DATASETS) ===')
for name in datasets:
    d = load_dataset(name)
    df_raw = d['df']
    target_col = d['target_col']
    n_samples = len(df_raw)
    n_classes = df_raw[target_col].nunique()
    vc = df_raw[target_col].value_counts()
    imbalance_ratio = round(float(vc.iloc[0] / vc.iloc[-1]), 2)
    num_cols, cat_cols = detect_features(df_raw, target_col)
    n_features = len(num_cols) + len(cat_cols)
    print(f"{name:15s} | OpenML: {d['openml_id']:5d} | N: {n_samples:5d} | Feat: {n_features:2d} (Num: {len(num_cols):2d}, Cat: {len(cat_cols):2d}) | C: {n_classes:2d} | IR: {imbalance_ratio:6.2f}")

print('\n=== 2. VERIFYING TABLE II (CORRUPTION SUMMARY & GRAND MEANS) ===')
df_corr = pd.read_csv('results/external_benchmark/analysis/corruption_summary.csv')
print(df_corr.round(4).to_string())

with open('results/external_benchmark/analysis/statistical_tests.json', 'r') as f:
    st = json.load(f)

print('\nGrand means (dataset-weighted):')
for k, v in st['grand_means'].items():
    print(f"  {k:22s}: {v:.4f}")

print('\nCondition means (condition-weighted):')
for k, v in st['condition_means'].items():
    print(f"  {k:22s}: {v:.4f}")

print('\n=== 3. VERIFYING TABLE III (STATISTICAL TESTS) ===')
for p in st['paired_tests']:
    print(f"{p['comparison']:25s} | Diff: {p['mean_diff']:+.4f} | W/L/T: {p['wins']}/{p['losses']}/{p['ties']} | W: {p['wilcoxon_w']:4.1f} | raw_p: {p['raw_p']:.4f} | holm_p: {p['holm_p']:.4f} | r_rb: {p['rank_biserial']:.4f}")

print('\n=== 4. VERIFYING HELDOUT SEVERITIES & UNSEEN TRANSFER ===')
with open('results/phase7/phase7_results.json', 'r') as f:
    p7 = json.load(f)

print('heldout_overall:', p7['heldout_overall'])
print('unseen_dataset_rows:', p7['unseen_dataset_rows'])

print('\n=== 5. VERIFYING HEATMAP / DROP VALUES ===')
df_p3 = pd.read_parquet('results/phase3/robustness.parquet')
models = ['Logistic Regression', 'KNN', 'Decision Tree', 'Random Forest', 'SVM (RBF)', 'XGBoost']
perts = ['feature_noise', 'label_noise', 'missing_mcar', 'outlier']
abs_pivot = df_p3.pivot_table(index='model', columns='perturbation', values='abs_drop', aggfunc='mean')
print(abs_pivot.loc[models, perts].round(4))
