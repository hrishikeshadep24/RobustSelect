// Global constants and formatting utilities for RobustSelect
export const MODEL_COLORS: Record<string, string> = {
  logistic_regression: '#2563eb', // Blue
  knn: '#059669',                 // Emerald/Teal
  decision_tree: '#d97706',       // Amber
  random_forest: '#7c3aed',       // Purple
  svm: '#dc2626',                 // Crimson
  svm_rbf: '#dc2626',             // Crimson
  xgboost: '#0284c7',             // Cyan/Sky
  gradient_boosting: '#0284c7',   // Cyan/Sky
}

export const MODEL_NAMES: Record<string, string> = {
  logistic_regression: 'Logistic Regression',
  knn: 'K-Nearest Neighbors',
  decision_tree: 'Decision Tree',
  random_forest: 'Random Forest',
  svm: 'SVM (RBF)',
  svm_rbf: 'SVM (RBF)',
  xgboost: 'XGBoost',
  gradient_boosting: 'Gradient Boosting',
}

export const MODEL_SHORT_NAMES: Record<string, string> = {
  logistic_regression: 'LR',
  knn: 'KNN',
  decision_tree: 'DT',
  random_forest: 'RF',
  svm: 'SVM',
  svm_rbf: 'SVM',
  xgboost: 'XGB',
  gradient_boosting: 'GBDT',
}

export function getModelColor(name: string): string {
  if (!name) return '#64748b'
  const key = name.toLowerCase().replace(/[\s\-_]/g, '').replace(/[\(\)]/g, '')
  if (key.includes('logistic')) return MODEL_COLORS.logistic_regression
  if (key.includes('knn') || key.includes('neighbor')) return MODEL_COLORS.knn
  if (key.includes('decision') || key.includes('dt')) return MODEL_COLORS.decision_tree
  if (key.includes('forest') || key.includes('rf')) return MODEL_COLORS.random_forest
  if (key.includes('svm')) return MODEL_COLORS.svm
  if (key.includes('xgboost') || key.includes('xgb') || key.includes('boost')) return MODEL_COLORS.xgboost
  return '#64748b'
}

export function formatScore(val: number | null | undefined, digits = 3): string {
  if (val === null || val === undefined || isNaN(val)) return 'unavailable'
  return Number(val).toFixed(digits)
}

export function formatDrop(val: number | null | undefined, digits = 1): string {
  if (val === null || val === undefined || isNaN(val)) return 'unavailable'
  const pct = Number(val) * 100
  return `${pct > 0 ? '+' : ''}${pct.toFixed(digits)}%`
}

export function formatPct(val: number | null | undefined, digits = 1): string {
  if (val === null || val === undefined || isNaN(val)) return 'unavailable'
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
