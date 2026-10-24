import { Link, useLocation } from 'react-router-dom'
import { PHASES, type Phase } from '@/types'
import { useAppStore } from '@/store'
import { cn } from '@/lib/utils'
import {
  Lock, CheckCircle2, ChevronRight, Beaker, Zap, BarChart3,
  Brain, Target, TrendingUp, Globe, PanelLeftClose, PanelLeft,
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

interface SidebarProps {
  phase1Locked: boolean
}

export function Sidebar({ phase1Locked }: SidebarProps) {
  const location = useLocation()
  const { sidebarCollapsed, toggleSidebar, currentPhase } = useAppStore()

  const getPhaseStatus = (phase: Phase): Phase['status'] => {
    if (phase.id === 1) return phase1Locked ? 'done' : 'active'
    if ((phase.id === 2 || phase.id === 3 || phase.id === 6) && phase1Locked) return 'available'
    return 'locked'
  }

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 h-screen z-30 flex flex-col transition-all duration-300',
        'border-r border-sidebar-border',
        'bg-[hsl(var(--sidebar))]',
        sidebarCollapsed ? 'w-14' : 'w-64'
      )}
    >
      {/* Logo */}
      <div className="flex items-center h-14 px-3 border-b border-sidebar-border shrink-0">
        {!sidebarCollapsed && (
          <div className="flex items-center gap-2 flex-1 min-w-0">
            <div className="w-7 h-7 rounded-lg bg-primary flex items-center justify-center shrink-0">
              <Beaker size={14} className="text-primary-foreground" />
            </div>
            <div className="min-w-0">
              <div className="text-sm font-semibold truncate">DataSense</div>
              <div className="text-[10px] text-muted-foreground truncate">Research Platform</div>
            </div>
          </div>
        )}
        <button
          onClick={toggleSidebar}
          className="p-1.5 rounded-md hover:bg-muted transition-colors ml-auto"
          title={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {sidebarCollapsed
            ? <PanelLeft size={16} className="text-muted-foreground" />
            : <PanelLeftClose size={16} className="text-muted-foreground" />
          }
        </button>
      </div>

      {/* Phase stepper */}
      <nav className="flex-1 overflow-y-auto py-4 px-2 space-y-1">
        {!sidebarCollapsed && (
          <div className="px-2 mb-3 text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
            Phases
          </div>
        )}
        {PHASES.map((phase, idx) => {
          const status = getPhaseStatus(phase)
          const Icon = PHASE_ICONS[idx]
          const isActive = location.pathname === `/phase/${phase.id}`
          const isLocked = status === 'locked'
          const color = PHASE_COLORS[idx]

          return (
            <div key={phase.id}>
              <Link
                to={isLocked ? '#' : `/phase/${phase.id}`}
                onClick={isLocked ? (e) => e.preventDefault() : undefined}
                className={cn(
                  'sidebar-item',
                  isActive && !isLocked ? 'sidebar-item-active' : 'sidebar-item-hover',
                  isLocked ? 'sidebar-item-locked' : '',
                )}
                title={sidebarCollapsed ? `Phase ${phase.id}: ${phase.name}` : undefined}
              >
                <div
                  className={cn(
                    'w-7 h-7 rounded-lg flex items-center justify-center shrink-0 transition-colors',
                    isActive ? 'bg-primary/20' : 'bg-muted/50',
                  )}
                  style={isActive ? { backgroundColor: `${color}20`, color } : {}}
                >
                  {status === 'done' ? (
                    <CheckCircle2 size={14} style={{ color }} />
                  ) : isLocked ? (
                    <Lock size={12} className="text-muted-foreground" />
                  ) : (
                    <Icon size={14} style={{ color: isActive ? color : undefined }} />
                  )}
                </div>

                {!sidebarCollapsed && (
                  <>
                    <div className="flex-1 min-w-0">
                      <div className={cn(
                        'text-xs font-medium truncate',
                        isActive ? 'text-primary' : isLocked ? 'text-muted-foreground' : ''
                      )}>
                        P{phase.id} · {phase.name}
                      </div>
                      {!isLocked && (
                        <div className="text-[10px] text-muted-foreground truncate">
                          {phase.description}
                        </div>
                      )}
                    </div>
                    {isActive && !isLocked && (
                      <ChevronRight size={12} className="text-primary shrink-0" />
                    )}
                    {isLocked && (
                      <span className="text-[9px] text-muted-foreground shrink-0">LOCKED</span>
                    )}
                  </>
                )}
              </Link>

              {/* Phase 1→2 connector line */}
              {idx < PHASES.length - 1 && !sidebarCollapsed && (
                <div className="flex items-center ml-5 my-0.5">
                  <div className={cn(
                    'w-px h-3',
                    status === 'done' ? 'bg-primary/40' : 'bg-border'
                  )} />
                </div>
              )}
            </div>
          )
        })}
      </nav>

      {/* Bottom status */}
      {!sidebarCollapsed && (
        <div className="px-3 py-3 border-t border-sidebar-border">
          <div className="flex items-center gap-2">
            <div className={cn(
              'w-2 h-2 rounded-full',
              phase1Locked ? 'bg-green-500' : 'bg-amber-500 animate-pulse'
            )} />
            <span className="text-[11px] text-muted-foreground">
              {phase1Locked ? 'Phase 1 locked' : 'Phase 1 active'}
            </span>
          </div>
        </div>
      )}
    </aside>
  )
}
