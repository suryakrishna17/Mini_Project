"""Dataset loading, stdlib XLSX fallback reader, and telemetry profiling."""

from __future__ import annotations

import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CSV_DATASET_PATH = DATA_DIR / "ev_battery_dataset.csv"
XLSX_DATASET_PATH = DATA_DIR / "ev_battery_test_data.xlsx"
HARDWARE_CAPTURE_PATH = DATA_DIR / "battery_readings.csv"

CORE_FEATURES = [
    "voltage_V",
    "current_A",
    "battery_temp_C",
    "ambient_temp_C",
]
ALL_FEATURES = [*CORE_FEATURES, "humidity_percent"]
TARGET = "fault_label"
FAULT_TYPE_COL = "fault_type"

_XLSX_NS = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def read_xlsx_sheet_stdlib(path: Path, sheet_index: int = 1) -> pd.DataFrame:
    """Read an inlineStr/numeric XLSX worksheet without requiring openpyxl."""
    with zipfile.ZipFile(path) as archive:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            sst_root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for si in sst_root.findall("main:si", _XLSX_NS):
                text = "".join(t.text or "" for t in si.findall(".//main:t", _XLSX_NS))
                shared_strings.append(text)

        sheet_root = ET.fromstring(archive.read(f"xl/worksheets/sheet{sheet_index}.xml"))
        rows: list[list[str | None]] = []
        for row_el in sheet_root.findall(".//main:row", _XLSX_NS):
            row_values: list[str | None] = []
            for cell in row_el.findall("main:c", _XLSX_NS):
                cell_type = cell.attrib.get("t")
                val_el = cell.find("main:v", _XLSX_NS)
                inline_el = cell.find("main:is/main:t", _XLSX_NS)
                if inline_el is not None:
                    row_values.append(inline_el.text)
                elif val_el is not None:
                    if cell_type == "s":
                        row_values.append(shared_strings[int(val_el.text)])
                    else:
                        row_values.append(val_el.text)
                else:
                    row_values.append(None)
            if row_values:
                rows.append(row_values)

    if not rows:
        return pd.DataFrame()
    header, body = rows[0], rows[1:]
    return pd.DataFrame(body, columns=header)


def load_raw_dataset(path: Path | None = None) -> pd.DataFrame:
    """Load dataset from CSV (preferred) or XLSX with stdlib fallback."""
    target = path or (CSV_DATASET_PATH if CSV_DATASET_PATH.exists() else XLSX_DATASET_PATH)
    if not target.exists():
        raise FileNotFoundError(f"Dataset not found: {target}")

    if target.suffix.lower() == ".csv":
        df = pd.read_csv(target)
    else:
        try:
            df = pd.read_excel(target, sheet_name="Data")
        except ImportError:
            df = read_xlsx_sheet_stdlib(target, sheet_index=1)

    df = df.copy()
    if "humidity_percent" not in df.columns:
        df["humidity_percent"] = float("nan")
    if FAULT_TYPE_COL in df.columns:
        df[FAULT_TYPE_COL] = df[FAULT_TYPE_COL].fillna("None").astype(str)
    if "scenario" in df.columns:
        df["scenario"] = df["scenario"].fillna("Unknown").astype(str)

    for col in [TARGET, *ALL_FEATURES]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=[TARGET])
    df = df[df[TARGET].isin([0, 1])]
    df[TARGET] = df[TARGET].astype(int)
    df = df.dropna(subset=ALL_FEATURES, how="all")

    if df.empty:
        raise ValueError("Dataset contains no usable telemetry rows.")
    return df


def build_dataset_profile(df: pd.DataFrame) -> dict:
    """Compute per-scenario statistics and overall dataset summary."""
    scenarios: dict[str, dict] = {}
    group_col = "scenario" if "scenario" in df.columns else FAULT_TYPE_COL
    for name, group in df.groupby(group_col, sort=False):
        feature_stats = {}
        for col in CORE_FEATURES:
            series = group[col].dropna()
            feature_stats[col] = {
                "min": round(float(series.min()), 3),
                "max": round(float(series.max()), 3),
                "mean": round(float(series.mean()), 3),
                "std": round(float(series.std(ddof=1)), 3) if len(series) > 1 else 0.0,
            }
        scenarios[str(name)] = {
            "count": int(len(group)),
            "fault_label": int(group[TARGET].mode().iloc[0]),
            "features": feature_stats,
        }

    return {
        "total_rows": int(len(df)),
        "normal_rows": int((df[TARGET] == 0).sum()),
        "fault_rows": int((df[TARGET] == 1).sum()),
        "columns": list(df.columns),
        "scenarios": scenarios,
    }


def load_hardware_capture(path: Path = HARDWARE_CAPTURE_PATH) -> list[dict]:
    """Load the captured ESP32 serial & preview readings CSV."""
    if not path.exists():
        return []
    df = pd.read_csv(path)
    return df.where(pd.notna(df), None).to_dict(orient="records")


def export_clean_csv(
    xlsx_path: Path = XLSX_DATASET_PATH,
    csv_path: Path = CSV_DATASET_PATH,
) -> Path:
    """Mirror the source XLSX Data sheet to a clean CSV file."""
    df = load_raw_dataset(xlsx_path)
    if "humidity_percent" in df.columns and df["humidity_percent"].isna().all():
        df = df.drop(columns=["humidity_percent"])
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)
    return csv_path
