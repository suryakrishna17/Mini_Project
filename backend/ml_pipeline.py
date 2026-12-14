"""Dual-paradigm ML pipeline: Unsupervised Isolation Forest + Supervised Fault Classifiers."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

from backend.dataset import (
    CORE_FEATURES,
    FAULT_TYPE_COL,
    TARGET,
    build_dataset_profile,
    load_raw_dataset,
)
from backend.esp32_export import export_model_header, verify_exported_predictor

ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = ROOT / "models"
OUTPUTS_DIR = ROOT / "outputs"
METRICS_PATH = OUTPUTS_DIR / "model_metrics.json"
PROFILE_PATH = OUTPUTS_DIR / "dataset_profile.json"
COLLECTED_READINGS_PATH = OUTPUTS_DIR / "esp32_readings.csv"
ESP32_HEADER_PATH = ROOT / "hardware" / "esp32_firmware" / "esp32_model_data.h"

IFOREST_FEATURES = {
    "iforest_a": ["voltage_V", "current_A", "battery_temp_C"],
    "iforest_b": [
        "voltage_V",
        "current_A",
        "battery_temp_C",
        "ambient_temp_C",
        "humidity_percent",
    ],
}

CONTAMINATION = 0.05


def make_iforest_pipeline(contamination: float = CONTAMINATION) -> Pipeline:
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
            (
                "isolation_forest",
                IsolationForest(
                    n_estimators=200,
                    contamination=contamination,
                    random_state=42,
                ),
            ),
        ]
    )


def _binary_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist(),
    }


def train_all_models(dataset_path: Path | None = None) -> dict:
    """Train unsupervised Isolation Forests and supervised multi-class classifiers."""
    df = load_raw_dataset(dataset_path)
    if df[TARGET].nunique() < 2:
        raise ValueError("Evaluation requires both normal (0) and fault (1) labels.")

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save dataset profile alongside model metrics
    profile = build_dataset_profile(df)
    PROFILE_PATH.write_text(json.dumps(profile, indent=2), encoding="utf-8")

    stratify_col = df[FAULT_TYPE_COL] if FAULT_TYPE_COL in df.columns else df[TARGET]
    train_df, test_df = train_test_split(
        df,
        test_size=0.25,
        random_state=42,
        stratify=stratify_col,
    )

    comparison: list[dict] = []

    # 1) Unsupervised Isolation Forests (fit ONLY on normal rows of train split)
    normal_train = train_df[train_df[TARGET] == 0]
    if len(normal_train) < 10:
        raise ValueError("At least 10 normal training rows are required.")

    for name, features in IFOREST_FEATURES.items():
        model = make_iforest_pipeline()
        model.fit(normal_train[features])
        preds = (model.predict(test_df[features]) == -1).astype(int)
        metrics = _binary_metrics(test_df[TARGET].to_numpy(), preds)
        metrics.update(
            {
                "model": name,
                "paradigm": "Unsupervised Anomaly Detection",
                "algorithm": "Isolation Forest",
                "features": features,
                "training_samples": int(len(normal_train)),
                "test_samples": int(len(test_df)),
                "contamination": CONTAMINATION,
                "multiclass_accuracy": None,
                "macro_f1": None,
                "edge_exported": name == "iforest_b",
            }
        )
        joblib.dump(model, MODELS_DIR / f"{name}.pkl")
        comparison.append(metrics)

    # 2) Supervised Multi-Class Fault Classifiers (Random Forest + XGBoost)
    if FAULT_TYPE_COL in df.columns and df[FAULT_TYPE_COL].nunique() >= 2:
        le = LabelEncoder()
        y_train_mc = le.fit_transform(train_df[FAULT_TYPE_COL].astype(str))
        y_test_mc = le.transform(test_df[FAULT_TYPE_COL].astype(str))
        normal_class_label = "None" if "None" in le.classes_ else "Normal"
        y_test_bin = (test_df[TARGET].to_numpy() == 1).astype(int)

        supervised_specs = {
            "rf_classifier": (
                "Random Forest Classifier",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("clf", RandomForestClassifier(n_estimators=200, random_state=42)),
                    ]
                ),
            ),
            "xgb_classifier": (
                "XGBoost Classifier",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        (
                            "clf",
                            XGBClassifier(
                                n_estimators=150,
                                max_depth=4,
                                learning_rate=0.1,
                                eval_metric="mlogloss",
                                random_state=42,
                            ),
                        ),
                    ]
                ),
            ),
        }

        joblib.dump(le, MODELS_DIR / "fault_label_encoder.pkl")

        for name, (algo_label, pipe) in supervised_specs.items():
            pipe.fit(train_df[CORE_FEATURES], y_train_mc)
            mc_preds = pipe.predict(test_df[CORE_FEATURES])
            pred_labels = le.inverse_transform(mc_preds)
            bin_preds = (pred_labels != normal_class_label).astype(int)

            clf_step = pipe.named_steps["clf"]
            importances = {
                feat: round(float(val), 4)
                for feat, val in zip(CORE_FEATURES, clf_step.feature_importances_)
            }

            metrics = _binary_metrics(y_test_bin, bin_preds)
            metrics.update(
                {
                    "model": name,
                    "paradigm": "Supervised Multi-Class Fault Diagnosis",
                    "algorithm": algo_label,
                    "features": CORE_FEATURES,
                    "training_samples": int(len(train_df)),
                    "test_samples": int(len(test_df)),
                    "contamination": None,
                    "multiclass_accuracy": round(float(accuracy_score(y_test_mc, mc_preds)), 4),
                    "macro_f1": round(float(f1_score(y_test_mc, mc_preds, average="macro")), 4),
                    "class_labels": le.classes_.tolist(),
                    "multiclass_confusion_matrix": confusion_matrix(
                        y_test_mc, mc_preds, labels=list(range(len(le.classes_)))
                    ).tolist(),
                    "feature_importances": importances,
                    "edge_exported": False,
                }
            )
            joblib.dump(pipe, MODELS_DIR / f"{name}.pkl")
            comparison.append(metrics)

    verify_exported_predictor(MODELS_DIR / "iforest_b.pkl")
    export_model_header(MODELS_DIR / "iforest_b.pkl", ESP32_HEADER_PATH)

    output = {
        "dataset": {
            "total_rows": profile["total_rows"],
            "normal_rows": profile["normal_rows"],
            "fault_rows": profile["fault_rows"],
            "train_rows": int(len(train_df)),
            "test_rows": int(len(test_df)),
        },
        "contamination": CONTAMINATION,
        "esp32_header": str(ESP32_HEADER_PATH.relative_to(ROOT)),
        "comparison": comparison,
    }
    METRICS_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


def retrain_from_collected_readings(
    readings_path: Path = COLLECTED_READINGS_PATH,
    models_dir: Path = MODELS_DIR,
    metrics_path: Path = METRICS_PATH,
    header_path: Path = ESP32_HEADER_PATH,
) -> dict:
    """Unsupervised retraining of Isolation Forests from unlabeled Wi-Fi CSV readings."""
    if not readings_path.exists():
        raise FileNotFoundError(
            f"Collected readings not found: {readings_path}. Collect readings first."
        )

    df = pd.read_csv(readings_path)
    required = IFOREST_FEATURES["iforest_b"]
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"Collected readings missing columns: {sorted(missing)}")

    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    models_dir.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)

    comparison = []
    for name, features in IFOREST_FEATURES.items():
        usable = df.dropna(subset=features, how="all")
        if len(usable) < 10:
            raise ValueError(f"{name} requires at least 10 readings; found {len(usable)}.")
        empty_feats = [f for f in features if usable[f].isna().all()]
        if empty_feats:
            raise ValueError(f"{name} has no values for features: {empty_feats}")

        model = make_iforest_pipeline()
        model.fit(usable[features])
        joblib.dump(model, models_dir / f"{name}.pkl")
        comparison.append(
            {
                "model": name,
                "paradigm": "Unsupervised Anomaly Detection (Live Retrain)",
                "algorithm": "Isolation Forest",
                "features": features,
                "training_samples": int(len(usable)),
                "test_samples": None,
                "accuracy": None,
                "precision": None,
                "recall": None,
                "f1_score": None,
                "confusion_matrix": None,
                "multiclass_accuracy": None,
                "macro_f1": None,
                "contamination": CONTAMINATION,
                "edge_exported": name == "iforest_b",
            }
        )

    verify_exported_predictor(models_dir / "iforest_b.pkl")
    export_model_header(models_dir / "iforest_b.pkl", header_path)

    output = {
        "training_approach": "Fully unsupervised retrain from collected Wi-Fi telemetry.",
        "evaluation": "Classification metrics unavailable for unlabeled Wi-Fi readings.",
        "collected_samples": int(len(df)),
        "contamination": CONTAMINATION,
        "comparison": comparison,
    }
    metrics_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


if __name__ == "__main__":
    summary = train_all_models()
    for item in summary["comparison"]:
        print(
            f"{item['model']:15s} | bin_acc={item['accuracy']} | "
            f"bin_f1={item['f1_score']} | mc_acc={item['multiclass_accuracy']}"
        )
