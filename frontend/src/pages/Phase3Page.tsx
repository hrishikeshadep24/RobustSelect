import React, { useState, useEffect, useCallback, useMemo } from 'react'
import { Link } from 'react-router-dom'
import {
  Play, RotateCcw, Download, Info, CheckCircle2, AlertTriangle,
  Lock, TrendingDown, BarChart2, Table as TableIcon, Layers, Brain,
  Sparkles, Clock, RefreshCw, XCircle, ArrowUpRight, Award, EyeOff,
  Waves, Zap, Tag, ShieldCheck, Activity, HelpCircle
} from 'lucide-react'
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { phase3Api, jobsApi } from '@/lib/api'
import { cn } from '@/lib/utils'
import { MODEL_COLORS } from './Phase2Page'

export const PERTURBATION_ICONS: Record<string, any> = {
  missing_mcar: EyeOff,
  feature_noise: Waves,
  outlier: Zap,
  label_noise: Tag,
}

export const PERTURBATION_LABELS: Record<string, string> = {
  missing_mcar: 'Missing Values (MCAR)',
  feature_noise: 'Feature Noise (Gaussian)',
  outlier: 'Outliers (Extreme)',
  label_noise: 'Label Noise (Class Flip)',
}

export default function Phase3Page() {
  const [loading, setLoading] = useState(true)
  const [status, setStatus] = useState<any>(null)
  const [rawRecords, setRawRecords] = useState<any[]>([])
  const [aggregated, setAggregated] = useState<any>(null)
  const [activeTab, setActiveTab] = useState<'overview' | 'curves' | 'friedman' | 'table'>('overview')
  const [selectedPerturbation, setSelectedPerturbation] = useState('missing_mcar')
  const [selectedDataset, setSelectedDataset] = useState('wine-quality')
  const [viewAsTable, setViewAsTable] = useState(false)
  const [runningJob, setRunningJob] = useState(false)
  const [jobProgress, setJobProgress] = useState<{ pct: number; msg: string } | null>(null)

  const loadData = useCallback(async () => {
    try {
      const [st, res, agg] = await Promise.all([
        phase3Api.getStatus(),
        phase3Api.getResults(),
        phase3Api.getAggregated(),
      ])
      setStatus(st)
      setRawRecords(res.records || [])
      setAggregated(agg)
    } catch (err) {
      console.error('Failed to load Phase 3 data:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadData()
  }, [loadData])

  // Job progress polling
  useEffect(() => {
    let interval: ReturnType<typeof setInterval>
    if (status?.active_job) {
      setRunningJob(true)
      interval = setInterval(async () => {
        try {
          const job = (await jobsApi.get(status.active_job.id)) as any
          if (job) {
            setJobProgress({ pct: job.progress, msg: job.message })
            if (job.status === 'done' || job.status === 'failed' || job.status === 'cancelled') {
              setRunningJob(false)
              setJobProgress(null)
              loadData()
            }
          }
        } catch {
          // Ignore
        }
      }, 1500)
    } else {
      setRunningJob(false)
    }
    return () => clearInterval(interval)
  }, [status?.active_job, loadData])

  const handleStartStudy = async (quick: boolean = false) => {
    try {
      setRunningJob(true)
      const res = (await phase3Api.run(quick)) as any
      setJobProgress({ pct: 0, msg: `Initiating ${quick ? 'Quick' : 'Full'} study...` })
      loadData()
    } catch (err: any) {
      alert(`Error starting study: ${err.message}`)
      setRunningJob(false)
    }
  }

  const handleCancel = async () => {
    try {
      await phase3Api.cancel()
      setJobProgress(prev => (prev ? { ...prev, msg: 'Cancelling job...' } : null))
    } catch (err: any) {
      alert(`Error cancelling job: ${err.message}`)
    }
  }

  // Filter degradation curves for selected dataset & perturbation
  const curveData = useMemo(() => {
    if (!rawRecords.length) return []
    const subset = rawRecords.filter(
      r => r.dataset === selectedDataset && r.perturbation === selectedPerturbation
    )
    if (!subset.length) return []

    // Group by severity
    const severities = Array.from(new Set(subset.map(r => r.severity))).sort((a, b) => a - b)
    const points: any[] = [{ severity: 0.0 }]
    // Add baseline zero drop
    Object.keys(MODEL_COLORS).forEach(m => {
      points[0][m] = 0.0
    })

    severities.forEach(sev => {
      const row: any = { severity: sev }
      Object.keys(MODEL_COLORS).forEach(m => {
        const matches = subset.filter(r => r.severity === sev && r.model === m)
        if (matches.length) {
          const meanDrop = matches.reduce((acc, curr) => acc + curr.abs_drop, 0) / matches.length
          row[m] = Number(meanDrop.toFixed(4))
        }
      })
      points.push(row)
    })
    return points
  }, [rawRecords, selectedDataset, selectedPerturbation])

  // Aggregate degradation per algorithm for overview
  const algorithmOverview = useMemo(() => {
    if (!aggregated?.summary_records) return []
    const summary: any[] = aggregated.summary_records
    const models = Object.keys(MODEL_COLORS)

    return models.map(m => {
      const records = summary.filter(s => s.model === m)
      const avgDrop = records.length
        ? records.reduce((acc, r) => acc + r.mean_abs_drop, 0) / records.length
        : 0
      const avgAuc = records.length
        ? records.reduce((acc, r) => acc + r.auc_deg, 0) / records.length
        : 0
      const avgStability = records.length
        ? records.reduce((acc, r) => acc + r.stability_std_drop, 0) / records.length
        : 0

      return {
        model: m,
        meanDrop: Number(avgDrop.toFixed(4)),
        aucDeg: Number(avgAuc.toFixed(4)),
        stability: Number(avgStability.toFixed(4)),
      }
    }).sort((a, b) => a.aucDeg - b.aucDeg)
  }, [aggregated])

  const friedmanSummary = useMemo(() => {
    return aggregated?.friedman_by_perturbation || {}
  }, [aggregated])

  if (loading) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-10 bg-surface-2 rounded-lg w-1/3" />
        <div className="h-32 bg-surface-2 rounded-xl" />
        <div className="h-96 bg-surface-2 rounded-xl" />
      </div>
    )
  }

  // Prerequisite barrier
  if (!status?.ready && !rawRecords.length) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground flex items-center gap-2">
            <Layers className="w-6 h-6 text-primary" /> Phase 3: Controlled Perturbation & Robustness Study
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            Evaluate algorithm performance degradation under controlled data-quality corruptions.
          </p>
        </div>

        <div className="p-8 border border-border/80 bg-surface rounded-xl flex flex-col items-center justify-center text-center space-y-4 shadow-sm">
          <div className="w-12 h-12 rounded-full bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-500">
            <Lock className="w-6 h-6" />
          </div>
          <div className="space-y-1">
            <h3 className="font-semibold text-lg text-foreground">Phase Prerequisites Not Complete</h3>
            <p className="text-sm text-muted-foreground max-w-md">
              Phase 3 requires Phase 1 configuration locking and complete Phase 2 baseline runs to compute degradation drops.
            </p>
          </div>
          <div className="flex items-center gap-3 pt-2">
            <Link
              to="/phase/2"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground font-medium text-sm hover:bg-primary/90 transition-colors"
            >
              Go to Phase 2 Benchmark <ArrowUpRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </div>
    )
  }

  const isCompleted = status?.is_complete || rawRecords.length >= 3120

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground flex items-center gap-2">
            <Layers className="w-6 h-6 text-primary" /> Phase 3: Controlled Perturbation & Robustness Study
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            Measure degradation curves, stability, and omnibus significance across 3,120 active perturbation runs.
          </p>
        </div>

        {/* Global Action Buttons */}
        <div className="flex items-center gap-2">
          {runningJob ? (
            <button
              onClick={handleCancel}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-rose-500/30 bg-rose-500/10 text-rose-500 text-xs font-medium hover:bg-rose-500/20 transition-colors"
            >
              <XCircle className="w-3.5 h-3.5" /> Cancel Job
            </button>
          ) : (
            <>
              <button
                onClick={() => handleStartStudy(true)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border bg-surface text-foreground text-xs font-medium hover:bg-surface-2 transition-colors"
              >
                <Play className="w-3.5 h-3.5 text-amber-500" /> Quick Mode
              </button>
              <button
                onClick={() => handleStartStudy(false)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-primary text-primary-foreground text-xs font-medium hover:bg-primary/90 transition-colors shadow-sm"
              >
                <RefreshCw className="w-3.5 h-3.5" /> {rawRecords.length > 0 ? 'Resume / Re-run Grid' : 'Run Full Grid (3,120)'}
              </button>
            </>
          )}

          <a
            href="/api/v1/phase3/export/csv"
            download="robustness_benchmark.csv"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border bg-surface text-foreground text-xs font-medium hover:bg-surface-2 transition-colors"
          >
            <Download className="w-3.5 h-3.5" /> CSV
          </a>
        </div>
      </div>

      {/* Live SSE Job Banner */}
      {runningJob && jobProgress && (
        <div className="p-4 border border-primary/30 bg-primary/5 rounded-xl space-y-2 animate-in fade-in">
          <div className="flex items-center justify-between text-xs font-medium">
            <span className="flex items-center gap-2 text-primary">
              <RefreshCw className="w-3.5 h-3.5 animate-spin" /> {jobProgress.msg || 'Running perturbation benchmark...'}
            </span>
            <span className="font-mono text-muted-foreground">{jobProgress.pct}%</span>
          </div>
          <div className="w-full bg-surface-2 rounded-full h-2 overflow-hidden">
            <div
              className="bg-primary h-full transition-all duration-300 ease-out"
              style={{ width: `${Math.max(5, jobProgress.pct)}%` }}
            />
          </div>
        </div>
      )}

      {/* Grid Execution Status Card */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 border border-border bg-surface rounded-xl shadow-xs">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Runs Completed</span>
            <Activity className="w-4 h-4 text-primary" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-bold font-mono text-foreground">
              {rawRecords.length.toLocaleString()}
            </span>
            <span className="text-xs text-muted-foreground font-mono">/ 3,120</span>
          </div>
          <p className="text-[11px] text-muted-foreground mt-1">
            {isCompleted ? '✓ Full experimental surface complete' : 'Checkpoint-saved & resumable'}
          </p>
        </div>

        <div className="p-4 border border-border bg-surface rounded-xl shadow-xs">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Perturbations</span>
            <Sparkles className="w-4 h-4 text-emerald-500" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono text-foreground">4 Types</div>
          <p className="text-[11px] text-muted-foreground mt-1">MCAR, Noise, Outliers, Label</p>
        </div>

        <div className="p-4 border border-border bg-surface rounded-xl shadow-xs">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Non-numeric Guard</span>
            <ShieldCheck className="w-4 h-4 text-indigo-500" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono text-foreground">2 Skipped</div>
          <p className="text-[11px] text-muted-foreground mt-1">mushroom & car-eval noise = N/A</p>
        </div>

        <div className="p-4 border border-border bg-surface rounded-xl shadow-xs">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Config Version</span>
            <CheckCircle2 className="w-4 h-4 text-primary" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono text-foreground">v1.2.0</div>
          <p className="text-[11px] text-muted-foreground mt-1">Pollution Mode = Train strictly</p>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="flex border-b border-border gap-6">
        {[
          { key: 'overview', label: 'Overview & Rankings', icon: BarChart2 },
          { key: 'curves', label: 'Degradation Curves', icon: TrendingDown },
          { key: 'friedman', label: 'Omnibus Statistical Tests', icon: Award },
          { key: 'table', label: 'Raw Run Explorer', icon: TableIcon },
        ].map(tab => {
          const Icon = tab.icon
          const isActive = activeTab === tab.key
          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key as any)}
              className={cn(
                'flex items-center gap-2 py-3 px-1 border-b-2 text-sm font-medium transition-colors',
                isActive
                  ? 'border-primary text-primary'
                  : 'border-transparent text-muted-foreground hover:text-foreground'
              )}
            >
              <Icon className="w-4 h-4" />
              {tab.label}
            </button>
          )
        })}
      </div>

      {/* TAB 1: OVERVIEW & RANKINGS */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          <div className="p-6 border border-border bg-surface rounded-xl space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-base text-foreground">Algorithm Robustness Leaderboard</h3>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Aggregated across all datasets and severities. Lower AUC degradation indicates superior robustness.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="md:col-span-2 h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={algorithmOverview} margin={{ top: 10, right: 10, left: 0, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--border))" />
                    <XAxis dataKey="model" stroke="hsl(var(--muted-foreground))" fontSize={11} interval={0} angle={-15} textAnchor="end" />
                    <YAxis stroke="hsl(var(--muted-foreground))" fontSize={11} label={{ value: 'Normalized AUC Drop', angle: -90, position: 'insideLeft', fontSize: 11 }} />
                    <Tooltip
                      contentStyle={{ backgroundColor: 'hsl(var(--surface))', borderColor: 'hsl(var(--border))', borderRadius: '8px' }}
                      formatter={(val: any) => [`${val}`, 'AUC Degradation']}
                    />
                    <Bar dataKey="aucDeg" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="space-y-3">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Summary Metrics</h4>
                <div className="divide-y divide-border/60 text-xs">
                  {algorithmOverview.map((item, idx) => (
                    <div key={item.model} className="py-2 flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="w-4 h-4 rounded-full bg-surface-2 flex items-center justify-center font-mono text-[10px]">
                          {idx + 1}
                        </span>
                        <span className="font-medium text-foreground">{item.model}</span>
                      </div>
                      <div className="font-mono text-right">
                        <div>AUC: {item.aucDeg.toFixed(4)}</div>
                        <div className="text-[10px] text-muted-foreground">Stab: {item.stability.toFixed(4)}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: DEGRADATION CURVES */}
      {activeTab === 'curves' && (
        <div className="space-y-6">
          <div className="p-6 border border-border bg-surface rounded-xl space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h3 className="font-semibold text-base text-foreground">Performance Degradation Trajectories</h3>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Macro-F1 drop (score_clean - score_perturbed) as a function of corruption severity level.
                </p>
              </div>

              {/* Dataset & Perturbation Selectors */}
              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={selectedDataset}
                  onChange={e => setSelectedDataset(e.target.value)}
                  className="px-2.5 py-1.5 rounded-lg border border-border bg-surface-2 text-xs font-medium text-foreground focus:outline-hidden"
                >
                  {['wine-quality', 'mushroom', 'churn', 'glass', 'sonar', 'optdigits', 'banknote', 'car-evaluation'].map(d => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                </select>

                <select
                  value={selectedPerturbation}
                  onChange={e => setSelectedPerturbation(e.target.value)}
                  className="px-2.5 py-1.5 rounded-lg border border-border bg-surface-2 text-xs font-medium text-foreground focus:outline-hidden"
                >
                  {Object.entries(PERTURBATION_LABELS).map(([key, label]) => (
                    <option key={key} value={key}>{label}</option>
                  ))}
                </select>
              </div>
            </div>

            {/* Degradation Chart */}
            <div className="h-80 w-full pt-4">
              {curveData.length > 1 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={curveData} margin={{ top: 10, right: 30, left: 10, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--border))" />
                    <XAxis
                      dataKey="severity"
                      stroke="hsl(var(--muted-foreground))"
                      fontSize={11}
                      label={{ value: 'Severity (s)', position: 'insideBottom', offset: -10, fontSize: 11 }}
                    />
                    <YAxis
                      stroke="hsl(var(--muted-foreground))"
                      fontSize={11}
                      label={{ value: 'Macro-F1 Absolute Drop', angle: -90, position: 'insideLeft', fontSize: 11 }}
                    />
                    <Tooltip
                      contentStyle={{ backgroundColor: 'hsl(var(--surface))', borderColor: 'hsl(var(--border))', borderRadius: '8px' }}
                    />
                    <Legend verticalAlign="top" height={36} wrapperStyle={{ fontSize: 11 }} />
                    {Object.entries(MODEL_COLORS).map(([model, color]) => (
                      <Line
                        key={model}
                        type="monotone"
                        dataKey={model}
                        stroke={color}
                        strokeWidth={2}
                        dot={{ r: 3 }}
                        activeDot={{ r: 5 }}
                      />
                    ))}
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-full flex items-center justify-center text-xs text-muted-foreground">
                  No data available for {selectedDataset} under {selectedPerturbation}. (Perturbation might be N/A).
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* TAB 3: OMNIBUS STATISTICAL TESTS */}
      {activeTab === 'friedman' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {Object.entries(friedmanSummary).map(([pert, res]: [string, any]) => {
              const Icon = PERTURBATION_ICONS[pert] || Activity
              return (
                <div key={pert} className="p-6 border border-border bg-surface rounded-xl space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <div className="p-2 rounded-lg bg-surface-2 text-primary">
                        <Icon className="w-5 h-5" />
                      </div>
                      <div>
                        <h4 className="font-semibold text-sm text-foreground">{PERTURBATION_LABELS[pert] || pert}</h4>
                        <span className="text-[11px] text-muted-foreground">
                          {res.n_blocks} blocks (dataset × severity) | {res.n_models} algorithms
                        </span>
                      </div>
                    </div>

                    {res.significant ? (
                      <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-500 border border-emerald-500/20 text-[11px] font-medium">
                        p &lt; 0.05
                      </span>
                    ) : (
                      <span className="px-2 py-0.5 rounded-full bg-surface-2 text-muted-foreground text-[11px] font-medium">
                        Not Sig.
                      </span>
                    )}
                  </div>

                  <div className="grid grid-cols-2 gap-2 text-xs font-mono p-3 bg-surface-2/50 rounded-lg">
                    <div>Chi-Square Q: <span className="font-bold text-foreground">{res.statistic ?? 'N/A'}</span></div>
                    <div>p-value: <span className="font-bold text-foreground">{res.p_value ? res.p_value.toExponential(4) : 'N/A'}</span></div>
                  </div>

                  <p className="text-xs text-muted-foreground leading-relaxed">
                    {res.interpretation}
                  </p>

                  {res.mean_ranks && (
                    <div className="space-y-1.5 pt-2 border-t border-border/60">
                      <h5 className="text-[11px] font-semibold text-muted-foreground uppercase tracking-wider">Average Ranks (Lower = More Robust)</h5>
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        {Object.entries(res.mean_ranks).map(([model, rank]: [string, any]) => (
                          <div key={model} className="flex items-center justify-between py-1 px-2 rounded bg-surface-2/40">
                            <span className="text-foreground">{model}</span>
                            <span className="font-mono font-bold text-primary">{rank.toFixed(2)}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* TAB 4: RAW RUN EXPLORER */}
      {activeTab === 'table' && (
        <div className="p-6 border border-border bg-surface rounded-xl space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-sm text-foreground">Raw Experimental Runs ({rawRecords.length.toLocaleString()})</h3>
            <span className="text-xs text-muted-foreground font-mono">results/phase3/robustness.parquet</span>
          </div>

          <div className="overflow-x-auto max-h-96 rounded-lg border border-border">
            <table className="w-full text-xs text-left border-collapse">
              <thead className="bg-surface-2 text-muted-foreground sticky top-0 border-b border-border font-medium">
                <tr>
                  <th className="py-2 px-3">Dataset</th>
                  <th className="py-2 px-3">Perturbation</th>
                  <th className="py-2 px-3">Severity</th>
                  <th className="py-2 px-3">Model</th>
                  <th className="py-2 px-3">Seed</th>
                  <th className="py-2 px-3 font-mono">Clean F1</th>
                  <th className="py-2 px-3 font-mono">Perturbed F1</th>
                  <th className="py-2 px-3 font-mono">Abs Drop</th>
                  <th className="py-2 px-3 font-mono">Rel Drop</th>
                  <th className="py-2 px-3 font-mono">Time (s)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/40 font-mono">
                {rawRecords.slice(0, 100).map((r, i) => (
                  <tr key={i} className="hover:bg-surface-2/50 transition-colors">
                    <td className="py-1.5 px-3 font-sans font-medium text-foreground">{r.dataset}</td>
                    <td className="py-1.5 px-3 font-sans text-muted-foreground">{r.perturbation}</td>
                    <td className="py-1.5 px-3">{r.severity.toFixed(2)}</td>
                    <td className="py-1.5 px-3 font-sans text-foreground">{r.model}</td>
                    <td className="py-1.5 px-3">{r.seed}</td>
                    <td className="py-1.5 px-3">{r.clean_f1.toFixed(4)}</td>
                    <td className="py-1.5 px-3">{r.perturbed_f1.toFixed(4)}</td>
                    <td className={cn('py-1.5 px-3 font-bold', r.abs_drop > 0 ? 'text-rose-500' : 'text-emerald-500')}>
                      {r.abs_drop > 0 ? `+${r.abs_drop.toFixed(4)}` : r.abs_drop.toFixed(4)}
                    </td>
                    <td className="py-1.5 px-3">{isNaN(r.rel_drop) || r.rel_drop === null ? 'N/A (flagged)' : `${(r.rel_drop * 100).toFixed(1)}%`}</td>
                    <td className="py-1.5 px-3 text-muted-foreground">{r.train_time.toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-[11px] text-muted-foreground">Showing first 100 runs. Full dataset is exportable via CSV above.</p>
        </div>
      )}

      {/* Methodology Notes Collapsible */}
      <div className="p-4 border border-border/80 bg-surface/50 rounded-xl space-y-2 text-xs text-muted-foreground">
        <div className="flex items-center gap-2 font-semibold text-foreground">
          <Info className="w-4 h-4 text-primary" /> Phase 3 Methodology & Guarantees
        </div>
        <ul className="list-disc pl-5 space-y-1 leading-relaxed">
          <li><strong>Train Pollution Only:</strong> Corruptions are injected strictly into the training split. Validation and test splits stay untouched.</li>
          <li><strong>Identical Model Exposure:</strong> All 6 model architectures receive identical perturbed training matrices per condition, validated via SHA256 input data hashes.</li>
          <li><strong>Numeric Guards:</strong> Datasets with 0 numeric features (<code>mushroom</code>, <code>car-evaluation</code>) have Gaussian noise and extreme outlier runs marked as N/A (skipped, never faked).</li>
          <li><strong>Baseline Consistency:</strong> Severity 0.0 metrics reproduce Phase 2 baseline benchmark numbers down to the last decimal.</li>
        </ul>
      </div>
    </div>
  )
}
