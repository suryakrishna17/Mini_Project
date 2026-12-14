import React, { useEffect, useState } from 'react'
import { Wifi, Usb, RefreshCw, Terminal, CheckCircle2, AlertCircle, RotateCcw } from 'lucide-react'

export default function HardwareOps({ onNewReading, onModelsUpdated }) {
  const [serialLine, setSerialLine] = useState('3.74,0.85,29.5,24.8,47.0')
  const [serialPorts, setSerialPorts] = useState([])
  const [selectedPort, setSelectedPort] = useState('')
  const [baudRate, setBaudRate] = useState(115200)
  const [pyserialAvailable, setPyserialAvailable] = useState(false)
  const [wifiRows, setWifiRows] = useState([])
  const [wifiCount, setWifiCount] = useState(0)
  const [confirmRetrain, setConfirmRetrain] = useState(false)
  const [feedback, setFeedback] = useState(null)
  const [busy, setBusy] = useState(false)

  const refreshStatus = async () => {
    try {
      const [portsRes, wifiRes] = await Promise.all([
        fetch('/api/serial/ports').then((r) => r.json()),
        fetch('/api/wifi-readings').then((r) => r.json()),
      ])
      setPyserialAvailable(Boolean(portsRes.available))
      setSerialPorts(portsRes.ports || [])
      if (portsRes.ports?.length && !selectedPort) {
        setSelectedPort(portsRes.ports[0].device)
      }
      setWifiRows(wifiRes.rows || [])
      setWifiCount(wifiRes.count || 0)
    } catch {
      setFeedback({ type: 'error', text: 'Could not reach backend hardware endpoints.' })
    }
  }

  useEffect(() => {
    refreshStatus()
  }, [])

  const handleParseSerial = async (e) => {
    e.preventDefault()
    setBusy(true)
    setFeedback(null)
    try {
      const res = await fetch('/api/serial/parse', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ line: serialLine }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Serial parse failed')
      onNewReading(data.result)
      setFeedback({ type: 'success', text: `Parsed serial packet -> ${data.result.display_status}` })
    } catch (err) {
      setFeedback({ type: 'error', text: err.message })
    } finally {
      setBusy(false)
    }
  }

  const handleReadComPort = async () => {
    if (!selectedPort) return
    setBusy(true)
    setFeedback(null)
    try {
      const res = await fetch('/api/serial/read', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ port: selectedPort, baud_rate: baudRate }),
      })
      if (res.status === 204) {
        setFeedback({ type: 'error', text: 'COM port connected, but no line received yet.' })
        return
      }
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Serial read failed')
      onNewReading(data.result)
      setFeedback({ type: 'success', text: `ESP32 COM packet -> ${data.result.display_status}` })
    } catch (err) {
      setFeedback({ type: 'error', text: err.message })
    } finally {
      setBusy(false)
    }
  }

  const handleRetrain = async () => {
    setBusy(true)
    setFeedback(null)
    try {
      const res = await fetch('/api/retrain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ confirm: confirmRetrain }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Retrain failed')
      onModelsUpdated(data.metrics)
      setFeedback({
        type: 'success',
        text: 'Unsupervised Isolation Forests retrained and esp32_model_data.h regenerated.',
      })
    } catch (err) {
      setFeedback({ type: 'error', text: err.message })
    } finally {
      setBusy(false)
    }
  }

  const handleRestoreBaseline = async () => {
    setBusy(true)
    setFeedback(null)
    try {
      const res = await fetch('/api/retrain/baseline', { method: 'POST' })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Baseline restore failed')
      onModelsUpdated(data.metrics)
      setFeedback({ type: 'success', text: 'All 4 baseline models & ESP32 header restored from dataset.' })
    } catch (err) {
      setFeedback({ type: 'error', text: err.message })
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="space-y-6">
      {feedback && (
        <div
          className={`flex items-center gap-2.5 rounded-xl border px-4 py-3 text-sm ${
            feedback.type === 'success'
              ? 'border-emerald-500/40 bg-emerald-950/30 text-emerald-200'
              : 'border-red-500/40 bg-red-950/30 text-red-200'
          }`}
        >
          {feedback.type === 'success' ? (
            <CheckCircle2 className="h-4 w-4 shrink-0" />
          ) : (
            <AlertCircle className="h-4 w-4 shrink-0" />
          )}
          <span>{feedback.text}</span>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
              <Usb className="h-4 w-4 text-cyan-400" />
              <span>ESP32 USB Serial & Packet Tester</span>
            </div>
            <button
              onClick={refreshStatus}
              className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-700 px-2.5 py-1 text-xs text-slate-300 hover:bg-slate-800"
            >
              <RefreshCw className="h-3.5 w-3.5" /> Scan
            </button>
          </div>

          <div className="rounded-xl bg-slate-950/70 p-3 text-xs text-slate-300">
            {pyserialAvailable ? (
              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={selectedPort}
                  onChange={(e) => setSelectedPort(e.target.value)}
                  className="rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1.5 font-mono text-xs"
                >
                  {serialPorts.length === 0 ? (
                    <option value="">No COM ports detected</option>
                  ) : (
                    serialPorts.map((p) => (
                      <option key={p.device} value={p.device}>
                        {p.device} — {p.description}
                      </option>
                    ))
                  )}
                </select>
                <select
                  value={baudRate}
                  onChange={(e) => setBaudRate(Number(e.target.value))}
                  className="rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1.5 font-mono text-xs"
                >
                  {[115200, 57600, 9600].map((b) => (
                    <option key={b} value={b}>
                      {b} baud
                    </option>
                  ))}
                </select>
                <button
                  disabled={!selectedPort || busy}
                  onClick={handleReadComPort}
                  className="cursor-pointer rounded-lg bg-cyan-600 px-3 py-1.5 font-semibold text-white hover:bg-cyan-500 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  Read Packet
                </button>
              </div>
            ) : (
              <span>
                Optional <code className="text-cyan-300">pyserial</code> driver not installed in this
                Python environment; manual CSV/JSON packet ingestion and Wi-Fi telemetry remain active.
              </span>
            )}
          </div>

          <form onSubmit={handleParseSerial} className="space-y-2.5">
            <label className="block text-xs font-medium text-slate-400">
              Inject Raw Serial Line (CSV 3–5 fields or JSON with <code>cell_voltages</code>)
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={serialLine}
                onChange={(e) => setSerialLine(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 font-mono text-xs text-slate-100 focus:border-cyan-400 focus:outline-none"
              />
              <button
                type="submit"
                disabled={busy}
                className="cursor-pointer rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-500"
              >
                Ingest
              </button>
            </div>
            <div className="flex flex-wrap gap-2 text-[11px]">
              <button
                type="button"
                onClick={() => setSerialLine('3.74,0.85,29.5,24.8,47.0')}
                className="cursor-pointer rounded bg-slate-800 px-2 py-1 font-mono text-slate-300 hover:bg-slate-700"
              >
                CSV Sample
              </button>
              <button
                type="button"
                onClick={() =>
                  setSerialLine(
                    '{"voltage":3.65,"current":1.2,"battery_temp":31.5,"ambient_temp":25.0,"cell_voltages":[3.72,3.71,3.21,3.70]}'
                  )
                }
                className="cursor-pointer rounded bg-slate-800 px-2 py-1 font-mono text-slate-300 hover:bg-slate-700"
              >
                JSON Multi-Cell Outlier
              </button>
            </div>
          </form>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
              <Wifi className="h-4 w-4 text-emerald-400" />
              <span>Wi-Fi Telemetry & Edge Retraining ({wifiCount} rows)</span>
            </div>
            <button
              onClick={handleRestoreBaseline}
              disabled={busy}
              className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-700 px-2.5 py-1 text-xs text-slate-300 hover:bg-slate-800"
            >
              <RotateCcw className="h-3.5 w-3.5" /> Restore Baseline
            </button>
          </div>

          <p className="text-xs text-slate-400">
            ESP32 devices POST JSON telemetry to{' '}
            <code className="text-cyan-300">/api/telemetry/ingest</code> (or standalone{' '}
            <code className="text-cyan-300">hardware/wifi_collector.py</code>). Copy{' '}
            <code className="text-cyan-300">config.example.h</code> to{' '}
            <code className="text-cyan-300">config.h</code> before flashing firmware.
          </p>

          <div className="max-h-36 overflow-auto rounded-xl border border-slate-800 bg-slate-950/70 p-2 font-mono text-[11px]">
            {wifiRows.length === 0 ? (
              <div className="py-6 text-center text-slate-500">
                No Wi-Fi telemetry rows collected yet in outputs/esp32_readings.csv.
              </div>
            ) : (
              wifiRows.map((r, i) => (
                <div key={i} className="flex justify-between border-b border-slate-800/60 py-1">
                  <span className="text-slate-400">{r.timestamp}</span>
                  <span className="text-emerald-300">
                    {r.voltage_V}V | {r.current_A}A | {r.battery_temp_C}°C
                  </span>
                </div>
              ))
            )}
          </div>

          <div className="space-y-3 border-t border-slate-800 pt-3">
            <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-300">
              <input
                type="checkbox"
                checked={confirmRetrain}
                onChange={(e) => setConfirmRetrain(e.target.checked)}
                className="rounded border-slate-600 bg-slate-900 text-emerald-500"
              />
              I reviewed the collected Wi-Fi readings (mostly healthy baseline) and want to retrain.
            </label>
            <button
              disabled={!confirmRetrain || wifiCount < 10 || busy}
              onClick={handleRetrain}
              className="w-full cursor-pointer rounded-xl bg-amber-600 px-4 py-2 text-xs font-semibold text-white hover:bg-amber-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Retrain Isolation Forest & Export esp32_model_data.h
            </button>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
          <Terminal className="h-4 w-4 text-cyan-400" />
          <span>ESP32 Pin Mapping & Wokwi Simulation Reference</span>
        </div>
        <div className="mt-4 grid gap-3 font-mono text-xs sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl bg-slate-950/70 p-3">
            <div className="text-cyan-400">INA219 (Pack V & I)</div>
            <div className="mt-1 text-slate-300">I2C SDA GPIO21 / SCL GPIO22</div>
          </div>
          <div className="rounded-xl bg-slate-950/70 p-3">
            <div className="text-amber-400">DS18B20 (Battery Temp)</div>
            <div className="mt-1 text-slate-300">1-Wire GPIO4 (4.7k pull-up)</div>
          </div>
          <div className="rounded-xl bg-slate-950/70 p-3">
            <div className="text-emerald-400">DHT22 (Amb & Humidity)</div>
            <div className="mt-1 text-slate-300">Data GPIO13 (10k pull-up)</div>
          </div>
          <div className="rounded-xl bg-slate-950/70 p-3">
            <div className="text-rose-400">ILI9341 TFT + Alerts</div>
            <div className="mt-1 text-slate-300">SPI 18/19/23, Buzzer 27, LED 32</div>
          </div>
        </div>
      </div>
    </div>
  )
}
