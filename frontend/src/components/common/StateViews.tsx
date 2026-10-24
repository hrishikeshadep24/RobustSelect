import React from 'react'
import { AlertCircle, RefreshCw, FolderSearch } from 'lucide-react'

export function Skeleton({ className = '' }: { className?: string }) {
  return (
    <div className={`animate-pulse bg-muted rounded-md ${className}`} />
  )
}

export function SkeletonCard() {
  return (
    <div className="p-5 rounded-xl border border-border bg-card space-y-3">
      <Skeleton className="h-4 w-1/3" />
      <Skeleton className="h-8 w-1/2" />
      <Skeleton className="h-3 w-3/4" />
    </div>
  )
}

interface EmptyStateProps {
  title?: string
  description?: string
  actionLabel?: string
  onAction?: () => void
  icon?: React.ReactNode
}

export function EmptyState({
  title = 'No records found',
  description = 'There is no data to display for the current selection.',
  actionLabel,
  onAction,
  icon,
}: EmptyStateProps) {
  return (
    <div className="py-12 px-4 text-center rounded-xl border border-dashed border-border bg-card/30 flex flex-col items-center justify-center space-y-3">
      <div className="p-3 rounded-full bg-muted text-muted-foreground">
        {icon || <FolderSearch size={24} />}
      </div>
      <h4 className="text-sm font-semibold text-foreground">{title}</h4>
      <p className="text-xs text-muted-foreground max-w-sm">{description}</p>
      {actionLabel && onAction && (
        <button
          type="button"
          onClick={onAction}
          className="mt-2 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-primary text-primary-foreground text-xs font-semibold hover:opacity-90 transition-opacity"
        >
          {actionLabel}
        </button>
      )}
    </div>
  )
}

interface ErrorStateProps {
  title?: string
  message?: string
  onRetry?: () => void
}

export function ErrorState({
  title = 'Failed to load data',
  message = 'An unexpected error occurred while communicating with the server.',
  onRetry,
}: ErrorStateProps) {
  return (
    <div className="py-10 px-4 text-center rounded-xl border border-destructive/20 bg-destructive/5 flex flex-col items-center justify-center space-y-3">
      <div className="p-3 rounded-full bg-destructive/10 text-destructive">
        <AlertCircle size={24} />
      </div>
      <h4 className="text-sm font-semibold text-foreground">{title}</h4>
      <p className="text-xs text-muted-foreground max-w-sm">{message}</p>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-2 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border bg-card hover:bg-muted text-xs font-medium text-foreground transition-colors"
        >
          <RefreshCw size={12} />
          <span>Retry</span>
        </button>
      )}
    </div>
  )
}
