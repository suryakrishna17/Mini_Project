"""Calibrated rule-based and time-series safety indicators for 2S Li-ion EV cells."""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from statistics import median, pstdev
from typing import Mapping, Sequence

# Voltage thresholds calibrated to Li-ion per-cell limits and dataset faults
UNDERVOLTAGE_THRESHOLD_V = 2.95
OVERVOLTAGE_THRESHOLD_V = 4.15
HIGH_BATTERY_TEMP_C = 45.0
HOT_AMBIENT_TEMP_C = 35.0
HIGH_CURRENT_A = 3.0

# Rolling z-score baseline
VOLTAGE_Z_THRESHOLD = 3.0
CURRENT_Z_THRESHOLD = 3.0
BASELINE_WINDOW = timedelta(minutes=5)
BASELINE_SAMPLE_COUNT = 5
EPSILON = 1e-6

# Thermal runaway & rise rate
THERMAL_RUNAWAY_TEMP_C = 55.0
THERMAL_RISE_RATE_C_PER_MIN = 1.0
THERMAL_RATE_WINDOW = timedelta(seconds=60)
THERMAL_MIN_RATE_SPAN = timedelta(seconds=30)
THERMAL_CORROBORATION_TEMP_C = 45.0
THERMAL_CORROBORATION_CURRENT_A = 3.0

# Multi-cell MAD internal-short heuristic
CELL_DEVIATION_Z_THRESHOLD = 3.5
CELL_DEVIATION_PERSISTENCE = 3

# Resting self-discharge OLS slope
SELF_DISCHARGE_CURRENT_A = 0.1
SELF_DISCHARGE_WINDOW = timedelta(hours=1)
SELF_DISCHARGE_MIN_SAMPLES = 3
SELF_DISCHARGE_MAX_TEMP_SPREAD_C = 2.0
EXPECTED_REST_SLOPE_V_PER_HOUR = 0.0
SELF_DISCHARGE_SLOPE_MARGIN_V_PER_HOUR = 0.05

Reading = Mapping[str, object]


def classify_threshold_fault(reading: Reading) -> tuple[str, str]:
    """Return (fault_type, severity) from calibrated single-sample thresholds."""
    voltage = float(reading["voltage"])
    current = float(reading["current"])
    battery_temp = float(reading["battery_temp"])
    ambient_temp = reading.get("ambient_temp")

    if battery_temp >= THERMAL_RUNAWAY_TEMP_C:
        return "Possible_Thermal_Runaway", "Critical"
    if battery_temp >= HIGH_BATTERY_TEMP_C:
        return "High_Battery_Temperature", "High"
    if voltage >= OVERVOLTAGE_THRESHOLD_V:
        return "Overvoltage", "High"
    if voltage <= UNDERVOLTAGE_THRESHOLD_V:
        return "Undervoltage", "High"
    if abs(current) >= HIGH_CURRENT_A:
        return "High_Current", "High"
    if ambient_temp is not None and float(ambient_temp) >= HOT_AMBIENT_TEMP_C:
        return "Hot_Environment", "Medium"
    return "Normal", "Low"


def _timed_samples(
    history: Sequence[Reading],
    timestamp: datetime,
    window: timedelta,
) -> list[Reading]:
    return sorted(
        (
            sample
            for sample in history
            if isinstance(sample.get("timestamp"), datetime)
            and timedelta(0) <= timestamp - sample["timestamp"] <= window
        ),
        key=lambda sample: sample["timestamp"],
    )


def calculate_rolling_zscore(
    value: float,
    history: Sequence[Reading],
    timestamp: datetime,
    feature: str,
    *,
    window: timedelta = BASELINE_WINDOW,
    sample_count: int = BASELINE_SAMPLE_COUNT,
    epsilon: float = EPSILON,
) -> float | None:
    """Standardize a value against the latest prior readings within window."""
    baseline = _timed_samples(history, timestamp, window)
    values = [
        float(sample[feature])
        for sample in baseline
        if sample.get(feature) is not None and math.isfinite(float(sample[feature]))
    ]
    if sample_count < 1 or len(values) < sample_count:
        return None

    values = values[-sample_count:]
    std = pstdev(values)
    return (float(value) - sum(values) / len(values)) / (std + epsilon)


def calculate_cell_voltage_zscores(
    cell_voltages: Sequence[float],
    *,
    epsilon: float = EPSILON,
) -> list[float] | None:
    """Return MAD-standardized deviations from same-pack cell peers."""
    if len(cell_voltages) < 3:
        return None
    voltages = [float(v) for v in cell_voltages]
    if not all(math.isfinite(v) for v in voltages):
        return None

    pack_median = median(voltages)
    deviations = [v - pack_median for v in voltages]
    dev_median = median(deviations)
    mad = median(abs(d - dev_median) for d in deviations)
    robust_scale = 1.4826 * mad
    return [(d - dev_median) / (robust_scale + epsilon) for d in deviations]


def detect_persistent_cell_deviation(
    cell_voltages: Sequence[float],
    history: Sequence[Reading],
    *,
    z_threshold: float = CELL_DEVIATION_Z_THRESHOLD,
    persistence: int = CELL_DEVIATION_PERSISTENCE,
) -> dict[str, float | int] | None:
    """Flag a cell that remains a robust outlier across consecutive samples."""
    current_zscores = calculate_cell_voltage_zscores(cell_voltages)
    if current_zscores is None or persistence < 1:
        return None

    prior_vectors = [
        sample.get("cell_voltages")
        for sample in history
        if isinstance(sample.get("cell_voltages"), (list, tuple))
    ]
    zscore_vectors = []
    for vec in prior_vectors[-(persistence - 1):] if persistence > 1 else []:
        z = calculate_cell_voltage_zscores(vec)
        if z is not None and len(z) == len(current_zscores):
            zscore_vectors.append(z)

    for idx, zscore in enumerate(current_zscores):
        if abs(zscore) <= z_threshold:
            continue
        series = [vec[idx] for vec in zscore_vectors] + [zscore]
        if (
            len(series) >= persistence
            and all(abs(s) > z_threshold for s in series)
            and all(math.copysign(1, s) == math.copysign(1, zscore) for s in series)
        ):
            return {"cell_index": idx, "zscore": zscore}
    return None


def calculate_rest_voltage_slope(
    history: Sequence[Reading],
    timestamp: datetime,
    *,
    window: timedelta = SELF_DISCHARGE_WINDOW,
    current_limit_a: float = SELF_DISCHARGE_CURRENT_A,
    max_temperature_spread_c: float = SELF_DISCHARGE_MAX_TEMP_SPREAD_C,
    min_samples: int = SELF_DISCHARGE_MIN_SAMPLES,
) -> float | None:
    """Estimate rested voltage slope in V/hour by ordinary least squares."""
    samples = _timed_samples(history, timestamp, window)
    if len(samples) < min_samples or timestamp - samples[0]["timestamp"] < window:
        return None

    try:
        currents = [abs(float(s["current"])) for s in samples]
        voltages = [float(s["voltage"]) for s in samples]
        temps = [
            float(s["battery_temp"])
            for s in samples
            if s.get("battery_temp") is not None
        ]
    except (KeyError, TypeError, ValueError):
        return None

    if not all(math.isfinite(v) for v in currents + voltages + temps):
        return None
    if any(c > current_limit_a for c in currents) or len(temps) != len(samples):
        return None
    if max(temps) - min(temps) > max_temperature_spread_c:
        return None

    times_h = [
        (s["timestamp"] - samples[0]["timestamp"]).total_seconds() / 3600.0
        for s in samples
    ]
    mean_t = sum(times_h) / len(times_h)
    mean_v = sum(voltages) / len(voltages)
    denom = sum((t - mean_t) ** 2 for t in times_h)
    if denom == 0:
        return None
    return sum((t - mean_t) * (v - mean_v) for t, v in zip(times_h, voltages)) / denom


def detect_safety_alerts(
    reading: Reading,
    history: Sequence[Reading],
    timestamp: datetime,
    *,
    voltage_z_threshold: float = VOLTAGE_Z_THRESHOLD,
    current_z_threshold: float = CURRENT_Z_THRESHOLD,
    cell_deviation_z_threshold: float = CELL_DEVIATION_Z_THRESHOLD,
    cell_deviation_persistence: int = CELL_DEVIATION_PERSISTENCE,
    expected_rest_slope_v_per_hour: float = EXPECTED_REST_SLOPE_V_PER_HOUR,
    self_discharge_slope_margin_v_per_hour: float = SELF_DISCHARGE_SLOPE_MARGIN_V_PER_HOUR,
) -> list[dict[str, str]]:
    """Run rolling-baseline, thermal-runaway, peer-cell, and rest self-discharge checks."""
    alerts: list[dict[str, str]] = []
    voltage = float(reading["voltage"])
    current_val = float(reading["current"])
    battery_temp = float(reading["battery_temp"])

    voltage_z = calculate_rolling_zscore(voltage, history, timestamp, "voltage")
    current_z = calculate_rolling_zscore(current_val, history, timestamp, "current")

    thermal_samples = _timed_samples(history, timestamp, THERMAL_RATE_WINDOW)
    rise_rate: float | None = None
    if thermal_samples:
        first = thermal_samples[0]
        elapsed = timestamp - first["timestamp"]
        if elapsed >= THERMAL_MIN_RATE_SPAN and first.get("battery_temp") is not None:
            rise_rate = (battery_temp - float(first["battery_temp"])) / (
                elapsed.total_seconds() / 60.0
            )

    rapid_rise = rise_rate is not None and rise_rate >= THERMAL_RISE_RATE_C_PER_MIN
    if battery_temp >= THERMAL_RUNAWAY_TEMP_C or rapid_rise:
        alerts.append(
            {
                "type": "Possible_Thermal_Runaway",
                "severity": "Critical" if battery_temp >= THERMAL_RUNAWAY_TEMP_C else "High",
                "message": (
                    f"Critical battery temperature ({battery_temp:.1f} °C)."
                    if battery_temp >= THERMAL_RUNAWAY_TEMP_C
                    else f"Rapid battery temperature rise ({rise_rate:.2f} °C/min)."
                ),
            }
        )
    elif (
        voltage_z is not None
        and abs(voltage_z) > voltage_z_threshold
        and (
            battery_temp >= THERMAL_CORROBORATION_TEMP_C
            or abs(current_val) >= THERMAL_CORROBORATION_CURRENT_A
        )
    ):
        alerts.append(
            {
                "type": "Possible_Thermal_Runaway",
                "severity": "High",
                "message": (
                    "Rolling voltage anomaly corroborated by high temperature or current "
                    f"(voltage z-score {voltage_z:.2f})."
                ),
            }
        )
    elif voltage_z is not None and abs(voltage_z) > voltage_z_threshold:
        alerts.append(
            {
                "type": "Voltage_Anomaly",
                "severity": "Investigate",
                "message": f"Voltage deviates from rolling baseline (z-score {voltage_z:.2f}).",
            }
        )

    if current_z is not None and current_z < -current_z_threshold:
        alerts.append(
            {
                "type": "Low_Current",
                "severity": "Investigate",
                "message": f"Current dropped below rolling baseline (z-score {current_z:.2f}).",
            }
        )

    cell_voltages = reading.get("cell_voltages")
    if isinstance(cell_voltages, (list, tuple)):
        cell_alert = detect_persistent_cell_deviation(
            cell_voltages,
            history,
            z_threshold=cell_deviation_z_threshold,
            persistence=cell_deviation_persistence,
        )
        if cell_alert is not None:
            alerts.append(
                {
                    "type": "Possible_Internal_Short_Circuit",
                    "severity": "High",
                    "message": (
                        f"Cell {cell_alert['cell_index'] + 1} shows persistent peer deviation "
                        f"(MAD z-score {cell_alert['zscore']:.2f})."
                    ),
                }
            )

    rest_samples = _timed_samples(history, timestamp, SELF_DISCHARGE_WINDOW)
    rest_samples.append({**reading, "timestamp": timestamp})
    rest_slope = calculate_rest_voltage_slope(rest_samples, timestamp)
    slope_limit = expected_rest_slope_v_per_hour - self_discharge_slope_margin_v_per_hour
    if rest_slope is not None and rest_slope < slope_limit:
        alerts.append(
            {
                "type": "Possible_Self_Discharge",
                "severity": "Medium",
                "message": (
                    f"Resting voltage decay ({rest_slope:.4f} V/hr) exceeds limit "
                    f"({slope_limit:.4f} V/hr)."
                ),
            }
        )

    return alerts
