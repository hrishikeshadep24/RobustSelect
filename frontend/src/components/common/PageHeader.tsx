import React from 'react'
import { Badge } from '@/components/common/EvidenceBadge'

interface PageHeaderProps {
  title: string
  description?: string
  badge?: string
  statusTag?: 'validation' | 'cached' | 'not executed' | 'ready'
  actions?: React.ReactNode
  breadcrumbs?: Array<{ label: string; href?: string }>
}

export function PageHeader({
  title,
  description,
  badge,
  statusTag,
  actions,
  breadcrumbs,
}: PageHeaderProps) {
  return (
    <div className="mb-6 space-y-2 border-b border-border/50 pb-5">
      {breadcrumbs && breadcrumbs.length > 0 && (
        <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs text-muted-foreground mb-1">
          {breadcrumbs.map((crumb, idx) => (
            <React.Fragment key={idx}>
              {idx > 0 && <span className="opacity-40">/</span>}
              {crumb.href ? (
                <a href={crumb.href} className="hover:text-foreground transition-colors">
                  {crumb.label}
                </a>
              ) : (
                <span className="text-foreground font-medium">{crumb.label}</span>
              )}
            </React.Fragment>
          ))}
        </nav>
      )}

      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5 flex-wrap">
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-foreground">
              {title}
            </h1>
            {badge && (
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-primary/10 text-primary border border-primary/20 font-medium">
                {badge}
              </span>
            )}
            {statusTag && (
              <span
                className={`text-[11px] font-mono uppercase tracking-wider px-2 py-0.5 rounded border ${
                  statusTag === 'validation'
                    ? 'bg-blue-500/10 text-blue-800 dark:text-blue-300 border-blue-500/30'
                    : statusTag === 'cached'
                    ? 'bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 border-emerald-500/30'
                    : statusTag === 'not executed'
                    ? 'bg-amber-500/10 text-amber-800 dark:text-amber-300 border-amber-500/30'
                    : 'bg-muted text-muted-foreground border-border'
                }`}
              >
                {statusTag}
              </span>
            )}
          </div>
          {description && (
            <p className="text-sm text-muted-foreground mt-1 max-w-3xl leading-relaxed">
              {description}
            </p>
          )}
        </div>
        {actions && <div className="flex items-center gap-2 shrink-0">{actions}</div>}
      </div>
    </div>
  )
}
