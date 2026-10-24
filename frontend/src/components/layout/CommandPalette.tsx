import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Search, Compass, BookOpen, Sparkles, Layers, ShieldCheck, X } from 'lucide-react'

interface CommandPaletteProps {
  open: boolean
  onClose: () => void
}

interface CommandItem {
  id: string
  title: string
  category: string
  path: string
  shortcut?: string
}

const COMMAND_ITEMS: CommandItem[] = [
  { id: 'home', title: 'Research Overview & Central RQ', category: 'Navigation', path: '/' },
  { id: 'p1', title: 'Phase 1: Research Foundation & Locked Design', category: 'Phases', path: '/phase/1', shortcut: '1' },
  { id: 'p2', title: 'Phase 2: Clean Baseline Benchmark (Clean F1)', category: 'Phases', path: '/phase/2', shortcut: '2' },
  { id: 'p3', title: 'Phase 3: Controlled Perturbation Robustness', category: 'Phases', path: '/phase/3', shortcut: '3' },
  { id: 'p4', title: 'Phase 4: Cross-Dataset Profiles & Findings F1-F4', category: 'Phases', path: '/phase/4', shortcut: '4' },
  { id: 'p5', title: 'Phase 5: Knowledge Base & LODO Prior Engine', category: 'Phases', path: '/phase/5', shortcut: '5' },
  { id: 'p6', title: 'Phase 6: Adaptive Hybrid Ensemble Studio & Benchmarks', category: 'Phases', path: '/phase/6', shortcut: '6' },
  { id: 'p7', title: 'Phase 7: Frozen Plan, Audit Log & Generalization', category: 'Phases', path: '/phase/7', shortcut: '7' },
  { id: 'f1', title: 'Finding F1: Intrinsic Algorithm Robustness (Mixed)', category: 'Findings', path: '/phase/4#f1' },
  { id: 'f2', title: 'Finding F2: Asymmetric Perturbation Impacts (Mixed)', category: 'Findings', path: '/phase/4#f2' },
  { id: 'f3', title: 'Finding F3: Imbalance vs Label Noise Vulnerability (Weak)', category: 'Findings', path: '/phase/4#f3' },
  { id: 'f4', title: 'Finding F4: Dataset Dissimilarity Independence (Inconclusive)', category: 'Findings', path: '/phase/4#f4' },
  { id: 'f5', title: 'Finding F5: Adaptive Ensemble vs Baselines (Inconclusive)', category: 'Findings', path: '/phase/6#f5' },
  { id: 'f6', title: 'Finding F6: Alpha Selection & Prior Signal (Inconclusive)', category: 'Findings', path: '/phase/6#f6' },
  { id: 'f7', title: 'Finding F7: Agnostic vs Profile-Informed Priors (Inconclusive)', category: 'Findings', path: '/phase/6#f7' },
]

export function CommandPalette({ open, onClose }: CommandPaletteProps) {
  const [query, setQuery] = useState('')
  const [selectedIndex, setSelectedIndex] = useState(0)
  const navigate = useNavigate()

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        if (open) onClose()
        else setQuery('')
      }
      if (e.key === 'Escape' && open) {
        onClose()
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [open, onClose])

  const filtered = COMMAND_ITEMS.filter((item) =>
    item.title.toLowerCase().includes(query.toLowerCase()) ||
    item.category.toLowerCase().includes(query.toLowerCase())
  )

  useEffect(() => {
    setSelectedIndex(0)
  }, [query])

  const handleSelect = (path: string) => {
    navigate(path)
    onClose()
  }

  const handleKeyDownModal = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      setSelectedIndex((prev) => (prev + 1) % (filtered.length || 1))
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      setSelectedIndex((prev) => (prev - 1 + (filtered.length || 1)) % (filtered.length || 1))
    } else if (e.key === 'Enter') {
      e.preventDefault()
      if (filtered[selectedIndex]) {
        handleSelect(filtered[selectedIndex].path)
      }
    }
  }

  if (!open) return null

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Command Navigation Palette"
      className="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4 bg-background/80 backdrop-blur-sm animate-in fade-in"
      onClick={onClose}
    >
      <div
        className="w-full max-w-xl rounded-xl border border-border bg-card text-card-foreground shadow-2xl overflow-hidden focus:outline-none"
        onClick={(e) => e.stopPropagation()}
        onKeyDown={handleKeyDownModal}
      >
        <div className="flex items-center px-4 py-3 border-b border-border bg-muted/30">
          <Search size={18} className="text-muted-foreground mr-3 shrink-0" aria-hidden="true" />
          <input
            type="text"
            autoFocus
            aria-label="Search pages, phases, and findings"
            placeholder="Type a phase, finding, or keyword (or press Esc)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="w-full bg-transparent text-sm focus:outline-none text-foreground placeholder:text-muted-foreground"
          />
          <button
            onClick={onClose}
            aria-label="Close command palette"
            className="text-muted-foreground hover:text-foreground p-1 rounded-md ml-2"
          >
            <X size={16} />
          </button>
        </div>

        <div className="max-h-80 overflow-y-auto p-2 divide-y divide-border/40">
          {filtered.length === 0 ? (
            <div className="py-8 text-center text-xs text-muted-foreground">
              No matching pages or findings found for "{query}".
            </div>
          ) : (
            filtered.map((item, idx) => {
              const isSelected = idx === selectedIndex
              return (
                <button
                  key={item.id}
                  onClick={() => handleSelect(item.path)}
                  className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left text-xs transition-colors ${
                    isSelected ? 'bg-primary text-primary-foreground font-medium' : 'hover:bg-muted text-foreground'
                  }`}
                >
                  <div className="flex items-center gap-2.5 truncate">
                    <span className={`text-[10px] uppercase font-mono px-1.5 py-0.5 rounded ${
                      isSelected ? 'bg-primary-foreground/20 text-primary-foreground' : 'bg-muted text-muted-foreground'
                    }`}>
                      {item.category}
                    </span>
                    <span className="truncate">{item.title}</span>
                  </div>
                  {item.shortcut && (
                    <span className="text-[10px] opacity-70 font-mono ml-2 shrink-0">
                      Phase {item.shortcut}
                    </span>
                  )}
                </button>
              )
            })
          )}
        </div>

        <div className="px-4 py-2 border-t border-border bg-muted/20 flex items-center justify-between text-[11px] text-muted-foreground">
          <span>Navigate with <kbd className="font-mono bg-muted px-1 rounded">↑</kbd> <kbd className="font-mono bg-muted px-1 rounded">↓</kbd></span>
          <span>Select with <kbd className="font-mono bg-muted px-1 rounded">Enter</kbd></span>
          <span>Close with <kbd className="font-mono bg-muted px-1 rounded">Esc</kbd></span>
        </div>
      </div>
    </div>
  )
}
