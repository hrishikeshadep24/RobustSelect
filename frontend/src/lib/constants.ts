// Canonical 6-model registry for RobustSelect
export const CANONICAL_MODEL_IDS = [
  'logistic_regression',
  'knn',
  'decision_tree',
  'random_forest',
  'svm_rbf',
  'xgboost',
] as const

export type ModelId = typeof CANONICAL_MODEL_IDS[number]

export const MODEL_COLORS: Record<ModelId, string> = {
  logistic_regression: '#3b82f6', // Blue
  knn: '#8b5cf6',                 // Purple
  decision_tree: '#f59e0b',       // Amber
  random_forest: '#10b981',       // Emerald
  svm_rbf: '#ec4899',             // Pink
  xgboost: '#06b6d4',             // Cyan
}

export const MODEL_NAMES: Record<ModelId, string> = {
  logistic_regression: 'Logistic Regression',
  knn: 'KNN',
  decision_tree: 'Decision Tree',
  random_forest: 'Random Forest',
  svm_rbf: 'SVM (RBF)',
  xgboost: 'XGBoost',
}

export const MODEL_SHORT_NAMES: Record<ModelId, string> = {
  logistic_regression: 'LR',
  knn: 'KNN',
  decision_tree: 'DT',
  random_forest: 'RF',
  svm_rbf: 'SVM',
  xgboost: 'XGB',
}

export function getModelColor(idOrName: string): string {
  if (!idOrName) return '#64748b'
  const key = idOrName.toLowerCase().replace(/[\s\-_]/g, '').replace(/[\(\)]/g, '')
  if (key.includes('logistic')) return MODEL_COLORS.logistic_regression
  if (key.includes('knn') || key.includes('neighbor')) return MODEL_COLORS.knn
  if (key.includes('decision') || key.includes('dt')) return MODEL_COLORS.decision_tree
  if (key.includes('forest') || key.includes('rf')) return MODEL_COLORS.random_forest
  if (key.includes('svm')) return MODEL_COLORS.svm_rbf
  if (key.includes('xgboost') || key.includes('xgb')) return MODEL_COLORS.xgboost
  return '#64748b'
}

export function formatScore(val: number | null | undefined, digits = 3): string {
  if (val === null || val === undefined || isNaN(val)) return 'N/A'
  return Number(val).toFixed(digits)
}

export function formatDrop(val: number | null | undefined, digits = 1): string {
  if (val === null || val === undefined || isNaN(val)) return 'N/A'
  const pct = Number(val) * 100
  return `${pct > 0 ? '+' : ''}${pct.toFixed(digits)}%`
}

export function formatPct(val: number | null | undefined, digits = 1): string {
  if (val === null || val === undefined || isNaN(val)) return 'N/A'
  return `${(Number(val) * 100).toFixed(digits)}%`
}

export function exportToCsv(filename: string, rows: Record<string, any>[]) {
  if (!rows || rows.length === 0) return
  const headers = Object.keys(rows[0])
  const csvContent = [
    headers.join(','),
    ...rows.map(row =>
      headers.map(header => {
        const val = row[header]
        if (typeof val === 'string' && val.includes(',')) {
          return `"${val.replace(/"/g, '""')}"`
        }
        return val ?? ''
      }).join(',')
    )
  ].join('\n')

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.setAttribute('href', url)
  link.setAttribute('download', `${filename}.csv`)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}
