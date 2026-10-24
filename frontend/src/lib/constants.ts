// Global constants and formatting utilities for DataSense
export const MODEL_COLORS: Record<string, string> = {
  logistic_regression: '#3b82f6', // blue
  random_forest: '#10b981',      // emerald
  gradient_boosting: '#8b5cf6',  // purple
  svm: '#f59e0b',                // amber
  mlp: '#ec4899',                // pink
}

export const MODEL_NAMES: Record<string, string> = {
  logistic_regression: 'Logistic Regression',
  random_forest: 'Random Forest',
  gradient_boosting: 'Gradient Boosting',
  svm: 'Support Vector Machine',
  mlp: 'Multi-Layer Perceptron',
}

export const MODEL_SHORT_NAMES: Record<string, string> = {
  logistic_regression: 'LR',
  random_forest: 'RF',
  gradient_boosting: 'GBDT',
  svm: 'SVM',
  mlp: 'MLP',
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
