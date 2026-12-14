import tempfile
from pathlib import Path

import joblib
import pandas as pd

from backend.dataset import CSV_DATASET_PATH, load_raw_dataset
from backend.esp32_export import (
    DEFAULT_MODEL,
    MODEL_FEATURES,
    embedded_predict,
    export_model_header,
    verify_exported_predictor,
)


def test_esp32_embedded_predict_matches_sklearn():
    pipeline = joblib.load(DEFAULT_MODEL)
    features = list(pipeline.feature_names_in_)
    data = load_raw_dataset(CSV_DATASET_PATH)
    vectors = data.reindex(columns=features).head(40).values.tolist()
    vectors.extend(
        [
            [3.75, 0.74, 28.9, 24.4, 45.0],
            [4.28, 0.80, 30.2, 24.5, 45.0],
            [2.84, 0.90, 28.1, 24.0, 45.0],
            [float("nan"), 1.0, 30.0, 25.0, 50.0],
        ]
    )
    for row in vectors:
        vals = row[: len(features)]
        frame = pd.DataFrame([vals], columns=features)
        expected = int(pipeline.predict(frame)[0] == -1)
        assert embedded_predict(pipeline, vals) == expected


def test_export_header_contains_expected_constants():
    verify_exported_predictor(DEFAULT_MODEL)
    with tempfile.TemporaryDirectory() as tmp:
        out = export_model_header(DEFAULT_MODEL, Path(tmp) / "esp32_model_data.h")
        text = out.read_text(encoding="utf-8")
    assert "TREE_COUNT = 200" in text
    assert f"FEATURE_COUNT = {len(MODEL_FEATURES['iforest_b'])}" in text
    assert "ANOMALY_SCORE_THRESHOLD" in text
    assert "static const Node NODES" in text
