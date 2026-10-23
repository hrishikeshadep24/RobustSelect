import React, { useState, useEffect, useCallback } from 'react'
import {
  Lock, Unlock, CheckCircle2, AlertTriangle, XCircle, FileText,
  Download, Copy, Check, Sparkles, ArrowRight, ShieldCheck, RefreshCw
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { phase1Api, datasetsApi } from '@/lib/api'
import { useAppStore } from '@/store'
import { useNavigate } from 'react-router-dom'

interface ReviewLockTabProps {
  onLocked?: () => void
}

export function ReviewLockTab({ onLocked }: ReviewLockTabProps) {
  const navigate = useNavigate()
  const { phase1State, setPhase1State, unlockPhase } = useAppStore()

  const [loading, setLoading] = useState(true)
  const [config, setConfig] = useState<any>(null)
  const [yamlText, setYamlText] = useState('')
  const [validation, setValidation] = useState<{
    valid: boolean
    errors: string[]
    warnings: string[]
    checklist_done?: boolean
  } | null>(null)

  const [lockModalOpen, setLockModalOpen] = useState(false)
  const [locking, setLocking] = useState(false)
  const [copied, setCopied] = useState(false)
  const [justLocked, setJustLocked] = useState(false)
  const [selectingDatasets, setSelectingDatasets] = useState(false)

  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      const [cfg, val, state] = await Promise.all([
        phase1Api.getConfig(),
        phase1Api.validate().catch(() => ({ valid: false, errors: ['Could not validate.'], warnings: [] })),
        phase1Api.getState(),
      ])
      setConfig(cfg)
      setValidation(val as any)
      if (state) setPhase1State(state as any)

      // Format YAML or JSON
      try {
        setYamlText(typeof cfg === 'string' ? cfg : JSON.stringify(cfg, null, 2))
      } catch {
        setYamlText('')
      }
    } catch (err) {
      console.error('Error loading review data:', err)
    } finally {
      setLoading(false)
    }
  }, [setPhase1State])

  useEffect(() => {
    loadData()
  }, [loadData])

  const handleQuickSelect = async () => {
    setSelectingDatasets(true)
    try {
      await datasetsApi.runSelection({ target_n: 10, n_unseen: 2 })
      await loadData()
    } catch (err) {
      console.error('Quick selection failed:', err)
    } finally {
      setSelectingDatasets(false)
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(yamlText)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleDownloadDoc = async () => {
    try {
      const doc = await phase1Api.exportDocument()
      const blob = new Blob([doc], { type: 'text/markdown' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'PHASE1_RESEARCH_DESIGN_DOCUMENT.md'
      a.click()
      URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Export failed:', err)
    }
  }

  const handleLock = async () => {
    setLocking(true)
    try {
      const res = await phase1Api.lock() as any
      setLockModalOpen(false)
      setJustLocked(true)
      unlockPhase(2)
      await loadData()
      if (onLocked) onLocked()
    } catch (err: any) {
      alert(`Lock failed: ${err.message || err}`)
    } finally {
      setLocking(false)
    }
  }

  const handleUnlock = async () => {
    const reason = prompt('Enter reason for unlocking Phase 1 configuration:')
    if (!reason) return
    try {
      await phase1Api.unlock(reason)
      await loadData()
      if (onLocked) onLocked()
    } catch (err) {
      alert('Unlock failed')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center p-16 text-muted-foreground">
        <RefreshCw className="animate-spin mr-2" size={18} />
        Loading Phase 1 configuration and validation status...
      </div>
    )
  }

  const isLocked = phase1State?.locked

  return (
    <div className="space-y-8 pt-4">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight">Review & Lock Phase 1</h2>
          <p className="text-sm text-muted-foreground mt-1">
            Formal validation, design document export, and immutable configuration lock for reproducible execution.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleDownloadDoc}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg border border-border bg-card/60 hover:bg-card text-xs font-semibold transition-all"
          >
            <Download size={14} />
            Export Design Document (MD)
          </button>

          {isLocked ? (
            <button
              onClick={handleUnlock}
              className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg border border-border hover:bg-secondary text-xs font-semibold transition-all"
            >
              <Unlock size={14} />
              Unlock Phase 1
            </button>
          ) : (
            <button
              onClick={() => setLockModalOpen(true)}
              disabled={!validation?.valid}
              className={cn(
                'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all shadow-sm',
                validation?.valid
                  ? 'bg-primary text-primary-foreground hover:opacity-90 shadow-primary/20'
                  : 'bg-muted text-muted-foreground cursor-not-allowed opacity-60'
              )}
            >
              <Lock size={14} />
              Lock Phase 1 & Unlock Phase 2
            </button>
          )}
        </div>
      </div>

      {/* Just Locked Banner */}
      {(justLocked || isLocked) && (
        <div className="p-5 rounded-xl border border-emerald-500/40 bg-emerald-500/10 backdrop-blur space-y-3 animate-fade-in">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
                <ShieldCheck size={22} />
              </div>
              <div>
                <h3 className="font-bold text-foreground flex items-center gap-2">
                  Phase 1 Locked Successfully
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 font-mono">
                    IMMUTABLE
                  </span>
                </h3>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Version hash: <span className="font-mono text-emerald-400 font-bold">{phase1State?.config_version || 'v1.0.0'}</span> • Locked at: {phase1State?.locked_at ? new Date(phase1State.locked_at).toLocaleString() : 'Just now'}
                </p>
              </div>
            </div>

            <button
              onClick={() => navigate('/phase/2')}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-500 text-black font-bold text-xs hover:bg-emerald-400 transition-all shadow-lg shadow-emerald-500/20"
            >
              Proceed to Phase 2
              <ArrowRight size={14} />
            </button>
          </div>
          <div className="text-xs text-emerald-300/80 pl-13">
            Written to <code className="px-1.5 py-0.5 rounded bg-secondary font-mono text-foreground">config/experiment.yaml</code>. All subsequent phases (2–7) will consume this locked artifact.
          </div>
        </div>
      )}

      {/* Validation Checklist Card */}
      <div className="p-5 rounded-xl border border-border bg-card/60 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 className={validation?.valid ? 'text-emerald-400' : 'text-amber-400'} size={20} />
            <h3 className="font-semibold text-sm">Specification Validation Checks</h3>
          </div>
          <span
            className={cn(
              'text-xs px-2.5 py-0.5 rounded-full font-bold uppercase tracking-wider',
              validation?.valid
                ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                : 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
            )}
          >
            {validation?.valid ? 'All Criteria Satisfied' : 'Action Required'}
          </span>
        </div>

        {validation?.errors && validation.errors.length > 0 && (
          <div className="space-y-2 p-3.5 rounded-lg bg-rose-500/10 border border-rose-500/20 text-xs text-rose-300">
            <div className="font-bold flex items-center gap-2">
              <XCircle size={15} />
              Validation Errors ({validation.errors.length}):
            </div>
            <ul className="list-disc pl-5 space-y-1 text-rose-300/90">
              {validation.errors.map((err, i) => (
                <li key={i}>{err}</li>
              ))}
            </ul>
            {validation.errors.some(e => e.includes('dataset selection') || e.includes('datasets')) && (
              <div className="mt-2 pt-2 border-t border-rose-500/20">
                <button
                  onClick={handleQuickSelect}
                  disabled={selectingDatasets}
                  className="px-3 py-1.5 rounded bg-rose-500 text-white font-bold hover:bg-rose-600 transition-all flex items-center gap-1.5"
                >
                  <Sparkles size={12} />
                  {selectingDatasets ? 'Selecting...' : 'Auto-Select Optimal 10 Datasets (8 KB + 2 Unseen)'}
                </button>
              </div>
            )}
          </div>
        )}

        {validation?.warnings && validation.warnings.length > 0 && (
          <div className="space-y-1.5 p-3 rounded-lg bg-amber-500/10 border border-amber-500/20 text-xs text-amber-300">
            <div className="font-bold flex items-center gap-2">
              <AlertTriangle size={14} />
              Advisories & Coverage Notes:
            </div>
            <ul className="list-disc pl-5 space-y-0.5 text-amber-300/90">
              {validation.warnings.map((w, i) => (
                <li key={i}>{w}</li>
              ))}
            </ul>
          </div>
        )}

        {validation?.valid && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
            <div className="p-3 rounded-lg bg-secondary/30 border border-border flex items-center gap-2 text-foreground">
              <CheckCircle2 size={16} className="text-emerald-400 shrink-0" />
              <span>Dataset count & unseen split verified (≥2 unseen)</span>
            </div>
            <div className="p-3 rounded-lg bg-secondary/30 border border-border flex items-center gap-2 text-foreground">
              <CheckCircle2 size={16} className="text-emerald-400 shrink-0" />
              <span>Held-out severities strictly isolated from main grid</span>
            </div>
            <div className="p-3 rounded-lg bg-secondary/30 border border-border flex items-center gap-2 text-foreground">
              <CheckCircle2 size={16} className="text-emerald-400 shrink-0" />
              <span>Protocol ratios sum to 1.0 & CV stratified</span>
            </div>
          </div>
        )}
      </div>

      {/* Configuration YAML Preview */}
      <div className="p-5 rounded-xl border border-border bg-card/60 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <FileText className="text-primary" size={18} />
            <h3 className="font-semibold text-sm">Configuration Artifact Preview</h3>
            <span className="text-[11px] font-mono text-muted-foreground">config/experiment.yaml</span>
          </div>

          <button
            onClick={handleCopy}
            className="flex items-center gap-1 px-3 py-1 rounded bg-secondary hover:bg-secondary/80 text-xs font-mono text-foreground transition-all"
          >
            {copied ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
            {copied ? 'Copied' : 'Copy'}
          </button>
        </div>

        <div className="p-4 rounded-lg bg-black/60 border border-border font-mono text-xs text-emerald-300/90 overflow-x-auto max-h-[420px] leading-relaxed">
          <pre>{yamlText}</pre>
        </div>
      </div>

      {/* Lock Confirmation Modal */}
      {lockModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="max-w-md w-full rounded-2xl border border-border bg-card p-6 shadow-2xl space-y-4 animate-scale-in">
            <div className="w-12 h-12 rounded-full bg-primary/20 text-primary flex items-center justify-center mx-auto">
              <Lock size={24} />
            </div>

            <div className="text-center space-y-1">
              <h3 className="font-bold text-lg text-foreground">Lock Phase 1 Configuration?</h3>
              <p className="text-xs text-muted-foreground leading-relaxed">
                Locking finalizes all research questions, literature findings, dataset selections, and perturbation specifications.
              </p>
            </div>

            <div className="p-3.5 rounded-xl bg-secondary/50 border border-border text-xs space-y-2">
              <div className="flex items-center gap-2 text-foreground font-medium">
                <CheckCircle2 size={14} className="text-emerald-400" />
                Writes versioned <code className="text-primary font-mono">config/experiment.yaml</code>
              </div>
              <div className="flex items-center gap-2 text-foreground font-medium">
                <CheckCircle2 size={14} className="text-emerald-400" />
                Computes cryptographic SHA256 integrity hash
              </div>
              <div className="flex items-center gap-2 text-foreground font-medium">
                <CheckCircle2 size={14} className="text-emerald-400" />
                Unlocks Phase 2: Benchmark Execution
              </div>
            </div>

            <div className="flex gap-3 pt-2">
              <button
                onClick={() => setLockModalOpen(false)}
                className="flex-1 px-4 py-2 rounded-lg border border-border hover:bg-secondary text-xs font-semibold transition-all"
              >
                Cancel
              </button>
              <button
                onClick={handleLock}
                disabled={locking}
                className="flex-1 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-xs font-bold hover:opacity-90 transition-all flex items-center justify-center gap-1.5 shadow-md shadow-primary/20"
              >
                {locking ? 'Locking...' : 'Confirm & Lock'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
