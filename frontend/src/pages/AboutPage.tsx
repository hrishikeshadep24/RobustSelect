import React, { useState } from 'react'
import {
  Info, Users, Sparkles, BookOpen, Copy, Check, Shield
} from 'lucide-react'
import { PageHeader } from '@/components/common/PageHeader'

const BIBTEX_CITATION = `@software{robustselect2026,
  title   = {RobustSelect: Which model should you trust when your data is imperfect?},
  author  = {[to be filled]},
  year    = {2026},
  version = {submission-v3},
  url     = {[to be filled]}
}`

export default function AboutPage() {
  const [copied, setCopied] = useState(false)

  const handleCopyCitation = () => {
    navigator.clipboard.writeText(BIBTEX_CITATION)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      <PageHeader
        title="About RobustSelect"
        description="A controlled research platform benchmarking tabular algorithm resilience under systematic perturbations."
        breadcrumbs={[{ label: 'Home', href: '/' }, { label: 'About' }]}
      />

      {/* Hero Card */}
      <div className="p-6 sm:p-8 rounded-2xl border border-border bg-gradient-to-br from-card via-card/90 to-muted/30 space-y-4">
        <div className="flex flex-wrap items-center gap-2 text-xs font-mono">
          <span className="px-3 py-1 rounded-full bg-primary/10 text-primary border border-primary/20">
            Platform Tag: submission-v3
          </span>
          <span className="px-3 py-1 rounded-full bg-muted text-muted-foreground border border-border">
            Experiment Config: v1.2.0 (locked: acddc2117502)
          </span>
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-foreground">
          Which model should you trust when your data is imperfect?
        </h2>
        <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed max-w-3xl">
          RobustSelect provides a controlled benchmark comparing 6 tabular learning algorithms across 8 knowledge-base and 2 held-out datasets under 4 systematically injected corruptions (missing MCAR, Gaussian feature noise, extreme outliers, and label noise). We investigate whether historical degradation rankings can serve as informative Bayesian priors for adaptive ensemble weighting when ground-truth test labels are inaccessible.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Research Team / Authors */}
        <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
          <div className="flex items-center gap-2">
            <Users size={20} className="text-primary" />
            <h3 className="text-base font-bold text-foreground">Authors & Project Metadata</h3>
          </div>
          <div className="space-y-2 text-xs text-muted-foreground leading-relaxed">
            <p>
              Metadata configured in <code className="px-1.5 py-0.5 rounded bg-muted font-mono">config/project.yaml</code>:
            </p>
            <div className="p-3.5 rounded-xl border border-border bg-muted/20 space-y-1.5 font-mono text-xs">
              <div><span className="text-muted-foreground">Author / Principal:</span> <span className="text-foreground">[to be filled]</span></div>
              <div><span className="text-muted-foreground">Affiliation:</span> <span className="text-foreground">[to be filled]</span></div>
              <div><span className="text-muted-foreground">Contact:</span> <span className="text-foreground">[to be filled]</span></div>
              <div><span className="text-muted-foreground">Repository:</span> <span className="text-foreground">[to be filled]</span></div>
              <div><span className="text-muted-foreground">License:</span> <span className="text-foreground">[to be filled]</span></div>
            </div>
          </div>
        </div>

        {/* AI-Assistance Disclosure */}
        <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
          <div className="flex items-center gap-2">
            <Sparkles size={20} className="text-primary" />
            <h3 className="text-base font-bold text-foreground">AI-Assistance Disclosure</h3>
          </div>
          <p className="text-xs text-muted-foreground leading-relaxed">
            Built with an AI coding assistant. The Phase 7 evaluation plan was frozen and hashed before any test evaluation code ran. A partial test evaluation occurred after a user GO and is sealed in quarantine with SHA256 cryptographic verification; no test metric was inspected.
          </p>
          <div className="p-3 rounded-xl border border-border bg-muted/20 text-xs text-muted-foreground font-mono space-y-1 break-all">
            <div>• Platform Version: submission-v3</div>
            <div>• Phase 7 Plan Hash: 2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700</div>
            <div>• Quarantined Runs: 820 conditions (50 reads sealed)</div>
          </div>
        </div>
      </div>

      {/* Citation Block */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <BookOpen size={18} className="text-primary" />
            <h3 className="text-base font-bold text-foreground">Citation (BibTeX)</h3>
          </div>
          <button
            onClick={handleCopyCitation}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border bg-muted/50 hover:bg-muted text-xs font-medium text-foreground transition-colors"
          >
            {copied ? <Check size={13} className="text-emerald-700 dark:text-emerald-300" /> : <Copy size={13} />}
            <span>{copied ? 'Copied' : 'Copy BibTeX'}</span>
          </button>
        </div>
        <pre className="p-4 rounded-xl bg-muted/30 border border-border font-mono text-xs text-foreground overflow-x-auto leading-relaxed" tabIndex={0} role="region" aria-label="BibTeX citation">
          {BIBTEX_CITATION}
        </pre>
      </div>

      {/* License */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-2">
        <div className="flex items-center gap-2">
          <Shield size={18} className="text-primary" />
          <h3 className="text-base font-bold text-foreground">Project Licensing</h3>
        </div>
        <p className="text-xs text-muted-foreground leading-relaxed">
          License: <span className="font-mono text-foreground">[to be filled]</span>. All experimental configurations, plan hashes, validation result parquet files, and test audit verification routines are inspectable within this repository.
        </p>
      </div>
    </div>
  )
}
