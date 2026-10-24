import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Compass, ArrowRight, ShieldAlert, CheckCircle2, AlertTriangle,
  HelpCircle, Database, Cpu, Layers, Activity, FileText, ChevronRight,
  TrendingUp, Sparkles, Sliders, Target
} from 'lucide-react'
import { phase6Api } from '@/lib/api'
import { HonestyBanner } from '@/components/common/HonestyBanner'
import { TooltipInfo } from '@/components/common/TooltipInfo'

interface KpiData {
  datasets: number
  models: number
  perturbations: number
  totalRuns: number | null
}

const HEADLINE_FINDINGS = [
  {
    id: 'f1',
    badge: 'Mixed',
    badgeClass: 'bg-amber-500/10 text-amber-500 border-amber-500/30',
    title: 'Model Robustness Differs Substantially by Perturbation',
    description: 'Tree ensembles (Random Forest, XGBoost) preserve rank ordering and stability against extreme outliers and feature scaling, whereas KNN and linear classifiers collapse under label noise and out-of-range shifts.',
    link: '/insights#f1',
  },
  {
    id: 'f2',
    badge: 'Weak',
    badgeClass: 'bg-orange-500/10 text-orange-500 border-orange-500/30',
    title: 'Outlier Rankings Show Weak Evidence of Transfer',
    description: 'Rank orders of model degradation under heavy-tailed outlier corruption exhibit slight transfer across datasets, but transfer on other corruptions is near-random.',
    link: '/insights#f2',
  },
  {
    id: 'f3',
    badge: 'Inconclusive',
    badgeClass: 'bg-slate-500/10 text-slate-400 border-slate-500/30',
    title: 'No Evidence Similar Datasets Share Robustness Profiles',
    description: 'Meta-feature distance does not significantly correlate with model degradation distance (Mantel test r = -0.212, p = 0.424). Zero out of 120 correlation tests survive FDR 0.05.',
    link: '/insights#f4',
  },
  {
    id: 'f4',
    badge: 'Inconclusive',
    badgeClass: 'bg-slate-500/10 text-slate-400 border-slate-500/30',
    title: 'No Evidence Robustness Prior Improves on Validation Weighting',
    description: 'On 8 validation datasets, the adaptive hybrid ensemble (M5) is statistically indistinguishable from CV-weighted (M3). The Wilcoxon signed-rank test is inconclusive (W = 5.0, Holm p = 0.328).',
    link: '/ensemble#f5',
  },
]

const PIPELINE_STEPS = [
  { title: 'Datasets', desc: '8 KB + 2 Holdout', path: '/datasets', color: 'hsl(220 75% 52%)' },
  { title: 'Clean Bench', desc: '6 Estimators', path: '/benchmark', color: 'hsl(258 80% 65%)' },
  { title: 'Perturbations', desc: '6 Shifts x 4 Sevs', path: '/robustness', color: 'hsl(174 72% 48%)' },
  { title: 'Insights', desc: 'Findings F1–F4', path: '/insights', color: 'hsl(38 92% 55%)' },
  { title: 'Recommender', desc: 'Custom Upload', path: '/recommender', color: 'hsl(350 80% 62%)' },
  { title: 'Ensemble Studio', desc: 'Dynamic Alpha', path: '/ensemble', color: 'hsl(142 72% 45%)' },
  { title: 'Evidence', desc: 'Frozen Integrity', path: '/evidence', color: 'hsl(280 70% 60%)' },
]

export default function HomePage() {
  const [kpis, setKpis] = useState<KpiData>({
    datasets: 8,
    models: 6,
    perturbations: 6,
    totalRuns: null,
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    phase6Api.getResults()
      .then((data: any) => {
        if (!mounted) return
        setKpis({
          datasets: data.n_datasets ?? 8,
          models: 6,
          perturbations: 6,
          totalRuns: data.n_conditions ? data.n_conditions * (data.n_datasets ?? 8) : 660,
        })
      })
      .catch(() => {})
      .finally(() => {
        if (mounted) setLoading(false)
      })
    return () => { mounted = false }
  }, [])

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Honesty Banner */}
      <HonestyBanner type="validation-only" />

      {/* Hero Section */}
      <div className="relative overflow-hidden rounded-2xl border border-border bg-gradient-to-br from-card via-card/95 to-muted/40 p-6 sm:p-10 shadow-sm">
        <div className="max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono bg-primary/10 text-primary border border-primary/20">
            <Sparkles size={14} />
            <span>RobustSelect Research Platform</span>
          </div>

          <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-foreground leading-tight">
            Which model should you trust when your data is imperfect?
          </h1>

          <p className="text-sm sm:text-base text-muted-foreground leading-relaxed">
            A controlled, reproducible investigation into whether pre-computed model robustness profiles can serve as informative Bayesian priors for adaptive ensemble weighting when tabular models encounter synthetic noise, corruption, and label shifts.
          </p>

          <div className="flex flex-wrap items-center gap-3 pt-3">
            <Link
              to="/insights"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground font-semibold text-xs hover:opacity-90 transition-all shadow-md shadow-primary/20"
            >
              <span>Explore the Findings</span>
              <ArrowRight size={14} />
            </Link>
            <Link
              to="/recommender"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-secondary text-secondary-foreground font-semibold text-xs hover:bg-secondary/80 transition-all border border-border"
            >
              <Target size={14} />
              <span>Try It on Your Data</span>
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
            {kpis.datasets}
          </div>
          <div className="text-[11px] text-muted-foreground">
            + 2 held-out (Adult, Letter)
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
            LR, KNN, DT, RF, SVM, XGB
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
            4 severities each (24 conditions)
          </div>
        </div>

        <div className="p-4 rounded-xl border border-border bg-card shadow-sm space-y-1">
          <div className="flex items-center justify-between text-muted-foreground text-xs font-medium">
            <span>Evaluation Grid</span>
            <Activity size={16} className="text-amber-500" />
          </div>
          <div className="text-2xl font-bold font-mono text-foreground">
            {loading ? '…' : (kpis.totalRuns ?? 660)}
          </div>
          <div className="text-[11px] text-muted-foreground">
            520 perturbed + 140 baseline runs
          </div>
        </div>
      </div>

      {/* Interactive Pipeline Diagram */}
      <div className="p-6 rounded-2xl border border-border bg-card space-y-4">
        <div>
          <h2 className="text-base font-bold text-foreground">Research Pipeline Architecture</h2>
          <p className="text-xs text-muted-foreground">Click any phase stage to inspect its data, method rules, and empirical artifacts.</p>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-7 gap-2.5 pt-1">
          {PIPELINE_STEPS.map((s, idx) => (
            <Link
              key={s.path}
              to={s.path}
              className="p-3.5 rounded-xl border border-border bg-muted/20 hover:bg-muted/60 hover:border-primary/40 transition-all flex flex-col justify-between group"
            >
              <div className="space-y-1">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded" style={{ backgroundColor: `${s.color}20`, color: s.color }}>
                    0{idx + 1}
                  </span>
                  <ChevronRight size={12} className="text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
                </div>
                <div className="font-semibold text-xs text-foreground group-hover:text-primary transition-colors">
                  {s.title}
                </div>
                <div className="text-[10px] text-muted-foreground">
                  {s.desc}
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* "What We Found" Section */}
      <div className="space-y-4">
        <div>
          <h2 className="text-lg font-bold text-foreground">What We Found (Headline Findings)</h2>
          <p className="text-xs text-muted-foreground">
            Rigorous verdicts based on pre-registered statistical hypotheses, non-parametric tests, and FDR correction.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {HEADLINE_FINDINGS.map((f) => (
            <Link
              key={f.id}
              to={f.link}
              className="p-5 rounded-xl border border-border bg-card hover:border-primary/40 transition-all flex flex-col justify-between space-y-3 group"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono font-bold text-muted-foreground uppercase">
                    Finding {f.id.toUpperCase()}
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
                <span>Inspect empirical evidence</span>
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
            <div className="font-semibold text-foreground">1. No Prior Superiority Over CV Weighting</div>
            <p>
              We did <strong>not</strong> show that profile-informed Bayesian priors outperform simple dynamic CV weighting (M3) or equal weighting (M2). On the 8 validation datasets, M3 and M5 perform comparably, and the Wilcoxon signed-rank test is inconclusive (W = 5.0, Holm p = 0.328).
            </p>
          </div>

          <div className="p-3.5 rounded-xl bg-card/60 border border-border space-y-1.5">
            <div className="font-semibold text-foreground">2. Meta-Features Do Not Predict Shift Vulnerability</div>
            <p>
              We did <strong>not</strong> find that classic tabular meta-features (entropy, kurtosis, correlation) correlate reliably with model degradation. The Mantel test between meta-feature distance and perturbation response distance was null (r = -0.212, p = 0.424).
            </p>
          </div>

          <div className="p-3.5 rounded-xl bg-card/60 border border-border space-y-1.5">
            <div className="font-semibold text-foreground">3. Small Sample Size & Low Statistical Power</div>
            <p>
              With n = 8 validation datasets, the Wilcoxon signed-rank test has minimum achievable two-sided p-value of 1/2^7 = 0.0078 under unanimous rank agreement, giving limited statistical power to detect small effect sizes (Δ &lt; 0.005).
            </p>
          </div>

          <div className="p-3.5 rounded-xl bg-card/60 border border-border space-y-1.5">
            <div className="font-semibold text-foreground">4. Test Evaluation Was Not Completed</div>
            <p>
              Test evaluation was not completed in this submission build. A partial evaluation (820 of 950 conditions, 50 split reads) started after a user GO and is sealed in quarantine with SHA256s; no metric was inspected. Headline results reflect validation splits only.
            </p>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="pt-6 border-t border-border flex flex-col sm:flex-row items-center justify-between text-xs text-muted-foreground gap-3">
        <div className="flex items-center gap-2">
          <span>RobustSelect Platform v1.2.0</span>
          <span>•</span>
          <span className="font-mono">Config: acddc2117502</span>
        </div>
        <div className="flex items-center gap-4">
          <Link to="/evidence" className="hover:text-foreground transition-colors underline">
            Evidence & Reproducibility
          </Link>
          <Link to="/method" className="hover:text-foreground transition-colors underline">
            Methodology & Limitations
          </Link>
          <Link to="/about" className="hover:text-foreground transition-colors underline">
            About & Transparency
          </Link>
        </div>
      </footer>
    </div>
  )
}
