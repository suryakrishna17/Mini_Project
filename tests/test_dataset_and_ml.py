import tempfile
from pathlib import Path

import joblib
import pandas as pd
import pytest

from backend.dataset import (
    CORE_FEATURES,
    CSV_DATASET_PATH,
    HARDWARE_CAPTURE_PATH,
    XLSX_DATASET_PATH,
    build_dataset_profile,
    load_hardware_capture,
    load_raw_dataset,
)
from backend.ml_pipeline import (
    IFOREST_FEATURES,
    MODELS_DIR,
    retrain_from_collected_readings,
    train_all_models,
)


def test_csv_and_xlsx_datasets_match():
    df_csv = load_raw_dataset(CSV_DATASET_PATH)
    df_xlsx = load_raw_dataset(XLSX_DATASET_PATH)
    assert len(df_csv) == 240
    assert len(df_xlsx) == 240
    assert (df_csv["fault_label"] == 0).sum() == 40
    assert (df_csv["fault_label"] == 1).sum() == 200
    profile = build_dataset_profile(df_csv)
    assert set(profile["scenarios"].keys()) == {
        "Normal",
        "High_Battery_Temperature",
        "Overvoltage",
        "Undervoltage",
        "High_Current",
        "Hot_Environment",
    }


def test_hardware_capture_csv_loads():
    rows = load_hardware_capture(HARDWARE_CAPTURE_PATH)
    assert len(rows) == 20
    serial_rows = [r for r in rows if r["source"] == "serial"]
    dataset_rows = [r for r in rows if r["source"] == "dataset"]
    assert len(serial_rows) == 5
    assert len(dataset_rows) == 15
    assert all(r["fault_type"] == "Undervoltage" for r in serial_rows)


def test_train_all_models_produces_metrics_and_artifacts():
    summary = train_all_models()
    models = {m["model"]: m for m in summary["comparison"]}
    assert {"iforest_a", "iforest_b", "rf_classifier", "xgb_classifier"} <= set(models.keys())
    assert models["rf_classifier"]["multiclass_accuracy"] >= 0.95
    assert models["iforest_b"]["f1_score"] >= 0.85
    for name in ("iforest_a.pkl", "iforest_b.pkl", "rf_classifier.pkl", "xgb_classifier.pkl"):
        assert (MODELS_DIR / name).exists()


def test_unsupervised_retrain_from_wifi_readings():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        csv_path = root / "esp32_readings.csv"
        models_dir = root / "models"
        metrics_path = root / "metrics.json"
        header_path = root / "esp32_model_data.h"
        pd.DataFrame(
            {
                "timestamp": [f"2026-12-01T00:00:{i:02d}Z" for i in range(20)],
                "voltage_V": [3.70 + i * 0.005 for i in range(20)],
                "current_A": [0.50 + i * 0.02 for i in range(20)],
                "battery_temp_C": [27.0 + i * 0.1 for i in range(20)],
                "ambient_temp_C": [23.0 + i * 0.1 for i in range(20)],
                "humidity_percent": [45.0 + i * 0.2 for i in range(20)],
            }
        ).to_csv(csv_path, index=False)

        result = retrain_from_collected_readings(csv_path, models_dir, metrics_path, header_path)
        assert result["collected_samples"] == 20
        assert header_path.exists()
        model_b = joblib.load(models_dir / "iforest_b.pkl")
        assert list(model_b.feature_names_in_) == IFOREST_FEATURES["iforest_b"]
        assert len(CORE_FEATURES) == 4


def test_retrain_rejects_insufficient_samples():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        csv_path = root / "small.csv"
        pd.DataFrame(
            {
                "voltage_V": [3.7] * 5,
                "current_A": [0.5] * 5,
                "battery_temp_C": [27.0] * 5,
                "ambient_temp_C": [24.0] * 5,
                "humidity_percent": [45.0] * 5,
            }
        ).to_csv(csv_path, index=False)
        with pytest.raises(ValueError, match="at least 10"):
            retrain_from_collected_readings(
                csv_path, root / "m", root / "metrics.json", root / "h.h"
            )
