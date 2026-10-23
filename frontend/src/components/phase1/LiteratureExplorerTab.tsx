import { useState, useEffect, useCallback } from 'react'
import { literatureApi } from '@/lib/api'
import type { Paper } from '@/types'
import { cn, downloadText, formatAbsNumber } from '@/lib/utils'
import {
  Search, Star, BookOpen, Filter, BarChart3, Download, X,
  BookMarked, BookCheck,
} from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts'

const STATUS_COLORS = {
  unread: 'bg-muted text-muted-foreground',
  reading: 'bg-amber-500/15 text-amber-600 dark:text-amber-400',
  read: 'bg-green-500/15 text-green-600 dark:text-green-400',
}

const STATUS_ICONS = {
  unread: BookOpen,
  reading: BookMarked,
  read: BookCheck,
}

const CATEGORY_COLORS = [
  '#6366f1', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899',
]

interface PaperCardProps {
  paper: Paper
  onOpen: (p: Paper) => void
}

function PaperCard({ paper, onOpen }: PaperCardProps) {
  const StatusIcon = STATUS_ICONS[paper.reading_status] || BookOpen
  return (
    <div
      className={cn(
        'rounded-xl border border-border bg-card p-4 cursor-pointer transition-all',
        'hover:border-primary/40 hover:shadow-md hover:-translate-y-0.5',
      )}
      onClick={() => onOpen(paper)}
    >
      <div className="flex items-start gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            {paper.is_key_paper && (
              <Star size={12} className="text-amber-500 fill-amber-500 shrink-0" />
            )}
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-primary/10 text-primary font-medium truncate">
              {paper.category}
            </span>
            <span className="text-[10px] text-muted-foreground shrink-0">{paper.year}</span>
          </div>
          <h3 className="text-sm font-medium leading-snug mb-1 line-clamp-2">{paper.title}</h3>
          <p className="text-xs text-muted-foreground line-clamp-2">{paper.main_work}</p>
        </div>
        <div className={cn('flex items-center gap-1 px-2 py-1 rounded-full text-[10px] font-medium shrink-0', STATUS_COLORS[paper.reading_status])}>
          <StatusIcon size={10} />
          {paper.reading_status}
        </div>
      </div>
    </div>
  )
}

function PaperDrawer({
  paper,
  onClose,
  onStatusUpdate,
}: {
  paper: Paper | null
  onClose: () => void
  onStatusUpdate: (id: string, status: string, notes: string) => void
}) {
  const [notes, setNotes] = useState(paper?.user_notes || '')
  const [status, setStatus] = useState<Paper['reading_status']>(paper?.reading_status || 'unread')

  useEffect(() => {
    if (paper) {
      setNotes(paper.user_notes || '')
      setStatus(paper.reading_status || 'unread')
    }
  }, [paper])

  if (!paper) return null

  const handleSave = () => {
    literatureApi.updateStatus(paper.id, status, notes)
    onStatusUpdate(paper.id, status, notes)
  }

  return (
    <div className="fixed inset-0 z-50 flex justify-end" onClick={onClose}>
      <div className="w-full max-w-lg h-full bg-card border-l border-border shadow-2xl overflow-auto animate-slide-in-right"
           onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-4 border-b border-border sticky top-0 bg-card z-10">
          <div>
            <div className="flex items-center gap-2 mb-1">
              {paper.is_key_paper && <Star size={12} className="text-amber-500 fill-amber-500" />}
              <span className="text-xs text-muted-foreground">{paper.category} · {paper.year}</span>
            </div>
            <h2 className="text-base font-semibold leading-tight">{paper.title}</h2>
          </div>
          <button onClick={onClose} className="p-1.5 hover:bg-muted rounded-md">
            <X size={16} />
          </button>
        </div>

        <div className="px-5 py-4 space-y-5">
          {/* Status selector */}
          <div>
            <label className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2 block">
              Reading Status
            </label>
            <div className="flex gap-2">
              {(['unread', 'reading', 'read'] as const).map(s => (
                <button
                  key={s}
                  onClick={() => setStatus(s)}
                  className={cn(
                    'flex-1 px-3 py-2 rounded-lg text-xs font-medium border transition-colors',
                    status === s
                      ? STATUS_COLORS[s] + ' border-current'
                      : 'border-border text-muted-foreground hover:bg-muted'
                  )}
                >
                  {s.charAt(0).toUpperCase() + s.slice(1)}
                </button>
              ))}
            </div>
          </div>

          {/* Sections */}
          {[
            { label: 'Main Work', content: paper.main_work },
            { label: 'Relevance', content: paper.relevance },
            { label: 'Limitation', content: paper.limitation },
            { label: 'How Our Work Goes Beyond', content: paper.how_we_go_beyond },
          ].map(({ label, content }) => (
            <div key={label}>
              <div className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-1.5">
                {label}
              </div>
              <p className="text-sm leading-relaxed text-foreground/90">{content}</p>
            </div>
          ))}

          {/* Notes */}
          <div>
            <div className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-1.5">
              Notes
            </div>
            <textarea
              value={notes}
              onChange={e => setNotes(e.target.value)}
              placeholder="Add your notes here…"
              className="w-full h-32 px-3 py-2 text-sm rounded-lg border border-border bg-muted/30
                         resize-none outline-none focus:ring-1 focus:ring-primary/50"
            />
          </div>

          <button
            onClick={handleSave}
            className="w-full py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium
                       hover:bg-primary/90 transition-colors"
          >
            Save Status & Notes
          </button>
        </div>
      </div>
    </div>
  )
}

export function LiteratureExplorerTab() {
  const [papers, setPapers] = useState<Paper[]>([])
  const [categories, setCategories] = useState<Record<string, number>>({})
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [keyOnly, setKeyOnly] = useState(false)
  const [search, setSearch] = useState('')
  const [yearMin, setYearMin] = useState(2009)
  const [yearMax, setYearMax] = useState(2023)
  const [selectedPaper, setSelectedPaper] = useState<Paper | null>(null)
  const [viewMode, setViewMode] = useState<'grid' | 'table'>('grid')
  const [loading, setLoading] = useState(true)

  const loadPapers = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, string> = {}
      if (selectedCategory) params.category = selectedCategory
      if (keyOnly) params.key_only = 'true'
      if (search) params.search = search
      if (yearMin > 2009) params.year_min = String(yearMin)
      if (yearMax < 2023) params.year_max = String(yearMax)

      const data = await literatureApi.getPapers(params) as {
        papers: Paper[]
        categories: Record<string, number>
      }
      setPapers(data.papers)
      setCategories(data.categories)
    } catch {
      // Backend not up
    }
    setLoading(false)
  }, [selectedCategory, keyOnly, search, yearMin, yearMax])

  useEffect(() => { loadPapers() }, [loadPapers])

  const handleStatusUpdate = (id: string, status: string, notes: string) => {
    setPapers(prev => prev.map(p =>
      p.id === id ? { ...p, reading_status: status as Paper['reading_status'], user_notes: notes } : p
    ))
  }

  const catChartData = Object.entries(categories).map(([name, count]) => ({ name: name.split(' ')[0], count, full: name }))
  const readCount = papers.filter(p => p.reading_status === 'read').length

  return (
    <div className="space-y-6">
      {/* Visual landscape */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Category bar chart */}
        <div className="rounded-xl border border-border bg-card p-4">
          <h3 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3">
            Papers per Category
          </h3>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={catChartData} layout="vertical">
              <XAxis type="number" tick={{ fontSize: 10 }} />
              <YAxis type="category" dataKey="name" tick={{ fontSize: 10 }} width={80} />
              <Tooltip
                content={({ payload }) => {
                  if (!payload?.length) return null
                  const d = payload[0].payload
                  return (
                    <div className="bg-popover border border-border rounded-lg px-3 py-2 text-xs shadow-lg">
                      <div className="font-medium">{d.full}</div>
                      <div className="text-muted-foreground">{d.count} papers</div>
                    </div>
                  )
                }}
              />
              <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                {catChartData.map((_, i) => (
                  <Cell key={i} fill={CATEGORY_COLORS[i % CATEGORY_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Reading progress ring */}
        <div className="rounded-xl border border-border bg-card p-4 flex items-center gap-6">
          <div className="relative w-28 h-28 shrink-0">
            <svg viewBox="0 0 100 100" className="w-full h-full -rotate-90">
              <circle cx="50" cy="50" r="42" fill="none" stroke="hsl(var(--muted))" strokeWidth="10" />
              <circle
                cx="50" cy="50" r="42" fill="none"
                stroke="hsl(var(--primary))" strokeWidth="10"
                strokeDasharray={`${2 * Math.PI * 42}`}
                strokeDashoffset={`${2 * Math.PI * 42 * (1 - readCount / Math.max(papers.length, 1))}`}
                strokeLinecap="round"
                className="transition-all duration-700"
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
              <span className="text-xl font-bold">{readCount}</span>
              <span className="text-[10px] text-muted-foreground">/ {papers.length}</span>
            </div>
          </div>
          <div>
            <div className="text-2xl font-bold mb-1">
              {papers.length > 0 ? Math.round(100 * readCount / papers.length) : 0}%
            </div>
            <div className="text-sm text-muted-foreground mb-3">Papers read</div>
            <div className="space-y-1">
              {(['read', 'reading', 'unread'] as const).map(s => {
                const count = papers.filter(p => p.reading_status === s).length
                return (
                  <div key={s} className="flex items-center gap-2 text-xs">
                    <div className={cn('w-2 h-2 rounded-full', {
                      'bg-green-500': s === 'read',
                      'bg-amber-500': s === 'reading',
                      'bg-muted-foreground/30': s === 'unread',
                    })} />
                    <span className="text-muted-foreground capitalize">{s}</span>
                    <span className="font-medium">{count}</span>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-2 items-center">
        <div className="flex items-center gap-1.5 flex-1 min-w-48 px-3 py-2 rounded-lg border border-border bg-muted/30">
          <Search size={14} className="text-muted-foreground shrink-0" />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search papers…"
            className="flex-1 text-sm bg-transparent outline-none placeholder:text-muted-foreground"
          />
        </div>

        {/* Category chips */}
        <div className="flex flex-wrap gap-1.5">
          <button
            onClick={() => setSelectedCategory(null)}
            className={cn('phase-chip', selectedCategory === null ? 'phase-chip-active' : 'border border-border text-muted-foreground hover:bg-muted')}
          >
            All ({Object.values(categories).reduce((a, b) => a + b, 0)})
          </button>
          {Object.entries(categories).map(([cat, count]) => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(selectedCategory === cat ? null : cat)}
              className={cn('phase-chip', selectedCategory === cat ? 'phase-chip-active' : 'border border-border text-muted-foreground hover:bg-muted')}
            >
              {cat.split(' ')[0]} ({count})
            </button>
          ))}
        </div>

        {/* Key papers toggle */}
        <button
          onClick={() => setKeyOnly(!keyOnly)}
          className={cn('flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-sm font-medium transition-colors',
            keyOnly ? 'border-amber-500/50 bg-amber-500/10 text-amber-600 dark:text-amber-400' : 'border-border text-muted-foreground hover:bg-muted'
          )}
        >
          <Star size={12} />
          Key papers only
        </button>

        {/* View toggle */}
        <div className="flex rounded-lg border border-border overflow-hidden">
          <button
            onClick={() => setViewMode('grid')}
            className={cn('px-3 py-1.5 text-xs', viewMode === 'grid' ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:bg-muted')}
          >
            Grid
          </button>
          <button
            onClick={() => setViewMode('table')}
            className={cn('px-3 py-1.5 text-xs border-l border-border', viewMode === 'table' ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:bg-muted')}
          >
            Table
          </button>
        </div>

        {/* Export */}
        <button
          onClick={async () => {
            const md = await literatureApi.exportMd()
            downloadText('literature_survey.md', md)
          }}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border text-xs text-muted-foreground hover:bg-muted"
        >
          <Download size={12} /> MD
        </button>
        <button
          onClick={async () => {
            const csv = await literatureApi.exportCsv()
            downloadText('literature_survey.csv', csv, 'text/csv')
          }}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border text-xs text-muted-foreground hover:bg-muted"
        >
          <Download size={12} /> CSV
        </button>
      </div>

      {/* Paper grid / table */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {[...Array(6)].map((_, i) => <div key={i} className="h-36 rounded-xl shimmer" />)}
        </div>
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {papers.map(p => (
            <PaperCard key={p.id} paper={p} onOpen={setSelectedPaper} />
          ))}
        </div>
      ) : (
        <div className="rounded-xl border border-border overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-muted/50">
              <tr>
                {['ID', 'Title', 'Year', 'Category', 'Key', 'Status'].map(h => (
                  <th key={h} className="px-3 py-2.5 text-left text-xs font-semibold text-muted-foreground">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {papers.map(p => (
                <tr key={p.id} onClick={() => setSelectedPaper(p)} className="cursor-pointer hover:bg-muted/30 transition-colors">
                  <td className="px-3 py-2.5 font-mono text-xs text-muted-foreground">{p.id}</td>
                  <td className="px-3 py-2.5 max-w-xs truncate font-medium">{p.title}</td>
                  <td className="px-3 py-2.5 text-muted-foreground">{p.year}</td>
                  <td className="px-3 py-2.5 text-xs">{p.category.split(' ').slice(0, 2).join(' ')}</td>
                  <td className="px-3 py-2.5">{p.is_key_paper && <Star size={12} className="text-amber-500 fill-amber-500" />}</td>
                  <td className="px-3 py-2.5">
                    <span className={cn('phase-chip text-[10px]', STATUS_COLORS[p.reading_status])}>
                      {p.reading_status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Paper drawer */}
      <PaperDrawer paper={selectedPaper} onClose={() => setSelectedPaper(null)} onStatusUpdate={handleStatusUpdate} />
    </div>
  )
}
