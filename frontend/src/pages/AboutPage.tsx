import React, { useState } from 'react'
import {
  Info, Users, Sparkles, BookOpen, Copy, Check, Shield, Code, GitBranch
} from 'lucide-react'
import { PageHeader } from '@/components/common/PageHeader'

const BIBTEX_CITATION = `@software{robustselect2026,
  title   = {RobustSelect: Bayesian Prior Ensembling Under Systematic Tabular Distribution Shifts},
  author  = {Research Team & Contributors},
  year    = {2026},
  version = {2.0.0},
  url     = {https://github.com/robustselect/robustselect}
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
        description="A research platform for benchmarking tabular model resilience under synthetic perturbations and evaluating Bayesian prior ensemble weighting."
        breadcrumbs={[{ label: 'Home', href: '/' }, { label: 'About' }]}
      />

      {/* Hero Card */}
      <div className="p-6 sm:p-8 rounded-2xl border border-border bg-gradient-to-br from-card via-card/90 to-muted/30 space-y-4">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono bg-primary/10 text-primary border border-primary/20">
          <span>RobustSelect · Version 2.0.0</span>
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-foreground">
          Which model should you trust when your data is imperfect?
        </h2>
        <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed max-w-3xl">
          RobustSelect provides a controlled benchmark comparing 6 tabular learning algorithms across 8 knowledge-base and 2 held-out datasets under 6 systematically injected corruptions. We investigate whether historical degradation rankings can serve as informative Bayesian priors for adaptive ensemble weighting when ground-truth test labels are inaccessible.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Research Team Placeholder */}
        <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
          <div className="flex items-center gap-2">
            <Users size={20} className="text-primary" />
            <h3 className="text-base font-bold text-foreground">Research Team & Authors</h3>
          </div>
          <div className="space-y-2 text-xs text-muted-foreground leading-relaxed">
            <p>
              Developed as an open-source reproducibility study adhering to the Open Science Framework (OSF) pre-registration guidelines.
            </p>
            <div className="p-3.5 rounded-xl border border-border bg-muted/20 space-y-1 font-mono">
              <div className="text-foreground font-semibold">Principal Investigator: Research Team</div>
              <div>Affiliation: Computational Data Intelligence Group</div>
              <div>Contact: <span className="text-primary">research@robustselect.org</span></div>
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
            In accordance with international publication guidelines, we disclose that an agentic coding assistant was employed during software construction for code generation, frontend component implementation, automated test suites, and documentation packaging.
          </p>
          <div className="p-3.5 rounded-xl border border-border bg-muted/20 text-xs text-muted-foreground space-y-1">
            <div>• <strong>Experimental Design & Hypotheses:</strong> Authored and frozen by researchers.</div>
            <div>• <strong>Pre-registration & Verification:</strong> Hash-locked prior to code execution.</div>
            <div>• <strong>Verification & Integrity:</strong> Cryptographically verified via SHA-256 digests.</div>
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
            {copied ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
            <span>{copied ? 'Copied' : 'Copy BibTeX'}</span>
          </button>
        </div>
        <pre className="p-4 rounded-xl bg-muted/30 border border-border font-mono text-xs text-foreground overflow-x-auto leading-relaxed">
          {BIBTEX_CITATION}
        </pre>
      </div>

      {/* License */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-2">
        <div className="flex items-center gap-2">
          <Shield size={18} className="text-primary" />
          <h3 className="text-base font-bold text-foreground">Open Source License</h3>
        </div>
        <p className="text-xs text-muted-foreground leading-relaxed">
          Released under the <strong>MIT License</strong>. Free for academic and commercial use with attribution. All experimental logs, plan hashes, and verification routines are publicly inspectable.
        </p>
      </div>
    </div>
  )
}
