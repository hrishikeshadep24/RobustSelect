import React from 'react'
import { useParams, Link } from 'react-router-dom'
import { Lock, ArrowLeft, ShieldAlert, Sparkles, CheckCircle2 } from 'lucide-react'
import { PHASES } from '@/types'
import { useAppStore } from '@/store'

export default function PhasePlaceholderPage({ phaseId }: { phaseId?: number }) {
  const params = useParams<{ id: string }>()
  const id = phaseId ?? (params.id ? parseInt(params.id, 10) : 2)
  const phase = PHASES.find(p => p.id === id) || PHASES[1]
  const { phases } = useAppStore()
  const currentPhaseStatus = phases.find(p => p.id === id)?.status ?? 'locked'

  return (
    <div className="max-w-4xl mx-auto py-16 px-4 text-center space-y-6">
      <div className="relative inline-block">
        <div className="w-20 h-20 rounded-2xl bg-secondary/80 border border-border flex items-center justify-center text-3xl mx-auto shadow-inner">
          {phase.icon}
        </div>
        <div className="absolute -bottom-2 -right-2 w-8 h-8 rounded-full bg-amber-500/20 border border-amber-500/40 text-amber-400 flex items-center justify-center shadow-lg">
          <Lock size={14} />
        </div>
      </div>

      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono bg-secondary text-muted-foreground border border-border">
          <span>Phase {phase.id} of 7</span>
          <span>•</span>
          <span className="uppercase text-amber-400 font-semibold">{currentPhaseStatus}</span>
        </div>
        <h1 className="text-3xl font-extrabold tracking-tight text-foreground">
          {phase.name}
        </h1>
        <p className="text-muted-foreground max-w-lg mx-auto text-sm leading-relaxed">
          {phase.description}
        </p>
      </div>

      <div className="max-w-md mx-auto p-5 rounded-xl border border-border bg-card/60 backdrop-blur text-left space-y-3">
        <div className="flex items-center gap-2 text-foreground font-semibold text-xs uppercase tracking-wider text-muted-foreground">
          <ShieldAlert size={14} className="text-amber-400" />
          Prerequisite Dependency
        </div>
        <p className="text-xs text-muted-foreground leading-relaxed">
          This phase is strictly gated. Execution requires the outputs and locked configuration of{' '}
          <strong className="text-foreground">Phase {phase.id - 1}</strong>.
        </p>
        <div className="p-3 rounded-lg bg-secondary/50 border border-border/50 text-xs text-muted-foreground flex items-center justify-between">
          <span>Required Artifact:</span>
          <code className="text-primary font-mono text-[11px]">
            {phase.id === 2 ? 'config/experiment.yaml' : `artifacts/phase${phase.id - 1}_results.parquet`}
          </code>
        </div>
      </div>

      <div className="pt-4">
        <Link
          to="/phase/1"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground font-bold text-xs hover:opacity-90 transition-all shadow-md shadow-primary/20"
        >
          <ArrowLeft size={14} />
          Return to Phase 1 (Research Foundation)
        </Link>
      </div>
    </div>
  )
}
