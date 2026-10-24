import React, { useState } from 'react'
import { Download, Table as TableIcon, BarChart2, Info } from 'lucide-react'
import { TooltipInfo } from './TooltipInfo'

interface ChartCardProps {
  title: string
  subtitle?: string
  tooltip?: string
  legend?: React.ReactNode
  actions?: React.ReactNode
  csvData?: Array<Record<string, any>>
  csvFilename?: string
  children: React.ReactNode
  tableFallback?: React.ReactNode
  className?: string
}

export function ChartCard({
  title,
  subtitle,
  tooltip,
  legend,
  actions,
  csvData,
  csvFilename = 'chart-data.csv',
  children,
  tableFallback,
  className = '',
}: ChartCardProps) {
  const [showTable, setShowTable] = useState(false)

  const handleExportCSV = () => {
    if (!csvData || csvData.length === 0) return
    const keys = Object.keys(csvData[0])
    const headers = keys.map((k) => `"${k.replace(/"/g, '""')}"`).join(',')
    const rows = csvData.map((row) =>
      keys
        .map((k) => {
          const val = row[k]
          const cleanVal = val === null || val === undefined ? '' : String(val)
          return `"${cleanVal.replace(/"/g, '""')}"`
        })
        .join(',')
    )
    const csvContent = [headers, ...rows].join('\n')
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', csvFilename)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <div className={`p-5 rounded-xl border border-border bg-card/60 backdrop-blur-sm space-y-4 ${className}`}>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-border/40 pb-3">
        <div>
          <h3 className="text-sm sm:text-base font-semibold text-foreground flex items-center gap-1.5">
            <span>{title}</span>
            {tooltip && <TooltipInfo definition={tooltip} term={title} />}
          </h3>
          {subtitle && <p className="text-xs text-muted-foreground mt-0.5">{subtitle}</p>}
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {tableFallback && (
            <button
              type="button"
              onClick={() => setShowTable(!showTable)}
              aria-label={showTable ? 'Switch to chart view' : 'Switch to table view'}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-border bg-card hover:bg-muted text-xs text-muted-foreground hover:text-foreground transition-colors"
            >
              {showTable ? <BarChart2 size={13} /> : <TableIcon size={13} />}
              <span>{showTable ? 'Chart' : 'Table'}</span>
            </button>
          )}

          {csvData && (
            <button
              type="button"
              onClick={handleExportCSV}
              aria-label="Export chart data as CSV"
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-border bg-card hover:bg-muted text-xs text-muted-foreground hover:text-foreground transition-colors"
            >
              <Download size={13} />
              <span>CSV</span>
            </button>
          )}

          {actions}
        </div>
      </div>

      {legend && <div className="text-xs text-muted-foreground flex flex-wrap gap-3 items-center">{legend}</div>}

      <div className="min-h-[280px]">
        {showTable && tableFallback ? tableFallback : children}
      </div>
    </div>
  )
}
