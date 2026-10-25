import React from 'react'

export type EvidenceLevel = 'Strong' | 'Weak' | 'Inconclusive' | 'Negative' | 'Mixed'

interface EvidenceBadgeProps {
  level: EvidenceLevel | string
  className?: string
  showIcon?: boolean
}

export function EvidenceBadge({ level, className = '' }: EvidenceBadgeProps) {
  const norm = level.toLowerCase()
  let colorStyle = 'bg-slate-500/10 text-slate-400 border-slate-500/30'
  let dotColor = 'bg-slate-400'

  if (norm.includes('strong')) {
    colorStyle = 'bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 border-emerald-500/30'
    dotColor = 'bg-emerald-500'
  } else if (norm.includes('weak')) {
    colorStyle = 'bg-amber-500/10 text-amber-800 dark:text-amber-300 border-amber-500/30'
    dotColor = 'bg-amber-500'
  } else if (norm.includes('inconclusive')) {
    colorStyle = 'bg-slate-500/10 text-slate-800 dark:text-slate-200 border-slate-500/30'
    dotColor = 'bg-slate-500'
  } else if (norm.includes('negative')) {
    colorStyle = 'bg-rose-500/10 text-rose-800 dark:text-rose-300 border-rose-500/30'
    dotColor = 'bg-rose-500'
  } else if (norm.includes('mixed')) {
    colorStyle = 'bg-blue-500/10 text-blue-800 dark:text-blue-300 border-blue-500/30'
    dotColor = 'bg-blue-500'
  }

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border ${colorStyle} ${className}`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${dotColor}`} />
      <span>{level} Evidence</span>
    </span>
  )
}

export function Badge({ children, variant = 'default', className = '' }: { children: React.ReactNode; variant?: 'default' | 'outline' | 'secondary'; className?: string }) {
  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${
        variant === 'outline'
          ? 'border border-border text-foreground'
          : variant === 'secondary'
          ? 'bg-secondary text-secondary-foreground'
          : 'bg-primary/10 text-primary border border-primary/20'
      } ${className}`}
    >
      {children}
    </span>
  )
}
