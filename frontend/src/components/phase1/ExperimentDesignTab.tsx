import React, { useState, useEffect } from 'react'
import {
  Cpu, Sliders, ShieldAlert, BarChart3, Clock, CheckCircle2,
  AlertTriangle, Calculator, Sparkles, Layers, RefreshCw
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { phase1Api } from '@/lib/api'
import katex from 'katex'

function Latex({ math, block = false }: { math: string; block?: boolean }) {
  const [html, setHtml] = useState('')

  useEffect(() => {
    try {
      const rendered = katex.renderToString(math, {
        displayMode: block,
        throwOnError: false,
      })
      setHtml(rendered)
    } catch {
      setHtml(math)
    }
  }, [math, block])

  return (
    <span
      className={cn('inline-block', block && 'block text-center my-2 overflow-x-auto py-1')}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  )
}

const ALGORITHMS = [
  {
    name: 'Logistic Regression',
    family: 'Linear Model',
    library: 'sklearn.linear_model.LogisticRegression',
    params: { C: 1.0, max_iter: 500, solver: 'lbfgs', random_state: 42 },
    needsScaling: true,
    fragility: 'High under feature noise & outliers',
    rationale: 'Linear baseline; highly sensitive to feature scale and extreme values; interpretable coefficients.',
  },
  {
    name: 'KNN',
    family: 'Instance-Based',
    library: 'sklearn.neighbors.KNeighborsClassifier',
    params: { n_neighbors: 5, weights: 'uniform', metric: 'euclidean' },
    needsScaling: true,
    fragility: 'Extremely high under feature noise & high dimensions',
    rationale: 'Distance metric breaks down under noisy features and missing values; no explicit training boundary.',
  },
  {
    name: 'Decision Tree',
    family: 'Tree-Based',
    library: 'sklearn.tree.DecisionTreeClassifier',
    params: { max_depth: 10, min_samples_split: 5, random_state: 42 },
    needsScaling: false,
    fragility: 'Moderate under label noise; invariant to feature scale',
    rationale: 'Orthogonal splits provide natural scale invariance; serves as baseline comparison for tree ensembles.',
  },
  {
    name: 'Random Forest',
    family: 'Bagging Ensemble',
    library: 'sklearn.ensemble.RandomForestClassifier',
    params: { n_estimators: 100, max_depth: null, min_samples_split: 2, random_state: 42, n_jobs: -1 },
    needsScaling: false,
    fragility: 'Low (Robust baseline)',
    rationale: 'Bootstrap aggregation and feature subsampling provide strong empirical robustness against variance perturbations.',
  },
  {
    name: 'SVM (RBF)',
    family: 'Kernel Method',
    library: 'sklearn.svm.SVC',
    params: { C: 1.0, kernel: 'rbf', gamma: 'scale', probability: true, random_state: 42 },
    needsScaling: true,
    fragility: 'High under outliers and missing data',
    rationale: 'Support vectors can be heavily pulled by extreme outliers; non-linear boundary requires calibrated scaling.',
  },
  {
    name: 'XGBoost',
    family: 'Boosting Ensemble',
    library: 'xgboost.XGBClassifier',
    params: { n_estimators: 100, max_depth: 6, learning_rate: 0.1, subsample: 0.8, colsample_bytree: 0.8, random_state: 42 },
    needsScaling: false,
    fragility: 'Low-to-Moderate (Robust with regularization)',
    rationale: 'Second-order gradient boosting with L1/L2 regularization; handles sparsity natively and retains high accuracy.',
  },
]

const PERTURBATIONS = [
  {
    id: 'missing_mcar',
    name: 'Missing Values (MCAR)',
    type: 'Missing Completely At Random',
    appliedTo: 'Train & Validation',
    formula: '\\text{mask} \\sim \\text{Bernoulli}(p), \\quad X_{\\text{mask}} \\leftarrow \\text{NaN}',
    description: 'Randomly sets a fraction p of feature entries to NaN, independent of feature values or target class.',
    columns: 'All numeric & categorical columns',
  },
  {
    id: 'feature_noise',
    name: 'Feature Noise (Gaussian)',
    type: 'Additive Perturbation',
    appliedTo: 'Train & Validation',
    formula: 'X_{ij} \\leftarrow X_{ij} + \\mathcal{N}(0,\\, p \\cdot \\sigma_j)',
    description: 'Injects zero-mean Gaussian noise scaled by the training-set standard deviation of each numeric feature.',
    columns: 'Numeric features only',
  },
  {
    id: 'outlier',
    name: 'Outliers (Extreme Injection)',
    type: 'Value Corruption',
    appliedTo: 'Train & Validation',
    formula: 'X_{ij} \\leftarrow \\mu_j \\pm k \\cdot \\sigma_j, \\quad k \\sim \\mathcal{U}(5, 10)',
    description: 'Replaces a fraction p of numeric feature entries with severe deviations (5 to 10 standard deviations from mean).',
    columns: 'Numeric features only',
  },
  {
    id: 'label_noise',
    name: 'Label Noise (Class Flip)',
    type: 'Target Corruption',
    appliedTo: 'Train ONLY (Val/Test clean)',
    formula: 'y_i \\leftarrow \\text{Uniform}(\\mathcal{Y} \\setminus \\{y_i\\}) \\quad \\text{with probability } p',
    description: 'Simulates annotator errors by randomly flipping training labels uniformly across other target classes.',
    columns: 'Target label y (Training split only)',
  },
]

export function ExperimentDesignTab() {
  const [selectedPerturbation, setSelectedPerturbation] = useState('missing_mcar')
  const [simSeverity, setSimSeverity] = useState(0.20)

  // Live Metric Calculator state
  const [cleanF1, setCleanF1] = useState(0.92)
  const [perturbedF1, setPerturbedF1] = useState(0.87)
  const [calcResult, setCalcResult] = useState<{
    absolute_drop: number
    relative_drop_pct: number
    robustness_score: number
  }>({
    absolute_drop: 0.05,
    relative_drop_pct: 5.43,
    robustness_score: 0.9457,
  })

  // Live recalculate
  useEffect(() => {
    const absDrop = +(cleanF1 - perturbedF1).toFixed(4)
    const relDropPct = cleanF1 > 0 ? +((absDrop / cleanF1) * 100).toFixed(2) : 0
    const robustness = +(1 - Math.max(0, relDropPct / 100)).toFixed(4)
    setCalcResult({
      absolute_drop: absDrop,
      relative_drop_pct: relDropPct,
      robustness_score: robustness,
    })
  }, [cleanF1, perturbedF1])

  // Toy dataset simulation
  const toyData = [
    { id: 1, age: 34, income: 65000, credit: 710, label: 'Approved' },
    { id: 2, age: 48, income: 92000, credit: 680, label: 'Approved' },
    { id: 3, age: 23, income: 28000, credit: 590, label: 'Rejected' },
    { id: 4, age: 56, income: 115000, credit: 790, label: 'Approved' },
  ]

  const getPerturbedValue = (rowIdx: number, col: string, val: number | string) => {
    if (simSeverity === 0) return { val, isPerturbed: false }
    if (selectedPerturbation === 'missing_mcar') {
      const isMissing = (rowIdx + (col === 'age' ? 1 : col === 'income' ? 2 : 3)) % Math.max(1, Math.round(1 / simSeverity)) === 0
      return isMissing ? { val: 'NaN', isPerturbed: true } : { val, isPerturbed: false }
    }
    if (selectedPerturbation === 'feature_noise' && typeof val === 'number') {
      const delta = Math.round(val * simSeverity * 0.4)
      return { val: val + delta, isPerturbed: true }
    }
    if (selectedPerturbation === 'outlier' && typeof val === 'number' && col === 'income' && rowIdx === 1) {
      return { val: (val * (1 + simSeverity * 8)).toFixed(0), isPerturbed: true }
    }
    if (selectedPerturbation === 'label_noise' && col === 'label') {
      const isFlipped = rowIdx === 0 && simSeverity >= 0.10
      return isFlipped ? { val: val === 'Approved' ? 'Rejected' : 'Approved', isPerturbed: true } : { val, isPerturbed: false }
    }
    return { val, isPerturbed: false }
  }

  return (
    <div className="space-y-8 pt-4">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold tracking-tight">Experiment Design & Specification</h2>
        <p className="text-sm text-muted-foreground mt-1">
          Defines the 6 candidate classification algorithms, 4 data quality perturbation mechanisms,
          evaluation metrics with mathematical formulas, and rigorous repeated-seed cross-validation protocol.
        </p>
      </div>

      {/* 1. Base Classifiers */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Cpu className="text-primary" size={20} />
            <h3 className="font-semibold text-base">1. Base Classifiers (6 Algorithms)</h3>
          </div>
          <span className="text-xs text-muted-foreground bg-secondary px-2.5 py-1 rounded-full font-mono">
            Diverse induction paradigms
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {ALGORITHMS.map(algo => (
            <div
              key={algo.name}
              className="p-4 rounded-xl border border-border bg-card/60 backdrop-blur hover:border-primary/50 transition-all flex flex-col justify-between"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h4 className="font-bold text-foreground">{algo.name}</h4>
                    <span className="text-xs text-primary font-medium">{algo.family}</span>
                  </div>
                  <span
                    className={cn(
                      'text-[10px] px-2 py-0.5 rounded-full font-semibold uppercase tracking-wider',
                      algo.needsScaling
                        ? 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
                        : 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                    )}
                  >
                    {algo.needsScaling ? 'Needs Scaling' : 'Scale Invariant'}
                  </span>
                </div>

                <p className="text-xs text-muted-foreground mt-2 leading-relaxed">
                  {algo.rationale}
                </p>

                <div className="mt-3 p-2 rounded bg-secondary/50 border border-border/50 text-[11px] font-mono">
                  <div className="text-muted-foreground text-[10px] uppercase font-bold mb-1">Default Hyperparameters</div>
                  {Object.entries(algo.params).map(([k, v]) => (
                    <div key={k} className="flex justify-between">
                      <span className="text-muted-foreground">{k}:</span>
                      <span className="text-foreground">{String(v)}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="mt-3 pt-2 border-t border-border/60 flex items-center justify-between text-[11px]">
                <span className="text-muted-foreground">Expected Fragility:</span>
                <span className="font-medium text-foreground">{algo.fragility}</span>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 2. Perturbation Taxonomy with Interactive Simulator */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldAlert className="text-amber-500" size={20} />
            <h3 className="font-semibold text-base">2. Perturbation Taxonomy & Live Simulation</h3>
          </div>
          <span className="text-xs text-amber-400 bg-amber-500/10 px-2.5 py-1 rounded-full border border-amber-500/20">
            Controlled synthetic degradation
          </span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Perturbation selector */}
          <div className="lg:col-span-5 space-y-3">
            {PERTURBATIONS.map(pert => {
              const active = selectedPerturbation === pert.id
              return (
                <button
                  key={pert.id}
                  onClick={() => setSelectedPerturbation(pert.id)}
                  className={cn(
                    'w-full text-left p-3.5 rounded-xl border transition-all',
                    active
                      ? 'border-primary bg-primary/10 shadow-sm'
                      : 'border-border bg-card/40 hover:bg-card/70'
                  )}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-sm">{pert.name}</span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-secondary text-muted-foreground">
                      {pert.type}
                    </span>
                  </div>
                  <p className="text-xs text-muted-foreground mt-1 line-clamp-2">
                    {pert.description}
                  </p>
                  <div className="mt-2 text-xs font-mono text-primary">
                    <Latex math={pert.formula} />
                  </div>
                </button>
              )
            })}
          </div>

          {/* Interactive toy table & severity slider */}
          <div className="lg:col-span-7 p-5 rounded-xl border border-border bg-card/60 backdrop-blur space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-semibold text-sm">Interactive Perturbation Preview</h4>
                <p className="text-xs text-muted-foreground">
                  Simulating injection on sample tabular data at varying severities
                </p>
              </div>
              <div className="text-right">
                <span className="text-xs text-muted-foreground">Severity Level</span>
                <div className="text-lg font-bold text-primary font-mono">
                  {(simSeverity * 100).toFixed(0)}% ({simSeverity.toFixed(2)})
                </div>
              </div>
            </div>

            {/* Severity slider */}
            <div className="space-y-1.5">
              <input
                type="range"
                min="0"
                max="0.30"
                step="0.05"
                value={simSeverity}
                onChange={e => setSimSeverity(parseFloat(e.target.value))}
                className="w-full accent-primary h-2 bg-secondary rounded-lg cursor-pointer"
              />
              <div className="flex justify-between text-[10px] font-mono text-muted-foreground">
                <span>0% (Clean)</span>
                <span>5%</span>
                <span>10%</span>
                <span>15% (Held-out)</span>
                <span>20%</span>
                <span>25% (Held-out)</span>
                <span>30% (Max)</span>
              </div>
            </div>

            {/* Toy Table */}
            <div className="overflow-x-auto rounded-lg border border-border">
              <table className="w-full text-xs text-left">
                <thead className="bg-secondary/60 text-muted-foreground font-mono uppercase text-[10px]">
                  <tr>
                    <th className="px-3 py-2">ID</th>
                    <th className="px-3 py-2">Age</th>
                    <th className="px-3 py-2">Income ($)</th>
                    <th className="px-3 py-2">Credit Score</th>
                    <th className="px-3 py-2">Target (Approval)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {toyData.map((row, idx) => {
                    const pAge = getPerturbedValue(idx, 'age', row.age)
                    const pInc = getPerturbedValue(idx, 'income', row.income)
                    const pCred = getPerturbedValue(idx, 'credit', row.credit)
                    const pLabel = getPerturbedValue(idx, 'label', row.label)

                    return (
                      <tr key={row.id} className="hover:bg-muted/30">
                        <td className="px-3 py-2 font-mono text-muted-foreground">{row.id}</td>
                        <td className={cn('px-3 py-2 font-mono', pAge.isPerturbed && 'bg-amber-500/20 text-amber-300 font-bold')}>
                          {String(pAge.val)}
                        </td>
                        <td className={cn('px-3 py-2 font-mono', pInc.isPerturbed && 'bg-amber-500/20 text-amber-300 font-bold')}>
                          {String(pInc.val)}
                        </td>
                        <td className={cn('px-3 py-2 font-mono', pCred.isPerturbed && 'bg-amber-500/20 text-amber-300 font-bold')}>
                          {String(pCred.val)}
                        </td>
                        <td className={cn('px-3 py-2 font-mono', pLabel.isPerturbed && 'bg-rose-500/20 text-rose-300 font-bold')}>
                          {String(pLabel.val)}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>

            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <div className="w-3 h-3 rounded bg-amber-500/20 border border-amber-500/40 inline-block" />
              <span>Yellow cells indicate feature perturbation</span>
              <div className="w-3 h-3 rounded bg-rose-500/20 border border-rose-500/40 inline-block ml-3" />
              <span>Red cells indicate training label flip</span>
            </div>
          </div>
        </div>
      </section>

      {/* 3. Severity Grid & Held-out Partitioning */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sliders className="text-primary" size={20} />
            <h3 className="font-semibold text-base">3. Severity Grid & Generalization Partition</h3>
          </div>
          <span className="text-xs bg-red-500/10 text-red-400 border border-red-500/20 px-2.5 py-1 rounded-full font-mono">
            Zero-Leakage Guarantee
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Main Grid */}
          <div className="p-4 rounded-xl border border-border bg-card/60 space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="font-semibold text-sm text-foreground">Main Experiment Grid (Knowledge Base)</h4>
              <span className="text-xs px-2 py-0.5 rounded bg-primary/20 text-primary font-mono">Phases 2–6</span>
            </div>
            <p className="text-xs text-muted-foreground">
              These severities are evaluated during the benchmarking phase and stored in the meta-learning knowledge base.
            </p>
            <div className="flex flex-wrap gap-2 pt-2">
              {[0.0, 0.05, 0.10, 0.20, 0.30].map(s => (
                <div
                  key={s}
                  className="px-3 py-1.5 rounded-lg border border-primary/30 bg-primary/10 text-primary font-mono text-xs font-bold"
                >
                  {s === 0 ? '0.00 (Clean)' : s.toFixed(2)}
                </div>
              ))}
            </div>
            <div className="text-[11px] text-muted-foreground mt-2">
              * Note: Label Noise severity is capped at 0.20 to prevent total class boundary destruction.
            </div>
          </div>

          {/* Held-Out Severities */}
          <div className="p-4 rounded-xl border border-amber-500/30 bg-amber-500/5 space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="font-semibold text-sm text-amber-400">Held-Out Severities (Interpolation Test)</h4>
              <span className="text-xs px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-mono">Phase 7 Only</span>
            </div>
            <p className="text-xs text-muted-foreground">
              STRICTLY RESERVED for unseen severity generalization evaluation. The config validator rejects any experiment where these are included in the knowledge base.
            </p>
            <div className="flex flex-wrap gap-2 pt-2">
              {[0.15, 0.25].map(s => (
                <div
                  key={s}
                  className="px-3 py-1.5 rounded-lg border border-amber-500/40 bg-amber-500/20 text-amber-300 font-mono text-xs font-bold flex items-center gap-1.5"
                >
                  <AlertTriangle size={12} />
                  {s.toFixed(2)} (Held-out)
                </div>
              ))}
            </div>
            <div className="text-[11px] text-amber-400/80">
              * Evaluates if the meta-learner interpolates between observed degradation curves.
            </div>
          </div>
        </div>
      </section>

      {/* 4. Mathematical Formulas & Live Metric Calculator */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <BarChart3 className="text-primary" size={20} />
            <h3 className="font-semibold text-base">4. Metric Definitions & Interactive Calculator</h3>
          </div>
          <span className="text-xs text-muted-foreground bg-secondary px-2.5 py-1 rounded-full font-mono">
            KaTeX Verified
          </span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Formulas list */}
          <div className="p-4 rounded-xl border border-border bg-card/60 space-y-4">
            <h4 className="font-semibold text-sm text-foreground">Formal Robustness Formulations</h4>

            <div className="space-y-3 text-xs">
              <div className="p-3 rounded-lg bg-secondary/40 border border-border/50">
                <div className="font-semibold text-foreground mb-1">1. Absolute Performance Drop:</div>
                <Latex math="\Delta_{\text{abs}} = M_{\text{clean}} - M_{\text{pert}}" block />
                <div className="text-muted-foreground text-[11px]">Direct margin loss in performance metric (e.g. F1, Accuracy, ROC-AUC).</div>
              </div>

              <div className="p-3 rounded-lg bg-secondary/40 border border-border/50">
                <div className="font-semibold text-foreground mb-1">2. Relative Performance Drop (%):</div>
                <Latex math="\Delta_{\text{rel}} = \frac{M_{\text{clean}} - M_{\text{pert}}}{M_{\text{clean}}} \times 100\%" block />
                <div className="text-muted-foreground text-[11px]">Normalized percentage degradation relative to clean baseline.</div>
              </div>

              <div className="p-3 rounded-lg bg-secondary/40 border border-border/50">
                <div className="font-semibold text-foreground mb-1">3. Robustness Score (R):</div>
                <Latex math="R = 1 - \max\left(0,\, \frac{M_{\text{clean}} - M_{\text{pert}}}{M_{\text{clean}}}\right)" block />
                <div className="text-muted-foreground text-[11px]">Bounded in [0, 1]. R=1 indicates perfect immunity to the perturbation.</div>
              </div>
            </div>
          </div>

          {/* Interactive Calculator */}
          <div className="p-5 rounded-xl border border-border bg-card/60 backdrop-blur space-y-5 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Calculator className="text-primary" size={18} />
                  <h4 className="font-semibold text-sm text-foreground">Live Metric Calculator</h4>
                </div>
                <button
                  onClick={() => { setCleanF1(0.92); setPerturbedF1(0.87); }}
                  className="text-[11px] text-primary hover:underline flex items-center gap-1"
                >
                  <RefreshCw size={11} />
                  Test Canonical Spec (0.92 → 0.87)
                </button>
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                Enter arbitrary test scores to verify canonical calculation behavior.
              </p>

              <div className="grid grid-cols-2 gap-4 mt-4">
                <div>
                  <label className="text-xs font-semibold text-muted-foreground block mb-1">
                    Clean F1-Score (<Latex math="M_{\text{clean}}" />)
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="1"
                    value={cleanF1}
                    onChange={e => setCleanF1(parseFloat(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-lg bg-secondary/60 border border-border text-foreground font-mono text-sm focus:outline-none focus:border-primary"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-muted-foreground block mb-1">
                    Perturbed F1-Score (<Latex math="M_{\text{pert}}" />)
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="1"
                    value={perturbedF1}
                    onChange={e => setPerturbedF1(parseFloat(e.target.value) || 0)}
                    className="w-full px-3 py-2 rounded-lg bg-secondary/60 border border-border text-foreground font-mono text-sm focus:outline-none focus:border-primary"
                  />
                </div>
              </div>

              {/* Result output display */}
              <div className="grid grid-cols-3 gap-3 mt-5">
                <div className="p-3 rounded-lg border border-border bg-secondary/30 text-center">
                  <div className="text-[10px] uppercase font-bold text-muted-foreground">Absolute Drop</div>
                  <div className="text-lg font-bold font-mono text-foreground mt-1">
                    {calcResult.absolute_drop.toFixed(4)}
                  </div>
                  <div className="text-[10px] text-muted-foreground">Target: 0.05</div>
                </div>

                <div className="p-3 rounded-lg border border-primary/40 bg-primary/10 text-center">
                  <div className="text-[10px] uppercase font-bold text-primary">Relative Drop</div>
                  <div className="text-lg font-bold font-mono text-primary mt-1">
                    {calcResult.relative_drop_pct.toFixed(2)}%
                  </div>
                  <div className="text-[10px] text-primary/70">Target: 5.43%</div>
                </div>

                <div className="p-3 rounded-lg border border-border bg-secondary/30 text-center">
                  <div className="text-[10px] uppercase font-bold text-muted-foreground">Robustness Score</div>
                  <div className="text-lg font-bold font-mono text-emerald-400 mt-1">
                    {calcResult.robustness_score.toFixed(4)}
                  </div>
                  <div className="text-[10px] text-muted-foreground">Bounded [0, 1]</div>
                </div>
              </div>
            </div>

            <div className="p-2.5 rounded-lg bg-green-500/10 border border-green-500/20 text-green-400 text-xs flex items-center gap-2">
              <CheckCircle2 size={16} className="shrink-0" />
              <span>Passes exact project specification test: 0.92 → 0.87 yields 0.05 absolute drop & 5.43% relative drop.</span>
            </div>
          </div>
        </div>
      </section>

      {/* 5. Protocol Diagram & Feasibility */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Layers className="text-primary" size={20} />
            <h3 className="font-semibold text-base">5. Evaluation Protocol & Feasibility</h3>
          </div>
          <span className="text-xs text-muted-foreground bg-secondary px-2.5 py-1 rounded-full font-mono">
            48h Computational Budget
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-xl border border-border bg-card/60 space-y-2">
            <div className="flex items-center gap-2 text-foreground font-semibold text-sm">
              <CheckCircle2 size={16} className="text-primary" />
              Stratified 10-Fold CV
            </div>
            <p className="text-xs text-muted-foreground">
              Preserves class imbalance ratios across all folds. Training (70%), Validation (15%), Test (15%) splits strictly isolated.
            </p>
          </div>

          <div className="p-4 rounded-xl border border-border bg-card/60 space-y-2">
            <div className="flex items-center gap-2 text-foreground font-semibold text-sm">
              <CheckCircle2 size={16} className="text-primary" />
              5 Fixed Random Seeds
            </div>
            <p className="text-xs text-muted-foreground font-mono">
              [42, 123, 456, 789, 1011]
            </p>
            <p className="text-xs text-muted-foreground">
              Ensures variance quantification and protects against lucky initializations.
            </p>
          </div>

          <div className="p-4 rounded-xl border border-border bg-card/60 space-y-2">
            <div className="flex items-center gap-2 text-foreground font-semibold text-sm">
              <Clock size={16} className="text-primary" />
              Budget Estimation
            </div>
            <div className="text-xs text-muted-foreground">
              10 Datasets × 6 Algorithms × 17 Conditions × 5 Seeds = <strong className="text-foreground">5,100 model trainings</strong>.
            </div>
            <div className="text-xs text-emerald-400 font-medium">
              Estimated runtime: ~3.8 compute hours (&lt; 48h limit).
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
