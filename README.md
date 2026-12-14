<div align="center">

  [![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Sans&weight=800&size=30&pause=1000&color=10B981&center=true&vCenter=true&width=820&lines=EV+FaultGuard+%E2%80%94+Edge-AI+Battery+Telemetry;Dual-Paradigm+Anomaly+%26+Fault+Diagnosis;ESP32+C%2B%2B+Inference+%2B+Live+Wi-Fi+Retraining;Real-Time+BMS+Safety+Engine+%26+Virtual+TFT)](https://git.io/typing-svg)

  <br>

  *Full-Stack Electric Vehicle Battery Monitoring, Multi-Class Fault Diagnosis & Edge-Deployed Isolation Forest Telemetry.*
  <br>
  **Edge-AI BMS Prototype · Unsupervised + Supervised ML · ESP32 + Wokwi Simulation**

  <br>

  [![Python](https://img.shields.io/badge/Python_3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
  [![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
  [![React](https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)
  [![Vite](https://img.shields.io/badge/Vite_6-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev/)
  [![TailwindCSS](https://img.shields.io/badge/Tailwind_4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
  [![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
  [![XGBoost](https://img.shields.io/badge/XGBoost-189FDD?style=for-the-badge&logo=xgboost&logoColor=white)](https://xgboost.ai/)
  [![ESP32](https://img.shields.io/badge/ESP32_Edge_C++-E7352C?style=for-the-badge&logo=espressif&logoColor=white)](https://www.espressif.com/)

</div>

---

## ⚡ The Challenge: EV Battery Telemetry & Edge Constraints

Electric vehicle battery packs operate under rapidly shifting loads, ambient heat, and cell-aging dynamics where subtle electrical or thermal anomalies precede catastrophic failures:

- **Single-Threshold Blindness:** Simple static cutoffs miss multivariate correlations (e.g., normal voltage paired with abnormal load current or rising ambient-vs-cell temperature divergence) and cannot distinguish *why* a reading is abnormal.
- **Resource-Constrained Microcontrollers:** An ESP32 cannot run heavy Python ML runtimes on-device. Edge anomaly detection requires deterministic, low-memory C++ inference synchronized with offline/PC retraining pipelines.
- **Unlabeled Field Telemetry:** Live sensor streams from ESP32 nodes over Wi-Fi or USB serial arrive without ground-truth fault labels, requiring a safe bridge between supervised lab classifiers and unsupervised edge adaptation.

---

## 🛡️ The Solution: EV FaultGuard

**EV FaultGuard** is an upgraded full-stack **Edge-AI Battery Telemetry & Fault Intelligence** platform built around the 240-sample EV battery fault dataset (`Normal`, `High_Battery_Temperature`, `Overvoltage`, `Undervoltage`, `High_Current`, `Hot_Environment`).

It unifies **three complementary diagnostic layers** inside a single FastAPI + React OLED-dark cockpit:
1. **Unsupervised Edge Anomaly Detection (`Isolation Forest`)** — trained exclusively on normal baseline rows (`iforest_a` 3-feature and `iforest_b` 5-feature), with `iforest_b` compiled directly into a zero-dependency C++ header (`esp32_model_data.h`) verified for bit-level decision parity.
2. **Supervised Multi-Class Fault Diagnosis (`Random Forest` & `XGBoost`)** — classifies incoming telemetry across all 6 operating states with per-class probability confidence.
3. **Calibrated Time-Series BMS Safety Engine** — evaluates calibrated single-cell thresholds (`2.95 V` undervoltage / `4.15 V` overvoltage), rolling z-score deviations, `dT/dt` thermal runaway ramps, MAD peer-cell short-circuit persistence, and OLS resting self-discharge decay.

---

## ⚙️ Core Intelligence Pillars

| Intelligence Pillar | What It Automates | Engineering Impact |
|---|---|---|
| **1. Dual-Paradigm ML Engine** | Runs Unsupervised Isolation Forests alongside Supervised Random Forest & XGBoost classifiers on every packet. | Separates *novelty/outlier detection* from *explainable 6-class fault identification*. |
| **2. Bit-Verified ESP32 C++ Export** | Serializes the 200-tree `iforest_b` pipeline into `constexpr` C++ node arrays (`esp32_model_data.h`). | Enables standalone sub-millisecond edge inference on ESP32 without PC connectivity. |
| **3. Time-Series Safety Rules** | Computes 5-minute rolling voltage/current z-scores, `60s` thermal rise rates, MAD peer-cell outliers, and `1h` rest OLS slopes. | Catches dynamic faults (thermal runaway ramps, internal shorts, self-discharge) invisible to single-row snapshots. |
| **4. Live Wi-Fi & Serial Ingestion** | Accepts live ESP32 HTTP JSON telemetry (`/api/telemetry/ingest`) and USB Serial CSV/JSON packets (including multi-cell arrays). | Streams hardware readings directly into the dashboard and persists labeled/unlabeled logs. |
| **5. Guarded Edge Retraining** | Retrains `iforest_a` / `iforest_b` from collected Wi-Fi CSV rows and regenerates `esp32_model_data.h` on demand. | Adapts the edge baseline to new battery packs with an explicit review confirmation guard. |

---

## 🖥️ Core Workspaces

### 1. Live Cockpit & Fault Simulator
An interactive telemetry workstation with real-time ML & safety evaluation:
- **Fault Injection Controls:** 9 one-click scenario presets (`Normal`, `Overvoltage`, `Undervoltage`, `High_Current`, `High_Battery_Temperature`, `Hot_Environment`, `Possible_Thermal_Runaway`, `Possible_Internal_Short_Circuit`, `Possible_Self_Discharge`) plus precision sliders.
- **Virtual ESP32 ILI9341 TFT:** Mirrors the exact on-device 2S pack readout (`PACK VOLT`, `CELL AVG`, `CURRENT`, `BAT TEMP`, `AMB TEMP`, `HUMIDITY`, `STATUS`) in real time.
- **Multi-Class Confidence & Waveforms:** Displays Random Forest class probabilities, active time-series safety alerts, live multi-series SVG waveforms, and 1-click CSV export.

### 2. Model Arena & Diagnostics
Side-by-side evaluation of all four trained models (`iforest_a`, `iforest_b`, `rf_classifier`, `xgb_classifier`):
- **Interactive Confusion Matrices:** Inspect 2×2 binary matrices for Isolation Forests and 6×6 multi-class matrices for Random Forest / XGBoost.
- **Feature Importances:** Visualizes relative sensor contribution (`voltage_V`, `current_A`, `battery_temp_C`, `ambient_temp_C`).

### 3. Dataset Explorer (240 Samples)
Interactive audit of the reference dataset (`data/ev_battery_dataset.csv` & `data/ev_battery_test_data.xlsx`):
- **Scenario Range Cards:** Per-scenario `min`–`max` envelopes across voltage, current, battery temperature, and ambient temperature.
- **Filterable Telemetry Table:** Filter and inspect all 240 labeled samples in-browser.

### 4. ESP32 & Wi-Fi Operations
Unified hardware control deck:
- **USB Serial Bridge & Packet Tester:** Scan COM ports (when `pyserial` is installed) or inject raw 3–5 field CSV / JSON packets (including `cell_voltages` arrays).
- **Wi-Fi Stream & Edge Retraining:** Inspect `outputs/esp32_readings.csv`, trigger guarded unsupervised retraining, or restore baseline dataset models with one click.

---

## 🧠 Edge-to-Cloud Pipeline & Architecture

```mermaid
flowchart TD
    A["Sensors: INA219 + DS18B20 + DHT22 / Wokwi / Simulator"] --> B["ESP32 Edge Firmware"]
    B -->|"On-Device Inference"| C["esp32_model_data.h (200-Tree Isolation Forest)"]
    B -->|"Local Alerts"| D["ILI9341 TFT + Buzzer + Status LED"]
    B -->|"USB Serial / Wi-Fi JSON POST"| E["FastAPI Backend (/api/predict, /api/telemetry/ingest)"]
    E --> F["Dual ML Engine: IForest A/B + RF + XGBoost"]
    E --> G["Time-Series Safety Engine (Z-Score, dT/dt, MAD, OLS)"]
    F --> H["React 19 + Tailwind OLED Telemetry Cockpit"]
    G --> H
    E -->|"Append CSV"| I["outputs/esp32_readings.csv"]
    I -->|"Guarded Retrain"| J["ml_pipeline.py + esp32_export.py"]
    J -->|"Regenerate Header"| C
```

<details>
<summary><strong>🔌 Hardware Wiring Diagram (ESP32 + INA219 + DS18B20 + DHT22 + ILI9341)</strong></summary>
<br>
<p align="center">
  <img src="hardware/hardware_wiring.svg" alt="ESP32 Battery Monitor Wiring Diagram" width="760"/>
</p>
</details>

---

## 🔒 Calibrated Safety Model & Governance

> [!IMPORTANT]
> **Calibrated Thresholds & Prototype Boundaries:**
> - **Single-Cell Voltage Cutoffs:** `UNDERVOLTAGE_THRESHOLD_V = 2.95 V` and `OVERVOLTAGE_THRESHOLD_V = 4.15 V` (aligned with Li-ion cell limits and dataset fault distributions: `2.716–2.934 V` undervoltage, `4.228–4.344 V` overvoltage).
> - **Thermal & Current Cutoffs:** `HIGH_BATTERY_TEMP_C = 45.0 °C`, `THERMAL_RUNAWAY_TEMP_C = 55.0 °C`, `HIGH_CURRENT_A = 3.0 A`, `HOT_AMBIENT_TEMP_C = 35.0 °C`.
> - **Dynamic Time-Series Indicators:** Rolling baseline z-score (`|z| > 3.0` over 5 prior samples in 5 min), thermal rise rate (`>= 1.0 °C/min`), MAD peer-cell deviation (`|z| > 3.5` for 3 consecutive readings), and resting self-discharge OLS slope (`< -0.05 V/hr` across 1 hr at `|I| <= 0.1 A`).
> - **Credential Hygiene:** Wi-Fi SSID, password, and collector URL are isolated in gitignored `hardware/esp32_firmware/config.h` (copied from `config.example.h`).
>
> *This system is an engineering & academic prototype for telemetry monitoring and ML demonstration. It is not a certified Battery Management System (BMS) or safety protection controller.*

---

## 📊 Model Benchmarks & Dataset Profile

Evaluated on a stratified 75/25 split (`180` train / `60` test) of the 240-row dataset (`40` Normal, `200` Fault across 5 fault classes):

| Model | Paradigm | Features | Binary Acc | Binary F1 | Multi-Class Acc | Edge Exported |
|---|---|---|---|---|---|---|
| `iforest_a` | Unsupervised Anomaly | `voltage_V`, `current_A`, `battery_temp_C` | `80.0%` | `0.8636` | — | No |
| `iforest_b` | Unsupervised Anomaly | `voltage_V`, `current_A`, `battery_temp_C`, `ambient_temp_C`, `humidity_percent` | `85.0%` | `0.9011` | — | **Yes (`C++`)** |
| `rf_classifier` | Supervised 6-Class | `voltage_V`, `current_A`, `battery_temp_C`, `ambient_temp_C` | **`100.0%`** | **`1.0000`** | **`100.0%`** | No |
| `xgb_classifier` | Supervised 6-Class | `voltage_V`, `current_A`, `battery_temp_C`, `ambient_temp_C` | **`100.0%`** | **`1.0000`** | `95.0%` | No |

---

## 🛠️ Technology Stack

<p align="center">
  <a href="https://skillicons.dev">
    <img src="https://skillicons.dev/icons?i=python,fastapi,react,vite,tailwind,sklearn,arduino,git&theme=dark" alt="Tech Stack Icons" />
  </a>
</p>

| Component | Technology | Role |
|---|---|---|
| **Frontend UI** | React 19, Vite 6, Tailwind CSS 4, Lucide Icons | OLED-dark telemetry cockpit, SVG waveforms, Virtual TFT, Model Arena |
| **Backend API** | Python 3.14, FastAPI, Uvicorn, Pydantic | REST inference API, Wi-Fi ingestion, serial bridge, static SPA serving |
| **ML & Data** | scikit-learn, XGBoost, Pandas, NumPy, Joblib | Isolation Forest edge export, Random Forest & XGBoost 6-class diagnosis |
| **Dataset Loader** | CSV + stdlib XML/ZIP XLSX fallback | Zero-dependency reading of `ev_battery_test_data.xlsx` and `ev_battery_dataset.csv` |
| **Edge Firmware** | Arduino C++ (ESP32), Wokwi Simulator | Standalone 200-tree Isolation Forest inference, ILI9341/SSD1306 display, buzzer/LED |
| **Testing** | Pytest, FastAPI TestClient | 15 automated tests covering ML parity, safety rules, serial parsing, and APIs |

---

## 🚀 Quick Start

```powershell
# 1. Clone the repository
git clone https://github.com/suryakrishna17/Mini_Project.git
cd Mini_Project

# 2. Install Python dependencies
python -m pip install -r requirements.txt

# 3. Train all 4 models & export esp32_model_data.h
python -m backend.ml_pipeline

# 4. Start the full-stack app (FastAPI + built React UI)
python run.py
```

Open **`http://127.0.0.1:8000`** in your browser.

---

## 🧪 Local Development & Automated Tests

```powershell
# Frontend development (optional — frontend/dist is pre-built)
cd frontend
npm install
npm run dev        # Vite dev server on http://localhost:5173 (proxies /api to :8000)
npm run build      # Rebuilds production bundle to frontend/dist

# Run full automated test suite (15 passing tests)
python -m pytest -v
```

### ESP32 Hardware & Wokwi Simulation

1. **Physical Hardware:** Copy `hardware/esp32_firmware/config.example.h` to `hardware/esp32_firmware/config.h`, configure your Wi-Fi SSID/password and collector URL (`http://<PC_IP>:8000/api/telemetry/ingest`), and flash `hardware/esp32_firmware/esp32_firmware.ino` with `esp32_model_data.h`.
2. **Optional Standalone Collector:** Run `python hardware/wifi_collector.py` to collect readings on port `8765` independently of the FastAPI server.
3. **Wokwi Virtual Simulation:** Load `hardware/wokwi/sketch.ino`, `diagram.json`, and `libraries.txt` into [Wokwi](https://wokwi.com/) — see [hardware/wokwi/README.md](hardware/wokwi/README.md).

---

## 📂 Project Layout

```text
├── backend/
│   ├── dataset.py               # CSV loader + stdlib XLSX fallback + scenario profiling
│   ├── ml_pipeline.py           # Isolation Forest A/B + Random Forest + XGBoost training & retraining
│   ├── esp32_export.py          # C++ constexpr header serializer & bit-level parity verifier
│   ├── safety_engine.py         # Calibrated thresholds, z-score, dT/dt, MAD short-circuit, OLS rest slope
│   ├── serial_protocol.py       # 3–5 value CSV & JSON (cell_voltages) serial telemetry parser
│   ├── inference.py             # Unified multi-model + safety evaluation engine
│   └── main.py                  # FastAPI REST API + SPA static server
├── frontend/
│   ├── src/
│   │   ├── components/          # VirtualTft, TrendChart, ModelArena, DatasetExplorer, HardwareOps
│   │   ├── App.jsx              # Main OLED-dark telemetry cockpit
│   │   └── index.css            # Tailwind CSS v4 + Fira Sans / Fira Code styling
│   └── dist/                    # Pre-built production SPA served by FastAPI
├── hardware/
│   ├── esp32_firmware/          # esp32_firmware.ino, esp32_model_data.h, config.example.h
│   ├── wokwi/                   # Wokwi ESP32 simulation (diagram.json, sketch.ino, libraries.txt)
│   ├── wifi_collector.py        # Standalone LAN HTTP collector
│   └── hardware_wiring.svg      # ESP32 sensor & display wiring schematic
├── data/
│   ├── ev_battery_test_data.xlsx
│   └── ev_battery_dataset.csv
├── models/                      # Trained .pkl models & fault label encoder
├── outputs/                     # model_metrics.json, dataset_profile.json
├── tests/                       # Pytest suite (API, ML/dataset, C++ export parity, safety, serial)
├── requirements.txt
└── run.py                       # Single-command launcher
```

---

## 📋 Comprehensive API Reference

All endpoints are served under `/api` on `http://127.0.0.1:8000`:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health, `pyserial` availability, and live reading counts |
| `GET` | `/api/dataset` | Dataset profile, scenario presets, and filtered telemetry rows |
| `GET` | `/api/models` | Full benchmark metrics, confusion matrices, and feature importances |
| `POST` | `/api/predict` | Evaluate a telemetry reading across IForest, RF, XGBoost, and safety rules |
| `GET` | `/api/readings` | Fetch recent live/simulated telemetry buffer |
| `POST` | `/api/readings/reset` | Clear session telemetry buffer |
| `GET` | `/api/readings/export.csv` | Download session telemetry log as CSV |
| `POST` | `/api/telemetry/ingest` | Receive ESP32 Wi-Fi JSON payload, append CSV, and evaluate |
| `GET` | `/api/wifi-readings` | Inspect collected `outputs/esp32_readings.csv` rows |
| `POST` | `/api/retrain` | Guarded unsupervised retrain (`{"confirm": true}`) + C++ header export |
| `POST` | `/api/retrain/baseline` | Restore all 4 baseline models & ESP32 header from reference dataset |
| `GET` | `/api/serial/ports` | List available USB COM ports (when `pyserial` is installed) |
| `POST` | `/api/serial/parse` | Parse and evaluate a raw CSV or JSON serial line |
| `POST` | `/api/serial/read` | Read one telemetry line from a connected ESP32 COM port |

---

<div align="center">
  <i>EV FaultGuard · Edge-AI Battery Telemetry & Fault Intelligence · Built from <code>ev_battery_fault</code> for <code>Mini_Project</code>.</i>
</div>
