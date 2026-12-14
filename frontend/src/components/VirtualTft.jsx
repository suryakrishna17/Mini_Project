import React from 'react'
import { Cpu, AlertTriangle, CheckCircle2 } from 'lucide-react'

export default function VirtualTft({ reading, evaluation }) {
  const isFault =
    evaluation &&
    (evaluation.fault_type !== 'Normal' || evaluation.anomaly === 1)

  const statusColor = isFault
    ? evaluation?.severity === 'Critical' || evaluation?.severity === 'High'
      ? 'border-red-500/80 text-red-400 bg-red-950/40'
      : 'border-amber-400/80 text-amber-300 bg-amber-950/30'
    : 'border-emerald-400/80 text-emerald-300 bg-emerald-950/30'

  const voltage = Number(reading?.voltage ?? 0)
  const packVoltage = voltage * 2

  return (
    <div className="rounded-2xl border border-slate-700/80 bg-[#060D14] p-4 shadow-lg shadow-black/40">
      <div className="flex items-center justify-between border-b border-emerald-500/20 pb-2.5">
        <div className="flex items-center gap-2 text-xs font-semibold tracking-wider text-cyan-400 uppercase">
          <Cpu className="h-4 w-4" />
          <span>ESP32 ILI9341 Virtual TFT</span>
        </div>
        <span className="font-mono text-[11px] text-slate-400">2S PACK MONITOR</span>
      </div>

      <div className="mt-3 rounded-xl border-2 border-slate-800 bg-[#040A06] p-4 font-mono text-sm">
        <div className="flex items-center justify-between border-b border-emerald-900/60 pb-2 text-xs text-cyan-300">
          <span>EV BATTERY MONITOR</span>
          <span>MODEL B EDGE</span>
        </div>

        <div className="mt-3 space-y-1.5 text-[13px]">
          <div className="flex justify-between">
            <span className="text-slate-400">PACK VOLT</span>
            <span className="text-emerald-300">{packVoltage.toFixed(2)} V</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">CELL AVG</span>
            <span className="text-emerald-300">{voltage.toFixed(2)} V</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">CURRENT</span>
            <span className="text-sky-300">{Number(reading?.current ?? 0).toFixed(2)} A</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">BAT TEMP</span>
            <span className="text-amber-300">{Number(reading?.battery_temp ?? 0).toFixed(1)} °C</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">AMB TEMP</span>
            <span className="text-slate-200">
              {reading?.ambient_temp != null ? `${Number(reading.ambient_temp).toFixed(1)} °C` : 'N/A'}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">HUMIDITY</span>
            <span className="text-slate-200">
              {reading?.humidity_percent != null
                ? `${Number(reading.humidity_percent).toFixed(1)} %`
                : 'N/A'}
            </span>
          </div>
        </div>

        <div
          className={`mt-3.5 flex items-center justify-center gap-2 rounded-lg border px-3 py-2 text-center text-xs font-bold tracking-wide ${statusColor}`}
        >
          {isFault ? (
            <AlertTriangle className="h-4 w-4 shrink-0" />
          ) : (
            <CheckCircle2 className="h-4 w-4 shrink-0" />
          )}
          <span className="truncate">
            STATUS: {evaluation?.display_status || 'READY'}
          </span>
        </div>
      </div>
    </div>
  )
}
