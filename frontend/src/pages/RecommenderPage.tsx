import React, { useState, useEffect } from 'react'
import {
  Upload, FileText, CheckCircle2, AlertTriangle, AlertCircle,
  HelpCircle, RefreshCw, X, ArrowRight, ShieldCheck, Database, Layers
} from 'lucide-react'
import { phase5Api, phase6Api } from '@/lib/api'
import { MODEL_COLORS, getModelColor, formatScore } from '@/lib/constants'
import { PageHeader } from '@/components/common/PageHeader'
import { StatCard } from '@/components/common/StatCard'
import { EvidenceBadge } from '@/components/common/EvidenceBadge'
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
          // Default to last column or target-like name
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

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('target', targetCol.trim())

      const res = await phase5Api.recommend(formData)
      setRecommendation(res)
    } catch (err: any) {
      setError(err.message || 'Failed to generate recommendations.')
    } finally {
      setAnalyzing(false)
    }
  }

  const handleClear = () => {
    setFile(null)
    setTargetCol('')
    setAvailableCols([])
    setRecommendation(null)
    setError(null)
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
                <label className="text-xs font-semibold text-muted-foreground block mb-2">
                  Dataset CSV File
                </label>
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
                        <span className="text-[11px] text-muted-foreground">Supported format: comma-separated UTF-8 CSV</span>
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
                      className="w-full px-3 py-2 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
                    />
                  )}
                  <span className="text-[11px] text-muted-foreground mt-1 block">
                    The categorical or numerical classification outcome variable.
                  </span>
                </div>

                <div className="pt-2 flex items-center gap-3">
                  <button
                    type="button"
                    onClick={handleRecommend}
                    disabled={analyzing || !file}
                    className="flex-1 inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground font-semibold text-xs hover:opacity-90 disabled:opacity-50 transition-all shadow-md shadow-primary/20"
                  >
                    {analyzing ? (
                      <>
                        <RefreshCw size={14} className="animate-spin" />
                        <span>Extracting Meta-Features & Recommending...</span>
                      </>
                    ) : (
                      <>
                        <span>Generate Prior Recommendation</span>
                        <ArrowRight size={14} />
                      </>
                    )}
                  </button>

                  {file && (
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
                    <EvidenceBadge level="Weak" />
                  </div>
                  <p className="text-xs opacity-90 leading-relaxed max-w-3xl">
                    {recommendation.ood_flag}
                  </p>
                </div>
                <div className="shrink-0">
                  <span className="px-3 py-1 rounded-full text-xs font-mono font-bold bg-background/50 border border-current text-foreground">
                    Confidence: Low
                  </span>
                </div>
              </div>

              {/* Meta-Feature KPI Cards */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <StatCard
                  label="Sample Size"
                  value={recommendation.meta_features?.n_samples ?? '—'}
                  helperText="Instances in uploaded dataset"
                />
                <StatCard
                  label="Feature Count"
                  value={recommendation.meta_features?.n_features ?? '—'}
                  helperText={`${((recommendation.meta_features?.numeric_ratio ?? 0) * 100).toFixed(0)}% numeric`}
                />
                <StatCard
                  label="Class Balance"
                  value={
                    recommendation.meta_features?.imbalance_ratio !== undefined
                      ? `${recommendation.meta_features.imbalance_ratio.toFixed(2)}x`
                      : '—'
                  }
                  helperText="Majority / minority class ratio"
                />
                <StatCard
                  label="Difficulty Proxy"
                  value={
                    recommendation.meta_features?.difficulty_proxy !== undefined
                      ? recommendation.meta_features.difficulty_proxy.toFixed(3)
                      : '—'
                  }
                  helperText="1-NN error rate proxy"
                  tooltip="Computed from 1-nearest neighbor error rate on normalized numerical features"
                />
              </div>

              {/* Nearest KB Neighbors */}
              <div className="p-5 rounded-xl border border-border bg-card space-y-3">
                <h4 className="text-sm font-semibold text-foreground flex items-center gap-2">
                  <span>Nearest Knowledge Base Neighbors (k = 3)</span>
                  <TooltipInfo definition="The 3 datasets in our pre-computed knowledge base closest to your uploaded dataset in normalized meta-feature Euclidean distance." />
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  {(recommendation.nearest_kb_neighbors || []).map((n: any, idx: number) => (
                    <div key={idx} className="p-3 rounded-lg border border-border bg-muted/20 space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-mono font-bold text-foreground">{n.dataset}</span>
                        <span className="text-[11px] font-mono text-muted-foreground">Rank #{idx + 1}</span>
                      </div>
                      <div className="text-[11px] text-muted-foreground flex justify-between font-mono">
                        <span>Distance: {n.distance?.toFixed(3)}</span>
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
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-mono border"
                            style={{
                              backgroundColor: `${getModelColor(m)}15`,
                              borderColor: `${getModelColor(m)}40`,
                              color: getModelColor(m),
                            }}
                          >
                            <span className="font-bold">#{rankIdx + 1}</span>
                            <span>{m}</span>
                          </span>
                        ))}
                      </div>

                      <div className="text-[11px] text-muted-foreground pt-1 italic">
                        {rec.confidence_reason}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tab: Pre-computed Holdouts */}
      {activeTab === 'unseen' && (
        <div className="space-y-4">
          <div className="p-4 rounded-xl border border-border bg-card/60">
            <h4 className="text-sm font-semibold text-foreground mb-1">
              Pre-computed Holdout Datasets: Adult & Letter
            </h4>
            <p className="text-xs text-muted-foreground leading-relaxed">
              These held-out datasets were kept separate from knowledge base construction during Phase 1-4. Their meta-features were extracted and queried against the knowledge base under strict frozen conditions.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {['adult', 'letter'].map((dsName) => {
              const info = unseen?.[dsName]
              if (!info) {
                return (
                  <div key={dsName} className="p-5 rounded-xl border border-border bg-card">
                    <span className="font-mono text-xs text-muted-foreground">{dsName} data unavailable</span>
                  </div>
                )
              }
              return (
                <div key={dsName} className="p-5 rounded-xl border border-border bg-card space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-bold font-mono text-foreground capitalize">{dsName}</span>
                    <span className="text-xs font-mono px-2 py-0.5 rounded bg-muted text-muted-foreground border border-border">
                      {info.ood_flag?.includes('OUT-OF-DISTRIBUTION') ? 'OOD' : 'In-Dist'}
                    </span>
                  </div>
                  <div className="text-xs text-muted-foreground space-y-1">
                    <div>Nearest Neighbors: {info.nearest_kb_neighbors?.map((n: any) => n.dataset).join(', ')}</div>
                    <div>Confidence: <span className="font-semibold text-foreground">{info.confidence_label || 'Low'}</span></div>
                  </div>
                  <div className="border-t border-border/50 pt-2 text-[11px] text-muted-foreground font-mono">
                    Global Top Pick: {info.global_top_model || 'Random Forest'}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Tab: Nested LODO Protocol */}
      {activeTab === 'lodo' && (
        <div className="space-y-4">
          <div className="p-5 rounded-xl border border-border bg-card space-y-3">
            <h4 className="text-sm font-semibold text-foreground">
              Nested Leave-One-Dataset-Out (LODO) Protocol Results
            </h4>
            <p className="text-xs text-muted-foreground leading-relaxed">
              To test whether similarity-weighted priors outperform a simple global average prior without look-ahead contamination, we executed a Nested LODO evaluation where each dataset was sequentially held out, and internal λ hyperparameter selection was performed strictly inside outer folds.
            </p>
            <div className="p-3 rounded-lg border border-border bg-muted/20 font-mono text-xs text-muted-foreground space-y-1">
              <div>• Mean Global Prior Macro-F1: 0.8117</div>
              <div>• Mean Similarity-Weighted Macro-F1: 0.8086</div>
              <div>• Wilcoxon Signed-Rank Test: W = 5.0, p = 0.328 (No statistically significant improvement)</div>
              <div>• Pre-registered Decision: Retain λ = 1.0 (Global Prior default)</div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
