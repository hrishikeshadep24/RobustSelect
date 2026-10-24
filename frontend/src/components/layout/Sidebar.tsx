import { Link, useLocation } from 'react-router-dom'
import { PHASES, type Phase } from '@/types'
import { useAppStore } from '@/store'
import { cn } from '@/lib/utils'
import {
  Lock, CheckCircle2, ChevronRight, Beaker, Zap, BarChart3,
  Brain, Target, TrendingUp, Globe, PanelLeftClose, PanelLeft, Home,
  AlertCircle
} from 'lucide-react'

const PHASE_ICONS = [Beaker, Zap, BarChart3, Brain, Target, TrendingUp, Globe]
const PHASE_COLORS = [
  'hsl(220 75% 52%)',
  'hsl(258 80% 65%)',
  'hsl(174 72% 48%)',
  'hsl(38 92% 55%)',
  'hsl(350 80% 62%)',
  'hsl(142 72% 45%)',
  'hsl(280 70% 60%)',
]

// Status per specification:
// Phase 1-3: done
// Phase 4-6: validation-only
// Phase 7: not run
const PHASE_STATUS_SPEC: Record<number, { label: string; statusClass: string }> = {
  1: { label: 'done', statusClass: 'text-emerald-500 bg-emerald-500/10' },
  2: { label: 'done', statusClass: 'text-emerald-500 bg-emerald-500/10' },
  3: { label: 'done', statusClass: 'text-emerald-500 bg-emerald-500/10' },
  4: { label: 'val-only', statusClass: 'text-amber-500 bg-amber-500/10' },
  5: { label: 'val-only', statusClass: 'text-amber-500 bg-amber-500/10' },
  6: { label: 'val-only', statusClass: 'text-amber-500 bg-amber-500/10' },
  7: { label: 'not run', statusClass: 'text-slate-400 bg-slate-500/10' },
}

interface SidebarProps {
  phase1Locked: boolean
}

export function Sidebar({ phase1Locked }: SidebarProps) {
  const location = useLocation()
  const { sidebarCollapsed, toggleSidebar } = useAppStore()

  const isHome = location.pathname === '/'

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 h-screen z-30 flex flex-col transition-all duration-300',
        'border-r border-sidebar-border',
        'bg-[hsl(var(--sidebar))]',
        sidebarCollapsed ? 'w-14' : 'w-64'
      )}
    >
      {/* Header Logo */}
      <div className="flex items-center h-14 px-3 border-b border-sidebar-border shrink-0">
        {!sidebarCollapsed && (
          <Link to="/" className="flex items-center gap-2 flex-1 min-w-0">
            <div className="w-7 h-7 rounded-lg bg-primary flex items-center justify-center shrink-0">
              <Beaker size={14} className="text-primary-foreground" />
            </div>
            <div className="min-w-0">
              <div className="text-sm font-semibold truncate text-foreground">DataSense</div>
              <div className="text-[10px] text-muted-foreground truncate">Submission Platform</div>
            </div>
          </Link>
        )}
        <button
          onClick={toggleSidebar}
          className="p-1.5 rounded-md hover:bg-muted transition-colors ml-auto text-muted-foreground hover:text-foreground"
          title={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {sidebarCollapsed ? <PanelLeft size={16} /> : <PanelLeftClose size={16} />}
        </button>
      </div>

      {/* Navigation items */}
      <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-1">
        {/* Home / Overview Link */}
        <Link
          to="/"
          className={cn(
            'flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs font-medium transition-colors',
            isHome
              ? 'bg-primary/10 text-primary font-semibold'
              : 'text-muted-foreground hover:bg-muted/60 hover:text-foreground'
          )}
          title={sidebarCollapsed ? 'Research Overview' : undefined}
        >
          <div className={cn(
            'w-7 h-7 rounded-lg flex items-center justify-center shrink-0',
            isHome ? 'bg-primary text-primary-foreground' : 'bg-muted/50 text-muted-foreground'
          )}>
            <Home size={14} />
          </div>
          {!sidebarCollapsed && (
            <div className="flex-1 truncate">
              Overview & Hypotheses
            </div>
          )}
        </Link>

        {!sidebarCollapsed && (
          <div className="px-2 pt-3 pb-1 text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
            Experimental Phases
          </div>
        )}

        {PHASES.map((phase, idx) => {
          const Icon = PHASE_ICONS[idx]
          const isActive = location.pathname === `/phase/${phase.id}`
          const color = PHASE_COLORS[idx]
          const statusSpec = PHASE_STATUS_SPEC[phase.id] || { label: 'val-only', statusClass: 'text-amber-500 bg-amber-500/10' }

          return (
            <div key={phase.id}>
              <Link
                to={`/phase/${phase.id}`}
                className={cn(
                  'flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs transition-colors group',
                  isActive
                    ? 'bg-muted text-foreground font-semibold shadow-sm'
                    : 'text-muted-foreground hover:bg-muted/50 hover:text-foreground'
                )}
                title={sidebarCollapsed ? `P${phase.id}: ${phase.name} (${statusSpec.label})` : undefined}
              >
                <div
                  className="w-7 h-7 rounded-lg flex items-center justify-center shrink-0 transition-colors"
                  style={{
                    backgroundColor: isActive ? `${color}25` : 'transparent',
                    color: color,
                  }}
                >
                  <Icon size={14} />
                </div>

                {!sidebarCollapsed && (
                  <>
                    <div className="flex-1 min-w-0">
                      <div className="truncate text-xs">
                        P{phase.id} · {phase.name}
                      </div>
                    </div>
                    <span className={cn(
                      'text-[9px] uppercase font-mono font-bold px-1.5 py-0.5 rounded shrink-0',
                      statusSpec.statusClass
                    )}>
                      {statusSpec.label}
                    </span>
                  </>
                )}
              </Link>
            </div>
          )
        })}
      </nav>

      {/* Bottom Integrity Indicator */}
      {!sidebarCollapsed && (
        <div className="px-3 py-3 border-t border-sidebar-border bg-muted/20">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              <span className="text-[11px] font-mono text-muted-foreground">Zero Leakage</span>
            </div>
            <span className="text-[10px] font-mono text-muted-foreground">v1.0.0</span>
          </div>
        </div>
      )}
    </aside>
  )
}
