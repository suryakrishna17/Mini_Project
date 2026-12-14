"""Unified inference engine combining Isolation Forest, RF/XGBoost, and BMS safety rules."""

from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Sequence

import joblib
import pandas as pd

from backend.dataset import CORE_FEATURES
from backend.ml_pipeline import MODELS_DIR, train_all_models
from backend.safety_engine import classify_threshold_fault, detect_safety_alerts

SCENARIO_PRESETS: dict[str, dict[str, float]] = {
    "Normal": {
        "voltage": 3.75,
        "current": 0.74,
        "battery_temp": 28.9,
        "ambient_temp": 24.4,
        "humidity_percent": 45.0,
    },
    "High_Battery_Temperature": {
        "voltage": 3.72,
        "current": 1.08,
        "battery_temp": 48.9,
        "ambient_temp": 31.9,
        "humidity_percent": 50.0,
    },
    "Overvoltage": {
        "voltage": 4.28,
        "current": 0.80,
        "battery_temp": 30.2,
        "ambient_temp": 24.5,
        "humidity_percent": 45.0,
    },
    "Undervoltage": {
        "voltage": 2.84,
        "current": 0.90,
        "battery_temp": 28.1,
        "ambient_temp": 24.0,
        "humidity_percent": 45.0,
    },
    "High_Current": {
        "voltage": 3.54,
        "current": 4.90,
        "battery_temp": 34.7,
        "ambient_temp": 28.1,
        "humidity_percent": 50.0,
    },
    "Hot_Environment": {
        "voltage": 3.69,
        "current": 1.03,
        "battery_temp": 38.5,
        "ambient_temp": 41.9,
        "humidity_percent": 65.0,
    },
    "Possible_Thermal_Runaway": {
        "voltage": 3.65,
        "current": 1.10,
        "battery_temp": 56.0,
        "ambient_temp": 25.0,
        "humidity_percent": 45.0,
    },
    "Possible_Internal_Short_Circuit": {
        "voltage": 2.85,
        "current": 4.20,
        "battery_temp": 46.0,
        "ambient_temp": 25.0,
        "humidity_percent": 45.0,
    },
    "Possible_Self_Discharge": {
        "voltage": 3.60,
        "current": 0.02,
        "battery_temp": 29.0,
        "ambient_temp": 24.0,
        "humidity_percent": 45.0,
    },
}


def ensure_models_ready() -> None:
    required = [
        MODELS_DIR / "iforest_a.pkl",
        MODELS_DIR / "iforest_b.pkl",
        MODELS_DIR / "rf_classifier.pkl",
        MODELS_DIR / "xgb_classifier.pkl",
        MODELS_DIR / "fault_label_encoder.pkl",
    ]
    if not all(p.exists() for p in required):
        train_all_models()


@lru_cache(maxsize=8)
def load_artifact(filename: str):
    ensure_models_ready()
    path = MODELS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Model artifact missing: {path}")
    return joblib.load(path)


def clear_model_cache() -> None:
    load_artifact.cache_clear()


def evaluate_reading(
    reading: dict,
    history: Sequence[dict] | None = None,
    timestamp: datetime | None = None,
) -> dict:
    """Evaluate a sensor reading across Isolation Forest, RF/XGBoost, and safety rules."""
    ts = timestamp or datetime.now(timezone.utc)
    hist = list(history or [])

    iforest_name = "iforest_b" if reading.get("ambient_temp") is not None else "iforest_a"
    iforest = load_artifact(f"{iforest_name}.pkl")
    iforest_features = list(iforest.feature_names_in_)

    feature_values = {
        "voltage_V": float(reading["voltage"]),
        "current_A": float(reading["current"]),
        "battery_temp_C": float(reading["battery_temp"]),
        "ambient_temp_C": (
            float(reading["ambient_temp"]) if reading.get("ambient_temp") is not None else float("nan")
        ),
        "humidity_percent": (
            float(reading["humidity_percent"])
            if reading.get("humidity_percent") is not None
            else float("nan")
        ),
    }

    X_if = pd.DataFrame([{k: feature_values[k] for k in iforest_features}])
    is_anomaly = int(iforest.predict(X_if)[0] == -1)
    # Higher score = more normal in sklearn decision_function; invert for anomaly risk
    raw_decision = float(iforest.decision_function(X_if)[0])

    # Supervised multi-class classification
    rf = load_artifact("rf_classifier.pkl")
    xgb = load_artifact("xgb_classifier.pkl")
    le = load_artifact("fault_label_encoder.pkl")
    X_sup = pd.DataFrame([{k: feature_values[k] for k in CORE_FEATURES}])

    rf_probs = rf.predict_proba(X_sup)[0]
    xgb_probs = xgb.predict_proba(X_sup)[0]
    rf_idx = int(rf_probs.argmax())
    xgb_idx = int(xgb_probs.argmax())
    rf_label = str(le.inverse_transform([rf_idx])[0])
    xgb_label = str(le.inverse_transform([xgb_idx])[0])

    class_probabilities = {
        ("Normal" if cls == "None" else str(cls)): round(float(prob), 4)
        for cls, prob in zip(le.classes_, rf_probs)
    }

    threshold_fault, threshold_severity = classify_threshold_fault(reading)
    alerts = detect_safety_alerts(reading, hist, ts)

    if alerts:
        final_fault = alerts[0]["type"]
        final_severity = alerts[0]["severity"]
    elif threshold_fault != "Normal":
        final_fault = threshold_fault
        final_severity = threshold_severity
    elif rf_label not in {"None", "Normal"}:
        final_fault = rf_label
        final_severity = "High" if rf_probs[rf_idx] >= 0.8 else "Medium"
    elif is_anomaly:
        final_fault = "Unclassified_Anomaly"
        final_severity = "Investigate"
    else:
        final_fault = "Normal"
        final_severity = "Low"

    return {
        "timestamp": ts.isoformat(),
        "voltage": float(reading["voltage"]),
        "current": float(reading["current"]),
        "battery_temp": float(reading["battery_temp"]),
        "ambient_temp": (
            float(reading["ambient_temp"]) if reading.get("ambient_temp") is not None else None
        ),
        "humidity_percent": (
            float(reading["humidity_percent"])
            if reading.get("humidity_percent") is not None
            else None
        ),
        "iforest_model": iforest_name,
        "anomaly": is_anomaly,
        "anomaly_score": round(-raw_decision, 4),
        "rf_prediction": "Normal" if rf_label == "None" else rf_label,
        "rf_confidence": round(float(rf_probs[rf_idx]), 4),
        "xgb_prediction": "Normal" if xgb_label == "None" else xgb_label,
        "xgb_confidence": round(float(xgb_probs[xgb_idx]), 4),
        "class_probabilities": class_probabilities,
        "threshold_fault": threshold_fault,
        "fault_type": final_fault,
        "severity": final_severity,
        "display_status": final_fault.replace("_", " ").upper(),
        "alerts": alerts,
    }
