"""Parser for ESP32 USB serial telemetry (3-5 CSV values or JSON payload)."""

from __future__ import annotations

import json
import math


def parse_serial_line(raw_line: str) -> dict[str, object] | None:
    """Parse 3-5 CSV sensor values or a JSON telemetry line."""
    line = str(raw_line).strip()
    if not line:
        return None

    if line.startswith("{"):
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            return None
        if not isinstance(data, dict):
            return None

        required = ("voltage", "current", "battery_temp")
        if any(key not in data for key in required):
            return None

        try:
            reading: dict[str, object] = {key: float(data[key]) for key in required}
            reading["ambient_temp"] = (
                float(data["ambient_temp"])
                if data.get("ambient_temp") is not None
                else None
            )
            if data.get("humidity_percent") is not None:
                reading["humidity_percent"] = float(data["humidity_percent"])
            if "cell_voltages" in data:
                cells = data["cell_voltages"]
                if not isinstance(cells, list) or len(cells) < 3:
                    return None
                reading["cell_voltages"] = [float(v) for v in cells]
        except (OverflowError, TypeError, ValueError):
            return None

        nums = [
            reading[k]
            for k in ("voltage", "current", "battery_temp", "ambient_temp", "humidity_percent")
            if reading.get(k) is not None
        ]
        if "cell_voltages" in reading:
            nums.extend(reading["cell_voltages"])  # type: ignore[arg-type]
        if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in nums):
            return None
        return reading

    parts = line.split(",")
    if len(parts) not in {3, 4, 5}:
        return None

    try:
        values = [float(p.strip()) for p in parts]
    except ValueError:
        return None
    if not all(math.isfinite(v) for v in values):
        return None

    reading = {
        "voltage": values[0],
        "current": values[1],
        "battery_temp": values[2],
        "ambient_temp": values[3] if len(values) >= 4 else None,
    }
    if len(values) == 5:
        reading["humidity_percent"] = values[4]
    return reading
