import { useState, useEffect, useCallback } from 'react'
import { datasetsApi } from '@/lib/api'
import type { DatasetCharacteristics, SelectionResult, RankedCandidate } from '@/types'
import { cn, formatAbsNumber, formatPct } from '@/lib/utils'
import { useAppStore } from '@/store'
import {
  Database, RefreshCw, CheckCircle2, XCircle, AlertTriangle,
  Eye, TrendingUp, ChevronRight, Info, Lock,
} from 'lucide-react'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, Tooltip, Cell,
} from 'recharts'

const DOMAIN_COLORS: Record<string, string> = {
  finance: '#6366f1',
  medical: '#10b981',
  text_spam: '#f59e0b',
  signal_sensor: '#06b6d4',
  image_derived: '#8b5cf6',
  biology_nature: '#22c55e',
  consumer_telecom: '#ec4899',
  industrial: '#f97316',
  other: '#94a3b8',
}

const STEP_LABELS = ['Collect', 'Characterize', 'Select', 'Review', 'Confirm']

function StepBar({ current }: { current: number }) {
  return (
    <div className="flex items-center gap-0 mb-6">
      {STEP_LABELS.map((label, i) => (
        <div key={i} className="flex items-center">
          <div className={cn(
            'flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors',
            i === current ? 'bg-primary text-primary-foreground' :
            i < current ? 'text-green-600 dark:text-green-400' : 'text-muted-foreground'
          )}>
            {i < current && <CheckCircle2 size={12} />}
            {i === current && <div className="w-2 h-2 rounded-full bg-primary-foreground" />}
            {label}
          </div>
          {i < STEP_LABELS.length - 1 && (
            <ChevronRight size={14} className="text-muted-foreground mx-1" />
          )}
        </div>
      ))}
    </div>
  )
}

function DatasetCard({
  entry,
  char,
  isLoaded,
  isLoading,
  onLoad,
  onDetail,
}: {
  entry: { name: string; domain: string; tags: string[] }
  char?: DatasetCharacteristics
  isLoaded: boolean
  isLoading: boolean
  onLoad: () => void
  onDetail: () => void
}) {
  const color = DOMAIN_COLORS[entry.domain] || '#94a3b8'
  return (
    <div className={cn(
      'rounded-xl border bg-card p-4 transition-all',
      isLoaded ? 'border-border' : 'border-dashed border-border/60',
    )}>
      <div className="flex items-start justify-between mb-3">
        <div>
          <div className="font-medium text-sm">{entry.name}</div>
          <div className="flex items-center gap-1.5 mt-1">
            <span className="text-[10px] px-2 py-0.5 rounded-full font-medium"
                  style={{ backgroundColor: `${color}20`, color }}>
              {entry.domain.replace('_', '/')}
            </span>
          </div>
        </div>
        <div className="flex gap-1">
          {isLoaded && (
            <button
              onClick={onDetail}
              className="p-1.5 rounded-lg hover:bg-muted transition-colors"
              title="View details"
            >
              <Eye size={14} className="text-muted-foreground" />
            </button>
          )}
          <button
            onClick={onLoad}
            disabled={isLoading}
            className={cn(
              'p-1.5 rounded-lg transition-colors',
              isLoading ? 'opacity-50 cursor-not-allowed' : 'hover:bg-muted',
            )}
            title="Load/refresh"
          >
            <RefreshCw size={14} className={cn('text-muted-foreground', isLoading && 'animate-spin')} />
          </button>
        </div>
      </div>

      {char ? (
        <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
          <div className="text-muted-foreground">Rows</div>
          <div className="font-mono font-medium">{formatAbsNumber(char.n_samples)}</div>
          <div className="text-muted-foreground">Features</div>
          <div className="font-mono font-medium">{char.n_features}</div>
          <div className="text-muted-foreground">Classes</div>
          <div className="font-mono font-medium">{char.n_classes}</div>
          <div className="text-muted-foreground">Imbalance</div>
          <div className="font-mono font-medium">{char.imbalance_ratio.toFixed(1)}x</div>
        </div>
      ) : (
        <div className="text-xs text-muted-foreground italic">
          {isLoading ? 'Loading…' : 'Not loaded yet'}
        </div>
      )}

      <div className="flex flex-wrap gap-1 mt-3">
        {entry.tags.map(tag => (
          <span key={tag} className="text-[9px] px-1.5 py-0.5 rounded-full bg-muted text-muted-foreground">
            {tag}
          </span>
        ))}
      </div>
    </div>
  )
}

function CoverageBar({ dimension }: { dimension: { dimension: string; pool_min: number; pool_max: number; selected_min: number | null; selected_max: number | null; coverage_pct: number } }) {
  const range = dimension.pool_max - dimension.pool_min
  const selMin = dimension.selected_min ?? dimension.pool_min
  const selMax = dimension.selected_max ?? dimension.pool_min
  const selLeft = range > 0 ? ((selMin - dimension.pool_min) / range) * 100 : 0
  const selWidth = range > 0 ? ((selMax - selMin) / range) * 100 : 100

  return (
    <div className="flex items-center gap-4">
      <div className="w-32 text-xs text-muted-foreground shrink-0">{dimension.dimension}</div>
      <div className="flex-1 coverage-bar">
        <div className="coverage-bar-selected" style={{ left: `${selLeft}%`, width: `${selWidth}%` }} />
      </div>
      <div className={cn(
        'w-12 text-right text-xs font-mono font-medium shrink-0',
        dimension.coverage_pct >= 80 ? 'text-green-500' :
        dimension.coverage_pct >= 50 ? 'text-amber-500' : 'text-red-500'
      )}>
        {dimension.coverage_pct.toFixed(0)}%
      </div>
    </div>
  )
}

export function DatasetStudioTab() {
  const [step, setStep] = useState(0)
  const [registry, setRegistry] = useState<{ name: string; domain: string; tags: string[] }[]>([])
  const [chars, setChars] = useState<Record<string, DatasetCharacteristics>>({})
  const [selection, setSelection] = useState<SelectionResult | null>(null)
  const [loadingDatasets, setLoadingDatasets] = useState<Set<string>>(new Set())
  const [loading, setLoading] = useState(true)
  const [selectedDetail, setSelectedDetail] = useState<string | null>(null)
  const [detailData, setDetailData] = useState<Record<string, unknown> | null>(null)
  const { setSelectionResult } = useAppStore()

  const loadAll = useCallback(async () => {
    setLoading(true)
    try {
      const [regData, charData] = await Promise.all([
        datasetsApi.getRegistry(),
        datasetsApi.getCharacteristics(),
      ])
      setRegistry((regData as { candidates: typeof registry }).candidates)
      const charMap: Record<string, DatasetCharacteristics> = {}
      ;((charData as { datasets: DatasetCharacteristics[] }).datasets || []).forEach(c => {
        charMap[c.name] = c
      })
      setChars(charMap)

      try {
        const sel = await datasetsApi.getSelection()
        setSelection(sel as SelectionResult)
        setSelectionResult(sel as SelectionResult)
        setStep(4)
      } catch {
        if (Object.keys(charMap).length >= 5) setStep(2)
      }
    } catch { /* backend not ready */ }
    setLoading(false)
  }, [setSelectionResult])

  useEffect(() => { loadAll() }, [loadAll])

  const handleLoadDataset = async (name: string) => {
    setLoadingDatasets(prev => new Set([...prev, name]))
    try {
      await datasetsApi.loadDataset(name)
      // Poll until done
      await new Promise(resolve => setTimeout(resolve, 3000))
      const charData = await datasetsApi.getCharacteristics()
      const charMap: Record<string, DatasetCharacteristics> = {}
      ;((charData as { datasets: DatasetCharacteristics[] }).datasets || []).forEach(c => {
        charMap[c.name] = c
      })
      setChars(charMap)
    } catch { /* ignore */ }
    setLoadingDatasets(prev => { const s = new Set(prev); s.delete(name); return s })
  }

  const handleLoadAll = async () => {
    try {
      await datasetsApi.loadAll()
      // Poll every 5s for 2 minutes
      let tries = 0
      const poll = setInterval(async () => {
        tries++
        const charData = await datasetsApi.getCharacteristics()
        const charMap: Record<string, DatasetCharacteristics> = {}
        ;((charData as { datasets: DatasetCharacteristics[] }).datasets || []).forEach(c => {
          charMap[c.name] = c
        })
        setChars(charMap)
        if (tries > 24) clearInterval(poll)
      }, 5000)
    } catch { /* ignore */ }
  }

  const handleRunSelection = async () => {
    try {
      const result = await datasetsApi.runSelection({ target_n: 10, n_unseen: 2 }) as SelectionResult
      setSelection(result)
      setSelectionResult(result)
      setStep(4)
    } catch (e) {
      alert(String(e))
    }
  }

  const handleViewDetail = async (name: string) => {
    setSelectedDetail(name)
    try {
      const data = await datasetsApi.getDetails(name)
      setDetailData(data as Record<string, unknown>)
    } catch { /* ignore */ }
  }

  const loadedCount = Object.keys(chars).length
  const selectedCount = selection?.n_selected ?? 0
  const kbCount = selection?.knowledge_base.length ?? 0
  const unseenCount = selection?.unseen.length ?? 0

  return (
    <div className="space-y-6">
      <StepBar current={step} />

      {/* Selection funnel graphic */}
      <div className="rounded-xl border border-border bg-card p-4">
        <div className="flex items-center justify-center gap-4">
          <div className="text-center px-4">
            <div className="text-2xl font-bold">{registry.length}</div>
            <div className="text-xs text-muted-foreground">Candidates</div>
          </div>
          <ChevronRight size={20} className="text-muted-foreground" />
          <div className="text-center px-4">
            <div className="text-2xl font-bold">{loadedCount}</div>
            <div className="text-xs text-muted-foreground">Loaded</div>
          </div>
          <ChevronRight size={20} className="text-muted-foreground" />
          <div className="text-center px-4">
            <div className="text-2xl font-bold text-primary">{selectedCount}</div>
            <div className="text-xs text-muted-foreground">Selected</div>
          </div>
          <ChevronRight size={20} className="text-muted-foreground" />
          <div className="text-center px-4">
            <div className="text-2xl font-bold text-green-500">{kbCount}</div>
            <div className="text-xs text-muted-foreground">Knowledge Base</div>
          </div>
          <div className="mx-2 text-muted-foreground">+</div>
          <div className="text-center px-4">
            <div className="text-2xl font-bold text-destructive">{unseenCount}</div>
            <div className="text-xs text-muted-foreground">🔒 Unseen</div>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex gap-3 flex-wrap">
        <button
          onClick={handleLoadAll}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors"
        >
          <RefreshCw size={14} /> Load All Datasets
        </button>
        <button
          onClick={handleRunSelection}
          disabled={loadedCount < 5}
          className={cn(
            'flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium border transition-colors',
            loadedCount >= 5
              ? 'border-primary text-primary hover:bg-primary/10'
              : 'border-border text-muted-foreground cursor-not-allowed opacity-50'
          )}
        >
          <TrendingUp size={14} /> Run Selection ({loadedCount} loaded)
        </button>
      </div>

      {/* Dataset cards grid */}
      <div>
        <h3 className="text-sm font-semibold mb-3">Dataset Candidates ({registry.length})</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3">
          {registry.map(entry => (
            <DatasetCard
              key={entry.name}
              entry={entry}
              char={chars[entry.name]}
              isLoaded={!!chars[entry.name]}
              isLoading={loadingDatasets.has(entry.name)}
              onLoad={() => handleLoadDataset(entry.name)}
              onDetail={() => handleViewDetail(entry.name)}
            />
          ))}
        </div>
      </div>

      {/* Selection results */}
      {selection && (
        <div className="space-y-6">
          <h3 className="text-sm font-semibold">Selection Results</h3>

          {/* Coverage report */}
          <div className="rounded-xl border border-border bg-card p-5">
            <div className="flex items-center justify-between mb-4">
              <h4 className="text-sm font-semibold">Coverage Report (8 Dimensions)</h4>
              <div className={cn(
                'flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium',
                selection.coverage_report.valid
                  ? 'bg-green-500/10 text-green-600 dark:text-green-400'
                  : 'bg-amber-500/10 text-amber-600 dark:text-amber-400'
              )}>
                {selection.coverage_report.valid
                  ? <><CheckCircle2 size={12} /> Valid</>
                  : <><AlertTriangle size={12} /> Warnings</>
                }
              </div>
            </div>

            <div className="space-y-2.5">
              {selection.coverage_report.dimensions.map(dim => (
                <CoverageBar key={dim.dimension} dimension={dim} />
              ))}
            </div>

            {selection.coverage_report.warnings.length > 0 && (
              <div className="mt-4 space-y-1.5">
                {selection.coverage_report.warnings.map((w, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs text-amber-600 dark:text-amber-400">
                    <AlertTriangle size={12} />
                    {w}
                  </div>
                ))}
              </div>
            )}

            <div className="mt-4 flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Overall diversity score</span>
              <span className="font-bold text-primary">{selection.coverage_report.diversity_score}%</span>
            </div>
          </div>

          {/* Ranked candidates */}
          <div className="rounded-xl border border-border overflow-hidden">
            <div className="px-4 py-3 bg-muted/30 border-b border-border">
              <h4 className="text-sm font-semibold">Ranked Candidates with Reasons</h4>
            </div>
            <div className="divide-y divide-border">
              {selection.ranked_candidates.map(c => (
                <div key={c.name} className="flex items-start gap-3 px-4 py-3">
                  <div className={cn(
                    'w-6 h-6 rounded-full flex items-center justify-center shrink-0 mt-0.5',
                    c.kept ? 'bg-green-500/15' : 'bg-muted'
                  )}>
                    {c.kept
                      ? <CheckCircle2 size={14} className="text-green-500" />
                      : <XCircle size={14} className="text-muted-foreground" />
                    }
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-0.5">
                      <span className="text-sm font-medium">{c.name}</span>
                      {selection.unseen.includes(c.name) && (
                        <span className="flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full bg-destructive/10 text-destructive font-medium">
                          <Lock size={8} /> UNSEEN
                        </span>
                      )}
                      {selection.knowledge_base.includes(c.name) && (
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-primary/10 text-primary font-medium">
                          KB
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-muted-foreground">{c.reason}</p>
                    {c.unique_contributions.length > 0 && (
                      <div className="flex flex-wrap gap-1 mt-1">
                        {c.unique_contributions.map(uc => (
                          <span key={uc} className="text-[10px] px-1.5 py-0.5 rounded-full bg-primary/10 text-primary">
                            {uc}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                  {!c.kept && c.nearest_kept_neighbor && (
                    <span className="text-[10px] text-muted-foreground shrink-0">
                      → {c.nearest_kept_neighbor}
                    </span>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Unseen datasets lane */}
          {selection.unseen.length > 0 && (
            <div className="rounded-xl border border-destructive/30 bg-destructive/5 p-4">
              <div className="flex items-center gap-2 mb-3">
                <Lock size={16} className="text-destructive" />
                <h4 className="text-sm font-semibold text-destructive">
                  UNSEEN — Excluded from Knowledge Base Forever
                </h4>
              </div>
              <p className="text-xs text-muted-foreground mb-3">
                These datasets will ONLY be used in Phase 7 to test generalization. They must never appear in knowledge base construction.
              </p>
              <div className="flex flex-wrap gap-2">
                {selection.unseen.map(name => (
                  <div key={name} className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-destructive/10 border border-destructive/30 text-sm font-medium">
                    <Lock size={12} className="text-destructive" />
                    {name}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Dataset detail drawer */}
      {selectedDetail && (
        <div className="fixed inset-0 z-50 flex justify-end" onClick={() => setSelectedDetail(null)}>
          <div
            className="w-full max-w-2xl h-full bg-card border-l border-border shadow-2xl overflow-auto animate-slide-in-right"
            onClick={e => e.stopPropagation()}
          >
            <div className="flex items-center justify-between px-5 py-4 border-b border-border sticky top-0 bg-card z-10">
              <h2 className="text-base font-semibold">{selectedDetail}</h2>
              <button onClick={() => setSelectedDetail(null)} className="p-1.5 hover:bg-muted rounded-md">
                ✕
              </button>
            </div>
            <div className="px-5 py-4 space-y-6">
              {detailData ? (
                <>
                  <div className="grid grid-cols-2 gap-4">
                    {Object.entries(chars[selectedDetail] || {}).filter(([k]) =>
                      ['n_samples', 'n_features', 'n_classes', 'imbalance_ratio',
                       'missing_pct_overall', 'numeric_ratio', 'mean_abs_skewness',
                       'difficulty_proxy_lr_f1', 'difficulty_proxy_dt_f1'].includes(k)
                    ).map(([k, v]) => (
                      <div key={k} className="rounded-lg border border-border p-3">
                        <div className="text-xs text-muted-foreground mb-0.5">{k.replace(/_/g, ' ')}</div>
                        <div className="text-lg font-mono font-bold">
                          {typeof v === 'number' ? v.toFixed(3) : String(v)}
                        </div>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <div className="h-32 shimmer rounded-xl" />
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
