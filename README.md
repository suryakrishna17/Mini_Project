# EV FaultGuard — Edge-AI EV Battery Telemetry & Fault Intelligence

An upgraded full-stack EV Battery Monitoring, Fault Diagnosis, and Edge-AI Telemetry platform built from the `ev_battery_fault` dataset (`240` labeled samples across 6 operating scenarios).

## Key Upgrades

1. **Dual-Paradigm ML Pipeline (`backend/ml_pipeline.py`)**
   - **Unsupervised Anomaly Detection (Isolation Forest)**:
     - `iforest_a`: 3-feature model (`voltage_V`, `current_A`, `battery_temp_C`) — **80.0%** binary accuracy, **0.8636** F1.
     - `iforest_b`: 5-feature model (adds `ambient_temp_C`, `humidity_percent`) — **85.0%** binary accuracy, **0.9011** F1, exported directly to C++ for ESP32 edge inference.
   - **Supervised Multi-Class Fault Diagnosis (6 classes)**:
     - `rf_classifier` (Random Forest): **100.0%** binary & **100.0%** 6-class accuracy (`Normal`, `High_Battery_Temperature`, `Overvoltage`, `Undervoltage`, `High_Current`, `Hot_Environment`).
     - `xgb_classifier` (XGBoost): **100.0%** binary & **95.0%** 6-class accuracy.
   - **Live Unsupervised Retraining**: Collect live Wi-Fi telemetry (`outputs/esp32_readings.csv`) and retrain `iforest_a` / `iforest_b` + regenerate `hardware/esp32_firmware/esp32_model_data.h`.

2. **Calibrated Safety Engine (`backend/safety_engine.py`)**
   - Calibrated single-cell thresholds (`Undervoltage <= 2.95 V`, `Overvoltage >= 4.15 V`, `High Battery Temp >= 45.0 °C`, `Thermal Runaway >= 55.0 °C`, `High Current >= 3.0 A`, `Hot Ambient >= 35.0 °C`).
   - Time-series indicators: rolling z-score deviation, thermal `dT/dt` runaway check, MAD peer-cell persistent short-circuit detection, and OLS resting self-discharge slope.

3. **Modern OLED-Dark Telemetry Cockpit (`frontend/` + `backend/main.py`)**
   - FastAPI backend serving REST endpoints + built React/Tailwind SPA.
   - Live Fault Simulator, Virtual ESP32 ILI9341 TFT preview, multi-series telemetry waveforms, Model Arena (confusion matrices & feature importances), Dataset Explorer, and ESP32 Serial/Wi-Fi operations.

4. **Cleaned Hardware & Simulation (`hardware/`)**
   - `hardware/esp32_firmware/esp32_firmware.ino`: No hardcoded Wi-Fi secrets (uses `config.h` from `config.example.h`), calibrated thresholds, and generated `esp32_model_data.h` (verified for bit-level parity with scikit-learn).
   - `hardware/wokwi/`: Ready-to-run Wokwi ESP32 simulation (`diagram.json`, `sketch.ino`, `libraries.txt`).
   - `hardware/wifi_collector.py`: Optional standalone LAN HTTP collector.

---

## Quick Start

### 1. Train Models & Run Backend + UI

```powershell
python -m pip install -r requirements.txt
python -m backend.ml_pipeline
python run.py
```

Open **http://127.0.0.1:8000** in your browser.

### 2. Frontend Development (Optional)

```powershell
cd frontend
npm install
npm run build   # builds to frontend/dist served by FastAPI
# or npm run dev  # Vite dev server with /api proxy on :5173
```

### 3. Run Tests

```powershell
python -m pytest -v
```

### 4. ESP32 Firmware Setup

1. Copy `hardware/esp32_firmware/config.example.h` to `hardware/esp32_firmware/config.h` and enter your Wi-Fi SSID, password, and PC LAN URL (`http://<PC_IP>:8000/api/telemetry/ingest`).
2. Open `hardware/esp32_firmware/esp32_firmware.ino` in Arduino IDE with libraries: `Adafruit INA219`, `OneWire`, `DallasTemperature`, `DHT sensor library`, `Adafruit GFX`, and `Adafruit ILI9341`.
3. Re-run `python -m backend.ml_pipeline` (or trigger retrain in the UI) anytime to refresh `esp32_model_data.h`.

> **Safety Notice:** This project is an academic/engineering prototype for telemetry visualization and ML demonstration. It is not a certified Battery Management System (BMS) or safety protection controller.
