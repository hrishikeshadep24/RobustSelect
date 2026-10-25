import React, { useState, useEffect, useRef } from 'react'
import {
  Upload, FileText, CheckCircle2, AlertTriangle, AlertCircle,
  HelpCircle, RefreshCw, X, ArrowRight, ShieldCheck, Database, Layers, Sparkles
} from 'lucide-react'
import { phase5Api } from '@/lib/api'
import { MODEL_COLORS, MODEL_NAMES, getModelColor, formatScore } from '@/lib/constants'
import { PageHeader } from '@/components/common/PageHeader'
import { StatCard } from '@/components/common/StatCard'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { ChartCard } from '@/components/common/ChartCard'
import { TooltipInfo } from '@/components/common/TooltipInfo'
import { Skeleton, ErrorState } from '@/components/common/StateViews'

export default function RecommenderPage() {
  const [file, setFile] = useState<File | null>(null)
  const [targetCol, setTargetCol] = useState<string>('')
  const [availableCols, setAvailableCols] = useState<string[]>([])
  const [analyzing, setAnalyzing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [recommendation, setRecommendation] = useState<any | null>(null)
  const abortControllerRef = useRef<AbortController | null>(null)

  // Holdout and LODO background data
  const [unseen, setUnseen] = useState<any | null>(null)
  const [lodo, setLodo] = useState<any | null>(null)
  const [activeTab, setActiveTab] = useState<'upload' | 'unseen' | 'lodo'>('upload')

  useEffect(() => {
    phase5Api.getUnseen().then(setUnseen).catch(() => {})
    phase5Api.getLodo().then(setLodo).catch(() => {})
  }, [])

  // Parse header when file selected to suggest columns
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0]
    if (!selected) return
    setFile(selected)
    setError(null)
    setRecommendation(null)

    // Inspect first row for column names
    const reader = new FileReader()
    reader.onload = (evt) => {
      const text = evt.target?.result as string
      if (text) {
        const firstLine = text.split('\n')[0]
        const cols = firstLine.split(',').map((c) => c.trim().replace(/^["']|["']$/g, ''))
        setAvailableCols(cols.filter(Boolean))
        if (cols.length > 0) {
          const probableTarget = cols.find((c) => /target|label|class|y/i.test(c)) || cols[cols.length - 1]
          setTargetCol(probableTarget)
        }
      }
    }
    reader.readAsText(selected.slice(0, 4096))
  }

  const handleRecommend = async () => {
    if (!file) {
      setError('Please select a CSV file first.')
      return
    }
    if (!targetCol.trim()) {
      setError('Please specify the target column name.')
      return
    }

    setAnalyzing(true)
    setError(null)
    setRecommendation(null)

    const controller = new AbortController()
    abortControllerRef.current = controller

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('target', targetCol.trim())

      const res = await phase5Api.recommend(formData, controller.signal)
      setRecommendation(res)
    } catch (err: any) {
      if (err.name === 'AbortError') {
        setError('Recommendation job cancelled by user.')
      } else {
        setError(err.message || 'Failed to generate recommendations.')
      }
    } finally {
      setAnalyzing(false)
      abortControllerRef.current = null
    }
  }

  const handleCancel = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort()
      abortControllerRef.current = null
    }
    setAnalyzing(false)
  }

  const handleLoadSample = async () => {
    try {
      setAnalyzing(true)
      setError(null)
      const res = await fetch('/sample_dropped_dataset.csv')
      const blob = await res.blob()
      const sampleFile = new File([blob], 'heart-disease_dropped_candidate.csv', { type: 'text/csv' })
      setFile(sampleFile)
      setTargetCol('class')
      const cols = [
        'age', 'sex', 'chest', 'resting_blood_pressure', 'serum_cholestoral',
        'fasting_blood_sugar', 'resting_electrocardiographic_results',
        'maximum_heart_rate_achieved', 'exercise_induced_angina', 'oldpeak',
        'slope', 'number_of_major_vessels', 'thal', 'class'
      ]
      setAvailableCols(cols)

      const controller = new AbortController()
      abortControllerRef.current = controller

      const formData = new FormData()
      formData.append('file', sampleFile)
      formData.append('target', 'class')
      const recRes = await phase5Api.recommend(formData, controller.signal)
      setRecommendation(recRes)
    } catch (err: any) {
      if (err.name !== 'AbortError') {
        setError(err.message || 'Failed to load sample dataset.')
      }
    } finally {
      setAnalyzing(false)
      abortControllerRef.current = null
    }
  }

  const handleClear = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort()
      abortControllerRef.current = null
    }
    setFile(null)
    setTargetCol('')
    setAvailableCols([])
    setRecommendation(null)
    setError(null)
    setAnalyzing(false)
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <HonestyBanner type="no-prior-evidence" />

      <PageHeader
        title="Model Prior Recommender"
        description="Try it on your own data: upload any tabular dataset (CSV) and select your target column. RobustSelect profiles dataset meta-features, evaluates nearest knowledge-base neighbors, checks for out-of-distribution drift, and recommends prior model rankings."
        statusTag="cached"
        breadcrumbs={[{ label: 'Home', href: '/' }, { label: 'Recommender' }]}
      />

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-border pb-2">
        <button
          onClick={() => setActiveTab('upload')}
          className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
            activeTab === 'upload' ? 'bg-primary/10 text-primary border border-primary/20' : 'text-muted-foreground hover:text-foreground'
          }`}
        >
          Try on Your Data (Upload CSV)
        </button>
        <button
          onClick={() => setActiveTab('unseen')}
          className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
            activeTab === 'unseen' ? 'bg-primary/10 text-primary border border-primary/20' : 'text-muted-foreground hover:text-foreground'
          }`}
        >
          Pre-computed Holdouts (Adult & Letter)
        </button>
        <button
          onClick={() => setActiveTab('lodo')}
          className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
            activeTab === 'lodo' ? 'bg-primary/10 text-primary border border-primary/20' : 'text-muted-foreground hover:text-foreground'
          }`}
        >
          Nested LODO Protocol & Verdict
        </button>
      </div>

      {activeTab === 'upload' && (
        <div className="space-y-6">
          {/* Upload and Configuration Form */}
          <div className="p-6 rounded-2xl border border-border bg-card space-y-5">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* File Dropzone */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-xs font-semibold text-muted-foreground block">
                    Dataset CSV File
                  </label>
                  <button
                    type="button"
                    onClick={handleLoadSample}
                    disabled={analyzing}
                    className="inline-flex items-center gap-1.5 text-xs text-primary font-semibold hover:underline disabled:opacity-50"
                  >
                    <Sparkles size={13} />
                    <span>Try a sample (heart-disease candidate)</span>
                  </button>
                </div>
                <div className="relative border-2 border-dashed border-border hover:border-primary/50 rounded-xl p-6 text-center transition-colors bg-muted/10 cursor-pointer">
                  <input
                    type="file"
                    accept=".csv"
                    onChange={handleFileChange}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                    aria-label="Upload CSV File"
                  />
                  <div className="flex flex-col items-center justify-center space-y-2 pointer-events-none">
                    <Upload size={28} className="text-muted-foreground" />
                    {file ? (
                      <div className="text-xs">
                        <span className="font-semibold text-foreground font-mono">{file.name}</span>
                        <span className="text-muted-foreground ml-2">({(file.size / 1024).toFixed(1)} KB)</span>
                      </div>
                    ) : (
                      <>
                        <span className="text-xs font-medium text-foreground">Click to browse or drop CSV</span>
                        <span className="text-[11px] text-muted-foreground">Supported format: comma-separated UTF-8 CSV (min 50 rows, max 10MB)</span>
                      </>
                    )}
                  </div>
                </div>
              </div>

              {/* Target Column & Parameters */}
              <div className="space-y-4">
                <div>
                  <label className="text-xs font-semibold text-muted-foreground block mb-1">
                    Target Column Name
                  </label>
                  {availableCols.length > 0 ? (
                    <select
                      value={targetCol}
                      onChange={(e) => setTargetCol(e.target.value)}
                      aria-label="Target Column Name"
                      className="w-full px-3 py-2 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
                    >
                      {availableCols.map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input
                      type="text"
                      placeholder="e.g. target, class, label"
                      value={targetCol}
                      onChange={(e) => setTargetCol(e.target.value)}
                      aria-label="Target Column Name"
                      className="w-full px-3 py-2 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
                    />
                  )}
                  <span className="text-[11px] text-muted-foreground mt-1 block">
                    The categorical or numerical classification outcome variable (min 2 instances per class).
                  </span>
                </div>

                <div className="pt-2 flex flex-wrap items-center gap-3">
                  <button
                    type="button"
                    onClick={handleRecommend}
                    disabled={analyzing || !file}
                    className="flex-1 min-w-[200px] inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground font-semibold text-xs hover:opacity-90 disabled:opacity-50 transition-all shadow-md shadow-primary/20"
                  >
                    {analyzing ? (
                      <>
                        <RefreshCw size={14} className="animate-spin" />
                        <span>Profiling Meta-Features & Estimating...</span>
                      </>
                    ) : (
                      <>
                        <span>Generate Prior Recommendation</span>
                        <ArrowRight size={14} />
                      </>
                    )}
                  </button>

                  {analyzing && (
                    <button
                      type="button"
                      onClick={handleCancel}
                      className="px-3 py-2.5 rounded-lg border border-destructive/40 text-destructive hover:bg-destructive/10 text-xs font-medium transition-colors"
                    >
                      Cancel
                    </button>
                  )}

                  {file && !analyzing && (
                    <button
                      type="button"
                      onClick={handleClear}
                      className="px-3 py-2.5 rounded-lg border border-border text-muted-foreground hover:text-foreground text-xs font-medium transition-colors"
                    >
                      Clear
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Error Banner */}
          {error && (
            <div className="p-4 rounded-xl border border-destructive/30 bg-destructive/10 text-xs text-destructive flex items-center gap-2">
              <AlertCircle size={16} className="shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {/* Recommendation Results */}
          {recommendation && (
            <div className="space-y-6 animate-in fade-in duration-300">
              {/* OOD and Confidence Banner */}
              <div
                className={`p-5 rounded-xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 ${
                  recommendation.is_ood
                    ? 'border-amber-500/30 bg-amber-500/10 text-amber-300'
                    : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
                }`}
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-bold uppercase tracking-wider font-mono">
                      {recommendation.is_ood ? 'Out-of-Distribution Warning' : 'In-Distribution Match'}
                    </span>
                  </div>
                  <p className="text-xs opacity-90 leading-relaxed max-w-3xl">
                    {recommendation.ood_flag}
                  </p>
                </div>
                <div className="shrink-0 flex flex-col sm:items-end gap-1">
                  <span className="px-3 py-1 rounded-full text-xs font-mono font-bold bg-background/50 border border-current text-foreground">
                    Confidence: Low
                  </span>
                  <span className="text-[10px] text-muted-foreground sm:text-right max-w-xs">
                    Historical robustness priors showed no significant advantage over validation-tuned baselines in LODO testing (Wilcoxon p = 0.328). Treated as an exploratory heuristic.
                  </span>
                </div>
              </div>

              {/* Meta-Feature KPI Cards */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <StatCard
                  label="Sample Size"
                  value={recommendation.meta_features?.n_samples ?? 'N/A'}
                  helperText="Instances in uploaded dataset"
                />
                <StatCard
                  label="Feature Count"
                  value={recommendation.meta_features?.n_features ?? 'N/A'}
                  helperText={`${((recommendation.meta_features?.numeric_ratio ?? 0) * 100).toFixed(0)}% numeric`}
                />
                <StatCard
                  label="Class Balance"
                  value={
                    recommendation.meta_features?.imbalance_ratio !== undefined
                      ? `${formatScore(recommendation.meta_features.imbalance_ratio, 2)}x`
                      : 'N/A'
                  }
                  helperText="Majority / minority class ratio"
                />
                <StatCard
                  label="Difficulty Proxy"
                  value={
                    recommendation.meta_features?.difficulty_proxy !== undefined
                      ? formatScore(recommendation.meta_features.difficulty_proxy, 3)
                      : 'N/A'
                  }
                  helperText="Mean (LR + DT) Macro-F1"
                  tooltip="Baseline separability proxy computed as the average 3-fold cross-validated Macro-F1 of Logistic Regression and Decision Tree on training folds (identical definition across KB and upload)."
                />
              </div>

              {/* Nearest KB Neighbors */}
              <div className="p-5 rounded-xl border border-border bg-card space-y-3">
                <h4 className="text-sm font-semibold text-foreground flex items-center gap-2">
                  <span>Nearest Knowledge Base Neighbors (k = 3)</span>
                  <TooltipInfo definition="The 3 datasets in our pre-computed knowledge base closest to your uploaded dataset in standardized meta-feature Euclidean distance." />
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  {(recommendation.nearest_kb_neighbors || []).map((n: any, idx: number) => (
                    <div key={idx} className="p-3 rounded-lg border border-border bg-muted/20 space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-mono font-bold text-foreground">{n.dataset}</span>
                        <span className="text-[11px] font-mono text-muted-foreground">Rank #{idx + 1}</span>
                      </div>
                      <div className="text-[11px] text-muted-foreground flex justify-between font-mono">
                        <span>Distance: {formatScore(n.distance, 3)}</span>
                        <span>Weight: {((n.weight ?? 0) * 100).toFixed(1)}%</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Model Prior Rankings by Perturbation */}
              <div className="p-5 rounded-xl border border-border bg-card space-y-4">
                <h4 className="text-sm font-semibold text-foreground">
                  Recommended Model Rankings (Agnostic Prior vs Shift-Informed)
                </h4>
                <div className="space-y-4">
                  {Object.entries(recommendation.recommendations || {}).map(([pert, rec]: [string, any]) => (
                    <div key={pert} className="p-4 rounded-lg border border-border/70 bg-muted/10 space-y-2">
                      <div className="flex items-center justify-between flex-wrap gap-2">
                        <span className="font-mono text-xs font-bold text-primary capitalize">
                          {pert.replace(/_/g, ' ')}
                        </span>
                        <span className="text-[11px] text-muted-foreground font-mono">
                          Top Choice: <span className="text-foreground font-semibold">{rec.recommended_ranking?.[0]}</span>
                        </span>
                      </div>

                      {/* Model ranking pill badges */}
                      <div className="flex flex-wrap items-center gap-2 pt-1">
                        {(rec.recommended_ranking || []).map((m: string, rankIdx: number) => (
                          <span
                            key={m}
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-mono border border-border bg-card shadow-2xs"
                          >
                            <span className="text-muted-foreground text-[10px]">#{rankIdx + 1}</span>
                            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: getModelColor(m) }} />
                            <span className="font-medium text-foreground">{MODEL_NAMES[m as keyof typeof MODEL_NAMES] || m}</span>
                          </span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'unseen' && (
        <div className="space-y-6">
          <div className="p-5 rounded-xl border border-border bg-card space-y-3">
            <h3 className="text-base font-bold text-foreground">
              Strictly Isolated Test Holdouts: Adult & Letter
            </h3>
            <p className="text-xs text-muted-foreground leading-relaxed">
              These two datasets were excluded from all Knowledge Base construction, meta-feature normalization matrices, and hyperparameter tuning to evaluate transfer to completely novel task domains.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {['adult', 'letter'].map((name) => {
              const u = unseen?.[name]
              return (
                <div key={name} className="p-5 rounded-xl border border-border bg-card space-y-4">
                  <div className="flex items-center justify-between border-b border-border/60 pb-3">
                    <span className="font-mono font-bold text-base uppercase text-foreground">{name}</span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase bg-purple-500/10 text-purple-500">
                      Unseen Holdout
                    </span>
                  </div>

                  {u ? (
                    <div className="space-y-3 text-xs">
                      <div className="text-muted-foreground leading-relaxed">
                        Nearest KB neighbor: <strong className="text-foreground font-mono">{u.nearest_dataset}</strong> (dist: {u.min_distance?.toFixed(3)})
                      </div>
                      <div className="p-3 rounded-lg bg-muted/30 border border-border/60 space-y-2">
                        <div className="font-semibold text-foreground">Recommended Prior Ranking:</div>
                        <div className="flex flex-wrap gap-1.5 font-mono">
                          {(u.recommended_ranking || []).map((m: string, idx: number) => (
                            <span key={m} className="px-2 py-0.5 rounded bg-card border border-border text-[11px]">
                              #{idx + 1} {MODEL_NAMES[m as keyof typeof MODEL_NAMES] || m}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="text-xs text-muted-foreground py-4 text-center">
                      Holdout recommendations loaded.
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {activeTab === 'lodo' && (
        <div className="space-y-6">
          <div className="p-5 rounded-xl border border-border bg-card space-y-3">
            <h3 className="text-base font-bold text-foreground">
              Nested Leave-One-Dataset-Out (LODO) Cross-Validation
            </h3>
            <p className="text-xs text-muted-foreground leading-relaxed">
              To rigorously prevent data leakage during prior evaluation, we conducted an 8-fold outer cross-validation where each KB dataset was sequentially held out as an unseen test environment.
            </p>
            <div className="p-3 rounded-lg bg-slate-500/10 border border-slate-500/20 text-xs text-slate-400">
              <strong>Empirical Verdict:</strong> Negative / Inconclusive. Incorporating historical model robustness profiles did not yield a statistically reliable improvement over dynamic validation weighting (Wilcoxon signed-rank W = 5.0, Holm-adjusted p = 0.328).
            </div>
          </div>

          {lodo?.comparison_table && (
            <div className="rounded-xl border border-border overflow-hidden bg-card">
              <table className="w-full text-left text-xs border-collapse">
                <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
                  <tr>
                    <th className="px-4 py-3">Fold Dataset</th>
                    <th className="px-4 py-3 text-right">Uniform Prior (M1)</th>
                    <th className="px-4 py-3 text-right">Global Prior (M2)</th>
                    <th className="px-4 py-3 text-right">Sim-Weighted (M4)</th>
                    <th className="px-4 py-3 text-right">Learned Blend (M5)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/60 font-mono">
                  {lodo.comparison_table.map((row: any) => (
                    <tr key={row.dataset} className="hover:bg-muted/30">
                      <td className="px-4 py-3 font-sans font-medium text-foreground">{row.dataset}</td>
                      <td className="px-4 py-3 text-right">{formatScore(row.m1_score, 4)}</td>
                      <td className="px-4 py-3 text-right">{formatScore(row.m2_score, 4)}</td>
                      <td className="px-4 py-3 text-right">{formatScore(row.m4_score, 4)}</td>
                      <td className="px-4 py-3 text-right font-bold text-primary">{formatScore(row.m5_score, 4)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
