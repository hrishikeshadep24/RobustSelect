import React, { useState } from 'react'
import { Info } from 'lucide-react'
import { cn } from '@/lib/utils'

interface TooltipInfoProps {
  term?: string
  text?: string
  definition?: string
  className?: string
  children?: React.ReactNode
}

export function TooltipInfo({ term, text, definition, className, children }: TooltipInfoProps) {
  const [open, setOpen] = useState(false)
  const displayTitle = term || ''
  const displayContent = text || definition || ''

  return (
    <span className={cn('relative inline-flex items-center gap-1 group', className)}>
      {children ? <span>{children}</span> : term ? <span>{term}</span> : null}
      <button
        type="button"
        aria-label={`Definition of ${displayTitle || 'term'}`}
        onClick={() => setOpen(!open)}
        onMouseEnter={() => setOpen(true)}
        onMouseLeave={() => setOpen(false)}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        className="text-muted-foreground/70 hover:text-foreground focus:outline-none focus:ring-1 focus:ring-primary rounded p-0.5 inline-flex items-center"
      >
        <Info size={12} className="shrink-0" />
      </button>

      {open && (
        <span
          role="tooltip"
          className="absolute z-50 bottom-full left-1/2 -translate-x-1/2 mb-2 w-64 p-2.5 rounded-lg bg-popover text-popover-foreground text-[11px] leading-snug border border-border shadow-xl backdrop-blur-md pointer-events-none transition-all duration-150 animate-in fade-in"
        >
          {displayTitle && <span className="font-semibold block text-xs text-foreground mb-1">{displayTitle}</span>}
          <span className="text-muted-foreground">{displayContent}</span>
        </span>
      )}
    </span>
  )
}
