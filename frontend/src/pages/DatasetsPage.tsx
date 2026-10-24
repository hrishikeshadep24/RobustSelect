import React, { useEffect, useState } from 'react'
import {
  Database, Filter, Download, Search, ChevronRight, X,
  Layers, BarChart2, ShieldCheck, Info, CheckCircle2, AlertCircle
} from 'lucide-react'
import { datasetsApi } from '@/lib/api'
import { formatScore, formatPct, exportToCsv } from '@/lib/constants'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { TooltipInfo } from '@/components/common/TooltipInfo'
import type { DatasetCharacteristics } from '@/types'

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<DatasetCharacteristics[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'all' | 'kb' | 'heldout'>('all')
  const [selectedDataset, setSelectedDataset] = useState<DatasetCharacteristics | null>(null)
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    let mounted = true
    datasetsApi.getCharacteristics()
      .then((data: any) => {
        if (!mounted) return
        const list = Array.isArray(data) ? data : (data.datasets || [])
        setDatasets(list)
        if (list.length > 0) setSelectedDataset(list[0])
      })
      .catch((e: any) => {
        if (mounted) setError(e.message || 'Failed to load dataset metadata')
      })
      .finally(() => {
        if (mounted) setLoading(false)
      })
    return () => { mounted = false }
  }, [])

  const filtered = datasets.filter((d) => {
    const isHeldout = d.name === 'adult' || d.name === 'letter'
    if (activeTab === 'kb' && isHeldout) return false
    if (activeTab === 'heldout' && !isHeldout) return false
    if (searchQuery) {
      const q = searchQuery.toLowerCase()
      return d.name.toLowerCase().includes(q) || (d.domain && d.domain.toLowerCase().includes(q))
    }
    return true
  })

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Honesty Banner */}
      <HonestyBanner type="descriptive-only" />

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-border pb-5">
        <div>
          <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full text-xs font-mono bg-primary/10 text-primary border border-primary/20 mb-2">
            <span>Data Foundation · 8 KB + 2 Holdout</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-foreground">
            Datasets & Meta-Feature Profiles
          </h1>
          <p className="text-sm text-muted-foreground mt-1 max-w-3xl">
            Diverse benchmark of real-world OpenML datasets across healthcare, vision, finance, and physical sciences, with strictly isolated unseen holdouts.
          </p>
        </div>

        <button
          onClick={() => exportToCsv('datasets_characteristics', datasets)}
          disabled={datasets.length === 0}
          className="flex items-center gap-2 px-3 py-2 rounded-lg bg-secondary text-secondary-foreground text-xs font-semibold hover:bg-secondary/80 border border-border transition-all self-start sm:self-auto"
        >
          <Download size={14} />
          <span>Export Metadata CSV</span>
        </button>
      </div>

      {/* Search and Tabs */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-muted/50 border border-border">
          <button
            onClick={() => setActiveTab('all')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'all' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            All Datasets ({datasets.length})
          </button>
          <button
            onClick={() => setActiveTab('kb')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'kb' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            Knowledge Base (8)
          </button>
          <button
            onClick={() => setActiveTab('heldout')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'heldout' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            Held-Out (2)
          </button>
        </div>

        <div className="relative w-full sm:w-64">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search datasets, domains…"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-8 pr-3 py-1.5 text-xs rounded-xl bg-muted/40 border border-border text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-primary"
          />
        </div>
      </div>

      {/* Main Content Layout: Table + Detail Drawer */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Table View (2 Cols) */}
        <div className="lg:col-span-2 overflow-x-auto border border-border rounded-xl bg-card">
          <table className="w-full text-xs text-left">
            <thead className="bg-muted/40 border-b border-border text-muted-foreground font-mono uppercase text-[10px]">
              <tr>
                <th className="px-4 py-3">Dataset</th>
                <th className="px-4 py-3">Domain</th>
                <th className="px-4 py-3">Samples (N)</th>
                <th className="px-4 py-3">Features (D)</th>
                <th className="px-4 py-3">Numeric %</th>
                <th className="px-4 py-3">Imbalance Ratio</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/60">
              {loading ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-muted-foreground">
                    Loading dataset characteristics…
                  </td>
                </tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-muted-foreground">
                    No matching datasets found.
                  </td>
                </tr>
              ) : (
                filtered.map((d) => {
                  const isHeldout = d.name === 'adult' || d.name === 'letter'
                  const isSelected = selectedDataset?.name === d.name
                  return (
                    <tr
                      key={d.name}
                      onClick={() => setSelectedDataset(d)}
                      className={`cursor-pointer transition-colors ${
                        isSelected ? 'bg-primary/10' : 'hover:bg-muted/30'
                      }`}
                    >
                      <td className="px-4 py-3 font-medium text-foreground font-mono">
                        <div className="flex items-center gap-2">
                          <span className={`w-2 h-2 rounded-full ${isHeldout ? 'bg-purple-500' : 'bg-primary'}`} />
                          <span>{d.name}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-muted-foreground capitalize">{d.domain || 'tabular'}</td>
                      <td className="px-4 py-3 font-mono">{d.n_samples?.toLocaleString() ?? 'unavailable'}</td>
                      <td className="px-4 py-3 font-mono">{d.n_features ?? 'unavailable'}</td>
                      <td className="px-4 py-3 font-mono">{formatPct(d.numeric_ratio)}</td>
                      <td className="px-4 py-3 font-mono">{formatScore(d.imbalance_ratio, 2)}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase font-mono ${
                          isHeldout ? 'bg-purple-500/10 text-purple-500' : 'bg-emerald-500/10 text-emerald-500'
                        }`}>
                          {isHeldout ? 'Held-Out' : 'KB Active'}
                        </span>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Detail Drawer (1 Col) */}
        <div className="lg:col-span-1">
          {selectedDataset ? (
            <div className="p-5 rounded-xl border border-border bg-card space-y-4 sticky top-20 shadow-xs">
              <div className="flex items-center justify-between border-b border-border/60 pb-3">
                <div>
                  <h3 className="font-bold text-base text-foreground font-mono uppercase">{selectedDataset.name}</h3>
                  <div className="text-[11px] text-muted-foreground capitalize">{selectedDataset.domain || 'Tabular Benchmark'}</div>
                </div>
                <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase ${
                  selectedDataset.name === 'adult' || selectedDataset.name === 'letter'
                    ? 'bg-purple-500/10 text-purple-500'
                    : 'bg-primary/10 text-primary'
                }`}>
                  {selectedDataset.name === 'adult' || selectedDataset.name === 'letter' ? 'Holdout' : 'KB Active'}
                </span>
              </div>

              {/* Characteristics Grid */}
              <div className="grid grid-cols-2 gap-2.5 text-xs font-mono">
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Samples (N)</span>
                  <div className="font-bold text-foreground">{selectedDataset.n_samples?.toLocaleString() ?? 'unavailable'}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Features (D)</span>
                  <div className="font-bold text-foreground">{selectedDataset.n_features ?? 'unavailable'}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Numeric Ratio</span>
                  <div className="font-bold text-foreground">{formatPct(selectedDataset.numeric_ratio)}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Imbalance Ratio</span>
                  <div className="font-bold text-foreground">{formatScore(selectedDataset.imbalance_ratio, 2)}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Mean Skewness</span>
                  <div className="font-bold text-foreground">{formatScore(selectedDataset.mean_abs_skewness, 2)}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Missing %</span>
                  <div className="font-bold text-foreground">{formatPct(selectedDataset.missing_pct_overall)}</div>
                </div>
              </div>

              {/* Difficulty Proxy */}
              <div className="p-3 rounded-lg bg-muted/20 border border-border space-y-1 text-xs">
                <div className="flex items-center justify-between text-muted-foreground">
                  <span className="font-medium">Difficulty Proxy (Linear F1)</span>
                  <span className="font-mono font-bold text-foreground">
                    {formatScore(selectedDataset.difficulty_proxy_lr_f1, 3)}
                  </span>
                </div>
                <div className="text-[11px] text-muted-foreground">
                  Baseline linear separability proxy estimated on training folds.
                </div>
              </div>

              {/* Class Balance Visualizer */}
              {selectedDataset.class_distribution && (
                <div className="space-y-1.5 text-xs">
                  <span className="font-medium text-muted-foreground text-[11px] uppercase tracking-wider">Class Distribution</span>
                  <div className="space-y-1 font-mono text-[11px]">
                    {Object.entries(selectedDataset.class_distribution).map(([cls, pct]: any) => (
                      <div key={cls} className="space-y-0.5">
                        <div className="flex justify-between text-muted-foreground">
                          <span className="truncate">Class {cls}</span>
                          <span>{typeof pct === 'number' && pct <= 1 ? (pct * 100).toFixed(1) + '%' : pct}</span>
                        </div>
                        <div className="w-full h-1.5 bg-muted rounded-full overflow-hidden">
                          <div
                            className="h-full bg-primary rounded-full"
                            style={{ width: `${typeof pct === 'number' && pct <= 1 ? pct * 100 : Math.min(100, pct)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="p-8 rounded-xl border border-border bg-card text-center text-xs text-muted-foreground">
              Select a dataset to view meta-features.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
