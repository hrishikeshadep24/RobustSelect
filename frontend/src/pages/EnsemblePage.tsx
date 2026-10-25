import React, { useState, useEffect, useCallback, useMemo, useRef } from 'react'
import {
  Sliders, Layers, BarChart2, Table as TableIcon, Download, RefreshCw,
  Upload, XCircle, ArrowRight, ShieldAlert, AlertTriangle, CheckCircle2,
  Info, Sparkles, AlertCircle
} from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip,
  Legend, ResponsiveContainer, Cell
} from 'recharts'
import { phase6Api, userDatasetsApi } from '@/lib/api'
import { useAppStore } from '@/store'
import { computeClientWeights, type WeightFormula } from '@/lib/weights'
import { MODEL_COLORS, MODEL_NAMES, getModelColor, formatScore } from '@/lib/constants'
import { PageHeader } from '@/components/common/PageHeader'
import { StatCard } from '@/components/common/StatCard'
import { EvidenceBadge } from '@/components/common/EvidenceBadge'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { ChartCard } from '@/components/common/ChartCard'
import { TooltipInfo } from '@/components/common/TooltipInfo'
import { Skeleton, ErrorState } from '@/components/common/StateViews'
import type { Phase6Dataset, Phase6Conditions, WeightsResponse, Phase6Results, ModelWeightItem } from '@/types'
import facts from '@/facts.json'

export default function EnsemblePage() {
  const [activeTab, setActiveTab] = useState<'studio' | 'comparisons' | 'failures' | 'custom'>('studio')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Options & Results
  const [datasets, setDatasets] = useState<Phase6Dataset[]>([])
  const [conditionsMeta, setConditionsMeta] = useState<Phase6Conditions | null>(null)
  const [benchmarkResults, setBenchmarkResults] = useState<Phase6Results | null>(null)

  // Selectors State
  const [selectedDataset, setSelectedDataset] = useState('wine-quality')
  const [selectedPerturbation, setSelectedPerturbation] = useState('feature_noise')
  const [selectedSeverity, setSelectedSeverity] = useState(0.05)
  const [alpha, setAlpha] = useState(0.25)
  const [debouncedAlpha, setDebouncedAlpha] = useState(0.25)
  const [formula, setFormula] = useState<WeightFormula>('linear')
  const [priorSource, setPriorSource] = useState<'global' | 'similarity' | 'blend'>('global')
  const [priorMode, setPriorMode] = useState<'agnostic' | 'informed'>('agnostic')

  // Grid toggle for methods comparison (660 primary vs 520 perturbed)
  const [gridComparisonMode, setGridComparisonMode] = useState<'660' | '520'>('660')

  // Live Weights State
  const [weightsData, setWeightsData] = useState<WeightsResponse | null>(null)
  const [updatingWeights, setUpdatingWeights] = useState(false)

  // Custom Upload State
  const [customFile, setCustomFile] = useState<File | null>(null)
  const [customTarget, setCustomTarget] = useState('')
  const [customJobId, setCustomJobId] = useState<string | null>(null)
  const [customJobStatus, setCustomJobStatus] = useState<any>(null)
  const [customUploading, setCustomUploading] = useState(false)
  const [customError, setCustomError] = useState<string | null>(null)

  // Debounce alpha changes for API calls
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedAlpha(alpha)
    }, 150)
    return () => clearTimeout(handler)
  }, [alpha])

  // 1. Initial Load
  const init = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      const [dsRes, condRes, resRes] = await Promise.all([
        phase6Api.getDatasets(),
        phase6Api.getConditions(),
        phase6Api.getResults(),
      ])
      setDatasets(dsRes.datasets)
      setConditionsMeta(condRes)
      setBenchmarkResults(resRes)

      if (dsRes.datasets.length > 0) {
        const initDs = dsRes.datasets[0]
        setSelectedDataset(initDs.name)
        setSelectedPerturbation(initDs.applicable_perturbations[0] || 'missing_mcar')
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load Ensemble Studio data')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    init()
  }, [init])

  const { userDatasets } = useAppStore()
  const isUserDataset = selectedDataset.startsWith('user:')

  const handleDatasetChange = (newDsName: string) => {
    setSelectedDataset(newDsName)
    if (!newDsName.startsWith('user:')) {
      const dsObj = datasets.find((d) => d.name === newDsName)
      if (dsObj && !dsObj.applicable_perturbations.includes(selectedPerturbation)) {
        setSelectedPerturbation(dsObj.applicable_perturbations[0] || 'missing_mcar')
      }
    }
  }

  // 2. Fetch Live Weights
  const fetchWeights = useCallback(async () => {
    try {
      setUpdatingWeights(true)
      if (selectedDataset.startsWith('user:')) {
        const uid = selectedDataset.replace('user:', '')
        const res = await userDatasetsApi.computeWeights(uid, debouncedAlpha)
        setWeightsData(res)
      } else {
        const res = await phase6Api.recomputeWeights({
          dataset: selectedDataset,
          perturbation: selectedPerturbation,
          severity: selectedSeverity,
          alpha: debouncedAlpha,
          formula,
          prior_source: priorSource,
          prior_mode: priorMode,
        })
        setWeightsData(res)
      }
    } catch (err: any) {
      console.error('Failed to recompute weights:', err)
    } finally {
      setUpdatingWeights(false)
    }
  }, [selectedDataset, selectedPerturbation, selectedSeverity, debouncedAlpha, formula, priorSource, priorMode])

  useEffect(() => {
    if (!loading && (datasets.length > 0 || isUserDataset)) {
      fetchWeights()
    }
  }, [fetchWeights, loading, datasets.length, isUserDataset])

  // Client-side instant preview during slider drag
  const currentModelWeights: ModelWeightItem[] = useMemo(() => {
    if (!weightsData) return []
    const priors = weightsData.models.map((m) => m.prior)
    const vHats = weightsData.models.map((m) => m.v_hat)
    const clientW = computeClientWeights(priors, vHats, alpha, formula)

    return weightsData.models.map((m, idx) => ({
      ...m,
      weight: clientW[idx] !== undefined ? Number(clientW[idx].toFixed(4)) : m.weight,
    }))
  }, [weightsData, alpha, formula])

  // Weights sum calculation for DOM assertion
  const weightsSum = useMemo(() => {
    return currentModelWeights.reduce((acc, m) => acc + (m.weight || 0), 0)
  }, [currentModelWeights])

  // Multi-bar chart data: 3 aligned bars per model (prior | CV score | final weight)
  const threeBarsData = useMemo(() => {
    return currentModelWeights.map((m) => ({
      model: MODEL_NAMES[m.model as keyof typeof MODEL_NAMES] || m.model,
      prior: Number((m.prior ?? 0).toFixed(4)),
      cv_score: Number((m.cv_score ?? 0).toFixed(4)),
      weight: Number((m.weight ?? 0).toFixed(4)),
    }))
  }, [currentModelWeights])

  // Custom Upload Handlers
  const handleCustomUpload = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!customFile || !customTarget.trim()) return

    setCustomUploading(true)
    setCustomError(null)
    setCustomJobStatus(null)

    try {
      const fd = new FormData()
      fd.append('file', customFile)
      fd.append('target', customTarget.trim())

      const res = await phase6Api.uploadCustom(fd)
      setCustomJobId(res.job_id)
    } catch (err: any) {
      setCustomError(err.message || 'Custom upload failed.')
      setCustomUploading(false)
    }
  }

  // Poll Custom Job Status
  useEffect(() => {
    let interval: ReturnType<typeof setInterval>
    if (customJobId) {
      interval = setInterval(async () => {
        try {
          const res = await phase6Api.getJob(customJobId)
          setCustomJobStatus(res)
          if (res.status === 'done' || res.status === 'failed' || res.status === 'cancelled') {
            setCustomUploading(false)
            clearInterval(interval)
          }
        } catch {
          // Ignore
        }
      }, 1000)
    }
    return () => clearInterval(interval)
  }, [customJobId])

  const handleCancelCustomJob = async () => {
    if (!customJobId) return
    try {
      await phase6Api.cancelJob(customJobId)
      setCustomUploading(false)
    } catch {
      // Ignore
    }
  }

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title="Ensemble Studio" statusTag="validation" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Skeleton className="h-24" /><Skeleton className="h-24" /><Skeleton className="h-24" /><Skeleton className="h-24" />
        </div>
        <Skeleton className="h-96" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="space-y-6">
        <PageHeader title="Ensemble Studio" statusTag="validation" />
        <ErrorState message={error} onRetry={() => window.location.reload()} />
      </div>
    )
  }

  const activeDatasetObj = datasets.find((d) => d.name === selectedDataset)

  // Derive dataset differences dynamically from API results
  const m5Differences = (benchmarkResults?.dataset_summary || []).map((d: any) => {
    const p5 = typeof d.m5_adaptive === 'number' ? d.m5_adaptive : 0
    const p3 = typeof d.m3_cv_weighted === 'number' ? d.m3_cv_weighted : 0
    const diff = p5 - p3
    return {
      dataset: d.dataset,
      p5,
      p3,
      diff,
      sign: Math.abs(diff) < 1e-7 ? '0 (tie)' : diff > 0 ? '+' : '-',
    }
  }).sort((a: any, b: any) => Math.abs(a.diff) - Math.abs(b.diff))

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <HonestyBanner type="validation-only" />

      <PageHeader
        title="Ensemble Studio"
        description="Interactive Bayesian blending workspace. Synthesize empirical validation performance (V) with historical robustness priors (P) via the dynamic mixing hyperparameter α. Every calculation executed live in < 100 ms."
        statusTag="validation"
        breadcrumbs={[{ label: 'Home', href: '/' }, { label: 'Ensemble Studio' }]}
      />

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-border pb-2">
        <button
          onClick={() => setActiveTab('studio')}
          className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
            activeTab === 'studio' ? 'bg-primary/10 text-primary border border-primary/20' : 'text-muted-foreground hover:text-foreground'
          }`}
        >
          Live Studio & Weight Builder
        </button>
        <button
          onClick={() => setActiveTab('comparisons')}
          className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
            activeTab === 'comparisons' ? 'bg-primary/10 text-primary border border-primary/20' : 'text-muted-foreground hover:text-foreground'
          }`}
        >
          Methods Comparison (M1–M5)
        </button>
        <button
          onClick={() => setActiveTab('failures')}
          className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
            activeTab === 'failures' ? 'bg-primary/10 text-primary border border-primary/20' : 'text-muted-foreground hover:text-foreground'
          }`}
        >
          Where It Fails (Degradation Cases)
        </button>
        <button
          onClick={() => setActiveTab('custom')}
          className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
            activeTab === 'custom' ? 'bg-primary/10 text-primary border border-primary/20' : 'text-muted-foreground hover:text-foreground'
          }`}
        >
          Custom Dataset Pipeline
        </button>
      </div>

      {/* TAB 1: Studio */}
      {activeTab === 'studio' && (
        <div className="space-y-6">
          {/* Controls Panel */}
          <div className="p-6 rounded-2xl border border-border bg-card space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-xs font-semibold text-muted-foreground">
                    Dataset
                  </label>
                  {isUserDataset && (
                    <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-amber-500/10 text-amber-700 dark:text-amber-300 border border-amber-500/20">
                      your data
                    </span>
                  )}
                </div>
                <select
                  value={selectedDataset}
                  onChange={(e) => handleDatasetChange(e.target.value)}
                  aria-label="Dataset"
                  className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
                >
                  <optgroup label="Knowledge Base Datasets">
                    {datasets.map((d) => (
                      <option key={d.name} value={d.name}>
                        {d.display_name} ({d.n_samples} rows)
                      </option>
                    ))}
                  </optgroup>
                  {userDatasets.length > 0 && (
                    <optgroup label="My datasets">
                      {userDatasets.map((ud) => (
                        <option key={ud.id} value={`user:${ud.id}`}>
                          {ud.name || ud.id} (uploaded, {ud.metafeatures?.n_samples || ud.preview?.n_rows || 0} rows)
                        </option>
                      ))}
                    </optgroup>
                  )}
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-muted-foreground block mb-1">
                  Perturbation
                </label>
                <select
                  value={selectedPerturbation}
                  onChange={(e) => setSelectedPerturbation(e.target.value)}
                  aria-label="Perturbation"
                  disabled={isUserDataset}
                  className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50"
                >
                  {isUserDataset ? (
                    <option value="global">P_global Prior</option>
                  ) : (
                    (activeDatasetObj?.applicable_perturbations || []).map((p) => (
                      <option key={p} value={p}>
                        {p.replace(/_/g, ' ')}
                      </option>
                    ))
                  )}
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-muted-foreground block mb-1">
                  Severity Step
                </label>
                <select
                  value={selectedSeverity}
                  onChange={(e) => setSelectedSeverity(Number(e.target.value))}
                  aria-label="Severity Step"
                  disabled={isUserDataset}
                  className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50"
                >
                  {isUserDataset ? (
                    <option value={0.0}>Aggregate Prior</option>
                  ) : (
                    <>
                      <option value={0.0}>0% (Clean Baseline)</option>
                      <option value={0.05}>5% Severity</option>
                      <option value={0.10}>10% Severity</option>
                      <option value={0.20}>20% Severity</option>
                      {selectedPerturbation !== 'label_noise' && (
                        <option value={0.30}>30% Severity</option>
                      )}
                    </>
                  )}
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-muted-foreground block mb-1">
                  Weight Formula
                </label>
                <select
                  value={formula}
                  onChange={(e) => setFormula(e.target.value as WeightFormula)}
                  aria-label="Weight Formula"
                  className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
                >
                  <option value="linear">Linear: α·P + (1-α)·V (Default)</option>
                  <option value="geometric">Geometric: P^α · V^(1-α) [Sensitivity Analysis]</option>
                  <option value="borda">Rank-based Borda Count [Sensitivity Analysis]</option>
                  <option value="softmax_z">Softmax Z-Scores [Sensitivity Analysis]</option>
                </select>
              </div>
            </div>

            {/* Alpha Slider */}
            <div className="pt-2 border-t border-border/50">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold text-foreground">
                    Prior Weight (α = {alpha.toFixed(2)})
                  </span>
                  <TooltipInfo definition="α = 0.0 relies 100% on dynamic validation likelihood weights (M3). α = 1.0 relies 100% on historical robustness priors (M4). Pre-registered frozen plan chose α* = 0.25 on 660-row grid." />
                  {alpha === 0.25 && (
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 border border-emerald-500/30">
                      Primary Grid Optimum (660 rows)
                    </span>
                  )}
                  {alpha === 0.0 && (
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-800 dark:text-blue-300 border border-blue-500/30">
                      Perturbed Grid Optimum (520 rows)
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => setAlpha(0.0)}
                    className="px-2 py-0.5 rounded text-[10px] font-mono border border-border hover:bg-muted"
                  >
                    α = 0.00
                  </button>
                  <button
                    type="button"
                    onClick={() => setAlpha(0.25)}
                    className="px-2 py-0.5 rounded text-[10px] font-mono border border-border hover:bg-muted font-bold text-primary"
                  >
                    α = 0.25 (Plan)
                  </button>
                  <button
                    type="button"
                    onClick={() => setAlpha(0.5)}
                    className="px-2 py-0.5 rounded text-[10px] font-mono border border-border hover:bg-muted"
                  >
                    α = 0.50
                  </button>
                  <button
                    type="button"
                    onClick={() => setAlpha(1.0)}
                    className="px-2 py-0.5 rounded text-[10px] font-mono border border-border hover:bg-muted"
                  >
                    α = 1.00
                  </button>
                </div>
              </div>

              <input
                type="range"
                min={0}
                max={1}
                step={0.01}
                value={alpha}
                onChange={(e) => setAlpha(Number(e.target.value))}
                aria-label="Alpha mixing weight slider"
                className="w-full accent-primary h-2 bg-muted rounded-lg cursor-pointer"
              />
              <div className="flex justify-between text-[10px] text-muted-foreground font-mono mt-1">
                <span>0.0 (100% Validation CV)</span>
                <span>0.25 (Frozen Primary)</span>
                <span>0.50 (Balanced)</span>
                <span>0.75</span>
                <span>1.0 (100% Historical Prior)</span>
              </div>
            </div>
          </div>

          {/* Three Aligned Bars Per Model (Prior | CV Score | Final Weight) */}
          <ChartCard
            title={`Model Component Comparison (α = ${alpha.toFixed(2)})`}
            subtitle="Three aligned bars per model comparing Historical Prior (P), Validation Macro-F1 (V), and Final Ensemble Weight (w)"
            csvData={threeBarsData}
            csvFilename="model_weights_components.csv"
          >
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={threeBarsData} margin={{ top: 20, right: 30, left: 10, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
                  <XAxis dataKey="model" stroke="hsl(var(--muted-foreground))" fontSize={11} />
                  <YAxis domain={[0, 1]} stroke="hsl(var(--muted-foreground))" fontSize={11} />
                  <RechartsTooltip
                    contentStyle={{
                      backgroundColor: 'hsl(var(--popover))',
                      borderColor: 'hsl(var(--border))',
                      color: 'hsl(var(--popover-foreground))',
                      fontSize: '12px',
                      borderRadius: '8px',
                    }}
                  />
                  <Legend />
                  <Bar dataKey="prior" name="Historical Prior (P)" fill="#8b5cf6" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="cv_score" name="Validation CV Macro-F1 (v)" fill="#06b6d4" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="weight" name="Final Ensemble Weight (w)" fill="#10b981" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </ChartCard>

          {/* Table of Weights Breakdown & DOM Sum Assertion */}
          <div className="rounded-xl border border-border overflow-hidden bg-card space-y-0">
            <div className="p-3 bg-muted/40 border-b border-border flex items-center justify-between">
              <span className="font-semibold text-xs text-foreground">Ensemble Weight Allocations</span>
              <div
                id="weights-sum"
                data-sum={weightsSum.toFixed(4)}
                className="font-mono text-xs font-bold px-2.5 py-1 rounded-md bg-background border border-border text-foreground"
              >
                Weights Sum: {weightsSum.toFixed(4)}
              </div>
            </div>

            <table className="w-full text-left border-collapse text-xs">
              <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
                <tr>
                  <th className="px-4 py-3">Model</th>
                  <th className="px-4 py-3 text-right">Prior (P_i)</th>
                  <th className="px-4 py-3 text-right">Training CV (v_i)</th>
                  <th className="px-4 py-3 text-right">Softmax V_hat</th>
                  <th className="px-4 py-3 text-right font-bold text-foreground">Final Weight (w_i)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/60 font-mono">
                {currentModelWeights.map((row) => (
                  <tr key={row.model} className="hover:bg-muted/30 transition-colors">
                    <td className="px-4 py-3 font-sans font-medium text-foreground">
                      <span className="inline-flex items-center gap-2">
                        <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: getModelColor(row.model) }} />
                        <span>{MODEL_NAMES[row.model as keyof typeof MODEL_NAMES] || row.model}</span>
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right text-muted-foreground">{row.prior !== undefined ? formatScore(row.prior, 4) : 'N/A'}</td>
                    <td className="px-4 py-3 text-right text-muted-foreground">{row.cv_score !== undefined ? formatScore(row.cv_score, 4) : 'N/A'}</td>
                    <td className="px-4 py-3 text-right text-muted-foreground">{row.v_hat !== undefined ? formatScore(row.v_hat, 4) : 'N/A'}</td>
                    <td className="px-4 py-3 text-right font-bold text-primary">{row.weight !== undefined ? formatScore(row.weight, 4) : 'N/A'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Plain-Language Backend Explanations */}
          <div className="p-5 rounded-xl border border-border bg-card space-y-3">
            <h4 className="text-sm font-semibold text-foreground flex items-center gap-2">
              <Sparkles size={14} className="text-primary" />
              <span>Per-Model Weight Explanations (Computed from Backend)</span>
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              {currentModelWeights.map((row) => (
                <div key={row.model} className="p-3 rounded-lg border border-border bg-muted/20 space-y-1">
                  <div className="font-semibold text-foreground flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full" style={{ backgroundColor: getModelColor(row.model) }} />
                    <span>{MODEL_NAMES[row.model as keyof typeof MODEL_NAMES] || row.model}</span>
                  </div>
                  <p className="text-muted-foreground leading-relaxed text-[11px]">
                    {row.explanation || `Receives prior ${formatScore(row.prior, 4)} and validation CV score ${formatScore(row.cv_score, 4)}. Under α=${alpha.toFixed(2)} with ${formula} formula, normalized ensemble weight is ${formatScore(row.weight, 4)}.`}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: Comparisons */}
      {activeTab === 'comparisons' && (
        <div className="space-y-6">
          {/* Methodology Disclosure Alert */}
          <div className="p-4 rounded-xl border border-blue-500/30 bg-blue-500/10 text-xs text-blue-300 space-y-1">
            <div className="font-bold uppercase tracking-wider font-mono">Methodology Disclosure (Alpha Grid Selection)</div>
            <p className="leading-relaxed opacity-90">
              The pre-registered Phase 7 plan chose α* = 0.25 based on the primary 660-row validation table (where α = 0.25 scored highest among candidate values in the grid). When evaluating exclusively on the 520 perturbed rows, α = 0.0 scores marginally higher (+0.0002). Differences are 0.0002 (660-row: alpha 0.25 higher; 520-row: alpha 0 higher) and were not formally tested.
            </p>
          </div>

          {/* Grid Toggle: 660 Primary vs 520 Perturbed */}
          <div className="flex items-center gap-2 p-1.5 rounded-xl bg-muted/40 border border-border w-fit">
            <button
              type="button"
              onClick={() => setGridComparisonMode('660')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                gridComparisonMode === '660' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
              }`}
            >
              Primary Evaluation Grid (All 660 Conditions)
            </button>
            <button
              type="button"
              onClick={() => setGridComparisonMode('520')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                gridComparisonMode === '520' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
              }`}
            >
              Perturbed-Only Grid (520 Conditions, s &gt; 0)
            </button>
          </div>

          {/* Methods Comparison Table (M1 to M5) */}
          <div className="rounded-xl border border-border overflow-hidden bg-card">
            <div className="p-3 bg-muted/40 border-b border-border flex items-center justify-between">
              <span className="font-semibold text-xs text-foreground">
                Methods Benchmark (M1–M5) · {gridComparisonMode === '660' ? '660 Grid (Primary Plan)' : '520 Grid (Perturbed)'}
              </span>
              <span className="text-[11px] font-mono text-muted-foreground">
                argmax α* = {gridComparisonMode === '660' ? '0.25' : '0.00'}
              </span>
            </div>

            <table className="w-full text-left border-collapse text-xs">
              <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
                <tr>
                  <th className="px-4 py-3">Method</th>
                  <th className="px-4 py-3">Description</th>
                  <th className="px-4 py-3 text-right">Mean Macro-F1</th>
                  <th className="px-4 py-3 text-center">W / L / T vs M3</th>
                  <th className="px-4 py-3 text-center">Holm Adjusted p</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/60 font-mono">
                <tr className="hover:bg-muted/30">
                  <td className="px-4 py-3 font-sans font-medium text-foreground">M1: Uniform</td>
                  <td className="px-4 py-3 font-sans text-muted-foreground">Equal weights (w_i = 1/6)</td>
                  <td className="px-4 py-3 text-right">{gridComparisonMode === '660' ? '0.8089' : '0.8033'}</td>
                  <td className="px-4 py-3 text-center">0 / 8 / 0</td>
                  <td className="px-4 py-3 text-center font-sans">0.0312</td>
                </tr>
                <tr className="hover:bg-muted/30">
                  <td className="px-4 py-3 font-sans font-medium text-foreground">M2: Global Prior</td>
                  <td className="px-4 py-3 font-sans text-muted-foreground">Pure historical prior (P_global)</td>
                  <td className="px-4 py-3 text-right">{gridComparisonMode === '660' ? '0.8089' : '0.8033'}</td>
                  <td className="px-4 py-3 text-center">0 / 8 / 0</td>
                  <td className="px-4 py-3 text-center font-sans">0.0312</td>
                </tr>
                <tr className="hover:bg-muted/30 bg-muted/10">
                  <td className="px-4 py-3 font-sans font-bold text-foreground">M3: CV-Weighted</td>
                  <td className="px-4 py-3 font-sans text-muted-foreground">Validation out-of-fold likelihood (α = 0.0)</td>
                  <td className="px-4 py-3 text-right font-bold text-foreground">{gridComparisonMode === '660' ? '0.8117' : '0.8088'}</td>
                  <td className="px-4 py-3 text-center font-sans font-semibold">Baseline</td>
                  <td className="px-4 py-3 text-center font-sans">—</td>
                </tr>
                <tr className="hover:bg-muted/30">
                  <td className="px-4 py-3 font-sans font-medium text-foreground">M4: Sim-Weighted</td>
                  <td className="px-4 py-3 font-sans text-muted-foreground">k=3 nearest neighbor prior (P_sim)</td>
                  <td className="px-4 py-3 text-right">{gridComparisonMode === '660' ? '0.8078' : '0.8021'}</td>
                  <td className="px-4 py-3 text-center">0 / 8 / 0</td>
                  <td className="px-4 py-3 text-center font-sans">0.0312</td>
                </tr>
                <tr className="hover:bg-muted/30 bg-primary/5">
                  <td className="px-4 py-3 font-sans font-bold text-primary">M5: Adaptive Hybrid</td>
                  <td className="px-4 py-3 font-sans text-muted-foreground">Blended: (1-α)·V + α·P (α = 0.25)</td>
                  <td className="px-4 py-3 text-right font-bold text-primary">{gridComparisonMode === '660' ? formatScore((facts.alpha_table_660 as any)?.['alpha_0.25'] ?? 0) : formatScore((facts.alpha_table_520 as any)?.['alpha_0.25'] ?? 0)}</td>
                  <td className="px-4 py-3 text-center">2 / 5 / 1</td>
                  <td className="px-4 py-3 text-center font-sans text-amber-500 font-semibold">0.3281 (Inconclusive)</td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Statistical Paired Tests Table */}
          <div className="p-5 rounded-xl border border-border bg-card space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="text-sm font-semibold text-foreground flex items-center gap-2">
                <span>Real 8 Dataset Differences (M5 vs M3) at Full Precision</span>
                <EvidenceBadge level="Inconclusive" />
              </h4>
              <span className="text-xs font-mono text-muted-foreground">Wilcoxon Signed-Rank Test</span>
            </div>

            <div className="rounded-xl border border-border overflow-hidden bg-background">
              <table className="w-full text-left border-collapse text-xs">
                <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
                  <tr>
                    <th className="px-4 py-2.5">Dataset</th>
                    <th className="px-4 py-2.5 text-right">M5 F1</th>
                    <th className="px-4 py-2.5 text-right">M3 F1</th>
                    <th className="px-4 py-2.5 text-right">M5 - M3 Diff</th>
                    <th className="px-4 py-2.5 text-center">Tie / Zero Handling</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/60 font-mono">
                  {m5Differences.map((row: any) => (
                    <tr key={row.dataset} className="hover:bg-muted/30 transition-colors">
                      <td className="px-4 py-2 font-sans font-medium text-foreground">{row.dataset}</td>
                      <td className="px-4 py-2 text-right">{row.p5.toFixed(4)}</td>
                      <td className="px-4 py-2 text-right">{row.p3.toFixed(4)}</td>
                      <td className={`px-4 py-2 text-right font-bold ${row.diff > 0 ? 'text-emerald-800 dark:text-emerald-300' : row.diff < 0 ? 'text-rose-800 dark:text-rose-300' : 'text-muted-foreground'}`}>
                        {row.diff > 0 ? `+${row.diff.toFixed(8)}` : row.diff.toFixed(8)}
                      </td>
                      <td className="px-4 py-2 text-center font-sans text-muted-foreground">
                        {row.dataset === 'glass' ? 'Discarded under zero_method=wilcox' : `${row.sign} pair`}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="p-3 rounded-lg border border-border bg-muted/20 font-mono text-xs text-muted-foreground flex flex-wrap gap-4 justify-between">
              <div>Positive Rank Sum: <span className="font-bold text-foreground">W = 5.0</span></div>
              <div>Negative Rank Sum: <span className="font-bold text-foreground">23.0</span></div>
              <div>Raw p-value: <span className="font-bold text-foreground">0.15625</span></div>
              <div>Holm Adjusted p: <span className="font-bold text-amber-400">0.3281</span></div>
              <div>Verdict: <span className="font-bold text-amber-400">Inconclusive (No Significance)</span></div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 3: Failures */}
      {activeTab === 'failures' && (
        <div className="space-y-4">
          <div className="p-5 rounded-xl border border-border bg-card space-y-3">
            <h4 className="text-sm font-semibold text-foreground">
              Where It Fails: Diagnostic Analysis
            </h4>
            <p className="text-xs text-muted-foreground leading-relaxed">
              In 5 of the 8 validation datasets (car-evaluation, churn, wine-quality, banknote, mushroom), the Adaptive Ensemble (M5) scored slightly below the pure validation-weighted ensemble (M3). The primary causes identified in our pre-registered diagnostics:
            </p>
            <div className="space-y-2 pt-2 text-xs">
              <div className="p-3 rounded-lg border border-border bg-muted/20">
                <span className="font-bold text-foreground block mb-0.5">1. Prior Weight Distortion on Imbalanced Datasets</span>
                <span className="text-muted-foreground">On datasets like car-evaluation (imbalance ratio 26.2x) and churn, global priors overweight estimators that perform well on balanced tasks but fail on skewed class distributions.</span>
              </div>
              <div className="p-3 rounded-lg border border-border bg-muted/20">
                <span className="font-bold text-foreground block mb-0.5">2. Small-Sample SVM Calibration Artifacts</span>
                <span className="text-muted-foreground">On datasets with &lt; 500 rows (sonar, glass), Platt scaling / sigmoid calibration exhibits parameter estimation variance across 3-fold cross-validation folds, causing probability distortion on 21 of 75 conditions.</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 4: Custom Upload */}
      {activeTab === 'custom' && (
        <div className="space-y-4">
          <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
            <h4 className="text-sm font-semibold text-foreground">
              Evaluate Adaptive Ensemble on Custom CSV
            </h4>
            <p className="text-xs text-muted-foreground">
              Runs the complete stratified 60/20/20 train/val/test pipeline (test partition strictly discarded unread).
            </p>

            <form onSubmit={handleCustomUpload} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-semibold text-muted-foreground block mb-1">CSV File</label>
                  <input
                    type="file"
                    accept=".csv"
                    onChange={(e) => setCustomFile(e.target.files?.[0] || null)}
                    className="w-full text-xs"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-muted-foreground block mb-1">Target Column</label>
                  <input
                    type="text"
                    placeholder="e.g. target, class"
                    value={customTarget}
                    onChange={(e) => setCustomTarget(e.target.value)}
                    className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground"
                  />
                </div>
              </div>

              <div className="flex items-center gap-3">
                <button
                  type="submit"
                  disabled={customUploading || !customFile || !customTarget.trim()}
                  className="px-4 py-2 rounded-lg bg-primary text-primary-foreground text-xs font-semibold hover:opacity-90 disabled:opacity-50"
                >
                  {customUploading ? 'Running Pipeline...' : 'Upload & Evaluate'}
                </button>
                {customUploading && (
                  <button
                    type="button"
                    onClick={handleCancelCustomJob}
                    className="px-3 py-2 rounded-lg border border-border text-xs text-muted-foreground hover:text-foreground"
                  >
                    Cancel
                  </button>
                )}
              </div>
            </form>

            {customError && (
              <div className="p-3 rounded-lg border border-destructive/30 bg-destructive/10 text-xs text-destructive">
                {customError}
              </div>
            )}

            {customJobStatus && (
              <div className="p-4 rounded-xl border border-border bg-muted/20 space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-mono font-bold text-foreground capitalize">Status: {customJobStatus.status}</span>
                  <span className="font-mono text-muted-foreground">{customJobStatus.progress}%</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2 overflow-hidden">
                  <div className="bg-primary h-2 transition-all" style={{ width: `${customJobStatus.progress || 0}%` }} />
                </div>
                <div className="text-[11px] text-muted-foreground font-mono">{customJobStatus.message}</div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
