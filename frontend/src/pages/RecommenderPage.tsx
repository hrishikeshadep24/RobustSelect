import React, { useState, useEffect, useRef } from 'react'
import {
  Upload, FileText, CheckCircle2, AlertTriangle, AlertCircle,
  HelpCircle, RefreshCw, X, ArrowRight, ShieldCheck, Database, Layers, Sparkles, Plus, ExternalLink
} from 'lucide-react'
import { phase5Api, userDatasetsApi } from '@/lib/api'
import { useAppStore } from '@/store'
import { MODEL_COLORS, MODEL_NAMES, getModelColor, formatScore } from '@/lib/constants'
import { PageHeader } from '@/components/common/PageHeader'
import { StatCard } from '@/components/common/StatCard'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { ChartCard } from '@/components/common/ChartCard'
import { TooltipInfo } from '@/components/common/TooltipInfo'
import { Skeleton, ErrorState } from '@/components/common/StateViews'

export default function RecommenderPage() {
  const { userDatasets, addUserDataset } = useAppStore()
  const [file, setFile] = useState<File | null>(null)
  const [targetCol, setTargetCol] = useState<string>('')
  const [availableCols, setAvailableCols] = useState<string[]>([])
  const [inspecting, setInspecting] = useState(false)
  const [inspection, setInspection] = useState<any | null>(null)
  const [binNumeric, setBinNumeric] = useState(false)
  const [nBins, setNBins] = useState(3)
  const [analyzing, setAnalyzing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [recommendation, setRecommendation] = useState<any | null>(null)
  const [savedDatasetId, setSavedDatasetId] = useState<string | null>(null)
  const [showWhatIfModal, setShowWhatIfModal] = useState(false)
  const [whatIfResult, setWhatIfResult] = useState<any | null>(null)
  const [whatIfLoading, setWhatIfLoading] = useState(false)
  const abortControllerRef = useRef<AbortController | null>(null)

  // Holdout and LODO background data
  const [unseen, setUnseen] = useState<any | null>(null)
  const [lodo, setLodo] = useState<any | null>(null)
  const [activeTab, setActiveTab] = useState<'upload' | 'unseen' | 'lodo'>('upload')

  useEffect(() => {
    phase5Api.getUnseen().then(setUnseen).catch(() => {})
    phase5Api.getLodo().then(setLodo).catch(() => {})
  }, [])

  // Smart inspection when file selected
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0]
    if (!selected) return
    setFile(selected)
    setError(null)
    setRecommendation(null)
    setSavedDatasetId(null)
    setWhatIfResult(null)
    setInspection(null)

    setInspecting(true)
    userDatasetsApi.inspect(selected)
      .then((res: any) => {
        setInspection(res)
        const cols = (res.columns_info || []).map((c: any) => c.name)
        setAvailableCols(cols)
        if (res.best_target) {
          setTargetCol(res.best_target)
        } else if (res.candidate_targets?.length > 0) {
          setTargetCol(res.candidate_targets[0].column)
        } else if (cols.length > 0) {
          setTargetCol(cols[0])
        }
      })
      .catch((err: any) => {
        setError(err.message || 'Failed to inspect CSV file.')
      })
      .finally(() => setInspecting(false))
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
    setSavedDatasetId(null)
    setWhatIfResult(null)

    const controller = new AbortController()
    abortControllerRef.current = controller

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('target', targetCol.trim())
      formData.append('bin_numeric', binNumeric ? 'true' : 'false')
      formData.append('n_bins', nBins.toString())

      const res = await userDatasetsApi.upload(formData, controller.signal)
      addUserDataset(res)
      setSavedDatasetId(res.id)
      setRecommendation(res.recommendation || res)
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

  const handleRunWhatIf = async () => {
    if (!savedDatasetId) return
    setWhatIfLoading(true)
    try {
      const res = await userDatasetsApi.whatIf(savedDatasetId)
      setWhatIfResult(res)
    } catch (err: any) {
      setError(err.message || 'Failed to compute what-if simulation.')
    } finally {
      setWhatIfLoading(false)
      setShowWhatIfModal(false)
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
      const recRes = await userDatasetsApi.upload(formData, controller.signal)
      addUserDataset(recRes)
      setSavedDatasetId(recRes.id)
      setRecommendation(recRes.recommendation || recRes)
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
    setInspection(null)
    setRecommendation(null)
    setSavedDatasetId(null)
    setWhatIfResult(null)
    setError(null)
    setAnalyzing(false)
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <HonestyBanner type="no-prior-evidence" />

      <PageHeader
        title="Model Prior Recommender"
        description="Try it on your own data: upload any tabular dataset (CSV, up to 50MB) and select your target column. RobustSelect profiles dataset meta-features, evaluates nearest knowledge-base neighbors, checks for out-of-distribution drift, and recommends prior model rankings in an isolated session workspace."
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
                    Dataset CSV File (Max 50MB)
                  </label>
                  <button
                    type="button"
                    onClick={handleLoadSample}
                    disabled={analyzing}
                    className="inline-flex items-center gap-1.5 text-xs text-primary font-semibold hover:underline disabled:opacity-50"
                  >
                    <Sparkles size={13} />
                    <span>Try sample (heart-disease)</span>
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
                        <span className="text-muted-foreground ml-2">({(file.size / (1024 * 1024)).toFixed(2)} MB)</span>
                        {inspecting && (
                          <div className="text-[11px] text-primary mt-1 flex items-center justify-center gap-1.5">
                            <RefreshCw size={12} className="animate-spin" />
                            <span>Detecting encoding, delimiters, and target candidates...</span>
                          </div>
                        )}
                      </div>
                    ) : (
                      <>
                        <span className="text-xs font-medium text-foreground">Click to browse or drop CSV</span>
                        <span className="text-[11px] text-muted-foreground">Supported format: CSV (comma, semicolon, tab; UTF-8, Latin-1; up to 50MB)</span>
                      </>
                    )}
                  </div>
                </div>
              </div>

              {/* Target Column & Parameters */}
              <div className="space-y-4">
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <label className="text-xs font-semibold text-muted-foreground block">
                      Target Column Name
                    </label>
                    {inspection?.candidate_targets?.length > 0 ? (
                      <span className="text-[11px] text-emerald-400 font-mono">
                        {inspection.candidate_targets.length} valid target candidates
                      </span>
                    ) : inspection ? (
                      <span className="text-[11px] text-amber-400 font-medium">
                        No valid classification target · {inspection.binning_candidates?.length > 0 ? `Suggested to bin: ${inspection.binning_candidates.slice(0, 3).map((c: any) => c.column).join(', ')}` : 'Consider providing a discrete target column'}
                      </span>
                    ) : null}
                  </div>

                  {inspection?.columns_info ? (
                    <select
                      value={targetCol}
                      onChange={(e) => setTargetCol(e.target.value)}
                      aria-label="Target Column Name"
                      className="w-full px-3 py-2 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
                    >
                      {inspection.columns_info.map((c: any) => (
                        <option
                          key={c.name}
                          value={c.name}
                          disabled={c.looks_like_id && !binNumeric}
                        >
                          {c.name} {c.looks_like_id ? '(looks like an ID)' : c.is_candidate_target ? `(${c.n_unique} classes)` : ''}
                        </option>
                      ))}
                    </select>
                  ) : availableCols.length > 0 ? (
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
                    Classification target variable with 2 to min(50, n/5) distinct classes and &ge;2 rows per class.
                  </span>
                </div>

                {/* Optional: Bin numeric target toggle */}
                <div className="pt-1 space-y-2">
                  <div className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      id="bin-numeric-checkbox"
                      checked={binNumeric}
                      onChange={(e) => setBinNumeric(e.target.checked)}
                      className="rounded border-border text-primary focus:ring-primary cursor-pointer"
                    />
                    <label htmlFor="bin-numeric-checkbox" className="text-xs text-foreground font-medium cursor-pointer">
                      Bin a numeric target into classes (2–5 quantile bins)
                    </label>
                  </div>

                  {binNumeric && (
                    <div className="p-3 rounded-xl border border-amber-500/30 bg-amber-500/10 space-y-2 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-amber-300">Quantile Bin Count:</span>
                        <div className="flex items-center gap-1.5">
                          {[2, 3, 4, 5].map((b) => (
                            <button
                              key={b}
                              type="button"
                              onClick={() => setNBins(b)}
                              className={`px-2.5 py-0.5 rounded text-[11px] font-mono font-bold transition-colors ${
                                nBins === b
                                  ? 'bg-primary text-primary-foreground'
                                  : 'bg-muted/80 text-foreground hover:bg-muted'
                              }`}
                            >
                              {b} bins
                            </button>
                          ))}
                        </div>
                      </div>
                      <div className="text-[11px] text-amber-200/90 font-medium">
                        converted to classes; not a native classification target
                      </div>
                    </div>
                  )}
                </div>

                <div className="pt-2 flex flex-wrap items-center gap-3">
                  <button
                    type="button"
                    onClick={handleRecommend}
                    disabled={analyzing || !file || inspecting}
                    className="flex-1 min-w-[200px] inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground font-semibold text-xs hover:opacity-90 disabled:opacity-50 transition-all shadow-md shadow-primary/20"
                  >
                    {analyzing ? (
                      <>
                        <RefreshCw size={14} className="animate-spin" />
                        <span>Profiling Meta-Features & Saving to Workspace...</span>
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

            {/* Data Quality Preview */}
            {inspection && (
              <div className="mt-4 pt-4 border-t border-border/60 space-y-3">
                <div className="flex items-center justify-between text-xs font-semibold text-foreground">
                  <span>Data Quality Preview</span>
                  <span className="text-[11px] font-mono text-muted-foreground">
                    Format: {inspection.delimiter === '\t' ? 'Tab' : inspection.delimiter === ';' ? 'Semicolon' : 'Comma'} • Encoding: {inspection.encoding?.toUpperCase()}
                  </span>
                </div>

                {inspection.sampling_notice && (
                  <div className="p-2.5 rounded-lg bg-blue-500/10 border border-blue-500/20 text-[11px] text-blue-300">
                    {inspection.sampling_notice}
                  </div>
                )}

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px] font-mono">
                  <div className="p-2.5 rounded-lg bg-muted/20 border border-border">
                    <span className="text-muted-foreground block text-[10px]">Row × Col Counts</span>
                    <span className="font-semibold text-foreground">{inspection.n_rows?.toLocaleString()} × {inspection.quality_preview?.n_cols}</span>
                  </div>
                  <div className="p-2.5 rounded-lg bg-muted/20 border border-border">
                    <span className="text-muted-foreground block text-[10px]">Overall Missing %</span>
                    <span className="font-semibold text-foreground">{((inspection.quality_preview?.overall_missing_pct ?? 0) * 100).toFixed(1)}%</span>
                  </div>
                  <div className="p-2.5 rounded-lg bg-muted/20 border border-border">
                    <span className="text-muted-foreground block text-[10px]">Numeric vs Categorical</span>
                    <span className="font-semibold text-foreground">{inspection.quality_preview?.numeric_count} num / {inspection.quality_preview?.categorical_count} cat</span>
                  </div>
                  <div className="p-2.5 rounded-lg bg-muted/20 border border-border">
                    <span className="text-muted-foreground block text-[10px]">Eligible Target Candidates</span>
                    <span className="font-semibold text-foreground">{inspection.candidate_targets?.length ?? 0} valid</span>
                  </div>
                </div>

                {inspection.dropped_columns?.length > 0 && (
                  <div className="text-[11px] text-muted-foreground space-y-1 pt-1">
                    <span className="font-semibold text-foreground">Dropped Columns ({inspection.dropped_columns.length}):</span>
                    <div className="flex flex-wrap gap-2 pt-0.5">
                      {inspection.dropped_columns.map((dc: any, idx: number) => (
                        <span key={idx} className="px-2 py-0.5 rounded bg-muted/40 border border-border font-mono text-[10px]">
                          <strong>{dc.column}</strong> ({dc.reason})
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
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
              {/* Workspace Badge & What-if Action */}
              <div className="p-4 rounded-xl border border-primary/30 bg-primary/5 flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-xs">
                  <Database size={16} className="text-primary" />
                  <span className="font-semibold text-foreground">
                    Saved to My Datasets Workspace
                  </span>
                  <span className="text-muted-foreground font-mono text-[11px]">
                    (isolated: results/user_uploads/{savedDatasetId})
                  </span>
                </div>

                {(() => {
                  const currentDataset = userDatasets.find(d => d.id === savedDatasetId)
                  const canRunWhatIf = Boolean(currentDataset?.robustness_evaluated)
                  return (
                    <button
                      type="button"
                      disabled={!canRunWhatIf}
                      onClick={() => setShowWhatIfModal(true)}
                      title={!canRunWhatIf ? 'Run robustness test on this dataset in Perturbation Lab first to enable what-if simulation' : 'Compute real what-if prior with this dataset included'}
                      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
                        canRunWhatIf
                          ? 'bg-card border border-border text-foreground hover:bg-muted'
                          : 'bg-muted/30 border border-border/50 text-muted-foreground opacity-60 cursor-not-allowed'
                      }`}
                    >
                      <Sparkles size={13} className="text-purple-400" />
                      <span>What-if: include in knowledge base</span>
                      {!canRunWhatIf && <span className="text-[10px] text-muted-foreground ml-1">(Requires Lab test)</span>}
                    </button>
                  )
                })()}
              </div>

              {/* What-If Confirmation Modal */}
              {showWhatIfModal && (
                <div className="p-5 rounded-xl border border-purple-500/30 bg-card space-y-3 shadow-xl">
                  <div className="flex items-center justify-between">
                    <h4 className="text-xs font-bold uppercase tracking-wider font-mono text-purple-400">
                      What-If Simulation Confirmation
                    </h4>
                    <button onClick={() => setShowWhatIfModal(false)} className="text-muted-foreground hover:text-foreground">
                      <X size={14} />
                    </button>
                  </div>
                  <p className="text-xs text-muted-foreground leading-relaxed">
                    Compute a separate what-if prior in a temporary directory to inspect how rankings would hypothetically shift?
                    <br />
                    <strong className="text-foreground">Strict guarantee:</strong> Labeled &quot;what-if, not the study result&quot; and never writes to results/phase5.
                  </p>
                  <div className="flex items-center gap-3 pt-1">
                    <button
                      type="button"
                      onClick={handleRunWhatIf}
                      disabled={whatIfLoading}
                      className="px-3 py-1.5 rounded-lg bg-purple-600 text-white font-semibold text-xs hover:bg-purple-700 transition-colors"
                    >
                      {whatIfLoading ? 'Computing simulation...' : 'Confirm & Compute What-If'}
                    </button>
                    <button
                      type="button"
                      onClick={() => setShowWhatIfModal(false)}
                      className="px-3 py-1.5 rounded-lg border border-border text-xs text-muted-foreground hover:text-foreground"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              )}

              {/* What-If Results Card */}
              {whatIfResult && (
                <div className="p-5 rounded-xl border border-purple-500/30 bg-purple-500/5 space-y-3">
                  <div className="flex items-center justify-between flex-wrap gap-2">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-purple-400 uppercase">
                        What-If Prior Shift Analysis
                      </span>
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase bg-purple-500/10 text-purple-400 border border-purple-500/20">
                        {whatIfResult.label}
                      </span>
                    </div>
                    <span className="text-[11px] text-muted-foreground font-mono">
                      KB size: {whatIfResult.original_kb_size} &rarr; {whatIfResult.simulated_kb_size}
                    </span>
                  </div>
                  <p className="text-[11px] text-muted-foreground">
                    {whatIfResult.warning}
                  </p>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
                    {Object.entries(whatIfResult.comparisons || {}).map(([p, d]: [string, any]) => (
                      <div key={p} className="p-3 rounded-lg border border-border bg-card space-y-1.5 text-xs font-mono">
                        <div className="font-bold text-primary capitalize">{p.replace(/_/g, ' ')}</div>
                        <div className="text-[10px] text-muted-foreground">
                          Top Choice: <span className="text-foreground font-semibold">{d.what_if_ranking[0]}</span> (was {d.original_ranking[0]})
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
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
                    Historical robustness priors showed no significant advantage over dataset-agnostic baselines in nested LODO testing (Wilcoxon p_Holm = 0.750). Treated as an exploratory heuristic.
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

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {['adult', 'letter'].map((name) => {
              const u = unseen?.[name]
              return (
                <div key={name} className="p-5 rounded-xl border border-border bg-card space-y-5">
                  <div className="flex items-center justify-between border-b border-border/60 pb-3 flex-wrap gap-2">
                    <div className="flex items-center gap-2">
                      <span className="font-mono font-bold text-lg uppercase text-foreground">{name}</span>
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase bg-purple-500/10 text-purple-400 border border-purple-500/20">
                        Unseen Holdout
                      </span>
                    </div>
                    {u?.chosen_lambda !== undefined && (
                      <span className="text-xs font-mono bg-muted/40 px-2.5 py-1 rounded-md border border-border text-foreground">
                        λ used: <strong className="text-primary font-bold">{u.chosen_lambda.toFixed(2)}</strong>
                      </span>
                    )}
                  </div>

                  {u ? (
                    <div className="space-y-5 text-xs">
                      {/* OOD Guard */}
                      <div
                        className={`p-3.5 rounded-lg border flex items-center justify-between gap-3 ${
                          u.ood_guard?.is_ood
                            ? 'border-amber-500/30 bg-amber-500/10 text-amber-300'
                            : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
                        }`}
                      >
                        <div className="space-y-0.5">
                          <div className="font-mono font-bold text-[11px] uppercase tracking-wider">
                            {u.ood_guard?.is_ood ? 'Out-of-Distribution' : 'In-Distribution Match'}
                          </div>
                          <div className="text-[11px] opacity-90">{u.ood_guard?.ood_flag}</div>
                        </div>
                        <div className="text-right font-mono text-[10px] shrink-0 opacity-80">
                          dist: {u.ood_guard?.min_neighbor_distance?.toFixed(3)}
                        </div>
                      </div>

                      {/* Meta-features */}
                      <div className="space-y-2">
                        <div className="text-xs font-semibold text-foreground uppercase tracking-wider font-mono">
                          Meta-Features Profile
                        </div>
                        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-[11px] font-mono">
                          <div className="p-2.5 rounded-md bg-muted/20 border border-border/70">
                            <span className="text-muted-foreground block text-[10px]">Samples</span>
                            <span className="font-semibold text-foreground">{u.meta_features?.n_samples ?? 'N/A'}</span>
                          </div>
                          <div className="p-2.5 rounded-md bg-muted/20 border border-border/70">
                            <span className="text-muted-foreground block text-[10px]">Features</span>
                            <span className="font-semibold text-foreground">
                              {u.meta_features?.n_features ?? 'N/A'} ({((u.meta_features?.numeric_ratio ?? 0) * 100).toFixed(0)}% num)
                            </span>
                          </div>
                          <div className="p-2.5 rounded-md bg-muted/20 border border-border/70">
                            <span className="text-muted-foreground block text-[10px]">Imbalance</span>
                            <span className="font-semibold text-foreground">{formatScore(u.meta_features?.imbalance_ratio, 2)}x</span>
                          </div>
                          <div className="p-2.5 rounded-md bg-muted/20 border border-border/70">
                            <span className="text-muted-foreground block text-[10px]">Missing %</span>
                            <span className="font-semibold text-foreground">{((u.meta_features?.missing_pct_overall ?? 0) * 100).toFixed(1)}%</span>
                          </div>
                          <div className="p-2.5 rounded-md bg-muted/20 border border-border/70">
                            <span className="text-muted-foreground block text-[10px]">Mean Skew / Kurt</span>
                            <span className="font-semibold text-foreground">
                              {formatScore(u.meta_features?.mean_abs_skewness, 2)} / {formatScore(u.meta_features?.mean_kurtosis, 2)}
                            </span>
                          </div>
                          <div className="p-2.5 rounded-md bg-muted/20 border border-border/70">
                            <span className="text-muted-foreground block text-[10px]">Difficulty Proxy</span>
                            <span className="font-semibold text-foreground">{formatScore(u.meta_features?.difficulty_proxy, 3)}</span>
                          </div>
                        </div>
                      </div>

                      {/* 3 Nearest KB Neighbors */}
                      <div className="space-y-2">
                        <div className="text-xs font-semibold text-foreground uppercase tracking-wider font-mono">
                          3 Nearest Knowledge Base Neighbors
                        </div>
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                          {(u.nearest_kb_neighbors || []).slice(0, 3).map((n: any, idx: number) => (
                            <div key={idx} className="p-2.5 rounded-md border border-border/70 bg-muted/15 font-mono text-[11px] space-y-1">
                              <div className="flex items-center justify-between">
                                <span className="font-bold text-foreground">{n.dataset}</span>
                                <span className="text-muted-foreground text-[10px]">#{idx + 1}</span>
                              </div>
                              <div className="flex justify-between text-[10px] text-muted-foreground">
                                <span>dist: {formatScore(n.distance, 3)}</span>
                                <span>wt: {((n.weight ?? 0) * 100).toFixed(1)}%</span>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Per-Perturbation Prior Rankings & Confidence */}
                      <div className="space-y-2.5">
                        <div className="text-xs font-semibold text-foreground uppercase tracking-wider font-mono">
                          Prior Model Rankings & Confidence by Perturbation
                        </div>
                        <div className="space-y-2">
                          {Object.entries(u.perturbation_recommendations || {}).map(([pert, rec]: [string, any]) => (
                            <div key={pert} className="p-3 rounded-lg border border-border/60 bg-muted/10 space-y-2">
                              <div className="flex items-center justify-between flex-wrap gap-2 text-xs">
                                <span className="font-mono font-bold text-primary capitalize">
                                  {pert.replace(/_/g, ' ')}
                                </span>
                                <div className="flex items-center gap-2">
                                  <span className="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-primary/10 text-primary border border-primary/20">
                                    Top: {rec.top_recommended_model}
                                  </span>
                                  <span className="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-muted border border-border text-foreground">
                                    Conf: {rec.confidence_label}
                                  </span>
                                </div>
                              </div>
                              <p className="text-[11px] text-muted-foreground leading-relaxed font-sans">
                                {rec.confidence_reason}
                              </p>
                              <div className="flex flex-wrap gap-1.5 pt-0.5 font-mono text-[11px]">
                                {(rec.recommended_ranking || []).map((m: string, idx: number) => (
                                  <span
                                    key={m}
                                    className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded bg-card border border-border shadow-2xs"
                                  >
                                    <span className="text-[10px] text-muted-foreground">#{idx + 1}</span>
                                    <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: getModelColor(m) }} />
                                    <span className="text-foreground">{MODEL_NAMES[m as keyof typeof MODEL_NAMES] || m}</span>
                                  </span>
                                ))}
                              </div>
                            </div>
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
              To rigorously prevent data leakage during prior evaluation, we conducted an 8-fold outer cross-validation where each KB dataset was sequentially held out as an unseen test environment. Inner folds tuned the prior shrinkage parameter λ*.
            </p>
            {/* Verdict text from file */}
            <div className="p-4 rounded-xl bg-slate-500/10 border border-slate-500/20 text-xs text-foreground space-y-1">
              <div className="font-bold uppercase tracking-wider font-mono text-primary text-[11px]">
                Empirical Evaluation Verdict (Direct from results/phase5/lodo_evaluation.json)
              </div>
              <p className="leading-relaxed text-muted-foreground">
                {lodo?.verdict || 'Loading empirical verdict...'}
              </p>
            </div>
          </div>

          {/* Per-Fold Results Table */}
          {lodo?.outer_folds && (
            <div className="space-y-2">
              <h4 className="text-xs font-bold text-foreground uppercase tracking-wider font-mono">
                Per-Fold Evaluation (8 Outer Folds)
              </h4>
              <div className="rounded-xl border border-border overflow-hidden bg-card">
                <table className="w-full text-left text-xs border-collapse">
                  <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
                    <tr>
                      <th className="px-4 py-3">Held-out Dataset</th>
                      <th className="px-4 py-3 text-right">λ*</th>
                      <th className="px-4 py-3 text-right">P_global ρ</th>
                      <th className="px-4 py-3 text-right">P_sim ρ</th>
                      <th className="px-4 py-3 text-right">P_blend ρ</th>
                      <th className="px-4 py-3 text-center">Winner</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border/60 font-mono">
                    {lodo.outer_folds.map((fold: any) => {
                      const g = fold.P_global_mean_spearman
                      const s = fold.P_sim_mean_spearman
                      const b = fold.P_blend_mean_spearman
                      let winner = 'Tie'
                      if (s > g && s > b) winner = 'P_sim'
                      else if (g > s && g > b) winner = 'P_global'
                      else if (b > g && b > s) winner = 'P_blend'

                      return (
                        <tr key={fold.outer_dataset} className="hover:bg-muted/30">
                          <td className="px-4 py-3 font-sans font-medium text-foreground">{fold.outer_dataset}</td>
                          <td className="px-4 py-3 text-right text-muted-foreground">{fold.inner_best_lambda?.toFixed(2)}</td>
                          <td className="px-4 py-3 text-right">{formatScore(fold.P_global_mean_spearman, 4)}</td>
                          <td className="px-4 py-3 text-right">{formatScore(fold.P_sim_mean_spearman, 4)}</td>
                          <td className="px-4 py-3 text-right font-medium text-foreground">{formatScore(fold.P_blend_mean_spearman, 4)}</td>
                          <td className="px-4 py-3 text-center">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                              winner === 'Tie'
                                ? 'bg-muted text-muted-foreground'
                                : winner === 'P_sim'
                                ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                                : winner === 'P_global'
                                ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                                : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                            }`}>
                              {winner}
                            </span>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
              <div className="text-[11px] text-muted-foreground">
                * Note: Ties are not considered wins per pre-registered protocol.
              </div>
            </div>
          )}

          {/* Overall Comparison Table */}
          {lodo?.comparison_table && (
            <div className="space-y-2">
              <h4 className="text-xs font-bold text-foreground uppercase tracking-wider font-mono">
                Overall Strategy Comparison
              </h4>
              <div className="rounded-xl border border-border overflow-hidden bg-card">
                <table className="w-full text-left text-xs border-collapse">
                  <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
                    <tr>
                      <th className="px-4 py-3">Strategy</th>
                      <th className="px-4 py-3 text-right">Spearman ρ</th>
                      <th className="px-4 py-3 text-right">Kendall τ</th>
                      <th className="px-4 py-3 text-right">Top-1 Hit Rate</th>
                      <th className="px-4 py-3 text-right">Top-2 Hit Rate</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border/60 font-mono">
                    {lodo.comparison_table.map((row: any) => (
                      <tr key={row.method} className="hover:bg-muted/30">
                        <td className="px-4 py-3 font-sans font-medium text-foreground">{row.method}</td>
                        <td className="px-4 py-3 text-right">{formatScore(row.spearman_rho, 4)}</td>
                        <td className="px-4 py-3 text-right">{formatScore(row.kendall_tau, 4)}</td>
                        <td className="px-4 py-3 text-right">{((row.top1_hit_rate ?? 0) * 100).toFixed(1)}%</td>
                        <td className="px-4 py-3 text-right font-medium text-foreground">{((row.top2_hit_rate ?? 0) * 100).toFixed(1)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Paired Statistical Tests */}
          {lodo?.paired_tests && (
            <div className="space-y-2">
              <h4 className="text-xs font-bold text-foreground uppercase tracking-wider font-mono">
                Paired Statistical Hypothesis Tests (Wilcoxon Signed-Rank)
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {lodo.paired_tests.map((pt: any) => (
                  <div key={pt.comparison} className="p-4 rounded-xl border border-border bg-card space-y-3">
                    <div className="flex items-center justify-between border-b border-border/60 pb-2">
                      <span className="font-mono font-bold text-xs text-primary">{pt.comparison}</span>
                      <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-muted text-foreground">
                        {pt.folds_won}
                      </span>
                    </div>
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs font-mono">
                      <div className="p-2 rounded bg-muted/20 border border-border/60">
                        <span className="text-[10px] text-muted-foreground block">Mean Diff</span>
                        <span className="font-semibold text-foreground">{formatScore(pt.mean_difference ?? pt.mean_diff, 4)}</span>
                      </div>
                      <div className="p-2 rounded bg-muted/20 border border-border/60">
                        <span className="text-[10px] text-muted-foreground block">Wilcoxon W</span>
                        <span className="font-semibold text-foreground">{pt.wilcoxon_stat}</span>
                      </div>
                      <div className="p-2 rounded bg-muted/20 border border-border/60">
                        <span className="text-[10px] text-muted-foreground block">Raw p</span>
                        <span className="font-semibold text-foreground">{formatScore(pt.raw_p, 4)}</span>
                      </div>
                      <div className="p-2 rounded bg-muted/20 border border-border/60">
                        <span className="text-[10px] text-muted-foreground block">Holm p</span>
                        <span className="font-semibold text-foreground">{formatScore(pt.holm_p, 4)}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
