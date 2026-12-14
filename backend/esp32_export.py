"""Export a trained Isolation Forest pipeline to a standalone ESP32 C++ header."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = ROOT / "models" / "iforest_b.pkl"
DEFAULT_OUTPUT = ROOT / "hardware" / "esp32_firmware" / "esp32_model_data.h"

MODEL_FEATURES = {
    "iforest_a": ["voltage_V", "current_A", "battery_temp_C"],
    "iforest_b": [
        "voltage_V",
        "current_A",
        "battery_temp_C",
        "ambient_temp_C",
        "humidity_percent",
    ],
}
EULER_GAMMA = 0.5772156649015329


def average_path_length(sample_count: int) -> float:
    """Compute Isolation Forest average path length c(n)."""
    if sample_count <= 1:
        return 0.0
    if sample_count == 2:
        return 1.0
    return (
        2.0 * (math.log(sample_count - 1) + EULER_GAMMA)
        - 2.0 * (sample_count - 1) / sample_count
    )


def _float_literal(value: float) -> str:
    return f"{float(value):.17g}"


def export_model_header(
    model_path: Path = DEFAULT_MODEL,
    output_path: Path = DEFAULT_OUTPUT,
) -> Path:
    """Serialize scikit-learn IsolationForest pipeline into C++ constexpr arrays."""
    pipeline = joblib.load(model_path)
    model_features = list(pipeline.feature_names_in_)
    if model_features not in MODEL_FEATURES.values():
        raise ValueError("ESP32 export requires 3-feature or 5-feature Isolation Forest.")

    feature_count = len(model_features)
    forest = pipeline.named_steps["isolation_forest"]
    imputer = pipeline.named_steps["imputer"]

    if len(forest.estimators_) > 65535:
        raise ValueError("ESP32 export supports at most 65535 trees.")

    tree_offsets = [0]
    nodes: list[tuple[int, int, int, float, float]] = []
    for estimator, feat_idx in zip(forest.estimators_, forest.estimators_features_):
        tree = estimator.tree_
        if tree.node_count > 65534:
            raise ValueError("Tree exceeds uint16_t node index limit.")
        if list(feat_idx) != list(range(feature_count)):
            raise ValueError("ESP32 export expects every tree to use all model features.")

        for idx in range(tree.node_count):
            left = int(tree.children_left[idx])
            right = int(tree.children_right[idx])
            if left == right:
                nodes.append((65535, 65535, 255, 0.0, average_path_length(int(tree.n_node_samples[idx]))))
            else:
                feature = int(tree.feature[idx])
                nodes.append((left, right, feature, float(tree.threshold[idx]), 0.0))
        tree_offsets.append(len(nodes))

    denominator = average_path_length(int(forest.max_samples_))
    if denominator <= 0:
        raise ValueError("Invalid Isolation Forest max_samples_.")

    medians_map = dict(zip(model_features, imputer.statistics_))
    exported_medians = [
        0.0 if (medians_map.get(f) is None or math.isnan(float(medians_map[f]))) else float(medians_map[f])
        for f in model_features
    ]

    lines = [
        "#pragma once",
        "",
        "#include <stdint.h>",
        "",
        "namespace Esp32ModelData {",
        "struct Node {",
        "  uint16_t left;",
        "  uint16_t right;",
        "  uint8_t feature;",
        "  double threshold;",
        "  double leafCorrection;",
        "};",
        "",
        f"constexpr uint16_t TREE_COUNT = {len(forest.estimators_)};",
        f"constexpr uint16_t NODE_COUNT = {len(nodes)};",
        f"constexpr uint8_t FEATURE_COUNT = {feature_count};",
        f"constexpr double SCORE_DENOMINATOR = {_float_literal(denominator)};",
        f"constexpr double ANOMALY_SCORE_THRESHOLD = {_float_literal(-float(forest.offset_))};",
        f"constexpr double IMPUTER_MEDIANS[{feature_count}] = {{"
        + ", ".join(_float_literal(v) for v in exported_medians)
        + "};",
        "static const uint16_t TREE_OFFSETS[TREE_COUNT + 1] = {",
        "  " + ", ".join(str(v) for v in tree_offsets),
        "};",
        "static const Node NODES[NODE_COUNT] = {",
    ]
    for left, right, feature, threshold, correction in nodes:
        lines.append(
            f"  {{{left}, {right}, {feature}, {_float_literal(threshold)}, {_float_literal(correction)}}},"
        )
    lines.extend(["};", "}  // namespace Esp32ModelData", ""])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def embedded_predict(pipeline, values: list[float]) -> int:
    """Mirror the C++ Isolation Forest traversal on Python values; returns 1 for anomaly."""
    forest = pipeline.named_steps["isolation_forest"]
    imputer = pipeline.named_steps["imputer"]
    if len(values) != len(pipeline.feature_names_in_):
        raise ValueError(
            f"Model expects {len(pipeline.feature_names_in_)} features, got {len(values)}."
        )

    arr = np.asarray(values, dtype=float)
    stats = np.where(np.isnan(imputer.statistics_), 0.0, imputer.statistics_)
    arr = np.where(np.isnan(arr), stats, arr).astype(np.float32)

    path_lengths = []
    for estimator in forest.estimators_:
        tree = estimator.tree_
        idx = 0
        depth = 0
        while tree.children_left[idx] != tree.children_right[idx]:
            feat = int(tree.feature[idx])
            idx = int(
                tree.children_left[idx]
                if arr[feat] <= tree.threshold[idx]
                else tree.children_right[idx]
            )
            depth += 1
        path_lengths.append(depth + average_path_length(int(tree.n_node_samples[idx])))

    mean_path = float(np.mean(path_lengths))
    score = 2.0 ** (-mean_path / average_path_length(int(forest.max_samples_)))
    return int(score > -float(forest.offset_))


def verify_exported_predictor(model_path: Path = DEFAULT_MODEL) -> None:
    """Verify bit-level decision parity between scikit-learn and C++ traversal."""
    pipeline = joblib.load(model_path)
    features = list(pipeline.feature_names_in_)
    test_vectors = [
        [3.75, 0.74, 28.9, 24.4, 45.0],
        [4.28, 0.80, 30.2, 24.5, 45.0],
        [2.84, 0.90, 28.1, 24.0, 45.0],
        [3.72, 1.08, 48.9, 31.9, 50.0],
        [float("nan"), 1.0, 30.0, 25.0, 50.0],
    ]
    for vec in test_vectors:
        row = vec[: len(features)]
        frame = pd.DataFrame([row], columns=features)
        expected = int(pipeline.predict(frame)[0] == -1)
        actual = embedded_predict(pipeline, row)
        if actual != expected:
            raise AssertionError(
                f"Embedded C++ parity mismatch for {row}: expected {expected}, got {actual}"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    verify_exported_predictor(args.model)
    out = export_model_header(args.model, args.output)
    print(f"ESP32 header exported to {out}")
