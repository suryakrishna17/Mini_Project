import React from 'react'

export default function TrendChart({ readings }) {
  const series = readings.slice(-30)
  if (series.length < 2) {
    return (
      <div className="flex h-52 items-center justify-center rounded-xl border border-dashed border-slate-700/80 bg-slate-900/40 text-sm text-slate-400">
        Log at least 2 readings to render live telemetry waveforms.
      </div>
    )
  }

  const width = 760
  const height = 210
  const padX = 40
  const padY = 20
  const innerW = width - padX * 2
  const innerH = height - padY * 2

  const makePath = (getter, minVal, maxVal) => {
    const span = maxVal - minVal || 1
    return series
      .map((item, idx) => {
        const x = padX + (idx / (series.length - 1)) * innerW
        const norm = Math.max(0, Math.min(1, (getter(item) - minVal) / span))
        const y = padY + (1 - norm) * innerH
        return `${idx === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`
      })
      .join(' ')
  }

  const vPath = makePath((r) => Number(r.voltage), 2.0, 4.6)
  const iPath = makePath((r) => Number(r.current), 0.0, 6.0)
  const tPath = makePath((r) => Number(r.battery_temp), 20.0, 65.0)

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-5 text-xs text-slate-300">
        <span className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" />
          Voltage (2.0–4.6 V)
        </span>
        <span className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-cyan-400" />
          Current (0–6 A)
        </span>
        <span className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
          Battery Temp (20–65 °C)
        </span>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-950/70 p-2">
        <svg viewBox={`0 0 ${width} ${height}`} className="h-52 w-full">
          {[0, 0.25, 0.5, 0.75, 1].map((frac) => {
            const y = padY + frac * innerH
            return (
              <line
                key={frac}
                x1={padX}
                x2={width - padX}
                y1={y}
                y2={y}
                stroke="#1E293B"
                strokeDasharray="4 4"
              />
            )
          })}

          <path d={vPath} fill="none" stroke="#34D399" strokeWidth="2.4" strokeLinecap="round" />
          <path d={iPath} fill="none" stroke="#22D3EE" strokeWidth="2.2" strokeLinecap="round" />
          <path d={tPath} fill="none" stroke="#FBBF24" strokeWidth="2.2" strokeLinecap="round" />

          {series.map((item, idx) => {
            if (item.fault_type === 'Normal' && item.anomaly === 0) return null
            const x = padX + (idx / (series.length - 1)) * innerW
            return (
              <circle
                key={`${item.timestamp}-${idx}`}
                cx={x}
                cy={padY + 6}
                r="4"
                fill="#EF4444"
              />
            )
          })}
        </svg>
      </div>
    </div>
  )
}
