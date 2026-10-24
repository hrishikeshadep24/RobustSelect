import React, { useState, useEffect } from 'react'
import { useLocation, Link } from 'react-router-dom'
import { useAppStore } from '@/store'
import { phase1Api } from '@/lib/api'
import { cn } from '@/lib/utils'
import { Moon, Sun, Monitor, Search, ChevronRight } from 'lucide-react'
import { CommandPalette } from '@/components/layout/CommandPalette'
import type { Job } from '@/types'

const PHASE_NAMES = [
  'Research Foundation & Pre-registration',
  'Clean Baseline Benchmark',
  'Controlled Perturbation Profiling',
  'Stress Profiles & Meta-Learning',
  'Knowledge Base & Prior Engine',
  'Adaptive Ensemble Benchmarking',
  'Generalization & Frozen Plan',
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
  const isOverview = pathParts.length === 0

  let currentTitle = 'Overview'
  let phaseNum: number | null = null
  if (pathParts[0] === 'phase' && pathParts[1]) {
    phaseNum = parseInt(pathParts[1], 10)
    if (phaseNum >= 1 && phaseNum <= 7) {
      currentTitle = `Phase ${phaseNum}: ${PHASE_NAMES[phaseNum - 1]}`
    }
  }

  return (
    <>
      <header
        className="fixed top-0 right-0 left-0 h-14 z-20 border-b border-border bg-background/80 backdrop-blur-md flex items-center px-4 gap-4"
        style={{ paddingLeft: 'calc(var(--sidebar-width, 256px) + 16px)' }}
      >
        {/* Breadcrumbs */}
        <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs flex-1 min-w-0">
          <Link to="/" className="text-muted-foreground hover:text-foreground transition-colors shrink-0">
            DataSense
          </Link>
          <ChevronRight size={12} className="text-muted-foreground shrink-0" />
          <span className="text-foreground font-semibold truncate">
            {isOverview ? 'Overview & Hypotheses' : currentTitle}
          </span>
        </nav>

        {/* Command palette trigger */}
        <button
          onClick={() => setCmdOpen(true)}
          className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-border bg-muted/40
                     text-muted-foreground text-xs hover:bg-muted hover:text-foreground transition-colors"
          title="Open search & navigation palette"
        >
          <Search size={14} />
          <span className="hidden sm:inline">Search findings & phases…</span>
          <kbd className="hidden sm:inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px] bg-background border border-border font-mono">
            Ctrl+K
          </kbd>
        </button>

        {/* Config hash badge */}
        {phase1State?.locked && phase1State?.config_version && (
          <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-secondary/80 border border-border text-[11px] font-mono text-muted-foreground">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
            <span>Config:</span>
            <span className="font-bold text-foreground">{phase1State.config_version.slice(0, 8)}</span>
          </div>
        )}

        {/* Active jobs */}
        {activeJobs.length > 0 && (
          <div className="flex items-center gap-2 px-2.5 py-1 rounded-lg bg-primary/10 border border-primary/20 text-xs text-primary font-medium">
            <div className="w-2 h-2 rounded-full bg-primary animate-pulse" />
            <span>{activeJobs.length} active</span>
          </div>
        )}

        {/* Theme toggle (system default, dark, light) */}
        <div className="relative">
          <button
            onClick={() => setShowThemeMenu(!showThemeMenu)}
            className="p-2 rounded-lg hover:bg-muted text-muted-foreground hover:text-foreground transition-colors"
            title="Toggle color theme (Light / Dark / System)"
            aria-label="Toggle color theme"
          >
            {theme === 'dark' ? <Moon size={16} /> : theme === 'light' ? <Sun size={16} /> : <Monitor size={16} />}
          </button>

          {showThemeMenu && (
            <div className="absolute right-0 top-full mt-1.5 w-36 rounded-xl border border-border bg-card shadow-xl py-1 z-50 text-xs">
              {(['system', 'light', 'dark'] as const).map(t => (
                <button
                  key={t}
                  onClick={() => { setTheme(t); setShowThemeMenu(false) }}
                  className={cn(
                    'w-full flex items-center gap-2 px-3 py-2 hover:bg-muted transition-colors text-left',
                    theme === t ? 'text-primary font-semibold bg-primary/5' : 'text-foreground'
                  )}
                >
                  {t === 'light' ? <Sun size={14} /> : t === 'dark' ? <Moon size={14} /> : <Monitor size={14} />}
                  <span className="capitalize">{t === 'system' ? 'System Default' : t}</span>
                </button>
              ))}
            </div>
          )}
        </div>
      </header>

      {/* Global Command Palette */}
      <CommandPalette open={cmdOpen} onClose={() => setCmdOpen(false)} />
    </>
  )
}
