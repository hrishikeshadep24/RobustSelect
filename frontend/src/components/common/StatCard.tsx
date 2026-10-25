import React from 'react'
import { TooltipInfo } from './TooltipInfo'

interface StatCardProps {
  label: string
  value: string | number | React.ReactNode
  helperText?: string
  tooltip?: string
  icon?: React.ReactNode
  trend?: {
    value: string
    isPositive?: boolean
    neutral?: boolean
  }
  className?: string
}

export function StatCard({
  label,
  value,
  helperText,
  tooltip,
  icon,
  trend,
  className = '',
}: StatCardProps) {
  return (
    <div className={`p-4 rounded-xl border border-border bg-card/60 backdrop-blur-sm relative overflow-hidden transition-all duration-200 hover:border-border/80 ${className}`}>
      <div className="flex items-center justify-between text-xs text-muted-foreground mb-1.5">
        <span className="flex items-center gap-1 font-medium">
          {label}
          {tooltip && <TooltipInfo definition={tooltip} term={label} />}
        </span>
        {icon && <div className="text-muted-foreground/60">{icon}</div>}
      </div>
      <div className="text-2xl font-bold font-mono text-foreground tracking-tight">
        {value}
      </div>
      {(helperText || trend) && (
        <div className="mt-1 flex items-center gap-2 text-xs text-muted-foreground">
          {trend && (
            <span
              className={`font-mono text-[11px] font-semibold px-1.5 py-0.5 rounded ${
                trend.neutral
                  ? 'bg-muted text-muted-foreground'
                  : trend.isPositive
                  ? 'bg-emerald-500/10 text-emerald-800 dark:text-emerald-300'
                  : 'bg-rose-500/10 text-rose-800 dark:text-rose-300'
              }`}
            >
              {trend.value}
            </span>
          )}
          {helperText && <span className="truncate">{helperText}</span>}
        </div>
      )}
    </div>
  )
}
