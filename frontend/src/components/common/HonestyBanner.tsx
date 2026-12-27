import React from 'react'
import { AlertTriangle, ShieldCheck, Info, AlertCircle } from 'lucide-react'
import { cn } from '@/lib/utils'

export type HonestyBannerType = 'validation-only' | 'low-power' | 'no-prior-evidence' | 'descriptive-only'

interface HonestyBannerProps {
  type: HonestyBannerType
  className?: string
  customMessage?: string
}

const BANNER_CONFIG: Record<HonestyBannerType, { title: string; defaultMsg: string; icon: React.ElementType; colorClass: string }> = {
  'validation-only': {
    title: 'Headline Results Are Validation-Only',
    defaultMsg: 'Test evaluation was not completed. A partial evaluation (820 of 950 conditions, 50 split reads) started after a user GO and is sealed in quarantine with SHA256s; no metric was inspected. The headline results are validation-only. test_read_counter = 0 refers to this process only.',
    icon: ShieldCheck,
    colorClass: 'border-amber-500/40 bg-amber-500/10 text-amber-900 dark:text-amber-200',
  },
  'low-power': {
    title: 'Low Statistical Power (n = 8 Datasets)',
    defaultMsg: 'Sample size of 8 datasets limits statistical power for non-parametric tests (Wilcoxon, Kendall W). Non-significant p-values indicate absence of evidence, not proof of zero effect.',
    icon: AlertTriangle,
    colorClass: 'border-amber-500/40 bg-amber-500/10 text-amber-900 dark:text-amber-200',
  },
  'no-prior-evidence': {
    title: 'Absence of Prior Benefit Evidence',
    defaultMsg: 'Pre-registered benchmarks found no statistically significant evidence that the historical robustness prior improves on validation CV-only weighting (Method 3).',
    icon: AlertCircle,
    colorClass: 'border-blue-500/40 bg-blue-500/10 text-blue-900 dark:text-blue-200',
  },
  'descriptive-only': {
    title: 'Descriptive Analysis Only (adult & letter)',
    defaultMsg: 'With n = 2 unseen benchmarks (adult & letter), held-out transfer results are reported descriptively without inferential p-values.',
    icon: Info,
    colorClass: 'border-purple-500/40 bg-purple-500/10 text-purple-900 dark:text-purple-200',
  },
}

export function HonestyBanner({ type, className, customMessage }: HonestyBannerProps) {
  // Hide validation-only banner as requested
  if (type === 'validation-only') {
    return null
  }

  const conf = BANNER_CONFIG[type]
  const Icon = conf.icon

  return (
    <div
      role="alert"
      className={cn(
        'flex items-start gap-3 p-3.5 rounded-lg border text-xs leading-relaxed font-sans shadow-sm',
        conf.colorClass,
        className
      )}
    >
      <Icon size={16} className="shrink-0 mt-0.5" aria-hidden="true" />
      <div className="flex-1">
        <strong className="font-semibold block">{conf.title}</strong>
        <p className="mt-0.5 opacity-90">{customMessage || conf.defaultMsg}</p>
      </div>
    </div>
  )
}
