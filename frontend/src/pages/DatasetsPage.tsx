import React, { useEffect, useState } from 'react'
import {
  Database, Filter, Download, Search, ChevronRight, X,
  Layers, BarChart2, ShieldCheck, Info, CheckCircle2, AlertCircle
} from 'lucide-react'
import { datasetsApi } from '@/lib/api'
import { useAppStore } from '@/store'
import { formatScore, formatPct, exportToCsv } from '@/lib/constants'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { TooltipInfo } from '@/components/common/TooltipInfo'
import type { DatasetCharacteristics, SelectionResult, RankedCandidate } from '@/types'

interface DatasetWithSelection extends Partial<DatasetCharacteristics> {
  name: string
  status: 'In knowledge base' | 'Held-out (Unseen)' | 'Not selected' | 'Uploaded (not in knowledge base)'
  dropReason?: string
  nearestNeighbor?: string | null
  nearestDistance?: number | null
  isUserUpload?: boolean
  userDatasetId?: string
}

export default function DatasetsPage() {
  const { userDatasets } = useAppStore()
  const [datasets, setDatasets] = useState<DatasetWithSelection[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'all' | 'selected' | 'heldout' | 'not_selected' | 'my_datasets'>('all')
  const [selectedDataset, setSelectedDataset] = useState<DatasetWithSelection | null>(null)
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    let mounted = true
    Promise.all([
      datasetsApi.getCharacteristics(),
      datasetsApi.getSelection(),
    ])
      .then(([charsData, selData]: [any, any]) => {
        if (!mounted) return
        const charList: DatasetCharacteristics[] = Array.isArray(charsData) ? charsData : (charsData.datasets || [])
        const charMap = new Map<string, DatasetCharacteristics>()
        charList.forEach(c => charMap.set(c.name, c))

        const sel: SelectionResult = selData
        const kbSet = new Set(sel.knowledge_base || [])
        const unseenSet = new Set(sel.unseen || [])
        const rankedMap = new Map<string, RankedCandidate>()
        ;(sel.ranked_candidates || []).forEach(r => rankedMap.set(r.name, r))

        // Build unified list from ranked_candidates (or charList)
        const allNames = Array.from(new Set([
          ...(sel.ranked_candidates || []).map(r => r.name),
          ...charList.map(c => c.name)
        ]))

        const unified: DatasetWithSelection[] = allNames.map(name => {
          const char = charMap.get(name) || {}
          const ranked = rankedMap.get(name)
          let status: DatasetWithSelection['status'] = 'Not selected'
          if (kbSet.has(name)) {
            status = 'In knowledge base'
          } else if (unseenSet.has(name)) {
            status = 'Held-out (Unseen)'
          }

          return {
            ...char,
            name,
            status,
            dropReason: ranked && !ranked.kept ? ranked.reason : undefined,
            nearestNeighbor: ranked?.nearest_kept_neighbor,
            nearestDistance: ranked?.nearest_distance,
          }
        })

        // Sort: KB first, then Held-out, then Not selected
        unified.sort((a, b) => {
          const order = { 'In knowledge base': 1, 'Held-out (Unseen)': 2, 'Not selected': 3, 'Uploaded (not in knowledge base)': 4 }
          if (order[a.status] !== order[b.status]) {
            return order[a.status] - order[b.status]
          }
          return a.name.localeCompare(b.name)
        })

        setDatasets(unified)
        if (unified.length > 0) setSelectedDataset(unified[0])
      })
      .catch((e: any) => {
        if (!mounted) return
        setError(e.message || 'Failed to load dataset metadata')
      })
      .finally(() => {
        if (mounted) setLoading(false)
      })
    return () => { mounted = false }
  }, [])

  // Map user uploads
  const userMapped: DatasetWithSelection[] = (userDatasets || []).map((u: any) => ({
    name: u.name,
    status: 'Uploaded (not in knowledge base)',
    n_samples: u.meta_features?.n_samples ?? u.n_rows,
    n_features: u.meta_features?.n_features ?? u.n_cols,
    n_classes: u.classes?.length ?? 2,
    numeric_ratio: u.meta_features?.numeric_ratio ?? 1.0,
    missing_pct: u.meta_features?.missing_pct_overall ?? 0.0,
    imbalance_ratio: u.meta_features?.imbalance_ratio ?? 1.0,
    mean_skew: u.meta_features?.mean_abs_skewness ?? 0.0,
    mean_kurtosis: u.meta_features?.mean_kurtosis ?? 0.0,
    difficulty_proxy: u.meta_features?.difficulty_proxy ?? 0.0,
    domain: 'User Upload (Isolated Workspace)',
    isUserUpload: true,
    userDatasetId: u.id,
  }))

  const allCombined = [...datasets, ...userMapped]

  const countSelected = datasets.filter(d => d.status === 'In knowledge base').length
  const countHeldout = datasets.filter(d => d.status === 'Held-out (Unseen)').length
  const countNotSelected = datasets.filter(d => d.status === 'Not selected').length
  const countMyDatasets = userMapped.length
  const countAll = allCombined.length

  const filtered = allCombined.filter((d) => {
    if (activeTab === 'selected' && d.status !== 'In knowledge base') return false
    if (activeTab === 'heldout' && d.status !== 'Held-out (Unseen)') return false
    if (activeTab === 'not_selected' && d.status !== 'Not selected') return false
    if (activeTab === 'my_datasets' && d.status !== 'Uploaded (not in knowledge base)') return false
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
            <span>Data Foundation · 8 KB + 2 Holdout + 10 Candidates</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-foreground">
            Datasets & Meta-Feature Profiles
          </h1>
          <p className="text-sm text-muted-foreground mt-1 max-w-3xl">
            Controlled candidate pool selected via greedy diversity coverage. 8 datasets form the Knowledge Base, 2 are strictly held-out unseen test sets, and 10 were dropped with recorded justifications.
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
        <div className="flex flex-wrap items-center gap-1.5 p-1 rounded-xl bg-muted/50 border border-border">
          <button
            onClick={() => setActiveTab('all')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'all' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            All candidates ({countAll})
          </button>
          <button
            onClick={() => setActiveTab('selected')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'selected' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            Selected ({countSelected})
          </button>
          <button
            onClick={() => setActiveTab('heldout')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'heldout' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            Held-out ({countHeldout})
          </button>
          <button
            onClick={() => setActiveTab('not_selected')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'not_selected' ? 'bg-card text-foreground shadow-xs' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            Not selected ({countNotSelected})
          </button>
          <button
            onClick={() => setActiveTab('my_datasets')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              activeTab === 'my_datasets' ? 'bg-card text-primary shadow-xs border border-primary/20' : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            My datasets ({countMyDatasets})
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
        <div className="lg:col-span-2 overflow-x-auto border border-border rounded-xl bg-card" tabIndex={0} role="region" aria-label="Datasets table">
          <table className="w-full text-xs text-left">
            <thead className="bg-muted/40 border-b border-border text-muted-foreground font-mono uppercase text-[10px]">
              <tr>
                <th className="px-4 py-3">Dataset</th>
                <th className="px-4 py-3">Domain</th>
                <th className="px-4 py-3">Samples (N)</th>
                <th className="px-4 py-3">Features (D)</th>
                <th className="px-4 py-3">Numeric %</th>
                <th className="px-4 py-3">Status</th>
                {activeTab === 'not_selected' && <th className="px-4 py-3">Drop Reason</th>}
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
                  const isSelected = selectedDataset?.name === d.name
                  let badgeColor = 'bg-slate-500/10 text-slate-800 dark:text-slate-200'
                  let dotColor = 'bg-slate-500'
                  if (d.status === 'In knowledge base') {
                    badgeColor = 'bg-emerald-500/10 text-emerald-800 dark:text-emerald-300'
                    dotColor = 'bg-emerald-500'
                  } else if (d.status === 'Held-out (Unseen)') {
                    badgeColor = 'bg-purple-500/10 text-purple-800 dark:text-purple-300'
                    dotColor = 'bg-purple-500'
                  } else if (d.status === 'Uploaded (not in knowledge base)') {
                    badgeColor = 'bg-blue-500/10 text-blue-800 dark:text-blue-300 border border-blue-500/20'
                    dotColor = 'bg-blue-500'
                  }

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
                          <span className={`w-2 h-2 rounded-full ${dotColor}`} />
                          <span>{d.name}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-muted-foreground capitalize">{d.domain || 'tabular'}</td>
                      <td className="px-4 py-3 font-mono">{d.n_samples?.toLocaleString() ?? 'N/A'}</td>
                      <td className="px-4 py-3 font-mono">{d.n_features ?? 'N/A'}</td>
                      <td className="px-4 py-3 font-mono">{d.numeric_ratio != null ? formatPct(d.numeric_ratio) : 'N/A'}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase font-mono ${badgeColor}`}>
                          {d.status}
                        </span>
                      </td>
                      {activeTab === 'not_selected' && (
                        <td className="px-4 py-3 text-[11px] text-muted-foreground max-w-xs truncate" title={d.dropReason}>
                          {d.dropReason || 'Redundant coverage'}
                        </td>
                      )}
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
                  selectedDataset.status === 'In knowledge base'
                    ? 'bg-emerald-500/10 text-emerald-800 dark:text-emerald-300'
                    : selectedDataset.status === 'Held-out (Unseen)'
                    ? 'bg-purple-500/10 text-purple-800 dark:text-purple-300'
                    : 'bg-slate-500/10 text-slate-800 dark:text-slate-200'
                }`}>
                  {selectedDataset.status}
                </span>
              </div>

              {/* Drop reason if not selected */}
              {selectedDataset.status === 'Not selected' && selectedDataset.dropReason && (
                <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/20 text-xs text-amber-600 dark:text-amber-400 space-y-1">
                  <div className="font-semibold flex items-center gap-1.5">
                    <AlertCircle size={14} />
                    <span>Selection Decision</span>
                  </div>
                  <p className="text-[11px] leading-relaxed">{selectedDataset.dropReason}</p>
                  {selectedDataset.nearestNeighbor && (
                    <div className="text-[10px] text-muted-foreground font-mono pt-1">
                      Nearest kept: {selectedDataset.nearestNeighbor} (dist: {selectedDataset.nearestDistance?.toFixed(2)})
                    </div>
                  )}
                </div>
              )}

              {/* Characteristics Grid */}
              <div className="grid grid-cols-2 gap-2.5 text-xs font-mono">
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Samples (N)</span>
                  <div className="font-bold text-foreground">{selectedDataset.n_samples?.toLocaleString() ?? 'N/A'}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Features (D)</span>
                  <div className="font-bold text-foreground">{selectedDataset.n_features ?? 'N/A'}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Numeric Ratio</span>
                  <div className="font-bold text-foreground">{selectedDataset.numeric_ratio != null ? formatPct(selectedDataset.numeric_ratio) : 'N/A'}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Imbalance Ratio</span>
                  <div className="font-bold text-foreground">{selectedDataset.imbalance_ratio != null ? formatScore(selectedDataset.imbalance_ratio, 2) : 'N/A'}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Mean Skewness</span>
                  <div className="font-bold text-foreground">{selectedDataset.mean_abs_skewness != null ? formatScore(selectedDataset.mean_abs_skewness, 2) : 'N/A'}</div>
                </div>
                <div className="p-2.5 rounded-lg bg-muted/30 border border-border/60 space-y-0.5">
                  <span className="text-muted-foreground text-[10px]">Missing %</span>
                  <div className="font-bold text-foreground">{selectedDataset.missing_pct_overall != null ? formatPct(selectedDataset.missing_pct_overall) : 'N/A'}</div>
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
