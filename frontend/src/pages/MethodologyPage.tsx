import React, { useEffect, useState } from 'react'
import {
  BookOpen, Download, Copy, Check, FileText, ShieldCheck,
  AlertTriangle, Code, ChevronRight
} from 'lucide-react'
import { methodologyApi } from '@/lib/api'
import { PageHeader } from '@/components/common/PageHeader'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { Skeleton, ErrorState } from '@/components/common/StateViews'

export default function MethodologyPage() {
  const [content, setContent] = useState<string>('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [copied, setCopied] = useState(false)
  const [viewMode, setViewMode] = useState<'styled' | 'raw'>('styled')

  useEffect(() => {
    let mounted = true
    methodologyApi.getContent()
      .then((res) => {
        if (!mounted) return
        setContent(res.content || '')
      })
      .catch((err) => {
        if (mounted) setError(err.message || 'Failed to load methodology document')
      })
      .finally(() => {
        if (mounted) setLoading(false)
      })
    return () => { mounted = false }
  }, [])

  const handleCopy = () => {
    navigator.clipboard.writeText(content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleDownload = () => {
    const blob = new Blob([content], { type: 'text/markdown;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'robustselect_methodology.md')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title="Methodology & Limitations" statusTag="validation" />
        <Skeleton className="h-20" />
        <Skeleton className="h-96" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="space-y-6">
        <PageHeader title="Methodology & Limitations" statusTag="validation" />
        <ErrorState message={error} onRetry={() => window.location.reload()} />
      </div>
    )
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <HonestyBanner type="validation-only" />

      <PageHeader
        title="Methodology & Limitations"
        description="Comprehensive formal specification of experimental protocols, leakage guards, alpha grid selection disclosures, and empirical limitations. Rendered directly from docs/methodology.md."
        statusTag="validation"
        breadcrumbs={[{ label: 'Home', href: '/' }, { label: 'Methodology' }]}
        actions={
          <div className="flex items-center gap-2">
            <button
              onClick={() => setViewMode(viewMode === 'styled' ? 'raw' : 'styled')}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border bg-card hover:bg-muted text-xs font-medium text-foreground transition-colors"
            >
              <Code size={13} />
              <span>{viewMode === 'styled' ? 'View Raw Markdown' : 'View Styled'}</span>
            </button>
            <button
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border bg-card hover:bg-muted text-xs font-medium text-foreground transition-colors"
            >
              {copied ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
              <span>{copied ? 'Copied' : 'Copy'}</span>
            </button>
            <button
              onClick={handleDownload}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-primary text-primary-foreground text-xs font-semibold hover:opacity-90 transition-opacity"
            >
              <Download size={13} />
              <span>Download .md</span>
            </button>
          </div>
        }
      />

      {viewMode === 'raw' ? (
        <div className="p-6 rounded-2xl border border-border bg-card font-mono text-xs text-foreground overflow-x-auto whitespace-pre-wrap leading-relaxed" tabIndex={0} role="region" aria-label="Methodology raw markdown">
          {content}
        </div>
      ) : (
        <div className="p-4 sm:p-10 rounded-2xl border border-border bg-card/70 space-y-6 text-foreground leading-relaxed max-w-full overflow-hidden break-words [overflow-wrap:anywhere]">
          {/* Render markdown content with beautiful typography */}
          <div className="space-y-4 text-xs sm:text-sm break-words [overflow-wrap:anywhere]">
            {content.split('\n\n').map((block, idx) => {
              if (block.startsWith('# ')) {
                return (
                  <h1 key={idx} className="text-2xl sm:text-3xl font-extrabold text-foreground border-b border-border pb-3">
                    {block.replace(/^#\s+/, '')}
                  </h1>
                )
              }
              if (block.startsWith('## ')) {
                return (
                  <h2 key={idx} className="text-lg sm:text-xl font-bold text-foreground mt-6 pt-4 border-t border-border/50">
                    {block.replace(/^##\s+/, '')}
                  </h2>
                )
              }
              if (block.startsWith('### ')) {
                return (
                  <h3 key={idx} className="text-sm sm:text-base font-semibold text-primary mt-4">
                    {block.replace(/^###\s+/, '')}
                  </h3>
                )
              }
              if (block.startsWith('> ')) {
                return (
                  <blockquote key={idx} className="p-4 rounded-xl border-l-4 border-primary bg-primary/5 text-foreground italic text-xs leading-relaxed">
                    {block.replace(/^>\s+/, '')}
                  </blockquote>
                )
              }
              if (block.startsWith('---')) {
                return <hr key={idx} className="border-border my-6" />
              }
              if (block.startsWith('- ') || block.startsWith('1. ')) {
                const lines = block.split('\n')
                return (
                  <ul key={idx} className="space-y-1.5 pl-5 list-disc text-muted-foreground text-xs leading-relaxed">
                    {lines.map((l, lIdx) => (
                      <li key={lIdx} className="text-foreground">
                        {l.replace(/^[-*]\s+|\d+\.\s+/, '')}
                      </li>
                    ))}
                  </ul>
                )
              }
              return (
                <p key={idx} className="text-muted-foreground leading-relaxed text-xs sm:text-sm">
                  {block}
                </p>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
