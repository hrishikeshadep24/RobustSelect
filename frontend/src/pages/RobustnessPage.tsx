import React, { useState, useEffect, useMemo } from 'react'
import { Sliders, Activity, Filter, Download, AlertTriangle, Layers } from 'lucide-react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { phase3Api } from '@/lib/api'
import { MODEL_COLORS, getModelColor, formatPct, formatScore } from '@/lib/constants'
import { PageHeader } from '@/components/common/PageHeader'
import { StatCard } from '@/components/common/StatCard'
import { ChartCard } from '@/components/common/ChartCard'
import { DataTable } from '@/components/common/DataTable'
import { TooltipInfo } from '@/components/common/TooltipInfo'
import { Skeleton, ErrorState } from '@/components/common/StateViews'

export default function RobustnessPage() {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [records, setRecords] = useState<any[]>([])
  const [selectedDataset, setSelectedDataset] = useState<string>('wine-quality')
  const [selectedPerturbation, setSelectedPerturbation] = useState<string>('gaussian_noise')
  const [severityFilter, setSeverityFilter] = useState<number>(2)
  const [metricMode, setMetricMode] = useState<'f1' | 'rel_drop'>('f1')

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
          const firstPert = list[0].perturbation
          if (firstPert) setSelectedPerturbation(firstPert)
        }
      })
      .catch((err) => {
        if (mounted) setError(err.message || 'Failed to load perturbation records')
      })
      .finally(() => {
        if (mounted) setLoading(false)
      })
    return () => { mounted = false }
  }, [])

  // Unique datasets and perturbations
  const datasets = useMemo(() => {
    const set = new Set<string>()
    records.forEach((r) => r.dataset && set.add(r.dataset))
    return Array.from(set).sort()
  }, [records])

  const perturbations = useMemo(() => {
    const set = new Set<string>()
    records.forEach((r) => r.perturbation && set.add(r.perturbation))
    return Array.from(set).sort()
  }, [records])

  const models = useMemo(() => {
    const set = new Set<string>()
    records.forEach((r) => r.model && set.add(r.model))
    return Array.from(set)
  }, [records])

  // Degradation curve data for selectedDataset + selectedPerturbation
  // X: severity 0, 1, 2, 3, 4
  const curveData = useMemo(() => {
    const subset = records.filter(
      (r) => r.dataset === selectedDataset && r.perturbation === selectedPerturbation
    )

    // Severities present: 1, 2, 3, 4 (and severity 0 is clean_f1)
    const points: Array<Record<string, any>> = [
      { severity: 0, severityLabel: '0 (Clean)' },
      { severity: 1, severityLabel: 'Sev 1' },
      { severity: 2, severityLabel: 'Sev 2' },
      { severity: 3, severityLabel: 'Sev 3' },
      { severity: 4, severityLabel: 'Sev 4' },
    ]

    models.forEach((m) => {
      // baseline clean
      const mRows = subset.filter((r) => r.model === m)
      const cleanF1 = mRows.length > 0 ? mRows[0].clean_f1 : null
      points[0][m] = metricMode === 'f1' ? cleanF1 : 0.0

      for (let s = 1; s <= 4; s++) {
        const row = mRows.find((r) => Number(r.severity) === s)
        if (row) {
          points[s][m] =
            metricMode === 'f1'
              ? Number(row.perturbed_f1.toFixed(4))
              : Number((row.rel_drop * 100).toFixed(2))
        } else {
          points[s][m] = null
        }
      }
    })

    return points
  }, [records, selectedDataset, selectedPerturbation, models, metricMode])

  // Model comparison at the slider severity
  const severityComparison = useMemo(() => {
    const subset = records.filter(
      (r) =>
        r.dataset === selectedDataset &&
        r.perturbation === selectedPerturbation &&
        Number(r.severity) === severityFilter
    )

    return models.map((m) => {
      const match = subset.find((r) => r.model === m)
      return {
        model: m,
        clean_f1: match ? match.clean_f1 : null,
        perturbed_f1: match ? match.perturbed_f1 : null,
        rel_drop: match ? match.rel_drop : null,
        color: getModelColor(m),
      }
    }).sort((a, b) => (b.perturbed_f1 ?? 0) - (a.perturbed_f1 ?? 0))
  }, [records, selectedDataset, selectedPerturbation, severityFilter, models])

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title="Perturbation Lab" statusTag="cached" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Skeleton className="h-24" />
          <Skeleton className="h-24" />
          <Skeleton className="h-24" />
          <Skeleton className="h-24" />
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

  const mostRobust = severityComparison[0]
  const leastRobust = severityComparison[severityComparison.length - 1]

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <PageHeader
        title="Perturbation Lab"
        description="Systematic stress-testing of 6 model architectures under 6 controlled data corruptions across 4 standardized severity steps. Explore degradation curves and resilience hierarchies."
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
              Knowledge Base Dataset
            </label>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
            >
              {datasets.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-xs font-semibold text-muted-foreground block mb-1">
              Corruption Type
            </label>
            <select
              value={selectedPerturbation}
              onChange={(e) => setSelectedPerturbation(e.target.value)}
              className="w-full px-3 py-1.5 rounded-lg border border-border bg-background text-xs font-mono text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
            >
              {perturbations.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="text-xs font-semibold text-muted-foreground flex items-center gap-1">
                <span>Severity Step</span>
                <TooltipInfo definition="Severity scale from 1 (mild) to 4 (extreme) defined in experiment protocol." />
              </label>
              <span className="font-mono text-xs font-bold text-primary">
                Level {severityFilter}
              </span>
            </div>
            <input
              type="range"
              min={1}
              max={4}
              step={1}
              value={severityFilter}
              onChange={(e) => setSeverityFilter(Number(e.target.value))}
              aria-label="Severity level slider"
              className="w-full accent-primary h-2 bg-muted rounded-lg cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-muted-foreground font-mono mt-1">
              <span>1 (Mild)</span>
              <span>2 (Moderate)</span>
              <span>3 (High)</span>
              <span>4 (Extreme)</span>
            </div>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label={`Most Resilient (Sev ${severityFilter})`}
          value={mostRobust?.model ?? '—'}
          helperText={`F1: ${mostRobust?.perturbed_f1 ? mostRobust.perturbed_f1.toFixed(4) : '—'} (${mostRobust?.rel_drop ? (mostRobust.rel_drop * 100).toFixed(1) : '0'}% drop)`}
          tooltip="Estimator that retained the highest score under selected perturbation and severity"
        />
        <StatCard
          label={`Most Vulnerable (Sev ${severityFilter})`}
          value={leastRobust?.model ?? '—'}
          helperText={`F1: ${leastRobust?.perturbed_f1 ? leastRobust.perturbed_f1.toFixed(4) : '—'} (${leastRobust?.rel_drop ? (leastRobust.rel_drop * 100).toFixed(1) : '0'}% drop)`}
          tooltip="Estimator that suffered the steepest performance degradation"
        />
        <StatCard
          label="Total Cached Records"
          value={records.length}
          helperText="Available across 8 KB datasets"
        />
        <StatCard
          label="Tested Perturbations"
          value={perturbations.length}
          helperText="Noise, missingness, outliers, label noise, scaling, drift"
        />
      </div>

      {/* Degradation Chart */}
      <ChartCard
        title={`Degradation Profile: ${selectedDataset} · ${selectedPerturbation}`}
        subtitle={
          metricMode === 'f1'
            ? 'Macro-F1 progression across clean baseline (0) to extreme severity (4)'
            : 'Percentage relative drop compared to unperturbed baseline'
        }
        tooltip="Tracks how model performance drops as perturbation severity increases from 0 to 4."
        legend={
          <div className="flex flex-wrap items-center gap-3">
            {models.map((m) => (
              <span key={m} className="inline-flex items-center gap-1.5 font-medium">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: getModelColor(m) }} />
                <span>{m}</span>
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

      {/* Snapshot at Severity Table */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-foreground flex items-center gap-2">
          <span>Model Comparison at Severity Level {severityFilter}</span>
          <TooltipInfo definition="Direct side-by-side comparison of all 6 estimators at the active slider severity level." />
        </h3>

        <div className="rounded-xl border border-border overflow-hidden bg-card">
          <table className="w-full text-left border-collapse text-xs">
            <thead className="bg-muted/70 text-muted-foreground font-semibold border-b border-border">
              <tr>
                <th className="px-4 py-3">Model</th>
                <th className="px-4 py-3 text-right">Clean F1</th>
                <th className="px-4 py-3 text-right">Perturbed F1</th>
                <th className="px-4 py-3 text-right">Relative Drop (%)</th>
                <th className="px-4 py-3 text-center">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/60 font-mono">
              {severityComparison.map((row) => {
                const dropPct = row.rel_drop !== null ? row.rel_drop * 100 : null
                return (
                  <tr key={row.model} className="hover:bg-muted/30 transition-colors">
                    <td className="px-4 py-3 font-sans font-medium text-foreground">
                      <span className="inline-flex items-center gap-2">
                        <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: row.color }} />
                        <span>{row.model}</span>
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right text-muted-foreground">
                      {row.clean_f1 !== null ? row.clean_f1.toFixed(4) : '—'}
                    </td>
                    <td className="px-4 py-3 text-right font-bold text-foreground">
                      {row.perturbed_f1 !== null ? row.perturbed_f1.toFixed(4) : '—'}
                    </td>
                    <td className="px-4 py-3 text-right">
                      {dropPct !== null ? (
                        <span
                          className={`px-2 py-0.5 rounded text-[11px] font-semibold ${
                            dropPct < 5
                              ? 'bg-emerald-500/10 text-emerald-400'
                              : dropPct < 20
                              ? 'bg-amber-500/10 text-amber-400'
                              : 'bg-rose-500/10 text-rose-400'
                          }`}
                        >
                          -{dropPct.toFixed(2)}%
                        </span>
                      ) : (
                        '—'
                      )}
                    </td>
                    <td className="px-4 py-3 text-center font-sans">
                      {dropPct !== null && dropPct < 5 ? (
                        <span className="text-emerald-400 text-[11px] font-medium">Robust</span>
                      ) : dropPct !== null && dropPct < 20 ? (
                        <span className="text-amber-400 text-[11px] font-medium">Moderate</span>
                      ) : (
                        <span className="text-rose-400 text-[11px] font-medium">Degraded</span>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
