import React, { useEffect, useState } from 'react'
import {
  Activity,
  AlertTriangle,
  BatteryCharging,
  Cpu,
  Database,
  Download,
  Flame,
  Gauge,
  Radio,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  Thermometer,
  Trash2,
  Zap,
} from 'lucide-react'
import VirtualTft from './components/VirtualTft'
import TrendChart from './components/TrendChart'
import ModelArena from './components/ModelArena'
import DatasetExplorer from './components/DatasetExplorer'
import HardwareOps from './components/HardwareOps'

const TABS = [
  { id: 'telemetry', label: 'Live Cockpit', icon: Activity },
  { id: 'models', label: 'Model Arena', icon: Cpu },
  { id: 'dataset', label: 'Dataset (240)', icon: Database },
  { id: 'hardware', label: 'ESP32 & Wi-Fi', icon: Radio },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('telemetry')
  const [datasetData, setDatasetData] = useState(null)
  const [modelsData, setModelsData] = useState(null)
  const [readings, setReadings] = useState([])
  const [selectedPreset, setSelectedPreset] = useState('Normal')
  const [inputs, setInputs] = useState({
    voltage: 3.75,
    current: 0.74,
    battery_temp: 28.9,
    ambient_temp: 24.4,
    humidity_percent: 45.0,
  })
  const [evaluation, setEvaluation] = useState(null)
  const [loading, setLoading] = useState(true)

  const runEvaluation = async (readingPayload, source = 'simulated') => {
    const res = await fetch('/api/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...readingPayload, source }),
    })
    if (!res.ok) return
    const data = await res.json()
    setEvaluation(data.result)
    setReadings((prev) => [...prev.slice(-99), data.result])
  }

  useEffect(() => {
    const boot = async () => {
      try {
        const [ds, md, rd] = await Promise.all([
          fetch('/api/dataset').then((r) => r.json()),
          fetch('/api/models').then((r) => r.json()),
          fetch('/api/readings').then((r) => r.json()),
        ])
        setDatasetData(ds)
        setModelsData(md)
        setReadings(rd.readings || [])
        if (ds?.presets?.Normal) {
          setInputs(ds.presets.Normal)
          await runEvaluation(ds.presets.Normal, 'simulated')
        }
      } finally {
        setLoading(false)
      }
    }
    boot()
  }, [])

  const applyPreset = async (presetName) => {
    const preset = datasetData?.presets?.[presetName]
    if (!preset) return
    setSelectedPreset(presetName)
    setInputs(preset)
    await runEvaluation(preset, 'simulated')
  }

  const updateSlider = (key, value) => {
    setInputs((prev) => ({ ...prev, [key]: Number(value) }))
  }

  const clearHistory = async () => {
    await fetch('/api/readings/reset', { method: 'POST' })
    setReadings([])
  }

  const isHealthy =
    evaluation && evaluation.fault_type === 'Normal' && evaluation.anomaly === 0

  const topProbs = evaluation?.class_probabilities
    ? Object.entries(evaluation.class_probabilities).sort((a, b) => b[1] - a[1])
    : []

  return (
    <div className="min-h-screen bg-[#0B1120] text-[#F8FAFC]">
      <header className="sticky top-0 z-30 border-b border-slate-800/90 bg-[#0B1120]/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500/20 to-cyan-500/20 ring-1 ring-emerald-400/40">
              <BatteryCharging className="h-5 w-5 text-emerald-400" />
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight text-slate-100 sm:text-lg">
                EV FaultGuard
              </h1>
              <p className="text-xs text-slate-400">
                Edge-AI Battery Telemetry, Fault Diagnosis & ESP32 BMS Studio
              </p>
            </div>
          </div>

          <nav className="flex flex-wrap items-center gap-1.5">
            {TABS.map((tab) => {
              const Icon = tab.icon
              const active = activeTab === tab.id
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex cursor-pointer items-center gap-2 rounded-xl px-3.5 py-2 text-xs font-semibold transition-all duration-150 ${
                    active
                      ? 'bg-cyan-500/15 text-cyan-300 ring-1 ring-cyan-400/40'
                      : 'text-slate-400 hover:bg-slate-800/70 hover:text-slate-200'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{tab.label}</span>
                </button>
              )
            })}
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        {loading ? (
          <div className="flex h-64 items-center justify-center text-sm text-slate-400">
            Initializing ML pipelines and telemetry workspace...
          </div>
        ) : activeTab === 'telemetry' ? (
          <div className="space-y-6">
            {/* Top Status Banner */}
            <div
              className={`flex flex-wrap items-center justify-between gap-4 rounded-2xl border p-4 ${
                isHealthy
                  ? 'border-emerald-500/30 bg-emerald-950/20'
                  : 'border-red-500/40 bg-red-950/20'
              }`}
            >
              <div className="flex items-center gap-3">
                {isHealthy ? (
                  <ShieldCheck className="h-7 w-7 text-emerald-400" />
                ) : (
                  <ShieldAlert className="h-7 w-7 text-red-400" />
                )}
                <div>
                  <div className="font-mono text-xs uppercase tracking-wider text-slate-400">
                    Active System Verdict
                  </div>
                  <div className="text-lg font-bold text-slate-100">
                    {evaluation?.display_status || 'NORMAL'}
                    <span className="ml-3 rounded-full bg-slate-800 px-2.5 py-0.5 font-mono text-xs text-slate-300">
                      Severity: {evaluation?.severity || 'Low'}
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2 font-mono text-xs">
                <span className="rounded-lg border border-slate-700 bg-slate-900/80 px-3 py-1.5">
                  IForest ({evaluation?.iforest_model}):{' '}
                  <strong className={evaluation?.anomaly ? 'text-amber-300' : 'text-emerald-300'}>
                    {evaluation?.anomaly ? 'OUTLIER' : 'INLIER'}
                  </strong>
                </span>
                <span className="rounded-lg border border-slate-700 bg-slate-900/80 px-3 py-1.5">
                  RF Diagnosis:{' '}
                  <strong className="text-cyan-300">
                    {evaluation?.rf_prediction} ({((evaluation?.rf_confidence || 0) * 100).toFixed(0)}%)
                  </strong>
                </span>
              </div>
            </div>

            {/* Simulator + KPI + TFT Grid */}
            <div className="grid gap-6 lg:grid-cols-12">
              {/* Left Simulator Controls */}
              <div className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/70 p-5 lg:col-span-5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
                    <Sliders className="h-4 w-4 text-cyan-400" />
                    <span>Fault Injection & Telemetry Simulator</span>
                  </div>
                </div>

                <div className="flex flex-wrap gap-1.5">
                  {Object.keys(datasetData?.presets || {}).map((name) => (
                    <button
                      key={name}
                      onClick={() => applyPreset(name)}
                      className={`cursor-pointer rounded-lg px-2.5 py-1.5 text-[11px] font-medium transition ${
                        selectedPreset === name
                          ? 'bg-cyan-500 text-slate-950 font-semibold'
                          : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                      }`}
                    >
                      {name.replace(/_/g, ' ')}
                    </button>
                  ))}
                </div>

                <div className="space-y-3 pt-1">
                  {[
                    { key: 'voltage', label: 'Cell Voltage (V)', min: 2.0, max: 4.6, step: 0.01 },
                    { key: 'current', label: 'Load Current (A)', min: 0.0, max: 6.0, step: 0.05 },
                    { key: 'battery_temp', label: 'Battery Temp (°C)', min: 15.0, max: 65.0, step: 0.1 },
                    { key: 'ambient_temp', label: 'Ambient Temp (°C)', min: 15.0, max: 50.0, step: 0.1 },
                    { key: 'humidity_percent', label: 'Humidity (%)', min: 10.0, max: 95.0, step: 0.5 },
                  ].map((slider) => (
                    <div key={slider.key} className="space-y-1">
                      <div className="flex justify-between text-xs">
                        <span className="text-slate-300">{slider.label}</span>
                        <span className="font-mono font-semibold text-cyan-300">
                          {Number(inputs[slider.key]).toFixed(slider.step < 0.1 ? 2 : 1)}
                        </span>
                      </div>
                      <input
                        type="range"
                        min={slider.min}
                        max={slider.max}
                        step={slider.step}
                        value={inputs[slider.key]}
                        onChange={(e) => updateSlider(slider.key, e.target.value)}
                        className="h-1.5 w-full cursor-pointer accent-cyan-400"
                      />
                    </div>
                  ))}
                </div>

                <button
                  onClick={() => runEvaluation(inputs, 'simulated')}
                  className="w-full cursor-pointer rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400"
                >
                  Evaluate & Log Telemetry Sample
                </button>
              </div>

              {/* Center KPIs + Probability Breakdown */}
              <div className="space-y-5 lg:col-span-4">
                <div className="grid grid-cols-2 gap-3">
                  <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
                    <div className="flex items-center gap-2 text-xs text-slate-400">
                      <Zap className="h-3.5 w-3.5 text-emerald-400" /> Cell Voltage
                    </div>
                    <div className="mt-1.5 font-mono text-2xl font-bold text-emerald-300">
                      {inputs.voltage.toFixed(2)} V
                    </div>
                  </div>
                  <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
                    <div className="flex items-center gap-2 text-xs text-slate-400">
                      <Gauge className="h-3.5 w-3.5 text-cyan-400" /> Current
                    </div>
                    <div className="mt-1.5 font-mono text-2xl font-bold text-cyan-300">
                      {inputs.current.toFixed(2)} A
                    </div>
                  </div>
                  <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
                    <div className="flex items-center gap-2 text-xs text-slate-400">
                      <Flame className="h-3.5 w-3.5 text-amber-400" /> Battery Temp
                    </div>
                    <div className="mt-1.5 font-mono text-2xl font-bold text-amber-300">
                      {inputs.battery_temp.toFixed(1)} °C
                    </div>
                  </div>
                  <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
                    <div className="flex items-center gap-2 text-xs text-slate-400">
                      <Thermometer className="h-3.5 w-3.5 text-slate-300" /> Ambient
                    </div>
                    <div className="mt-1.5 font-mono text-2xl font-bold text-slate-100">
                      {inputs.ambient_temp.toFixed(1)} °C
                    </div>
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4 space-y-2.5">
                  <div className="text-xs font-semibold uppercase tracking-wide text-slate-300">
                    Multi-Class Fault Confidence (Random Forest)
                  </div>
                  {topProbs.slice(0, 4).map(([cls, prob]) => (
                    <div key={cls} className="space-y-1">
                      <div className="flex justify-between font-mono text-xs">
                        <span className="text-slate-300">{cls.replace(/_/g, ' ')}</span>
                        <span className="text-cyan-300">{(prob * 100).toFixed(1)}%</span>
                      </div>
                      <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                        <div
                          className={`h-full rounded-full ${
                            cls === 'Normal' ? 'bg-emerald-400' : 'bg-rose-400'
                          }`}
                          style={{ width: `${Math.max(2, prob * 100)}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                {evaluation?.alerts?.length > 0 && (
                  <div className="rounded-2xl border border-amber-500/40 bg-amber-950/20 p-4 space-y-2">
                    <div className="flex items-center gap-2 text-xs font-semibold text-amber-300 uppercase">
                      <AlertTriangle className="h-4 w-4" /> Time-Series Safety Alerts
                    </div>
                    {evaluation.alerts.map((a, idx) => (
                      <div key={idx} className="text-xs text-amber-100">
                        <strong>{a.severity}:</strong> {a.message}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Right Virtual TFT */}
              <div className="lg:col-span-3">
                <VirtualTft reading={inputs} evaluation={evaluation} />
              </div>
            </div>

            {/* Waveform Trend + Log Table */}
            <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-sm font-semibold text-slate-100">
                  Session Telemetry Waveforms & Event Log ({readings.length})
                </h2>
                <div className="flex items-center gap-2">
                  <a
                    href="/api/readings/export.csv"
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-800"
                  >
                    <Download className="h-3.5 w-3.5" /> Export CSV
                  </a>
                  <button
                    onClick={clearHistory}
                    className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-800"
                  >
                    <Trash2 className="h-3.5 w-3.5" /> Clear
                  </button>
                </div>
              </div>

              <TrendChart readings={readings} />

              {readings.length > 0 && (
                <div className="max-h-56 overflow-auto rounded-xl border border-slate-800">
                  <table className="w-full text-left font-mono text-xs">
                    <thead className="sticky top-0 bg-slate-950 text-slate-400">
                      <tr>
                        <th className="px-3 py-2">Source</th>
                        <th className="px-3 py-2">V</th>
                        <th className="px-3 py-2">A</th>
                        <th className="px-3 py-2">Tbat</th>
                        <th className="px-3 py-2">IForest</th>
                        <th className="px-3 py-2">RF Class</th>
                        <th className="px-3 py-2">Final Verdict</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/70">
                      {[...readings].reverse().slice(0, 20).map((r, i) => (
                        <tr key={i} className="hover:bg-slate-800/40">
                          <td className="px-3 py-2 text-slate-400">{r.source}</td>
                          <td className="px-3 py-2 text-emerald-300">{r.voltage.toFixed(2)}</td>
                          <td className="px-3 py-2 text-cyan-300">{r.current.toFixed(2)}</td>
                          <td className="px-3 py-2 text-amber-300">{r.battery_temp.toFixed(1)}</td>
                          <td className="px-3 py-2">
                            {r.anomaly ? (
                              <span className="text-amber-300">Outlier</span>
                            ) : (
                              <span className="text-slate-400">Inlier</span>
                            )}
                          </td>
                          <td className="px-3 py-2 text-slate-200">{r.rf_prediction}</td>
                          <td className="px-3 py-2">
                            <span
                              className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${
                                r.fault_type === 'Normal'
                                  ? 'bg-emerald-500/15 text-emerald-300'
                                  : 'bg-red-500/15 text-red-300'
                              }`}
                            >
                              {r.fault_type}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        ) : activeTab === 'models' ? (
          <ModelArena modelsData={modelsData} />
        ) : activeTab === 'dataset' ? (
          <DatasetExplorer datasetData={datasetData} />
        ) : (
          <HardwareOps
            onNewReading={(res) => {
              setEvaluation(res)
              setReadings((prev) => [...prev.slice(-99), res])
              setInputs({
                voltage: res.voltage,
                current: res.current,
                battery_temp: res.battery_temp,
                ambient_temp: res.ambient_temp ?? 25.0,
                humidity_percent: res.humidity_percent ?? 45.0,
              })
              setActiveTab('telemetry')
            }}
            onModelsUpdated={(updated) => setModelsData(updated)}
          />
        )}
      </main>
    </div>
  )
}
