import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_parquet('results/phase7/test_runs.parquet')

# Check outlier counts per dataset across the entire parquet
outlier_df = df[df['perturbation'] == 'outlier']
print('=== ALL OUTLIER ROWS IN TEST_RUNS.PARQUET ===')
print(outlier_df.groupby(['dataset', 'is_heldout_severity', 'is_unseen_dataset']).size())

# Population 1: Set 1 KB Main Grid (N=6 numeric KB datasets)
set1_outlier = df[(df['perturbation'] == 'outlier') & (~df['is_heldout_severity']) & (~df['is_unseen_dataset'])]
print('\n=== POPULATION 1: Set 1 KB Main Grid Outliers (N=6 datasets, 120 runs) ===')
p1_means = set1_outlier.groupby('dataset')[['m3_cv_weighted_f1', 'm5_adaptive_f1']].mean()
p1_means['diff'] = p1_means['m5_adaptive_f1'] - p1_means['m3_cv_weighted_f1']
for d, row in p1_means.iterrows():
    print(f"  {d:15s}: M3={row['m3_cv_weighted_f1']:.6f}, M5={row['m5_adaptive_f1']:.6f}, diff={row['diff']:+.6f}")

p1_diffs = p1_means['diff'].values
p1_tt = stats.ttest_1samp(p1_diffs, 0.0)
p1_wx = stats.wilcoxon(p1_diffs, zero_method='pratt')
rng = np.random.default_rng(42)
boot_p1 = [float(np.mean(rng.choice(p1_diffs, size=len(p1_diffs), replace=True))) for _ in range(2000)]
ci_p1 = [np.percentile(boot_p1, 2.5), np.percentile(boot_p1, 97.5)]
print(f"Pop 1 (N={len(p1_diffs)}): Mean diff = {p1_diffs.mean():.6f}, t-stat = {p1_tt.statistic:.4f}, t-p = {p1_tt.pvalue:.4f}, W = {p1_wx.statistic:.4f}, wx-p = {p1_wx.pvalue:.4f}, 95% CI = [{ci_p1[0]:.4f}, {ci_p1[1]:.4f}]")

# Population 2: All KB Outliers (Main Grid + Held-Out, N=6 datasets, 180 runs)
kb_all_outlier = df[(df['perturbation'] == 'outlier') & (~df['is_unseen_dataset'])]
print('\n=== POPULATION 2: All KB Outliers Main+Heldout (N=6 datasets, 180 runs) ===')
p2_means = kb_all_outlier.groupby('dataset')[['m3_cv_weighted_f1', 'm5_adaptive_f1']].mean()
p2_means['diff'] = p2_means['m5_adaptive_f1'] - p2_means['m3_cv_weighted_f1']
for d, row in p2_means.iterrows():
    print(f"  {d:15s}: M3={row['m3_cv_weighted_f1']:.6f}, M5={row['m5_adaptive_f1']:.6f}, diff={row['diff']:+.6f}")

p2_diffs = p2_means['diff'].values
p2_tt = stats.ttest_1samp(p2_diffs, 0.0)
p2_wx = stats.wilcoxon(p2_diffs, zero_method='pratt')
boot_p2 = [float(np.mean(rng.choice(p2_diffs, size=len(p2_diffs), replace=True))) for _ in range(2000)]
ci_p2 = [np.percentile(boot_p2, 2.5), np.percentile(boot_p2, 97.5)]
print(f"Pop 2 (N={len(p2_diffs)}): Mean diff = {p2_diffs.mean():.6f}, t-stat = {p2_tt.statistic:.4f}, t-p = {p2_tt.pvalue:.4f}, W = {p2_wx.statistic:.4f}, wx-p = {p2_wx.pvalue:.4f}, 95% CI = [{ci_p2[0]:.4f}, {ci_p2[1]:.4f}]")

# Population 3: Set 3 Unseen Datasets (n=2 datasets, 40 runs)
unseen_outlier = df[(df['perturbation'] == 'outlier') & (df['is_unseen_dataset'])]
print('\n=== POPULATION 3: Unseen Datasets Outliers (n=2 datasets, 40 runs) ===')
p3_means = unseen_outlier.groupby('dataset')[['m3_cv_weighted_f1', 'm5_adaptive_f1']].mean()
p3_means['diff'] = p3_means['m5_adaptive_f1'] - p3_means['m3_cv_weighted_f1']
for d, row in p3_means.iterrows():
    print(f"  {d:15s}: M3={row['m3_cv_weighted_f1']:.6f}, M5={row['m5_adaptive_f1']:.6f}, diff={row['diff']:+.6f}")
print(f"Pop 3 (n=2): Mean diff = {p3_means['diff'].mean():.6f}")

# Population 4: Combined All Outlier Datasets (N=8 datasets: 6 KB + 2 Unseen, 220 runs)
all_outlier_ds = outlier_df.groupby('dataset')[['m3_cv_weighted_f1', 'm5_adaptive_f1']].mean()
all_outlier_ds['diff'] = all_outlier_ds['m5_adaptive_f1'] - all_outlier_ds['m3_cv_weighted_f1']
print('\n=== POPULATION 4: Combined All Outlier Datasets (N=8 datasets, 220 runs) ===')
for d, row in all_outlier_ds.iterrows():
    print(f"  {d:15s}: M3={row['m3_cv_weighted_f1']:.6f}, M5={row['m5_adaptive_f1']:.6f}, diff={row['diff']:+.6f}")
p4_diffs = all_outlier_ds['diff'].values
p4_tt = stats.ttest_1samp(p4_diffs, 0.0)
p4_wx = stats.wilcoxon(p4_diffs, zero_method='pratt')
boot_p4 = [float(np.mean(rng.choice(p4_diffs, size=len(p4_diffs), replace=True))) for _ in range(2000)]
ci_p4 = [np.percentile(boot_p4, 2.5), np.percentile(boot_p4, 97.5)]
print(f"Pop 4 (N={len(p4_diffs)}): Mean diff = {p4_diffs.mean():.6f}, t-stat = {p4_tt.statistic:.4f}, t-p = {p4_tt.pvalue:.4f}, W = {p4_wx.statistic:.4f}, wx-p = {p4_wx.pvalue:.4f}, 95% CI = [{ci_p4[0]:.4f}, {ci_p4[1]:.4f}]")
