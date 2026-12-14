"""FastAPI backend serving ML telemetry evaluation, dataset analytics, and hardware ingestion."""

from __future__ import annotations

import csv
import io
import json
import threading
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.dataset import build_dataset_profile, load_hardware_capture, load_raw_dataset
from backend.inference import (
    SCENARIO_PRESETS,
    clear_model_cache,
    ensure_models_ready,
    evaluate_reading,
)
from backend.ml_pipeline import (
    COLLECTED_READINGS_PATH,
    METRICS_PATH,
    PROFILE_PATH,
    retrain_from_collected_readings,
    train_all_models,
)
from backend.serial_protocol import parse_serial_line

try:
    import serial
    from serial.tools import list_ports

    PYSERIAL_AVAILABLE = True
except ImportError:
    serial = None  # type: ignore[assignment]
    list_ports = None  # type: ignore[assignment]
    PYSERIAL_AVAILABLE = False

ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIST = ROOT / "frontend" / "dist"
CSV_COLUMNS = [
    "timestamp",
    "voltage_V",
    "current_A",
    "battery_temp_C",
    "ambient_temp_C",
    "humidity_percent",
]

@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_models_ready()
    yield


app = FastAPI(
    title="EV Battery Fault Intelligence API",
    version="2.0.0",
    description="Dual-paradigm ML anomaly detection, multi-class fault classification, and ESP32 BMS telemetry.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_history_lock = threading.Lock()
_csv_lock = threading.Lock()
_live_history: deque[dict] = deque(maxlen=200)


class TelemetryInput(BaseModel):
    voltage: float = Field(..., ge=0.0, le=20.0)
    current: float = Field(..., ge=-20.0, le=50.0)
    battery_temp: float = Field(..., ge=-40.0, le=150.0)
    ambient_temp: float | None = Field(default=None, ge=-40.0, le=120.0)
    humidity_percent: float | None = Field(default=None, ge=0.0, le=100.0)
    cell_voltages: list[float] | None = None
    source: str = "simulated"


class Esp32WifiPayload(BaseModel):
    voltage_V: float = Field(..., ge=0.0, le=20.0)
    current_A: float = Field(..., ge=-20.0, le=50.0)
    battery_temp_C: float = Field(..., ge=-40.0, le=150.0)
    ambient_temp_C: float = Field(..., ge=-40.0, le=120.0)
    humidity_percent: float = Field(..., ge=0.0, le=100.0)


class SerialReadRequest(BaseModel):
    port: str
    baud_rate: int = 115200


class SerialParseRequest(BaseModel):
    line: str


class RetrainRequest(BaseModel):
    confirm: bool = False


def _history_for_safety() -> list[dict]:
    items = []
    for entry in _live_history:
        ts = datetime.fromisoformat(entry["timestamp"])
        items.append(
            {
                "timestamp": ts,
                "voltage": entry["voltage"],
                "current": entry["current"],
                "battery_temp": entry["battery_temp"],
                "ambient_temp": entry.get("ambient_temp"),
                "humidity_percent": entry.get("humidity_percent"),
                **(
                    {"cell_voltages": entry["cell_voltages"]}
                    if entry.get("cell_voltages") is not None
                    else {}
                ),
            }
        )
    return items


def _record_reading(reading: dict, source: str) -> dict:
    with _history_lock:
        hist = _history_for_safety()
        result = evaluate_reading(reading, history=hist)
        result["source"] = source
        if reading.get("cell_voltages") is not None:
            result["cell_voltages"] = reading["cell_voltages"]
        _live_history.append(result)
        return result


@app.get("/api/health")
def health() -> dict:
    ensure_models_ready()
    return {
        "status": "ok",
        "pyserial_available": PYSERIAL_AVAILABLE,
        "live_readings_count": len(_live_history),
        "wifi_readings_exists": COLLECTED_READINGS_PATH.exists(),
    }


@app.get("/api/dataset")
def get_dataset(
    scenario: str | None = Query(default=None),
    limit: int = Query(default=240, ge=1, le=500),
) -> dict:
    df = load_raw_dataset()
    profile = (
        json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        if PROFILE_PATH.exists()
        else build_dataset_profile(df)
    )
    filtered = df if not scenario or scenario == "All" else df[df["scenario"] == scenario]
    rows = filtered.head(limit).where(pd.notna(filtered.head(limit)), None).to_dict(orient="records")
    return {
        "profile": profile,
        "presets": SCENARIO_PRESETS,
        "rows": rows,
        "hardware_capture": load_hardware_capture(),
    }


@app.get("/api/models")
def get_models() -> dict:
    ensure_models_ready()
    if not METRICS_PATH.exists():
        return train_all_models()
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


@app.post("/api/predict")
def predict(payload: TelemetryInput) -> dict:
    reading = payload.model_dump(exclude={"source"})
    result = _record_reading(reading, source=payload.source)
    return {"result": result, "history_count": len(_live_history)}


@app.get("/api/readings")
def get_readings(limit: int = Query(default=50, ge=1, le=200)) -> dict:
    with _history_lock:
        items = list(_live_history)[-limit:]
    return {"readings": items, "total": len(_live_history)}


@app.post("/api/readings/reset")
def reset_readings() -> dict:
    with _history_lock:
        _live_history.clear()
    return {"status": "cleared"}


@app.get("/api/readings/export.csv")
def export_readings_csv() -> PlainTextResponse:
    with _history_lock:
        items = list(_live_history)
    buf = io.StringIO()
    fields = [
        "timestamp",
        "source",
        "voltage",
        "current",
        "battery_temp",
        "ambient_temp",
        "humidity_percent",
        "anomaly",
        "anomaly_score",
        "rf_prediction",
        "xgb_prediction",
        "fault_type",
        "severity",
    ]
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(items)
    return PlainTextResponse(
        buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="ev_battery_telemetry.csv"'},
    )


@app.post("/api/telemetry/ingest", status_code=201)
def ingest_wifi_telemetry(payload: Esp32WifiPayload) -> dict:
    """Receive JSON telemetry from ESP32 over Wi-Fi, persist CSV, and evaluate."""
    ts = datetime.now(timezone.utc).isoformat()
    COLLECTED_READINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _csv_lock:
        needs_header = (
            not COLLECTED_READINGS_PATH.exists() or COLLECTED_READINGS_PATH.stat().st_size == 0
        )
        with COLLECTED_READINGS_PATH.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
            if needs_header:
                writer.writeheader()
            writer.writerow({"timestamp": ts, **payload.model_dump()})

    result = _record_reading(
        {
            "voltage": payload.voltage_V,
            "current": payload.current_A,
            "battery_temp": payload.battery_temp_C,
            "ambient_temp": payload.ambient_temp_C,
            "humidity_percent": payload.humidity_percent,
        },
        source="esp32_wifi",
    )
    return {"status": "stored", "result": result}


@app.get("/api/wifi-readings")
def get_wifi_readings(limit: int = Query(default=50, ge=1, le=500)) -> dict:
    if not COLLECTED_READINGS_PATH.exists():
        return {"count": 0, "rows": []}
    df = pd.read_csv(COLLECTED_READINGS_PATH)
    tail = df.tail(limit)
    rows = tail.where(pd.notna(tail), None).to_dict(orient="records")
    return {"count": int(len(df)), "rows": rows}


@app.post("/api/retrain")
def retrain_unsupervised(payload: RetrainRequest) -> dict:
    if not payload.confirm:
        raise HTTPException(
            status_code=400,
            detail="Confirmation required before unsupervised retraining.",
        )
    try:
        metrics = retrain_from_collected_readings()
        clear_model_cache()
        return {"status": "retrained", "metrics": metrics}
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/retrain/baseline")
def retrain_baseline() -> dict:
    """Restore and retrain all models from the reference dataset."""
    metrics = train_all_models()
    clear_model_cache()
    return {"status": "trained", "metrics": metrics}


@app.get("/api/serial/ports")
def get_serial_ports() -> dict:
    if not PYSERIAL_AVAILABLE or list_ports is None:
        return {"available": False, "ports": [], "message": "pyserial not installed."}
    ports = [{"device": p.device, "description": p.description} for p in list_ports.comports()]
    return {"available": True, "ports": ports}


@app.post("/api/serial/parse")
def parse_raw_serial(payload: SerialParseRequest) -> dict:
    parsed = parse_serial_line(payload.line)
    if parsed is None:
        raise HTTPException(status_code=422, detail="Invalid serial CSV or JSON telemetry line.")
    result = _record_reading(parsed, source="serial_manual")
    return {"result": result}


@app.post("/api/serial/read")
def read_serial_once(payload: SerialReadRequest) -> dict:
    if not PYSERIAL_AVAILABLE or serial is None:
        raise HTTPException(status_code=501, detail="pyserial is not installed in this environment.")
    try:
        with serial.Serial(payload.port, payload.baud_rate, timeout=1.5) as handle:
            raw = handle.readline()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Serial read failed: {exc}") from exc

    if not raw:
        raise HTTPException(status_code=204, detail="No serial line received.")
    parsed = parse_serial_line(raw.decode("utf-8", errors="replace"))
    if parsed is None:
        raise HTTPException(status_code=422, detail="Malformed serial telemetry payload.")
    result = _record_reading(parsed, source="esp32_serial")
    return {"result": result}


if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
