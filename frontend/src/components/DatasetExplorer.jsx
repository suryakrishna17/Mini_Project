import React, { useState } from 'react'
import { Database, Filter } from 'lucide-react'

export default function DatasetExplorer({ datasetData }) {
  const profile = datasetData?.profile
  const rows = datasetData?.rows || []
  const hardwareRows = datasetData?.hardware_capture || []
  const scenarios = profile?.scenarios || {}
  const [selectedScenario, setSelectedScenario] = useState('All')
  const [activeView, setActiveView] = useState('reference')

  const filtered =
    selectedScenario === 'All'
      ? rows
      : rows.filter((r) => r.scenario === selectedScenario)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-2">
        <button
          onClick={() => setActiveView('reference')}
          className={`cursor-pointer rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
            activeView === 'reference'
              ? 'bg-cyan-500/15 text-cyan-300 ring-1 ring-cyan-400/40'
              : 'bg-slate-900 text-slate-400 hover:text-slate-200'
          }`}
        >
          Reference Training Dataset ({profile?.total_rows || rows.length})
        </button>
        <button
          onClick={() => setActiveView('hardware')}
          className={`cursor-pointer rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
            activeView === 'hardware'
              ? 'bg-emerald-500/15 text-emerald-300 ring-1 ring-emerald-400/40'
              : 'bg-slate-900 text-slate-400 hover:text-slate-200'
          }`}
        >
          Captured ESP32 Serial & Log Sample ({hardwareRows.length})
        </button>
      </div>

      {activeView === 'hardware' ? (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
            <Database className="h-4 w-4 text-emerald-400" />
            <span>Captured Hardware & Log Readings (data/battery_readings.csv)</span>
          </div>
          <p className="mt-1 text-xs text-slate-400">
            Contains 15 historical dataset log rows plus 5 live ESP32 serial test captures with
            humidity and Undervoltage anomaly flags.
          </p>
          <div className="mt-4 max-h-96 overflow-auto rounded-xl border border-slate-800">
            <table className="w-full text-left font-mono text-xs">
              <thead className="sticky top-0 bg-slate-950 text-slate-400">
                <tr>
                  <th className="px-3 py-2.5">Timestamp</th>
                  <th className="px-3 py-2.5">Voltage (V)</th>
                  <th className="px-3 py-2.5">Current (A)</th>
                  <th className="px-3 py-2.5">Bat Temp (°C)</th>
                  <th className="px-3 py-2.5">Amb Temp (°C)</th>
                  <th className="px-3 py-2.5">Humidity (%)</th>
                  <th className="px-3 py-2.5">Source</th>
                  <th className="px-3 py-2.5">Fault Type</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {hardwareRows.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40">
                    <td className="px-3 py-2 text-slate-300">{row.timestamp}</td>
                    <td className="px-3 py-2 text-emerald-300">{Number(row.voltage_V).toFixed(3)}</td>
                    <td className="px-3 py-2 text-sky-300">{Number(row.current_A).toFixed(3)}</td>
                    <td className="px-3 py-2 text-amber-300">{Number(row.battery_temp_C).toFixed(2)}</td>
                    <td className="px-3 py-2 text-slate-200">{Number(row.ambient_temp_C).toFixed(1)}</td>
                    <td className="px-3 py-2 text-slate-300">
                      {row.humidity_percent != null ? `${Number(row.humidity_percent).toFixed(1)}%` : '—'}
                    </td>
                    <td className="px-3 py-2">
                      <span
                        className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${
                          row.source === 'serial'
                            ? 'bg-cyan-500/15 text-cyan-300'
                            : 'bg-slate-700/60 text-slate-300'
                        }`}
                      >
                        {row.source}
                      </span>
                    </td>
                    <td className="px-3 py-2 text-rose-300">{row.fault_type || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {Object.entries(scenarios).map(([name, info]) => {
          const isNormal = info.fault_label === 0
          return (
            <button
              key={name}
              onClick={() => setSelectedScenario(name === selectedScenario ? 'All' : name)}
              className={`cursor-pointer rounded-2xl border p-4 text-left transition-all duration-200 ${
                selectedScenario === name
                  ? 'border-cyan-400/70 bg-slate-800/90'
                  : 'border-slate-800 bg-slate-900/70 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-xs font-bold text-slate-100">
                  {name.replace(/_/g, ' ')}
                </span>
                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                    isNormal
                      ? 'bg-emerald-500/15 text-emerald-300'
                      : 'bg-red-500/15 text-red-300'
                  }`}
                >
                  {isNormal ? 'NORMAL (0)' : 'FAULT (1)'} • n={info.count}
                </span>
              </div>

              <div className="mt-3 grid grid-cols-2 gap-x-4 gap-y-1.5 font-mono text-[11px] text-slate-300">
                <div>
                  <span className="text-slate-400">V: </span>
                  {info.features.voltage_V.min.toFixed(2)}–{info.features.voltage_V.max.toFixed(2)} V
                </div>
                <div>
                  <span className="text-slate-400">I: </span>
                  {info.features.current_A.min.toFixed(2)}–{info.features.current_A.max.toFixed(2)} A
                </div>
                <div>
                  <span className="text-slate-400">Tbat: </span>
                  {info.features.battery_temp_C.min.toFixed(1)}–{info.features.battery_temp_C.max.toFixed(1)} °C
                </div>
                <div>
                  <span className="text-slate-400">Tamb: </span>
                  {info.features.ambient_temp_C.min.toFixed(1)}–{info.features.ambient_temp_C.max.toFixed(1)} °C
                </div>
              </div>
            </button>
          )
        })}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
            <Database className="h-4 w-4 text-cyan-400" />
            <span>
              Reference Dataset ({filtered.length} / {profile?.total_rows || rows.length} rows)
            </span>
          </div>

          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 text-slate-400" />
            <select
              value={selectedScenario}
              onChange={(e) => setSelectedScenario(e.target.value)}
              className="cursor-pointer rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-cyan-400 focus:outline-none"
            >
              <option value="All">All Scenarios</option>
              {Object.keys(scenarios).map((sc) => (
                <option key={sc} value={sc}>
                  {sc}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="mt-4 max-h-96 overflow-auto rounded-xl border border-slate-800">
          <table className="w-full text-left font-mono text-xs">
            <thead className="sticky top-0 bg-slate-950 text-slate-400">
              <tr>
                <th className="px-3 py-2.5">ID</th>
                <th className="px-3 py-2.5">Timestamp</th>
                <th className="px-3 py-2.5">Voltage (V)</th>
                <th className="px-3 py-2.5">Current (A)</th>
                <th className="px-3 py-2.5">Bat Temp (°C)</th>
                <th className="px-3 py-2.5">Amb Temp (°C)</th>
                <th className="px-3 py-2.5">Scenario</th>
                <th className="px-3 py-2.5">Label</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {filtered.map((row) => (
                <tr key={row.sample_id} className="hover:bg-slate-800/40">
                  <td className="px-3 py-2 text-slate-400">{row.sample_id}</td>
                  <td className="px-3 py-2 text-slate-300">{row.timestamp}</td>
                  <td className="px-3 py-2 text-emerald-300">{Number(row.voltage_V).toFixed(3)}</td>
                  <td className="px-3 py-2 text-sky-300">{Number(row.current_A).toFixed(3)}</td>
                  <td className="px-3 py-2 text-amber-300">{Number(row.battery_temp_C).toFixed(2)}</td>
                  <td className="px-3 py-2 text-slate-200">{Number(row.ambient_temp_C).toFixed(2)}</td>
                  <td className="px-3 py-2">{row.scenario}</td>
                  <td className="px-3 py-2">
                    <span
                      className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${
                        row.fault_label === 0
                          ? 'bg-emerald-500/15 text-emerald-300'
                          : 'bg-red-500/15 text-red-300'
                      }`}
                    >
                      {row.fault_label === 0 ? 'Normal' : 'Fault'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
        </>
      )}
    </div>
  )
}
