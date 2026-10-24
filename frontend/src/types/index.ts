// Shared TypeScript types for the DataSense platform
export interface Paper {
  id: string
  title: string
  year: number
  category: string
  main_work: string
  relevance: string
  limitation: string
  how_we_go_beyond: string
  is_key_paper: boolean
  reading_status: 'unread' | 'reading' | 'read'
  user_notes: string
}

export interface DatasetCharacteristics {
  name: string
  n_samples: number
  n_features: number
  n_numeric: number
  n_categorical: number
  numeric_ratio: number
  n_classes: number
  class_distribution: Record<string, number>
  imbalance_ratio: number
  normalized_class_entropy: number
  missing_pct_overall: number
  missing_pct_max_feature: number
  has_natural_missing: boolean
  n_constant_features: number
  n_duplicate_rows: number
  mean_of_means: number
  mean_of_stds: number
  mean_abs_skewness: number
  mean_kurtosis: number
  mean_abs_pairwise_corr: number
  max_pairwise_corr: number
  difficulty_proxy_lr_f1: number | null
  difficulty_proxy_dt_f1: number | null
  difficulty_proxy_computed: boolean
  domain: string
  tags: string[]
}

export interface SelectionResult {
  selected_names: string[]
  knowledge_base: string[]
  unseen: string[]
  ranked_candidates: RankedCandidate[]
  coverage_report: CoverageReport
  n_selected: number
  n_candidates: number
}

export interface RankedCandidate {
  name: string
  kept: boolean
  forced_keep: boolean
  forced_drop: boolean
  nearest_kept_neighbor: string | null
  nearest_distance: number | null
  reason: string
  unique_contributions: string[]
}

export interface CoverageReport {
  dimensions: CoverageDimension[]
  warnings: string[]
  n_binary: number
  n_multiclass: number
  n_imbalanced: number
  n_mostly_categorical: number
  n_purely_numeric: number
  n_with_missing: number
  n_domains_covered: number
  diversity_score: number
  valid: boolean
}

export interface CoverageDimension {
  dimension: string
  pool_min: number
  pool_max: number
  selected_min: number | null
  selected_max: number | null
  coverage_pct: number
  pool_domains?: string[]
  selected_domains?: string[]
}

export interface Job {
  id: string
  name: string
  status: 'pending' | 'running' | 'done' | 'failed' | 'cancelled'
  progress: number
  message: string
  error: string | null
  created_at: string
  started_at: string | null
  finished_at: string | null
}

export interface Phase1State {
  locked: boolean
  config_version: string | null
  locked_at: string | null
  git_commit: string | null
  checklist: Record<string, boolean>
}

export interface ChecklistItem {
  key: string
  done: boolean
  label: string
}

export type PhaseStatus = 'active' | 'locked' | 'done' | 'available'

export interface Phase {
  id: number
  name: string
  description: string
  status: PhaseStatus
  icon: string
}

export const PHASES: Phase[] = [
  { id: 1, name: 'Research Foundation', description: 'Literature, datasets, experiment design', status: 'active', icon: '🔬' },
  { id: 2, name: 'Benchmark Execution', description: 'Run full perturbation benchmark', status: 'locked', icon: '⚡' },
  { id: 3, name: 'Robustness Profiling', description: 'Build performance knowledge base', status: 'locked', icon: '📊' },
  { id: 4, name: 'Meta-Learning', description: 'Condition predictor training', status: 'locked', icon: '🧠' },
  { id: 5, name: 'Adaptive Ensemble', description: 'Build the hybrid meta-learner', status: 'locked', icon: '🎯' },
  { id: 6, name: 'Adaptive Ensemble Studio', description: 'Benchmark vs baselines & interactive studio', status: 'available', icon: '📈' },
  { id: 7, name: 'Generalization', description: 'Unseen datasets & severities', status: 'locked', icon: '🌐' },
]

export interface Phase6Dataset {
  name: string
  display_name: string
  n_samples: number
  n_features: number
  numeric_ratio: number
  imbalance_ratio: number
  difficulty_proxy: number
  is_categorical_only: boolean
  applicable_perturbations: string[]
}

export interface Phase6Conditions {
  datasets: string[]
  perturbations: string[]
  severities: number[]
  formulas: { id: string; label: string; is_primary: boolean; tag?: string }[]
  prior_sources: { id: string; label: string; is_default: boolean }[]
  prior_modes: { id: string; label: string; is_default: boolean; warning?: string }[]
  models: string[]
  model_colors: Record<string, string>
}

export interface ModelWeightItem {
  model: string
  prior: number
  cv_score: number
  v_hat: number
  weight: number
  explanation: string
}

export interface WeightsResponse {
  dataset: string
  perturbation: string
  severity: number
  alpha: number
  formula: string
  prior_source: string
  prior_mode: string
  is_low_spread: boolean
  models: ModelWeightItem[]
  metrics: {
    macro_f1: number
    accuracy: number
    log_loss: number
  }
  baselines: {
    m1_best_cv: number
    m2_equal: number
    m3_cv_weighted: number
    m4_historical: number
    ref_oracle: number
    ref_prior_only: number
  }
  compute_time_ms: number
  meets_latency_sla: boolean
}

export interface Phase6Results {
  status: string
  n_datasets: number
  n_conditions: number
  runtime_seconds: number
  test_read_counter?: number
  svm_calibration_table: any[]
  svm_overall: any
  lodo_alpha_stars: Record<string, number>
  lodo_informed_alpha_stars: Record<string, number>
  validation_tuned_alphas: Record<string, number>
  dataset_summary: any[]
  paired_tests: any[]
  pert_breakdown: any[]
  sev_breakdown: any[]
  fail_cases: any[]
  verdict: string
  verdict_statement: string
  findings: Record<string, any>
  leakage_panel: {
    test_splits_locked: boolean
    test_read_counter: number
    test_leakage_detected: boolean
    outer_dataset_excluded_per_fold: boolean
    priors_sum_to_one: boolean
    max_priors_sum_error: number
    status: string
  }
}

