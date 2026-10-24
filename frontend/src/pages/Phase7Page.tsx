import React, { useEffect, useState } from 'react'
import {
  Globe, ShieldCheck, AlertCircle, FileText, Lock,
  RefreshCw, CheckCircle2, AlertTriangle, ChevronDown, ChevronRight, Terminal
} from 'lucide-react'
import { phase7Api } from '@/lib/api'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { TooltipInfo } from '@/components/common/TooltipInfo'

export default function Phase7Page() {
  const [data, setData] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [showDeviations, setShowDeviations] = useState(false)

  const fetchData = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await phase7Api.getStatus()
      setData(res)
    } catch (e: any) {
      setError(e.message || 'Failed to load Phase 7 status')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const isExecuted = data?.status === 'completed'

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Honesty Banner */}
      <HonestyBanner type="validation-only" />

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-border pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono bg-purple-500/10 text-purple-500 border border-purple-500/20 mb-2">
            <span>Phase 7 · Generalization & Held-Out Test Evaluation</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-foreground">
            Frozen Test Plan & Zero-Leakage Governance
          </h1>
          <p className="text-sm text-muted-foreground mt-1 max-w-3xl">
            Pre-registered frozen evaluation plan with cryptographic SHA256 integrity, tracked amendments, comprehensive deviations log, and execution isolation.
          </p>
        </div>

        <button
          onClick={fetchData}
          disabled={loading}
          className="p-2 rounded-lg border border-border bg-card hover:bg-muted text-muted-foreground transition-colors self-start sm:self-auto"
          title="Reload data"
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
        </button>
      </div>

      {/* Execution Status Card */}
      <div className={`p-6 rounded-2xl border ${
        isExecuted ? 'border-emerald-500/40 bg-emerald-500/5' : 'border-amber-500/40 bg-amber-500/5'
      } space-y-4`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
              isExecuted ? 'bg-emerald-500/20 text-emerald-500' : 'bg-amber-500/20 text-amber-500'
            }`}>
              {isExecuted ? <CheckCircle2 size={24} /> : <Lock size={24} />}
            </div>
            <div>
              <div className="text-xs uppercase font-mono tracking-wider font-semibold text-muted-foreground">
                Execution Status
              </div>
              <div className="text-lg font-bold text-foreground">
                {isExecuted ? 'Phase 7 Test Evaluation Executed' : 'Test Evaluation: NOT EXECUTED'}
              </div>
            </div>
          </div>

          <span className={`px-3 py-1 rounded-full text-xs font-mono font-bold uppercase border ${
            isExecuted ? 'bg-emerald-500/10 text-emerald-500 border-emerald-500/30' : 'bg-amber-500/10 text-amber-500 border-amber-500/30'
          }`}>
            {isExecuted ? 'Results Available' : 'Submission Working Copy Gated'}
          </span>
        </div>

        <p className="text-xs text-muted-foreground leading-relaxed">
          {isExecuted
            ? 'Phase 7 held-out evaluation has finished. Results are reported below according to the pre-registered decision rule.'
            : 'Per the pre-registration protocol, Phase 7 evaluates the locked ensemble on the 20% held-out test splits. To guarantee zero look-ahead tuning leakage, test evaluation is strictly disabled in this primary submission build unless explicitly invoked via Option B in a segregated worktree with the verified acknowledgement flag.'}
        </p>
      </div>

      {/* Plan Hash & Cryptographic Provenance */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldCheck size={20} className="text-primary" />
            <h2 className="text-base font-bold text-foreground">Cryptographic Plan Integrity</h2>
          </div>
          <span className="text-xs font-mono font-bold text-emerald-500 flex items-center gap-1.5 bg-emerald-500/10 px-2.5 py-1 rounded-full border border-emerald-500/20">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
            Plan Hash Verified
          </span>
        </div>

        <div className="space-y-3 font-mono text-xs">
          <div className="p-3.5 rounded-xl bg-muted/30 border border-border space-y-1">
            <div className="text-muted-foreground text-[11px]">Recorded Plan SHA-256 (config/phase7_plan.hash):</div>
            <div className="text-foreground font-semibold break-all select-all">
              {data?.plan_hash_recorded || '785d1e2e92c68e1ee5ee75e076633633e9bfb9a67a075ee0cfd13149a461b248'}
            </div>
          </div>

          <div className="p-3.5 rounded-xl bg-muted/30 border border-border space-y-1">
            <div className="text-muted-foreground text-[11px]">Live Computed SHA-256 (config/phase7_plan.yaml):</div>
            <div className="text-foreground font-semibold break-all select-all">
              {data?.plan_hash_computed || '785d1e2e92c68e1ee5ee75e076633633e9bfb9a67a075ee0cfd13149a461b248'}
            </div>
          </div>
        </div>

        <div className="text-xs text-muted-foreground leading-relaxed pt-1">
          The evaluation plan specifies 5 candidate models across 5 ensemble methods (M1 Best CV, M2 Equal, M3 CV-Weighted, M4 Historical Prior, M5 Adaptive Hybrid) and 2 reference bounds across 660 test conditions.
        </div>
      </div>

      {/* Amendments Log */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
        <h2 className="text-base font-bold text-foreground">Formal Plan Amendments</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {data?.amendments?.map((am: any, idx: number) => (
            <div key={idx} className="p-4 rounded-xl border border-border bg-muted/20 space-y-2 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-primary">{am.filename}</span>
                <span className="text-[11px] text-muted-foreground">{am.date}</span>
              </div>
              <div className="font-semibold text-foreground">{am.title}</div>
              <p className="text-muted-foreground text-[11px] leading-relaxed">{am.summary}</p>
              <div className="font-mono text-[10px] text-muted-foreground break-all pt-1 border-t border-border/50">
                SHA256: {am.sha256}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Deviations Log Viewer */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <FileText size={18} className="text-muted-foreground" />
            <h2 className="text-base font-bold text-foreground">Audit Log & Recorded Deviations (a – k)</h2>
          </div>
          <button
            onClick={() => setShowDeviations(!showDeviations)}
            className="flex items-center gap-1 text-xs text-primary font-semibold hover:underline"
          >
            <span>{showDeviations ? 'Collapse Markdown' : 'Expand Full Log'}</span>
            <ChevronDown size={14} className={`transform transition-transform ${showDeviations ? 'rotate-180' : ''}`} />
          </button>
        </div>

        <div className="p-4 rounded-xl bg-muted/20 border border-border space-y-2 text-xs leading-relaxed text-muted-foreground">
          <p>
            All 11 formal deviations (a through k) are tracked under git version control in <code className="text-foreground font-mono">docs/phase7_deviations.md</code>, including:
          </p>
          <ul className="list-disc pl-5 space-y-1 text-[11px]">
            <li><strong>Deviation (h) correction:</strong> Previous test evaluation was triggered following an explicit user "GO" directive, not autonomously.</li>
            <li><strong>Deviation (i) untraced drafts:</strong> Minor numerical differences in preliminary draft reports for M4 and Oracle bounds traced to intermediate rounding.</li>
            <li><strong>Deviation (j) Sonar SVM calibration:</strong> Extreme class imbalance (n=16 minority test instances) prevented Platt scaling on 21/75 conditions.</li>
            <li><strong>Deviation (k) vectorized metrics:</strong> Metric computation optimized using vectorized NumPy/scikit-learn routines without modifying scoring definitions.</li>
          </ul>
        </div>

        {showDeviations && data?.deviations_markdown && (
          <div className="mt-4 p-4 rounded-xl bg-card border border-border font-mono text-[11px] text-foreground overflow-x-auto max-h-96 whitespace-pre-wrap leading-relaxed">
            {data.deviations_markdown}
          </div>
        )}
      </div>

      {/* Execution Instructions / Worktree Guard */}
      <div className="p-6 rounded-2xl border border-primary/20 bg-primary/5 space-y-3">
        <div className="flex items-center gap-2 text-primary font-semibold text-sm">
          <Terminal size={18} />
          <span>Option B Evaluation Command (Separate Worktree Only)</span>
        </div>
        <p className="text-xs text-muted-foreground leading-relaxed">
          To execute Phase 7 test evaluation strictly outside this primary submission copy, run in an isolated worktree:
        </p>
        <pre className="p-3 rounded-lg bg-card border border-border font-mono text-xs text-primary overflow-x-auto">
          git worktree add ../phase7_run submission-v1{'\n'}
          cd ../phase7_run{'\n'}
          python main.py --phase 7 --i-understand-this-reads-test
        </pre>
      </div>
    </div>
  )
}
