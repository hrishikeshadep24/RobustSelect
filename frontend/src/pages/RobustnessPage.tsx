import React, { useState, useEffect, useMemo, useRef } from 'react'
import { Sliders, Activity, Filter, Download, AlertTriangle, Layers, Info, CheckCircle2, Play, X, Loader2 } from 'lucide-react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { phase3Api, userDatasetsApi } from '@/lib/api'
import { useAppStore } from '@/store'
import { MODEL_COLORS, MODEL_NAMES, getModelColor, formatPct, formatScore } from '@/lib/constants'
import { PageHeader } from '@/components/common/PageHeader'
import { StatCard } from '@/components/common/StatCard'
import { ChartCard } from '@/components/common/ChartCard'
import { TooltipInfo } from '@/components/common/TooltipInfo'
import { Skeleton, ErrorState } from '@/components/common/StateViews'

const PERTURBATION_OPTIONS = [
  { id: 'missing_mcar', label: 'Missing Values (MCAR)', desc: 'Random feature masking with median/mode imputation' },
  { id: 'feature_noise', label: 'Gaussian Feature Noise', desc: 'Zero-mean additive noise scaled by feature std' },
  { id: 'outlier', label: 'Extreme Outliers', desc: 'Injection of ±5σ extreme outlier values' },
  { id: 'label_noise', label: 'Label Noise', desc: 'Random class flip corruption (5%, 10%, 20%)' },
]

export default function RobustnessPage() {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [records, setRecords] = useState<any[]>([])
  const [selectedDataset, setSelectedDataset] = useState<string>('wine-quality')
  const [selectedPerturbation, setSelectedPerturbation] = useState<string>('missing_mcar')
  const [severityFilter, setSeverityFilter] = useState<number>(0.10)
  const [metricMode, setMetricMode] = useState<'f1' | 'rel_drop'>('f1')

  // User Datasets
  const { userDatasets, addUserDataset } = useAppStore()
  const [runningTest, setRunningTest] = useState(false)
  const [runProgress, setRunProgress] = useState(0)
  const [runEta, setRunEta] = useState(3)
  const abortRef = useRef<boolean>(false)

  useEffect(() => {
    let mounted = true
    phase3Api.getResults()
      .then((res: any) => {
        if (!mounted) return
        const list = res.records || []
        setRecords(list)
        if (list.length > 0) {
          const firstDs = list[0].dataset
          if (firstDs) setSelectedDataset(firstDs)
        }
      })
      .catch((err) => {
        if (!mounted) return
        setError(err.message || 'Failed to load perturbation records')
      })
      .finally(() => {
        if (mounted) setLoading(false)
      })
    return () => { mounted = false }
  }, [])

  // Datasets from records
  const datasets = useMemo(() => {
    const set = new Set<string>()
    records.forEach((r) => r.dataset && set.add(r.dataset))
    return Array.from(set).sort()
  }, [records])

  const models = useMemo(() => {
    const set = new Set<string>()
    records.forEach((r) => r.model && set.add(r.model))
    if (set.size === 0) {
      return ['decision_tree', 'knn', 'logistic_regression', 'random_forest', 'svm_rbf', 'xgboost']
    }
    return Array.from(set).sort()
  }, [records])

  const isUserDataset = selectedDataset.startsWith('user:')
  const currentUserId = isUserDataset ? selectedDataset.replace('user:', '') : null
  const currentUserDataset = isUserDataset ? userDatasets.find((u) => u.id === currentUserId) : null
  const activeRecords = isUserDataset ? (currentUserDataset?.robustness_records || []) : records
  const hasUserRecords = isUserDataset ? (currentUserDataset?.robustness_records && currentUserDataset.robustness_records.length > 0) : true

  const handleRunUserRobustness = async () => {
    if (!currentUserId || !currentUserDataset) return
    setRunningTest(true)
    setRunProgress(10)
    setRunEta(3)
    abortRef.current = false

    const interval = setInterval(() => {
      setRunProgress((prev) => {
        if (prev >= 85) return prev
        return prev + 15
      })
      setRunEta((prev) => (prev > 1 ? prev - 1 : 1))
    }, 500)

    try {
      const res = await userDatasetsApi.runRobustness(currentUserId)
      if (abortRef.current) return
      setRunProgress(100)
      if (res && res.records) {
        addUserDataset({
          ...currentUserDataset,
          robustness_records: res.records,
        })
      }
    } catch (err: any) {
      if (!abortRef.current) {
        alert(err.message || 'Robustness test failed')
      }
    } finally {
      clearInterval(interval)
      setRunningTest(false)
      setRunProgress(0)
    }
  }

  const handleCancelRun = () => {
    abortRef.current = true
    setRunningTest(false)
    setRunProgress(0)
  }

  // Is categorical-only dataset
  const isCategorical = selectedDataset === 'mushroom' || selectedDataset === 'car-evaluation'
  const isApplicable = !(isCategorical && (selectedPerturbation === 'feature_noise' || selectedPerturbation === 'outlier'))

  // Available severities for current perturbation
  const availableSeverities = useMemo(() => {
    if (selectedPerturbation === 'label_noise') {
      return [0.05, 0.10, 0.20]
    }
    return [0.05, 0.10, 0.20, 0.30]
  }, [selectedPerturbation])

  // Clamp severity if label_noise has no 30%
  useEffect(() => {
    if (selectedPerturbation === 'label_noise' && severityFilter > 0.20) {
      setSeverityFilter(0.20)
    }
  }, [selectedPerturbation, severityFilter])

  // Degradation curve points: clean (0%), 5%, 10%, 20%, 30%
  const curveData = useMemo(() => {
    if (!isApplicable || (isUserDataset && !hasUserRecords)) return []
    const targetDatasetName = isUserDataset ? currentUserId : selectedDataset
    const subset = activeRecords.filter(
      (r: any) => r.dataset === targetDatasetName && r.perturbation === selectedPerturbation
    )

    const severities = [0.0, ...availableSeverities]
    return severities.map((sev) => {
      const pt: Record<string, any> = {
        severity: sev,
        severityLabel: sev === 0 ? '0% (Clean)' : `${(sev * 100).toFixed(0)}%`,
      }

      models.forEach((m) => {
        const mRows = subset.filter((r: any) => r.model === m)
        if (sev === 0) {
          const cleanF1 = mRows.length > 0 ? mRows[0].clean_f1 : null
          pt[m] = metricMode === 'f1' ? cleanF1 : 0.0
        } else {
          // Average across seeds for this severity
          const matches = mRows.filter((r: any) => Math.abs(Number(r.severity) - sev) < 0.001)
          if (matches.length > 0) {
            const avgPertF1 = matches.reduce((acc: number, r: any) => acc + (r.perturbed_f1 ?? 0), 0) / matches.length
            const avgRelDrop = matches.reduce((acc: number, r: any) => acc + (r.rel_drop ?? 0), 0) / matches.length
            pt[m] = metricMode === 'f1' ? Number(avgPertF1.toFixed(4)) : Number((avgRelDrop * 100).toFixed(2))
          } else {
            pt[m] = null
          }
        }
      })
      return pt
    })
  }, [activeRecords, selectedDataset, selectedPerturbation, models, metricMode, availableSeverities, isApplicable, isUserDataset, hasUserRecords, currentUserId])

  // Snapshot table at chosen severityFilter
  const severityComparison = useMemo(() => {
    if (!isApplicable || (isUserDataset && !hasUserRecords)) return []
    const targetDatasetName = isUserDataset ? currentUserId : selectedDataset
    const subset = activeRecords.filter(
      (r: any) =>
        r.dataset === targetDatasetName &&
        r.perturbation === selectedPerturbation &&
        Math.abs(Number(r.severity) - severityFilter) < 0.001
    )

    const list = models.map((m) => {
      const mRows = subset.filter((r: any) => r.model === m)
      let clean_f1: number | null = null
      let perturbed_f1: number | null = null
      let rel_drop: number | null = null

      if (mRows.length > 0) {
        clean_f1 = mRows[0].clean_f1
        perturbed_f1 = mRows.reduce((acc: number, r: any) => acc + (r.perturbed_f1 ?? 0), 0) / mRows.length
        rel_drop = mRows.reduce((acc: number, r: any) => acc + (r.rel_drop ?? 0), 0) / mRows.length
      }

      return {
        model: m,
        color: getModelColor(m),
        clean_f1,
        perturbed_f1,
        rel_drop,
      }
    })

    // Sort by perturbed_f1 descending
    list.sort((a, b) => (b.perturbed_f1 ?? 0) - (a.perturbed_f1 ?? 0))

    // Assign rank 1 to 6
    return list.map((item, idx) => ({
      ...item,
      rank: item.perturbed_f1 !== null ? idx + 1 : 'N/A',
    }))
  }, [activeRecords, selectedDataset, selectedPerturbation, severityFilter, models, isApplicable, isUserDataset, hasUserRecords, currentUserId])

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title="Perturbation Lab" statusTag="cached" />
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
        <PageHeader title="Perturbation Lab" statusTag="cached" />
        <ErrorState message={error} onRetry={() => window.location.reload()} />
      </div>
    )
  }

  const validComparison = severityComparison.filter(s => s.perturbed_f1 !== null)
  const mostRobust = validComparison.length > 0 ? validComparison[0] : null
  const leastRobust = validComparison.length > 0 ? validComparison[validComparison.length - 1] : null

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <PageHeader
        title="Perturbation Lab"
        description="Systematic stress-testing of 6 model architectures under 4 controlled data corruptions across standardized severity tiers (5%, 10%, 20%, 30%). Explore empirical degradation curves and resilience hierarchies."
        statusTag="cached"
        breadcrumbs={[{ label: 'Home', href: '/' }, { label: 'Perturbation Lab' }]}
        actions={
          <div className="flex items-center gap-2">
            <div className="flex rounded-lg border border-border bg-card p-1">
              <button
                onClick={() => setMetricMode('f1')}
                className={`px-2.5 py-1 text-xs rounded-md font-medium transition-colors ${
                  metricMode === 'f1'
                    ? 'bg-primary text-primary-foreground shadow-xs'
                    : 'text-muted-foreground hover:text-foreground'
                }`}
              >
                Macro F1
              </button>
              <button
                onClick={() => setMetricMode('rel_drop')}
                className={`px-2.5 py-1 text-xs rounded-md font-medium transition-colors ${
                  metricMode === 'rel_drop'
                    ? 'bg-primary text-primary-foreground shadow-xs'
                    : 'text-muted-foreground hover:text-foreground'
                }`}
              >
                Relative Drop (%)
              </button>
            </div>
          </div>
        }
      />

      {/* Selectors Bar */}
      <div className="p-4 rounded-xl border border-border bg-card space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 items-center">
          <div>
            <label className="text-xs font-semibold text-muted-foreground block mb-1">
              Dataset
            </label>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              aria-label="Dataset"
              className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
            >
              <optgroup label="Knowledge Base Datasets">
                {datasets.map((d) => (
                  <option key={d} value={d}>
                    {d} {d === 'mushroom' || d === 'car-evaluation' ? '(categorical)' : ''}
                  </option>
                ))}
              </optgroup>
              {userDatasets.length > 0 && (
                <optgroup label="My datasets">
                  {userDatasets.map((ud) => (
                    <option key={ud.id} value={`user:${ud.id}`}>
                      {ud.name || ud.id} (uploaded)
                    </option>
                  ))}
                </optgroup>
              )}
            </select>
          </div>

          <div>
            <label className="text-xs font-semibold text-muted-foreground block mb-1">
              Corruption Type (4 Types)
            </label>
            <select
              value={selectedPerturbation}
              onChange={(e) => setSelectedPerturbation(e.target.value)}
              aria-label="Corruption Type"
              className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
            >
              {PERTURBATION_OPTIONS.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="text-xs font-semibold text-muted-foreground flex items-center gap-1">
                <span>Corruption Severity</span>
                <TooltipInfo definition="Real percentage scale defined in experimental protocol. Label noise is evaluated up to 20%." />
              </label>
              <span className="font-mono text-xs font-bold text-primary">
                {(severityFilter * 100).toFixed(0)}%
              </span>
            </div>
            <div className="flex items-center gap-2">
              {availableSeverities.map((sev) => (
                <button
                  key={sev}
                  type="button"
                  onClick={() => setSeverityFilter(sev)}
                  className={`flex-1 py-1.5 rounded-lg text-xs font-mono font-semibold transition-all ${
                    Math.abs(severityFilter - sev) < 0.001
                      ? 'bg-primary text-primary-foreground shadow-xs'
                      : 'bg-muted/40 text-muted-foreground hover:bg-muted hover:text-foreground'
                  }`}
                >
                  {(sev * 100).toFixed(0)}%
                </button>
              ))}
            </div>
            {selectedPerturbation === 'label_noise' && (
              <p className="text-[10px] text-muted-foreground mt-1">
                Note: Label noise omits 30% severity to preserve minimum class separability.
              </p>
            )}
          </div>
        </div>
      </div>

      {/* User Dataset Runner Card */}
      {isUserDataset && !hasUserRecords && (
        <div className="p-6 rounded-2xl border border-primary/30 bg-primary/5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-sm font-bold text-foreground">
                  Robustness Stress-Test: {currentUserDataset?.name || currentUserId}
                </h3>
                <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-500/10 text-amber-700 dark:text-amber-300 border border-amber-500/20">
                  uploaded, 1 seed, not part of the study
                </span>
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                Evaluate all 6 estimator architectures across 4 standardized corruptions on the 20% validation split (seed 42). Test split is sealed and never read.
              </p>
            </div>
          </div>

          {!runningTest ? (
            <button
              onClick={handleRunUserRobustness}
              className="px-4 py-2 rounded-lg bg-primary text-primary-foreground text-xs font-bold flex items-center gap-2 hover:bg-primary/90 transition-colors shadow-sm"
            >
              <Play size={14} />
              Run robustness test on this dataset
            </button>
          ) : (
            <div className="space-y-2 p-4 rounded-xl border border-primary/20 bg-background/50">
              <div className="flex items-center justify-between text-xs font-medium text-foreground">
                <span className="flex items-center gap-2">
                  <Loader2 size={14} className="animate-spin text-primary" />
                  Running 6 models × 4 perturbations (1 seed, validation split)...
                </span>
                <span className="font-mono text-muted-foreground">ETA ~{runEta}s ({runProgress}%)</span>
              </div>
              <div className="w-full bg-border h-2 rounded-full overflow-hidden">
                <div
                  className="bg-primary h-full transition-all duration-300 rounded-full"
                  style={{ width: `${runProgress}%` }}
                />
              </div>
              <div className="flex justify-end pt-1">
                <button
                  onClick={handleCancelRun}
                  className="px-2.5 py-1 text-[11px] font-medium rounded border border-border text-muted-foreground hover:text-foreground hover:bg-muted transition-colors flex items-center gap-1"
                >
                  <X size={12} />
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Categorical-only Guard Message */}
      {!isApplicable && (
        <div className="p-4 rounded-xl border border-amber-500/30 bg-amber-500/10 text-xs text-amber-600 dark:text-amber-400 space-y-1">
          <div className="font-bold flex items-center gap-1.5">
            <AlertTriangle size={15} />
            <span>Perturbation Not Applicable (N/A)</span>
          </div>
          <p>
            <strong>{selectedDataset}</strong> contains 0 continuous numeric features (it is purely categorical).
            Continuous Gaussian feature noise and outlier injections cannot be applied to non-numeric attributes.
            Please select <em>Missing Values (MCAR)</em> or <em>Label Noise</em> to view applicable stress tests for this dataset.
          </p>
        </div>
      )}

      {/* KPI Cards */}
      {isApplicable && hasUserRecords && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            label={`Most Resilient (${(severityFilter * 100).toFixed(0)}% Sev)`}
            value={mostRobust?.model ? (MODEL_NAMES[mostRobust.model as keyof typeof MODEL_NAMES] || mostRobust.model) : 'N/A'}
            helperText={mostRobust ? `F1: ${mostRobust.perturbed_f1 ? mostRobust.perturbed_f1.toFixed(3) : 'N/A'} (${mostRobust.rel_drop ? (mostRobust.rel_drop * 100).toFixed(1) : '0'}% drop)` : undefined}
            tooltip="Estimator that retained the highest validation Macro-F1 under this perturbation and severity"
          />
          <StatCard
            label={`Most Vulnerable (${(severityFilter * 100).toFixed(0)}% Sev)`}
            value={leastRobust?.model ? (MODEL_NAMES[leastRobust.model as keyof typeof MODEL_NAMES] || leastRobust.model) : 'N/A'}
            helperText={leastRobust ? `F1: ${leastRobust.perturbed_f1 ? leastRobust.perturbed_f1.toFixed(3) : 'N/A'} (${leastRobust.rel_drop ? (leastRobust.rel_drop * 100).toFixed(1) : '0'}% drop)` : undefined}
            tooltip="Estimator that suffered the steepest performance degradation"
          />
          <StatCard
            label="Total Evaluation Runs"
            value={isUserDataset ? "24" : "3,120"}
            helperText={isUserDataset ? "6 models × 4 corruptions × 1 seed" : "6 models × 104 conditions × 5 seeds"}
          />
          <StatCard
            label="Controlled Perturbations"
            value="4 Types"
            helperText="MCAR, Gaussian noise, outliers, label noise"
          />
        </div>
      )}

      {/* Degradation Chart */}
      {isApplicable && hasUserRecords && (
        <ChartCard
          title={`Degradation Profile: ${isUserDataset ? (currentUserDataset?.name || currentUserId) : selectedDataset} · ${selectedPerturbation}`}
          actions={
            isUserDataset ? (
              <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-500/10 text-amber-700 dark:text-amber-300 border border-amber-500/20">
                uploaded, 1 seed, not part of the study
              </span>
            ) : undefined
          }
          subtitle={
            metricMode === 'f1'
              ? 'Macro-F1 progression across clean baseline (0%) to extreme severity'
              : 'Percentage relative drop compared to unperturbed baseline'
          }
          tooltip="Tracks how model performance drops as perturbation severity increases from 0% baseline."
          legend={
            <div className="flex flex-wrap items-center gap-3">
              {models.map((m) => (
                <span key={m} className="inline-flex items-center gap-1.5 font-medium text-xs">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: getModelColor(m) }} />
                  <span>{MODEL_NAMES[m as keyof typeof MODEL_NAMES] || m}</span>
                </span>
              ))}
            </div>
          }
          csvData={curveData}
          csvFilename={`degradation-${selectedDataset}-${selectedPerturbation}.csv`}
        >
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={curveData} margin={{ top: 20, right: 30, left: 10, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
                <XAxis dataKey="severityLabel" stroke="hsl(var(--muted-foreground))" fontSize={11} />
                <YAxis
                  stroke="hsl(var(--muted-foreground))"
                  fontSize={11}
                  domain={metricMode === 'f1' ? [0, 1] : [0, 'auto']}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'hsl(var(--popover))',
                    borderColor: 'hsl(var(--border))',
                    color: 'hsl(var(--popover-foreground))',
                    fontSize: '12px',
                    borderRadius: '8px',
                  }}
                />
                {models.map((m) => (
                  <Line
                    key={m}
                    type="monotone"
                    dataKey={m}
                    name={MODEL_NAMES[m as keyof typeof MODEL_NAMES] || m}
                    stroke={getModelColor(m)}
                    strokeWidth={2}
                    dot={{ r: 4, fill: getModelColor(m) }}
                    activeDot={{ r: 6 }}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      )}

      {/* Snapshot at Severity Table */}
      {isApplicable && hasUserRecords && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-foreground flex items-center gap-2">
              <span>Model Hierarchy at {(severityFilter * 100).toFixed(0)}% Severity</span>
              {isUserDataset && (
                <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-500/10 text-amber-700 dark:text-amber-300 border border-amber-500/20">
                  uploaded, 1 seed, not part of the study
                </span>
              )}
              <TooltipInfo definition="Empirically computed metrics across all seeds at the active slider severity level." />
            </h3>
          </div>

          <div className="rounded-xl border border-border overflow-hidden bg-card">
            <table className="w-full text-left border-collapse text-xs">
              <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
                <tr>
                  <th className="px-4 py-3">Rank</th>
                  <th className="px-4 py-3">Model</th>
                  <th className="px-4 py-3 text-right">Clean Macro-F1</th>
                  <th className="px-4 py-3 text-right">Perturbed Macro-F1</th>
                  <th className="px-4 py-3 text-right">Relative Drop (%)</th>
                  <th className="px-4 py-3 text-center">Resilience Tier</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/60 font-mono">
                {severityComparison.map((row) => {
                  const dropPct = row.rel_drop !== null ? row.rel_drop * 100 : null
                  return (
                    <tr key={row.model} className="hover:bg-muted/30 transition-colors">
                      <td className="px-4 py-3 font-bold text-foreground">
                        #{row.rank}
                      </td>
                      <td className="px-4 py-3 font-sans font-medium text-foreground">
                        <span className="inline-flex items-center gap-2">
                          <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: row.color }} />
                          <span>{MODEL_NAMES[row.model as keyof typeof MODEL_NAMES] || row.model}</span>
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right text-muted-foreground">
                        {row.clean_f1 !== null ? formatScore(row.clean_f1, 4) : 'N/A'}
                      </td>
                      <td className="px-4 py-3 text-right font-bold text-foreground">
                        {row.perturbed_f1 !== null ? formatScore(row.perturbed_f1, 4) : 'N/A'}
                      </td>
                      <td className="px-4 py-3 text-right">
                        {dropPct !== null ? (
                          <span
                            className={`px-2 py-0.5 rounded text-[11px] font-semibold ${
                              dropPct < 5
                                ? 'bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 font-bold'
                                : dropPct < 20
                                ? 'bg-amber-500/10 text-amber-800 dark:text-amber-300 font-bold'
                                : 'bg-rose-500/10 text-rose-800 dark:text-rose-300 font-bold'
                            }`}
                          >
                            -{dropPct.toFixed(2)}%
                          </span>
                        ) : (
                          'N/A'
                        )}
                      </td>
                      <td className="px-4 py-3 text-center font-sans">
                        {dropPct !== null && dropPct < 5 ? (
                          <span className="text-emerald-800 dark:text-emerald-300 text-[11px] font-semibold">Robust</span>
                        ) : dropPct !== null && dropPct < 20 ? (
                          <span className="text-amber-800 dark:text-amber-300 text-[11px] font-semibold">Moderate</span>
                        ) : dropPct !== null ? (
                          <span className="text-rose-800 dark:text-rose-300 text-[11px] font-semibold">Degraded</span>
                        ) : (
                          'N/A'
                        )}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
