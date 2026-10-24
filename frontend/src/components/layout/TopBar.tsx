import { useState, useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import { useAppStore } from '@/store'
import { phase1Api } from '@/lib/api'
import { cn } from '@/lib/utils'
import { Moon, Sun, Monitor, Briefcase, Search, ChevronRight } from 'lucide-react'
import type { Job } from '@/types'

const PHASE_NAMES = [
  'Research Foundation',
  'Benchmark Execution',
  'Robustness Profiling',
  'Meta-Learning',
  'Adaptive Ensemble',
  'Evaluation',
  'Generalization',
]

export function TopBar({ jobs = [] }: { jobs?: Job[] }) {
  const location = useLocation()
  const { theme, setTheme, phase1State, setPhase1State } = useAppStore()
  const [showThemeMenu, setShowThemeMenu] = useState(false)
  const [cmdOpen, setCmdOpen] = useState(false)

  useEffect(() => {
    phase1Api.getState().then(s => setPhase1State(s as any)).catch(() => {})
  }, [setPhase1State])

  const activeJobs = jobs.filter(j => j.status === 'running' || j.status === 'pending')

  // Breadcrumb generation
  const pathParts = location.pathname.split('/').filter(Boolean)
  const breadcrumbs: string[] = ['DataSense']
  if (pathParts[0] === 'phase' && pathParts[1]) {
    const phaseNum = parseInt(pathParts[1])
    if (phaseNum >= 1 && phaseNum <= 7) {
      breadcrumbs.push(PHASE_NAMES[phaseNum - 1])
    }
  }

  // Global keyboard shortcuts
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === '/' && !e.ctrlKey && !e.metaKey) {
        e.preventDefault()
        setCmdOpen(true)
      }
      if (e.key === 'Escape') setCmdOpen(false)
    }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [])

  return (
    <header className="fixed top-0 right-0 left-0 h-14 z-20 border-b border-border bg-background/80 backdrop-blur-md flex items-center px-4 gap-4"
      style={{ paddingLeft: 'calc(var(--sidebar-width, 260px) + 16px)' }}
    >
      {/* Breadcrumbs */}
      <nav className="flex items-center gap-1 text-sm flex-1 min-w-0">
        {breadcrumbs.map((crumb, i) => (
          <span key={i} className="flex items-center gap-1 min-w-0">
            {i > 0 && <ChevronRight size={14} className="text-muted-foreground shrink-0" />}
            <span className={cn(
              'truncate',
              i === breadcrumbs.length - 1 ? 'text-foreground font-medium' : 'text-muted-foreground'
            )}>
              {crumb}
            </span>
          </span>
        ))}
      </nav>

      {/* Search / Command palette trigger */}
      <button
        onClick={() => setCmdOpen(true)}
        className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-border bg-muted/50
                   text-muted-foreground text-sm hover:bg-muted transition-colors"
      >
        <Search size={14} />
        <span className="hidden sm:block">Search…</span>
        <kbd className="hidden sm:flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px]
                        bg-background border border-border font-mono">
          /
        </kbd>
      </button>

      {/* Live config hash chip */}
      {phase1State?.locked && phase1State?.config_version && (
        <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-secondary/80 border border-border text-[11px] font-mono text-muted-foreground">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
          <span>Config:</span>
          <span className="font-bold text-foreground">{phase1State.config_version.slice(0, 8)}</span>
        </div>
      )}

      {/* Jobs indicator */}
      {activeJobs.length > 0 && (
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-primary/10 border border-primary/20">
          <div className="w-2 h-2 rounded-full bg-primary animate-pulse" />
          <span className="text-xs text-primary font-medium">
            {activeJobs.length} job{activeJobs.length > 1 ? 's' : ''}
          </span>
        </div>
      )}

      {/* Theme toggle */}
      <div className="relative">
        <button
          onClick={() => setShowThemeMenu(!showThemeMenu)}
          className="p-2 rounded-lg hover:bg-muted transition-colors"
          title="Toggle theme"
        >
          {theme === 'dark' ? <Moon size={16} className="text-muted-foreground" />
            : theme === 'light' ? <Sun size={16} className="text-muted-foreground" />
            : <Monitor size={16} className="text-muted-foreground" />}
        </button>
        {showThemeMenu && (
          <div className="absolute right-0 top-full mt-1 w-40 rounded-lg border border-border bg-popover shadow-lg py-1 z-50">
            {(['light', 'dark', 'system'] as const).map(t => (
              <button
                key={t}
                onClick={() => { setTheme(t); setShowThemeMenu(false) }}
                className={cn(
                  'w-full flex items-center gap-2 px-3 py-2 text-sm hover:bg-muted transition-colors',
                  theme === t ? 'text-primary' : 'text-foreground'
                )}
              >
                {t === 'light' ? <Sun size={14} /> : t === 'dark' ? <Moon size={14} /> : <Monitor size={14} />}
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Simple command palette */}
      {cmdOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-50 flex items-start justify-center pt-24"
          onClick={() => setCmdOpen(false)}
        >
          <div
            className="w-full max-w-lg rounded-xl border border-border bg-popover shadow-2xl overflow-hidden"
            onClick={e => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 px-4 py-3 border-b border-border">
              <Search size={16} className="text-muted-foreground" />
              <input
                autoFocus
                placeholder="Search phases, datasets, papers…"
                className="flex-1 bg-transparent text-sm outline-none placeholder:text-muted-foreground"
              />
              <kbd className="text-[10px] text-muted-foreground bg-muted px-1.5 py-0.5 rounded border border-border font-mono">
                ESC
              </kbd>
            </div>
            <div className="px-2 py-2 max-h-80 overflow-auto">
              <div className="text-[10px] font-semibold text-muted-foreground px-2 mb-1 uppercase tracking-wider">
                Quick navigation
              </div>
              {PHASE_NAMES.map((name, i) => (
                <button
                  key={i}
                  className="w-full flex items-center gap-2 px-2 py-2 rounded-md hover:bg-muted text-sm text-left"
                  onClick={() => {
                    window.location.hash = `/phase/${i + 1}`
                    setCmdOpen(false)
                  }}
                >
                  <Briefcase size={14} className="text-muted-foreground" />
                  Phase {i + 1} · {name}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </header>
  )
}
