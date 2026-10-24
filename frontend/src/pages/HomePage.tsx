import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Compass, ArrowRight, ShieldAlert, CheckCircle2, AlertTriangle,
  HelpCircle, Database, Cpu, Layers, Activity, FileText, ChevronRight
} from 'lucide-react'
import { phase6Api } from '@/lib/api'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { TooltipInfo } from '@/components/common/TooltipInfo'

interface KpiData {
  datasets: number | null
  models: number
  perturbations: number
  totalRuns: number | null
  runtime: number | null
}

const FINDINGS = [
  {
    id: 'f1',
    phase: 4,
    badge: 'Mixed',
    badgeClass: 'bg-amber-500/10 text-amber-500 border-amber-500/30',
    title: 'F1: Algorithm-Specific Robustness Hierarchy',
    description: 'Tree ensembles (Random Forest, Gradient Boosting) preserve rank accuracy better across perturbations, but Neural/Linear models degrade rapidly under label noise and out-of-range shifts.',
  },
  {
    id: 'f2',
    phase: 4,
    badge: 'Mixed',
    badgeClass: 'bg-amber-500/10 text-amber-500 border-amber-500/30',
    title: 'F2: Asymmetric Perturbation Sensitivity',
    description: 'Label noise and extreme missingness induce catastrophic Macro-F1 collapse, whereas linear feature scaling has zero impact on decision-tree based estimators.',
  },
  {
    id: 'f3',
    phase: 4,
    badge: 'Weak',
    badgeClass: 'bg-orange-500/10 text-orange-500 border-orange-500/30',
    title: 'F3: Imbalance vs Noise Vulnerability Interaction',
    description: 'Naturally imbalanced datasets exhibit compounding fragility when subjected to synthetic label flip or extreme class drop.',
  },
  {
    id: 'f4',
    phase: 4,
    badge: 'Inconclusive',
    badgeClass: 'bg-slate-500/10 text-slate-400 border-slate-500/30',
    title: 'F4: Meta-Feature & Dissimilarity Independence',
    description: 'Standard meta-feature distance fails to predict perturbation degradation patterns (Mantel test r=0.038, p=0.428; 0/120 correlations survive FDR 0.05).',
  },
  {
    id: 'f5',
    phase: 6,
    badge: 'Inconclusive',
    badgeClass: 'bg-slate-500/10 text-slate-400 border-slate-500/30',
    title: 'F5: Adaptive Ensemble vs Standard Baselines',
    description: 'The adaptive hybrid ensemble (M5) achieves unweighted mean Macro-F1 of 0.8117 vs CV-weighted (M3) 0.8121. Difference is not statistically significant (W=5.0, Holm p=0.328).',
  },
  {
    id: 'f6',
    phase: 6,
    badge: 'Inconclusive',
    badgeClass: 'bg-slate-500/10 text-slate-400 border-slate-500/30',
    title: 'F6: Prior Shrinkage Parameter Selection',
    description: 'Pure CV-likelihood weights (alpha=0.0) match or slightly outperform positive prior weights (alpha>0) across 8 validation datasets.',
  },
  {
    id: 'f7',
    phase: 6,
    badge: 'Inconclusive',
    badgeClass: 'bg-slate-500/10 text-slate-400 border-slate-500/30',
    title: 'F7: Profile-Informed vs Agnostic Priors',
    description: 'In-distribution profile priors provide no demonstrable gain over uniform agnostic priors in LODO evaluation.',
  },
]

const PHASES_LIST = [
  { id: 1, name: 'Foundation', desc: 'Protocol, Pre-registration & Locked Seed Grid', status: 'Done', color: 'hsl(220 75% 52%)' },
  { id: 2, name: 'Clean Bench', desc: '5 Candidate Estimators on 8 Unperturbed Datasets', status: 'Done', color: 'hsl(258 80% 65%)' },
  { id: 3, name: 'Perturbations', desc: '6 Controlled Shifts x 4 Severity Levels x 8 Datasets', status: 'Done', color: 'hsl(174 72% 48%)' },
  { id: 4, name: 'Profiling', desc: 'Stress Profiles, Meta-Features & Mantel Test', status: 'Validation-Only', color: 'hsl(38 92% 55%)' },
  { id: 5, name: 'Knowledge Base', desc: 'LODO Evaluation & Unseen Dataset Prior Engine', status: 'Validation-Only', color: 'hsl(350 80% 62%)' },
  { id: 6, name: 'Adaptive Ensemble', desc: 'Evaluation Grid (660 Runs), Alpha Tuning & Wilcoxon', status: 'Validation-Only', color: 'hsl(142 72% 45%)' },
  { id: 7, name: 'Generalization', desc: 'Frozen Test Plan & Zero-Leakage Execution Gate', status: 'Not Run', color: 'hsl(280 70% 60%)' },
]

export default function HomePage() {
  const [kpis, setKpis] = useState<KpiData>({
    datasets: 8,
    models: 5,
    perturbations: 6,
    totalRuns: null,
    runtime: null,
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    phase6Api.getResults()
      .then((data: any) => {
        if (!mounted) return
        setKpis({
          datasets: data.n_datasets ?? 8,
          models: 5,
          perturbations: 6,
          totalRuns: data.n_conditions ? data.n_conditions * (data.n_datasets ?? 8) : 660,
          runtime: data.runtime_seconds ?? null,
        })
      })
      .catch(() => {
        // Safe fallback
      })
      .finally(() => {
        if (mounted) setLoading(false)
      })
    return () => { mounted = false }
  }, [])

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Honesty Banner */}
      <HonestyBanner type="validation-only" />

      {/* Hero Header */}
      <div className="relative overflow-hidden rounded-2xl border border-border bg-gradient-to-br from-card via-card/90 to-muted/30 p-8 shadow-sm">
        <div className="max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono bg-primary/10 text-primary border border-primary/20">
            <Compass size={14} />
            <span>Research Investigation · Submission Edition</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-foreground">
            Do Historical Stress Profiles Improve Dynamic Classifier Ensemble Weights Under Distribution Shift?
          </h1>

          <p className="text-sm sm:text-base text-muted-foreground leading-relaxed">
            A controlled, reproducible investigation into whether pre-computed model robustness profiles can serve as informative Bayesian priors for adaptive ensemble weighting when tabular models encounter synthetic noise, corruption, and label shifts.
          </p>

          <div className="flex flex-wrap items-center gap-3 pt-2">
            <Link
              to="/phase/6"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground font-semibold text-xs hover:opacity-90 transition-all shadow-md shadow-primary/20"
            >
              <span>Explore Phase 6 Benchmark Studio</span>
              <ArrowRight size={14} />
            </Link>
            <Link
              to="/phase/1"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-secondary text-secondary-foreground font-semibold text-xs hover:bg-secondary/80 transition-all border border-border"
            >
              <span>View Research Foundation</span>
            </Link>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border border-border bg-card shadow-sm space-y-1">
          <div className="flex items-center justify-between text-muted-foreground text-xs font-medium">
            <span>Validation Datasets</span>
            <Database size={16} className="text-primary" />
          </div>
          <div className="text-2xl font-bold font-mono text-foreground">
            {kpis.datasets ?? 'unavailable'}
          </div>
          <div className="text-[11px] text-muted-foreground">
            + 2 descriptive holdouts (Adult, Letter)
          </div>
        </div>

        <div className="p-4 rounded-xl border border-border bg-card shadow-sm space-y-1">
          <div className="flex items-center justify-between text-muted-foreground text-xs font-medium">
            <span>Base Estimators</span>
            <Cpu size={16} className="text-emerald-500" />
          </div>
          <div className="text-2xl font-bold font-mono text-foreground">
            {kpis.models}
          </div>
          <div className="text-[11px] text-muted-foreground">
            LR, RF, GBDT, SVM, MLP
          </div>
        </div>

        <div className="p-4 rounded-xl border border-border bg-card shadow-sm space-y-1">
          <div className="flex items-center justify-between text-muted-foreground text-xs font-medium">
            <span>Shift Types</span>
            <Layers size={16} className="text-purple-500" />
          </div>
          <div className="text-2xl font-bold font-mono text-foreground">
            {kpis.perturbations}
          </div>
          <div className="text-[11px] text-muted-foreground">
            4 severities each (24 conditions + clean)
          </div>
        </div>

        <div className="p-4 rounded-xl border border-border bg-card shadow-sm space-y-1">
          <div className="flex items-center justify-between text-muted-foreground text-xs font-medium">
            <span>Evaluation Grid</span>
            <Activity size={16} className="text-amber-500" />
          </div>
          <div className="text-2xl font-bold font-mono text-foreground">
            {loading ? 'loading…' : (kpis.totalRuns ?? 660)}
          </div>
          <div className="text-[11px] text-muted-foreground">
            520 perturbed + 140 clean baseline runs
          </div>
        </div>
      </div>

      {/* Interactive Pipeline Diagram */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-bold text-foreground">Experimental Architecture Pipeline</h2>
            <p className="text-xs text-muted-foreground">Click any phase step to inspect its data, method rules, and result artifacts.</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-7 gap-2 pt-2">
          {PHASES_LIST.map((p, idx) => (
            <Link
              key={p.id}
              to={`/phase/${p.id}`}
              className="p-3.5 rounded-xl border border-border bg-muted/20 hover:bg-muted/50 hover:border-primary/40 transition-all flex flex-col justify-between group"
            >
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded" style={{ backgroundColor: `${p.color}20`, color: p.color }}>
                    Phase {p.id}
                  </span>
                  <ChevronRight size={12} className="text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
                </div>
                <div className="font-semibold text-xs text-foreground leading-snug group-hover:text-primary transition-colors">
                  {p.name}
                </div>
                <div className="text-[10px] text-muted-foreground leading-relaxed line-clamp-2">
                  {p.desc}
                </div>
              </div>

              <div className="pt-3">
                <span className={`text-[9px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded ${
                  p.status === 'Done' ? 'bg-emerald-500/10 text-emerald-500' :
                  p.status === 'Validation-Only' ? 'bg-amber-500/10 text-amber-500' :
                  'bg-slate-500/10 text-slate-400'
                }`}>
                  {p.status}
                </span>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* Headline Findings Cards */}
      <div className="space-y-4">
        <div>
          <h2 className="text-lg font-bold text-foreground">Headline Findings (F1 – F7)</h2>
          <p className="text-xs text-muted-foreground">
            Rigorous verdicts based on pre-registered statistical hypotheses, non-parametric tests, and FDR correction.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {FINDINGS.map((f) => (
            <Link
              key={f.id}
              to={`/phase/${f.phase}`}
              className="p-4 rounded-xl border border-border bg-card hover:border-primary/40 transition-all flex flex-col justify-between space-y-3 group"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-mono text-muted-foreground">
                    Finding {f.id.toUpperCase()} · Phase {f.phase}
                  </span>
                  <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-full border ${f.badgeClass}`}>
                    {f.badge}
                  </span>
                </div>
                <h3 className="text-sm font-bold text-foreground group-hover:text-primary transition-colors">
                  {f.title}
                </h3>
                <p className="text-xs text-muted-foreground leading-relaxed">
                  {f.description}
                </p>
              </div>

              <div className="flex items-center text-[11px] text-primary font-medium gap-1 pt-1">
                <span>Inspect in Phase {f.phase}</span>
                <ChevronRight size={12} />
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* Honest "What We Did NOT Show" Panel */}
      <div className="p-6 rounded-2xl border border-amber-500/30 bg-amber-500/5 space-y-4">
        <div className="flex items-center gap-2">
          <AlertTriangle size={20} className="text-amber-500 shrink-0" />
          <h2 className="text-base font-bold text-foreground">What We Did NOT Show (Honest Scientific Disclosure)</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-muted-foreground leading-relaxed">
          <div className="p-3.5 rounded-xl bg-card/60 border border-border space-y-1.5">
            <div className="font-semibold text-foreground">1. No Prior Superiority</div>
            <p>
              We did <strong>not</strong> show that profile-informed Bayesian priors outperform simple dynamic CV weighting (M3) or equal weighting (M2). On the 8 validation datasets, M3 achieves 0.8121 vs M5 0.8117, and the Wilcoxon test is inconclusive (W = 5.0, Holm p = 0.328).
            </p>
          </div>

          <div className="p-3.5 rounded-xl bg-card/60 border border-border space-y-1.5">
            <div className="font-semibold text-foreground">2. Meta-Features Do Not Predict Shift Vulnerability</div>
            <p>
              We did <strong>not</strong> find that classic tabular meta-features (entropy, kurtosis, correlation) correlate reliably with model degradation. The Mantel test between meta-feature distance and perturbation response distance was null (r = 0.038, p = 0.428).
            </p>
          </div>

          <div className="p-3.5 rounded-xl bg-card/60 border border-border space-y-1.5">
            <div className="font-semibold text-foreground">3. Small Sample Size & Low Power</div>
            <p>
              With n = 8 validation datasets, the Wilcoxon signed-rank test has minimum achievable two-sided p-value of 1/2^7 = 0.0078 under unanimous rank agreement, giving limited statistical power to detect small effect sizes (Δ &lt; 0.005).
            </p>
          </div>

          <div className="p-3.5 rounded-xl bg-card/60 border border-border space-y-1.5">
            <div className="font-semibold text-foreground">4. Phase 7 Test Set Is Unseen</div>
            <p>
              This submission reports results on the validation sets only. The Phase 7 test evaluation has <strong>not</strong> been executed in this main copy, preserving strict test integrity under the frozen plan hash.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
