import { useState, useEffect } from 'react'
import { researchApi } from '@/lib/api'
import { cn } from '@/lib/utils'
import { ChevronDown, ChevronRight, AlertOctagon, Info } from 'lucide-react'

interface RQ {
  id: string
  question: string
  phases: string[]
}

interface PipelineStage {
  stage: number
  name: string
  phase: string
  tooltip: string
}

export function ResearchBriefTab() {
  const [definition, setDefinition] = useState<{
    central_question: string
    core_principle: string
    research_questions: RQ[]
    objectives: { id: string; text: string; phase: string }[]
    do_not_rules: string[]
    pipeline_stages: PipelineStage[]
  } | null>(null)
  const [expandedRQs, setExpandedRQs] = useState<Set<string>>(new Set(['RQ1']))

  useEffect(() => {
    researchApi.getDefinition().then(d => setDefinition(d as typeof definition))
  }, [])

  if (!definition) {
    return (
      <div className="space-y-4">
        {[...Array(3)].map((_, i) => (
          <div key={i} className="h-24 rounded-xl shimmer" />
        ))}
      </div>
    )
  }

  const objectivesByPhase: Record<string, typeof definition.objectives> = {}
  definition.objectives.forEach(o => {
    objectivesByPhase[o.phase] = objectivesByPhase[o.phase] || []
    objectivesByPhase[o.phase].push(o)
  })

  return (
    <div className="space-y-8">
      {/* Core principle banner */}
      <div className="flex items-center gap-3 px-5 py-3 rounded-xl bg-primary/10 border border-primary/20">
        <div className="w-8 h-8 rounded-lg bg-primary/20 flex items-center justify-center shrink-0">
          <Info size={16} className="text-primary" />
        </div>
        <div>
          <div className="text-xs font-semibold text-primary uppercase tracking-wider mb-0.5">Core Principle</div>
          <div className="text-sm font-medium">{definition.core_principle}</div>
        </div>
      </div>

      {/* Central Research Question */}
      <div className="rounded-xl border border-border bg-card overflow-hidden">
        <div className="px-6 py-4 border-b border-border bg-gradient-to-r from-primary/5 to-transparent">
          <h2 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">
            Central Research Question
          </h2>
          <p className="text-lg font-medium leading-relaxed text-balance">
            "{definition.central_question}"
          </p>
        </div>

        {/* Pipeline diagram */}
        <div className="px-6 py-5">
          <div className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-4">
            Research Pipeline
          </div>
          <div className="flex items-center gap-0 overflow-x-auto pb-2">
            {definition.pipeline_stages.map((stage, i) => (
              <div key={stage.stage} className="flex items-center shrink-0">
                <div className="group relative">
                  <div className={cn(
                    'flex flex-col items-center gap-1 px-3 py-2.5 rounded-lg border transition-all cursor-default',
                    'hover:border-primary/50 hover:bg-primary/5',
                    'border-border bg-muted/30'
                  )}>
                    <div className="w-7 h-7 rounded-full bg-primary/15 flex items-center justify-center text-xs font-bold text-primary">
                      {stage.stage}
                    </div>
                    <div className="text-[10px] font-medium text-center leading-tight max-w-20">
                      {stage.name}
                    </div>
                    <div className="text-[9px] text-muted-foreground">{stage.phase}</div>
                  </div>
                  {/* Tooltip */}
                  <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2 py-1.5 rounded-md bg-popover border border-border shadow-lg
                                  text-[11px] whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                    {stage.tooltip}
                  </div>
                </div>
                {i < definition.pipeline_stages.length - 1 && (
                  <div className="flex items-center px-1">
                    <ChevronRight size={14} className="text-muted-foreground" />
                  </div>
                )}
              </div>
            ))}
            {/* Final node */}
            <div className="flex items-center pl-1">
              <ChevronRight size={14} className="text-muted-foreground" />
              <div className="flex flex-col items-center gap-1 px-3 py-2.5 rounded-lg border border-primary/50 bg-primary/10 cursor-default ml-1">
                <div className="w-7 h-7 rounded-full bg-primary flex items-center justify-center text-xs font-bold text-primary-foreground">
                  ★
                </div>
                <div className="text-[10px] font-semibold text-center text-primary leading-tight max-w-20">
                  Adaptive Ensemble
                </div>
                <div className="text-[9px] text-primary/70">Phase 5-6</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* RQ1-RQ6 */}
      <div>
        <h2 className="text-sm font-semibold mb-3">Research Questions (RQ1–RQ6)</h2>
        <div className="space-y-2">
          {definition.research_questions.map(rq => {
            const expanded = expandedRQs.has(rq.id)
            return (
              <div key={rq.id} className="rounded-lg border border-border overflow-hidden">
                <button
                  onClick={() => {
                    setExpandedRQs(prev => {
                      const next = new Set(prev)
                      expanded ? next.delete(rq.id) : next.add(rq.id)
                      return next
                    })
                  }}
                  className="w-full flex items-center gap-3 px-4 py-3 hover:bg-muted/50 transition-colors text-left"
                >
                  <span className="w-10 text-xs font-bold text-primary shrink-0">{rq.id}</span>
                  <span className="flex-1 text-sm">{rq.question}</span>
                  <div className="flex items-center gap-2 shrink-0">
                    {rq.phases.map(p => (
                      <span key={p} className="text-[10px] px-2 py-0.5 rounded-full bg-muted text-muted-foreground">
                        {p}
                      </span>
                    ))}
                    {expanded ? <ChevronDown size={14} className="text-muted-foreground" />
                              : <ChevronRight size={14} className="text-muted-foreground" />}
                  </div>
                </button>
                {expanded && (
                  <div className="px-4 pb-3 text-sm text-muted-foreground border-t border-border pt-2 bg-muted/20">
                    <strong>Answered in:</strong> {rq.phases.join(', ')}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </div>

      {/* Objectives by phase */}
      <div>
        <h2 className="text-sm font-semibold mb-3">12 Research Objectives</h2>
        <div className="space-y-4">
          {Object.entries(objectivesByPhase).map(([phase, objectives]) => (
            <div key={phase} className="rounded-lg border border-border overflow-hidden">
              <div className="px-4 py-2 bg-muted/30 border-b border-border">
                <span className="text-xs font-semibold text-muted-foreground">{phase}</span>
              </div>
              <div className="divide-y divide-border">
                {objectives.map(obj => (
                  <div key={obj.id} className="flex items-start gap-3 px-4 py-3">
                    <span className="text-xs font-mono text-muted-foreground shrink-0 mt-0.5">{obj.id}</span>
                    <span className="text-sm">{obj.text}</span>
                    <span className={cn(
                      'shrink-0 text-[10px] px-2 py-0.5 rounded-full',
                      obj.phase === 'Phase 1'
                        ? 'bg-primary/15 text-primary'
                        : 'bg-muted text-muted-foreground'
                    )}>
                      {obj.phase === 'Phase 1' ? '✓ This phase' : 'Future'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Do NOT do panel */}
      <div className="danger-banner">
        <AlertOctagon size={18} className="text-destructive shrink-0 mt-0.5" />
        <div>
          <div className="font-semibold text-destructive mb-2 text-sm">Phase 1 — Do NOT Do</div>
          <ul className="space-y-1.5">
            {definition.do_not_rules.map((rule, i) => (
              <li key={i} className="text-sm text-foreground/80">
                • {rule}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}
