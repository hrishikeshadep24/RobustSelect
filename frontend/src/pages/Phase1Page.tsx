import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { phase1Api } from '@/lib/api'
import { useAppStore } from '@/store'
import { cn } from '@/lib/utils'
import {
  BookOpen, Database, FlaskConical, CheckSquare, Lock,
  Check, AlertTriangle, ExternalLink,
} from 'lucide-react'
import { ResearchBriefTab } from '@/components/phase1/ResearchBriefTab'
import { LiteratureExplorerTab } from '@/components/phase1/LiteratureExplorerTab'
import { DatasetStudioTab } from '@/components/phase1/DatasetStudioTab'
import { ExperimentDesignTab } from '@/components/phase1/ExperimentDesignTab'
import { ReviewLockTab } from '@/components/phase1/ReviewLockTab'

const TABS = [
  { id: 'research', label: 'Research Brief', icon: BookOpen, checklistKey: 'research_question_finalized' },
  { id: 'literature', label: 'Literature Explorer', icon: FlaskConical, checklistKey: 'literature_reviewed' },
  { id: 'datasets', label: 'Dataset Studio', icon: Database, checklistKey: 'datasets_selected' },
  { id: 'design', label: 'Experiment Design', icon: CheckSquare, checklistKey: 'algorithms_selected' },
  { id: 'lock', label: 'Review & Lock', icon: Lock, checklistKey: 'config_locked' },
]

const CHECKLIST_LABELS: Record<string, string> = {
  research_question_finalized: 'Research question finalized',
  literature_reviewed: 'Literature reviewed',
  datasets_selected: 'Datasets selected',
  algorithms_selected: 'Algorithms selected',
  perturbations_defined: 'Perturbations defined',
  severities_metrics_defined: 'Severities & metrics defined',
  protocol_defined: 'Protocol defined',
  config_locked: 'Config locked',
}

const CHECKLIST_TABS: Record<string, string> = {
  research_question_finalized: 'research',
  literature_reviewed: 'literature',
  datasets_selected: 'datasets',
  algorithms_selected: 'design',
  perturbations_defined: 'design',
  severities_metrics_defined: 'design',
  protocol_defined: 'design',
  config_locked: 'lock',
}

export default function Phase1Page() {
  const navigate = useNavigate()
  const [activeTab, setActiveTab] = useState('research')
  const [checklist, setChecklist] = useState<Record<string, boolean>>({})
  const [checklistPct, setChecklistPct] = useState(0)
  const { phase1State, setPhase1State } = useAppStore()

  const loadChecklist = useCallback(async () => {
    try {
      const data = await phase1Api.getChecklist() as {
        items: { key: string; done: boolean; label: string }[]
        done: number
        total: number
        pct: number
      }
      const map: Record<string, boolean> = {}
      data.items.forEach(i => { map[i.key] = i.done })
      setChecklist(map)
      setChecklistPct(data.pct)
    } catch {
      // Backend may not be up yet
    }
  }, [])

  const loadState = useCallback(async () => {
    try {
      const state = await phase1Api.getState() as typeof phase1State
      if (state) setPhase1State(state)
    } catch {
      // Backend may not be up yet
    }
  }, [setPhase1State])

  useEffect(() => {
    loadChecklist()
    loadState()
    const interval = setInterval(loadChecklist, 10000)
    return () => clearInterval(interval)
  }, [loadChecklist, loadState])

  // Global keyboard shortcuts: g 1..7 = go to phase, ? = help
  useEffect(() => {
    let gPressed = false
    let gTimer: ReturnType<typeof setTimeout>
    const handler = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return
      if (e.key === 'g') {
        gPressed = true
        gTimer = setTimeout(() => { gPressed = false }, 1000)
      }
      if (gPressed && /^[1-7]$/.test(e.key)) {
        clearTimeout(gTimer)
        gPressed = false
        navigate(`/phase/${e.key}`)
      }
    }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [navigate])

  const isLocked = phase1State?.locked ?? false

  return (
    <div className="space-y-6">
      {/* Page header */}
      <div>
        <div className="flex items-center gap-3 mb-1">
          <div className="w-8 h-8 rounded-lg bg-primary/15 flex items-center justify-center">
            <FlaskConical size={16} className="text-primary" />
          </div>
          <div>
            <h1 className="text-xl font-semibold">Phase 1 — Research Foundation & Experiment Design</h1>
            <p className="text-sm text-muted-foreground">
              Define the research problem and lock the experimental configuration
            </p>
          </div>
          {isLocked && (
            <span className="ml-auto flex items-center gap-1.5 px-3 py-1 rounded-full bg-green-500/15 text-green-600 dark:text-green-400 border border-green-500/30 text-xs font-medium">
              <Lock size={12} /> LOCKED v{phase1State?.config_version?.slice(0, 8)}
            </span>
          )}
        </div>
      </div>

      {/* Phase 1 progress checklist card */}
      <div className="rounded-xl border border-border bg-card p-5">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-sm font-semibold flex items-center gap-2">
            <CheckSquare size={16} className="text-primary" />
            Phase 1 Progress Checklist
          </h2>
          <span className="text-sm font-semibold text-primary">{checklistPct}%</span>
        </div>

        {/* Progress bar */}
        <div className="h-2 rounded-full bg-muted mb-4 overflow-hidden">
          <div
            className="h-full rounded-full bg-gradient-to-r from-primary to-accent-teal transition-all duration-700"
            style={{ width: `${checklistPct}%` }}
          />
        </div>

        {/* Checklist items */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          {Object.entries(CHECKLIST_LABELS).map(([key, label]) => {
            const done = checklist[key] ?? false
            const tabTarget = CHECKLIST_TABS[key]
            return (
              <button
                key={key}
                onClick={() => tabTarget && setActiveTab(tabTarget)}
                className={cn(
                  'flex items-center gap-2 px-3 py-2 rounded-lg border text-left text-xs transition-all',
                  done
                    ? 'border-green-500/30 bg-green-500/10 text-green-600 dark:text-green-400'
                    : 'border-border bg-muted/30 text-muted-foreground hover:bg-muted',
                )}
              >
                <div className={cn(
                  'w-4 h-4 rounded-full flex items-center justify-center shrink-0 border',
                  done ? 'bg-green-500 border-green-500' : 'border-muted-foreground/50'
                )}>
                  {done && <Check size={10} className="text-white" />}
                </div>
                <span className="leading-tight">{label}</span>
              </button>
            )
          })}
        </div>

        {/* Warning if not locked */}
        {!isLocked && checklistPct === 100 && (
          <div className="mt-3 flex items-center gap-2 text-xs text-amber-600 dark:text-amber-400">
            <AlertTriangle size={12} />
            All items done — click <strong>Review & Lock</strong> to finalize Phase 1.
          </div>
        )}
      </div>

      {/* Tab navigation */}
      <div className="border-b border-border">
        <div className="flex gap-1">
          {TABS.map(tab => {
            const Icon = tab.icon
            const isDone = checklist[tab.checklistKey] ?? false
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  'flex items-center gap-2 px-4 py-2.5 text-sm font-medium border-b-2 transition-all',
                  activeTab === tab.id
                    ? 'border-primary text-primary'
                    : 'border-transparent text-muted-foreground hover:text-foreground hover:border-border'
                )}
              >
                <Icon size={14} />
                {tab.label}
                {isDone && (
                  <span className="w-4 h-4 rounded-full bg-green-500/20 flex items-center justify-center">
                    <Check size={10} className="text-green-500" />
                  </span>
                )}
              </button>
            )
          })}
        </div>
      </div>

      {/* Tab content */}
      <div className="animate-fade-in">
        {activeTab === 'research' && <ResearchBriefTab />}
        {activeTab === 'literature' && <LiteratureExplorerTab />}
        {activeTab === 'datasets' && <DatasetStudioTab />}
        {activeTab === 'design' && <ExperimentDesignTab />}
        {activeTab === 'lock' && (
          <ReviewLockTab
            onLocked={() => {
              loadChecklist()
              loadState()
            }}
          />
        )}
      </div>
    </div>
  )
}
