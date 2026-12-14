from datetime import datetime, timedelta, timezone

from backend.safety_engine import (
    calculate_cell_voltage_zscores,
    calculate_rest_voltage_slope,
    classify_threshold_fault,
    detect_safety_alerts,
)


def test_threshold_classification_matches_dataset_ranges():
    assert classify_threshold_fault(
        {"voltage": 3.75, "current": 0.74, "battery_temp": 28.9, "ambient_temp": 24.4}
    ) == ("Normal", "Low")
    assert classify_threshold_fault(
        {"voltage": 2.84, "current": 0.90, "battery_temp": 28.1, "ambient_temp": 24.0}
    )[0] == "Undervoltage"
    assert classify_threshold_fault(
        {"voltage": 4.28, "current": 0.80, "battery_temp": 30.2, "ambient_temp": 24.5}
    )[0] == "Overvoltage"
    assert classify_threshold_fault(
        {"voltage": 3.54, "current": 4.90, "battery_temp": 34.7, "ambient_temp": 28.1}
    )[0] == "High_Current"
    assert classify_threshold_fault(
        {"voltage": 3.72, "current": 1.08, "battery_temp": 48.9, "ambient_temp": 31.9}
    )[0] == "High_Battery_Temperature"


def test_thermal_runaway_rapid_rise_alert():
    now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
    history = [
        {
            "timestamp": now - timedelta(seconds=45),
            "voltage": 3.75,
            "current": 0.9,
            "battery_temp": 30.0,
        }
    ]
    alerts = detect_safety_alerts(
        {"voltage": 3.74, "current": 0.9, "battery_temp": 32.5},
        history,
        now,
    )
    assert any(a["type"] == "Possible_Thermal_Runaway" for a in alerts)


def test_persistent_peer_cell_short_circuit_detection():
    now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
    history = [
        {
            "timestamp": now - timedelta(seconds=20),
            "voltage": 3.70,
            "current": 0.8,
            "battery_temp": 29.0,
            "cell_voltages": [3.72, 3.71, 3.20, 3.71],
        },
        {
            "timestamp": now - timedelta(seconds=10),
            "voltage": 3.70,
            "current": 0.8,
            "battery_temp": 29.0,
            "cell_voltages": [3.72, 3.71, 3.19, 3.70],
        },
    ]
    zscores = calculate_cell_voltage_zscores([3.72, 3.71, 3.18, 3.71])
    assert zscores is not None and zscores[2] < -3.5
    alerts = detect_safety_alerts(
        {
            "voltage": 3.70,
            "current": 0.8,
            "battery_temp": 29.0,
            "cell_voltages": [3.72, 3.71, 3.18, 3.71],
        },
        history,
        now,
    )
    assert any(a["type"] == "Possible_Internal_Short_Circuit" for a in alerts)


def test_self_discharge_rest_slope_alert():
    now = datetime(2026, 12, 14, 13, 0, tzinfo=timezone.utc)
    history = [
        {
            "timestamp": now - timedelta(minutes=60),
            "voltage": 3.80,
            "current": 0.02,
            "battery_temp": 26.0,
        },
        {
            "timestamp": now - timedelta(minutes=30),
            "voltage": 3.74,
            "current": 0.02,
            "battery_temp": 26.1,
        },
    ]
    slope = calculate_rest_voltage_slope(
        history + [{"timestamp": now, "voltage": 3.68, "current": 0.01, "battery_temp": 26.1}],
        now,
    )
    assert slope is not None and slope < -0.05
    alerts = detect_safety_alerts(
        {"voltage": 3.68, "current": 0.01, "battery_temp": 26.1},
        history,
        now,
    )
    assert any(a["type"] == "Possible_Self_Discharge" for a in alerts)
