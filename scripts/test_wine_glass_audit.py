import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_parquet('results/phase7/test_runs.parquet')
kb_main = df[(~df['is_heldout_severity']) & (~df['is_unseen_dataset'])]

for d in ['wine-quality', 'glass']:
    print(f'=== DATASET: {d} ===')
    sub = kb_main[kb_main['dataset'] == d]
    
    # 1. Condition level (N=75)
    diffs_cond = sub['m5_adaptive_f1'] - sub['m3_cv_weighted_f1']
    w_cond = int(np.sum(diffs_cond > 1e-4))
    l_cond = int(np.sum(diffs_cond < -1e-4))
    t_cond = int(len(diffs_cond) - w_cond - l_cond)
    rng = np.random.default_rng(42)
    boot_cond = [float(np.mean(rng.choice(diffs_cond.values, size=len(diffs_cond), replace=True))) for _ in range(2000)]
    ci_cond = [np.percentile(boot_cond, 2.5), np.percentile(boot_cond, 97.5)]
    tt_cond = stats.ttest_1samp(diffs_cond, 0.0)
    wx_cond = stats.wilcoxon(diffs_cond, zero_method='pratt')
    print(f"Condition level (N={len(diffs_cond)}): Mean diff = {diffs_cond.mean():.6f}, W/L/T = {w_cond}/{l_cond}/{t_cond}, 95% CI = [{ci_cond[0]:.4f}, {ci_cond[1]:.4f}], t-p = {tt_cond.pvalue:.4f}, wx-p = {wx_cond.pvalue:.4f}")

    # 2. Seed level (N=5 independent splits)
    by_seed = sub.groupby('seed')[['m3_cv_weighted_f1', 'm5_adaptive_f1']].mean()
    diffs_seed = by_seed['m5_adaptive_f1'] - by_seed['m3_cv_weighted_f1']
    w_seed = int(np.sum(diffs_seed > 1e-4))
    l_seed = int(np.sum(diffs_seed < -1e-4))
    t_seed = int(len(diffs_seed) - w_seed - l_seed)
    boot_seed = [float(np.mean(rng.choice(diffs_seed.values, size=len(diffs_seed), replace=True))) for _ in range(2000)]
    ci_seed = [np.percentile(boot_seed, 2.5), np.percentile(boot_seed, 97.5)]
    tt_seed = stats.ttest_1samp(diffs_seed, 0.0)
    try:
        wx_seed = stats.wilcoxon(diffs_seed, zero_method='pratt')
        wx_seed_p = wx_seed.pvalue
    except Exception:
        wx_seed_p = 1.0
    print(f"Seed level (N={len(diffs_seed)}): Mean diff = {diffs_seed.mean():.6f}, W/L/T = {w_seed}/{l_seed}/{t_seed}, 95% CI = [{ci_seed[0]:.4f}, {ci_seed[1]:.4f}], t-p = {tt_seed.pvalue:.4f}, wx-p = {wx_seed_p:.4f}")

    # 3. Perturbation level (N=4 families)
    by_pert = sub.groupby('perturbation')[['m3_cv_weighted_f1', 'm5_adaptive_f1']].mean()
    diffs_pert = by_pert['m5_adaptive_f1'] - by_pert['m3_cv_weighted_f1']
    w_pert = int(np.sum(diffs_pert > 1e-4))
    l_pert = int(np.sum(diffs_pert < -1e-4))
    t_pert = int(len(diffs_pert) - w_pert - l_pert)
    boot_pert = [float(np.mean(rng.choice(diffs_pert.values, size=len(diffs_pert), replace=True))) for _ in range(2000)]
    ci_pert = [np.percentile(boot_pert, 2.5), np.percentile(boot_pert, 97.5)]
    print(f"Perturbation level (N={len(diffs_pert)}): Mean diff = {diffs_pert.mean():.6f}, W/L/T = {w_pert}/{l_pert}/{t_pert}, 95% CI = [{ci_pert[0]:.4f}, {ci_pert[1]:.4f}]")
    for p_name, row in by_pert.iterrows():
        p_diff = row['m5_adaptive_f1'] - row['m3_cv_weighted_f1']
        print(f"  {p_name:15s}: M3={row['m3_cv_weighted_f1']:.4f}, M5={row['m5_adaptive_f1']:.4f}, diff={p_diff:+.4f}")
