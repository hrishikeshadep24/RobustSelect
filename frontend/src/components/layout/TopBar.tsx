import React, { useState, useEffect } from 'react'
import { useLocation, Link } from 'react-router-dom'
import { useAppStore } from '@/store'
import { phase1Api, userDatasetsApi } from '@/lib/api'
import { cn } from '@/lib/utils'
import { Moon, Sun, Monitor, Search, ChevronRight, Menu, X, Database, Trash2 } from 'lucide-react'
import { CommandPalette } from '@/components/layout/CommandPalette'
import { NAV_ITEMS } from '@/components/layout/Sidebar'
import type { Job } from '@/types'

const ROUTE_TITLES: Record<string, string> = {
  '/': 'Overview',
  '/datasets': 'Datasets & Characteristics',
  '/benchmark': 'Clean Benchmark',
  '/robustness': 'Perturbation Lab',
  '/insights': 'Cross-Dataset Insights',
  '/recommender': 'Model Prior Recommender',
  '/ensemble': 'Ensemble Studio',
  '/evidence': 'Evidence & Reproducibility',
  '/method': 'Methodology & Limitations',
  '/about': 'About & AI Disclosure',
}

export function TopBar({ jobs = [] }: { jobs?: Job[] }) {
  const location = useLocation()
  const { theme, setTheme, phase1State, setPhase1State, sidebarCollapsed, userDatasets, setUserDatasets, removeUserDataset } = useAppStore()
  const [showThemeMenu, setShowThemeMenu] = useState(false)
  const [showDatasetsMenu, setShowDatasetsMenu] = useState(false)
  const [cmdOpen, setCmdOpen] = useState(false)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  useEffect(() => {
    phase1Api.getState().then(s => setPhase1State(s as any)).catch(() => {})
    userDatasetsApi.list().then(res => {
      if (res?.datasets) setUserDatasets(res.datasets)
    }).catch(() => {})
  }, [setPhase1State, setUserDatasets])

  const handleDeleteDataset = async (e: React.MouseEvent, id: string) => {
    e.stopPropagation()
    try {
      await userDatasetsApi.delete(id)
      removeUserDataset(id)
    } catch {
      // ignore
    }
  }

  const activeJobs = jobs.filter(j => j.status === 'running' || j.status === 'pending')

  // Breadcrumbs
  const currentTitle = ROUTE_TITLES[location.pathname] || 'Research Platform'

  return (
    <>
      <header
        className={cn(
          "fixed top-0 right-0 left-0 h-14 z-20 border-b border-border bg-background/80 backdrop-blur-md flex items-center px-4 gap-3 transition-all duration-300 pl-4",
          sidebarCollapsed ? "md:pl-[72px]" : "md:pl-[272px]"
        )}
      >
        {/* Mobile menu toggle */}
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="md:hidden p-1.5 rounded-lg border border-border text-muted-foreground hover:text-foreground"
          aria-label="Toggle navigation menu"
        >
          {mobileMenuOpen ? <X size={18} /> : <Menu size={18} />}
        </button>

        {/* Breadcrumb Navigation */}
        <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs flex-1 min-w-0">
          <Link to="/" className="text-muted-foreground hover:text-foreground transition-colors shrink-0 font-medium">
            RobustSelect
          </Link>
          <ChevronRight size={12} className="text-muted-foreground shrink-0" />
          <span className="text-foreground font-semibold truncate">
            {currentTitle}
          </span>
        </nav>

        {/* Command palette trigger */}
        <button
          onClick={() => setCmdOpen(true)}
          className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-border bg-muted/40
                     text-muted-foreground text-xs hover:bg-muted hover:text-foreground transition-colors"
        >
          <Search size={14} aria-hidden="true" />
          <span className="sr-only sm:not-sr-only sm:inline">Search findings, models…</span>
          <kbd aria-hidden="true" className="hidden sm:inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px] bg-background border border-border font-mono">
            Ctrl+K
          </kbd>
        </button>

        {/* My datasets badge */}
        <div className="relative">
          <button
            onClick={() => setShowDatasetsMenu(!showDatasetsMenu)}
            className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-xs font-mono font-medium transition-all ${
              userDatasets.length > 0
                ? 'bg-primary/10 border-primary/30 text-primary hover:bg-primary/20'
                : 'bg-muted/30 border-border text-muted-foreground hover:text-foreground'
            }`}
            title="Session-scoped uploaded datasets"
          >
            <Database size={13} />
            <span>My datasets ({userDatasets.length})</span>
          </button>

          {showDatasetsMenu && (
            <div className="absolute right-0 top-full mt-1.5 w-72 rounded-xl border border-border bg-card shadow-2xl py-2 z-50 text-xs">
              <div className="px-3 py-1.5 border-b border-border/60 flex items-center justify-between">
                <span className="font-bold text-foreground">My Datasets (Uploaded)</span>
                <span className="text-[10px] text-muted-foreground font-mono">Isolated Workspace</span>
              </div>
              {userDatasets.length === 0 ? (
                <div className="px-3 py-4 text-center text-muted-foreground text-xs">
                  No datasets uploaded yet.<br />
                  <Link
                    to="/recommender"
                    onClick={() => setShowDatasetsMenu(false)}
                    className="text-primary hover:underline font-medium inline-block mt-1"
                  >
                    Upload a CSV in Recommender
                  </Link>
                </div>
              ) : (
                <div className="max-h-64 overflow-y-auto divide-y divide-border/40">
                  {userDatasets.map((ds) => (
                    <div key={ds.id} className="p-2.5 hover:bg-muted/30 flex items-center justify-between gap-2">
                      <div className="min-w-0">
                        <div className="font-semibold text-foreground truncate">{ds.name}</div>
                        <div className="text-[10px] text-muted-foreground font-mono">
                          {ds.n_rows} rows • target: <span className="text-primary">{ds.target_col}</span>
                        </div>
                      </div>
                      <button
                        onClick={(e) => handleDeleteDataset(e, ds.id)}
                        className="p-1.5 rounded-lg text-muted-foreground hover:text-destructive hover:bg-destructive/10 transition-colors"
                        title="Delete uploaded dataset"
                        aria-label={`Delete ${ds.name}`}
                      >
                        <Trash2 size={13} />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Config hash badge */}
        <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-secondary/80 border border-border text-[11px] font-mono text-muted-foreground">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
          <span>Config:</span>
          <span className="font-bold text-foreground">
            {phase1State?.config_version ? phase1State.config_version.slice(0, 12) : 'acddc2117502'}
          </span>
        </div>

        {/* Active jobs badge */}
        {activeJobs.length > 0 && (
          <div className="flex items-center gap-2 px-2.5 py-1 rounded-lg bg-primary/10 border border-primary/20 text-xs text-primary font-medium">
            <div className="w-2 h-2 rounded-full bg-primary animate-pulse" />
            <span>{activeJobs.length} active</span>
          </div>
        )}

        {/* Theme toggle menu */}
        <div className="relative">
          <button
            onClick={() => setShowThemeMenu(!showThemeMenu)}
            className="p-2 rounded-lg hover:bg-muted text-muted-foreground hover:text-foreground transition-colors"
            title="Theme toggle"
            aria-label="Toggle theme"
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

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div
          className="fixed inset-0 z-40 bg-background/80 backdrop-blur-sm md:hidden"
          onClick={() => setMobileMenuOpen(false)}
        >
          <div
            className="w-64 h-full bg-card border-r border-border p-4 space-y-4 pt-16"
            onClick={e => e.stopPropagation()}
          >
            <div className="font-bold text-sm text-foreground mb-2">Navigation</div>
            <div className="space-y-1">
              {NAV_ITEMS.map((item) => (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setMobileMenuOpen(false)}
                  className="flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-foreground hover:bg-muted"
                >
                  <item.icon size={16} className="text-primary" />
                  <span>{item.name}</span>
                </Link>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Global Command Palette */}
      <CommandPalette open={cmdOpen} onClose={() => setCmdOpen(false)} />
    </>
  )
}
