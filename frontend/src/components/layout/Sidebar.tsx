import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAppStore } from '@/store'
import { cn } from '@/lib/utils'
import {
  Home, Database, BarChart3, Zap, Brain, Target, TrendingUp,
  ShieldCheck, BookOpen, Info, PanelLeftClose, PanelLeft, Layers
} from 'lucide-react'

export interface NavItem {
  name: string
  path: string
  icon: React.ElementType
  category?: 'explore' | 'tools' | 'governance'
}

export const NAV_ITEMS: NavItem[] = [
  { name: 'Overview', path: '/', icon: Home, category: 'explore' },
  { name: 'Datasets', path: '/datasets', icon: Database, category: 'explore' },
  { name: 'Clean Benchmark', path: '/benchmark', icon: BarChart3, category: 'explore' },
  { name: 'Perturbation Lab', path: '/robustness', icon: Zap, category: 'explore' },
  { name: 'Cross-Dataset Insights', path: '/insights', icon: Brain, category: 'explore' },
  { name: 'Model Recommender', path: '/recommender', icon: Target, category: 'tools' },
  { name: 'Ensemble Studio', path: '/ensemble', icon: TrendingUp, category: 'tools' },
  { name: 'Evidence & Reproducibility', path: '/evidence', icon: ShieldCheck, category: 'governance' },
  { name: 'Methodology', path: '/method', icon: BookOpen, category: 'governance' },
  { name: 'About & Transparency', path: '/about', icon: Info, category: 'governance' },
]

export function Sidebar() {
  const location = useLocation()
  const { sidebarCollapsed, toggleSidebar } = useAppStore()

  const isCurrent = (path: string) => {
    if (path === '/') return location.pathname === '/'
    return location.pathname === path || location.pathname.startsWith(`${path}/`)
  }

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 h-screen z-30 hidden md:flex flex-col transition-all duration-300',
        'border-r border-sidebar-border',
        'bg-[hsl(var(--sidebar))]',
        sidebarCollapsed ? 'w-14' : 'w-64'
      )}
    >
      {/* Header Logo */}
      <div className="flex items-center h-14 px-3.5 border-b border-sidebar-border shrink-0">
        {!sidebarCollapsed && (
          <Link to="/" className="flex items-center gap-2.5 flex-1 min-w-0 group">
            <div className="w-7 h-7 rounded-lg bg-primary flex items-center justify-center shrink-0 shadow-sm group-hover:scale-105 transition-transform">
              <Layers size={14} className="text-primary-foreground" />
            </div>
            <div className="min-w-0">
              <div className="text-sm font-bold truncate text-foreground tracking-tight">RobustSelect</div>
              <div className="text-[10px] text-muted-foreground truncate leading-none">Research Platform</div>
            </div>
          </Link>
        )}
        <button
          onClick={toggleSidebar}
          className="p-1.5 rounded-md hover:bg-muted transition-colors ml-auto text-muted-foreground hover:text-foreground"
          title={sidebarCollapsed ? 'Expand navigation' : 'Collapse navigation'}
          aria-label={sidebarCollapsed ? 'Expand navigation' : 'Collapse navigation'}
        >
          {sidebarCollapsed ? <PanelLeft size={16} /> : <PanelLeftClose size={16} />}
        </button>
      </div>

      {/* Navigation items */}
      <nav aria-label="Main Navigation" className="flex-1 overflow-y-auto py-3 px-2 space-y-4">
        {/* Explore Group */}
        <div className="space-y-0.5">
          {!sidebarCollapsed && (
            <div className="px-2.5 pb-1 text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
              Explore
            </div>
          )}
          {NAV_ITEMS.filter(item => item.category === 'explore').map((item) => {
            const Icon = item.icon
            const active = isCurrent(item.path)
            return (
              <Link
                key={item.path}
                to={item.path}
                className={cn(
                  'flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs font-medium transition-colors group',
                  active
                    ? 'bg-primary/10 text-primary font-semibold shadow-xs'
                    : 'text-muted-foreground hover:bg-muted/60 hover:text-foreground'
                )}
                title={sidebarCollapsed ? item.name : undefined}
              >
                <div className={cn(
                  'w-7 h-7 rounded-lg flex items-center justify-center shrink-0 transition-colors',
                  active ? 'bg-primary text-primary-foreground' : 'bg-muted/40 text-muted-foreground group-hover:text-foreground'
                )}>
                  <Icon size={14} />
                </div>
                {!sidebarCollapsed && <span className="truncate">{item.name}</span>}
              </Link>
            )
          })}
        </div>

        {/* Tools Group */}
        <div className="space-y-0.5">
          {!sidebarCollapsed && (
            <div className="px-2.5 pb-1 text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
              Tools & Ensembles
            </div>
          )}
          {NAV_ITEMS.filter(item => item.category === 'tools').map((item) => {
            const Icon = item.icon
            const active = isCurrent(item.path)
            return (
              <Link
                key={item.path}
                to={item.path}
                className={cn(
                  'flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs font-medium transition-colors group',
                  active
                    ? 'bg-primary/10 text-primary font-semibold shadow-xs'
                    : 'text-muted-foreground hover:bg-muted/60 hover:text-foreground'
                )}
                title={sidebarCollapsed ? item.name : undefined}
              >
                <div className={cn(
                  'w-7 h-7 rounded-lg flex items-center justify-center shrink-0 transition-colors',
                  active ? 'bg-primary text-primary-foreground' : 'bg-muted/40 text-muted-foreground group-hover:text-foreground'
                )}>
                  <Icon size={14} />
                </div>
                {!sidebarCollapsed && <span className="truncate">{item.name}</span>}
              </Link>
            )
          })}
        </div>

        {/* Governance Group */}
        <div className="space-y-0.5">
          {!sidebarCollapsed && (
            <div className="px-2.5 pb-1 text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
              Governance
            </div>
          )}
          {NAV_ITEMS.filter(item => item.category === 'governance').map((item) => {
            const Icon = item.icon
            const active = isCurrent(item.path)
            return (
              <Link
                key={item.path}
                to={item.path}
                className={cn(
                  'flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs font-medium transition-colors group',
                  active
                    ? 'bg-primary/10 text-primary font-semibold shadow-xs'
                    : 'text-muted-foreground hover:bg-muted/60 hover:text-foreground'
                )}
                title={sidebarCollapsed ? item.name : undefined}
              >
                <div className={cn(
                  'w-7 h-7 rounded-lg flex items-center justify-center shrink-0 transition-colors',
                  active ? 'bg-primary text-primary-foreground' : 'bg-muted/40 text-muted-foreground group-hover:text-foreground'
                )}>
                  <Icon size={14} />
                </div>
                {!sidebarCollapsed && <span className="truncate">{item.name}</span>}
              </Link>
            )
          })}
        </div>
      </nav>

      {/* Footer */}
      {!sidebarCollapsed && (
        <div className="p-3 border-t border-sidebar-border bg-muted/10 text-[11px] text-muted-foreground space-y-1">
          <div className="flex items-center justify-between font-mono text-[10px]">
            <span>Config: <strong className="text-foreground">acddc2117502</strong></span>
            <span>v1.2.0</span>
          </div>
        </div>
      )}
    </aside>
  )
}
