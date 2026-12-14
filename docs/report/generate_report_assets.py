"""Generate high-resolution figures for the BMSCE Mini Project Report."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def make_architecture_diagram() -> None:
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    boxes = [
        (0.3, 2.5, 2.0, 1.4, "#E0F2FE", "#0284C7", "1. Edge Sensing\n\nINA219 (V, I)\nDS18B20 (T_bat)\nDHT22 (T_amb, RH)\n/ Wokwi Pots"),
        (2.8, 2.5, 2.2, 1.4, "#DCFCE7", "#16A34A", "2. ESP32 Edge Node\n\nesp32_model_data.h\n(200-Tree IForest B)\nILI9341 TFT + Buzzer\n+ Status LED"),
        (5.5, 2.5, 2.1, 1.4, "#FEF3C7", "#D97706", "3. FastAPI Backend\n\nIForest A/B + RF + XGB\nTime-Series Safety\n(Z-score, dT/dt,\nMAD, OLS Slope)"),
        (8.0, 2.5, 1.7, 1.4, "#F3E8FF", "#7C3AED", "4. Web Cockpit\n\nReact 19 + Vite\nVirtual TFT\nModel Arena\nDataset Explorer"),
        (2.8, 0.4, 2.2, 1.2, "#F1F5F9", "#475569", "Local Calibration\n\noutputs/esp32_readings.csv\nGuarded Retrain Flow"),
        (5.5, 0.4, 2.1, 1.2, "#FEE2E2", "#DC2626", "C++ Header Export\n\nesp32_export.py\nBit-Level Parity Check\n(sklearn == C++)"),
    ]

    for x, y, w, h, fc, ec, text in boxes:
        rect = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, linewidth=1.6
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8, fontweight="medium", color="#0F172A")

    arrows = [
        ((2.35, 3.2), (2.75, 3.2), "I2C / 1-Wire"),
        ((5.05, 3.2), (5.45, 3.2), "Wi-Fi / Serial"),
        ((7.65, 3.2), (7.95, 3.2), "REST JSON"),
        ((6.55, 2.42), (6.55, 1.68), "Retrain"),
        ((5.45, 1.0), (5.05, 1.0), "CSV"),
        ((5.45, 1.2), (4.6, 2.42), "Reflash .h"),
    ]
    for start, end, label in arrows:
        ax.annotate(
            "", xy=end, xytext=start,
            arrowprops=dict(arrowstyle="->", color="#334155", lw=1.5)
        )
        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        ax.text(mx, my + 0.14, label, ha="center", va="bottom", fontsize=7, color="#334155", fontweight="bold")

    ax.set_title("High-Level Edge-to-Cloud Architecture (EV FaultGuard)", fontsize=11, fontweight="bold", pad=10)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_architecture.png", dpi=300)
    plt.close(fig)


def make_dataset_distributions() -> None:
    df = pd.read_csv(ROOT / "data" / "ev_battery_dataset.csv")
    scenarios = [
        "Normal", "High_Battery_Temperature", "Overvoltage",
        "Undervoltage", "High_Current", "Hot_Environment"
    ]
    short_labels = ["Normal", "High Bat\nTemp", "Over\nvoltage", "Under\nvoltage", "High\nCurrent", "Hot\nEnv"]

    fig, axes = plt.subplots(2, 2, figsize=(10, 6.2), dpi=300)
    features = [
        ("voltage_V", "Cell Voltage (V)", "#10B981"),
        ("current_A", "Load Current (A)", "#0284C7"),
        ("battery_temp_C", "Battery Temperature (°C)", "#F59E0B"),
        ("ambient_temp_C", "Ambient Temperature (°C)", "#8B5CF6"),
    ]
    for ax, (col, title, color) in zip(axes.flat, features):
        data = [df[df["scenario"] == s][col].values for s in scenarios]
        bp = ax.boxplot(data, tick_labels=short_labels, patch_artist=True)
        for patch in bp["boxes"]:
            patch.set_facecolor(color)
            patch.set_alpha(0.35)
            patch.set_edgecolor(color)
        ax.set_title(title, fontsize=9.5, fontweight="bold")
        ax.tick_params(axis="x", labelsize=7.5)
        ax.tick_params(axis="y", labelsize=8)
        ax.grid(axis="y", linestyle="--", alpha=0.4)

    fig.suptitle("Reference Dataset Sensor Distributions Across 6 Scenarios (n = 240)", fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_dataset_distributions.png", dpi=300)
    plt.close(fig)


def make_model_comparison() -> None:
    metrics = json.loads((ROOT / "outputs" / "model_metrics.json").read_text(encoding="utf-8"))
    comp = metrics["comparison"]
    names = [m["model"] for m in comp]
    bin_acc = [m["accuracy"] * 100 for m in comp]
    bin_f1 = [m["f1_score"] * 100 for m in comp]
    mc_acc = [(m["multiclass_accuracy"] or 0) * 100 for m in comp]

    x = np.arange(len(names))
    width = 0.25
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300, gridspec_kw={"width_ratios": [1.35, 1]})

    ax1.bar(x - width, bin_acc, width, label="Binary Accuracy (%)", color="#0284C7")
    ax1.bar(x, bin_f1, width, label="Binary F1 (%)", color="#10B981")
    ax1.bar(x + width, mc_acc, width, label="6-Class Accuracy (%)", color="#F59E0B")
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, fontsize=8)
    ax1.set_ylim(0, 112)
    ax1.set_ylabel("Score (%)")
    ax1.set_title("Model Benchmark Comparison (Test Split, n = 60)", fontsize=9.5, fontweight="bold")
    ax1.legend(fontsize=7.5, loc="lower right")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for bars in ax1.containers:
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.1f}", ha="center", va="bottom", fontsize=6.5)

    rf_imp = next(m["feature_importances"] for m in comp if m["model"] == "rf_classifier")
    feats = list(rf_imp.keys())
    vals = [rf_imp[f] * 100 for f in feats]
    y_pos = np.arange(len(feats))
    ax2.barh(y_pos, vals, color="#0D9488", alpha=0.85)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(feats, fontsize=8)
    ax2.set_xlabel("Importance (%)")
    ax2.set_xlim(0, 46)
    ax2.set_title("Random Forest Feature Importances", fontsize=9.5, fontweight="bold")
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    for i, v in enumerate(vals):
        ax2.text(v + 0.5, i, f"{v:.1f}%", va="center", fontsize=7.5)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_model_comparison.png", dpi=300)
    plt.close(fig)


def make_confusion_matrices() -> None:
    metrics = json.loads((ROOT / "outputs" / "model_metrics.json").read_text(encoding="utf-8"))
    comp = {m["model"]: m for m in metrics["comparison"]}
    cm_if = np.array(comp["iforest_b"]["confusion_matrix"])
    cm_rf = np.array(comp["rf_classifier"]["multiclass_confusion_matrix"])
    rf_labels = ["High Temp", "High Curr", "Hot Env", "Normal", "Overvolt", "Undervolt"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=300, gridspec_kw={"width_ratios": [1, 1.45]})

    im1 = ax1.imshow(cm_if, cmap="Blues")
    ax1.set_xticks([0, 1])
    ax1.set_yticks([0, 1])
    ax1.set_xticklabels(["Normal", "Anomaly"], fontsize=8)
    ax1.set_yticklabels(["Normal", "Anomaly"], fontsize=8)
    ax1.set_xlabel("Predicted")
    ax1.set_ylabel("Actual")
    ax1.set_title("iforest_b (ESP32 Edge Model)\nAccuracy = 85.0%, F1 = 90.1%", fontsize=9, fontweight="bold")
    for i in range(2):
        for j in range(2):
            ax1.text(j, i, str(cm_if[i, j]), ha="center", va="center",
                     color="white" if cm_if[i, j] > cm_if.max() / 2 else "black", fontweight="bold")

    im2 = ax2.imshow(cm_rf, cmap="Greens")
    ax2.set_xticks(range(6))
    ax2.set_yticks(range(6))
    ax2.set_xticklabels(rf_labels, rotation=30, ha="right", fontsize=7.5)
    ax2.set_yticklabels(rf_labels, fontsize=7.5)
    ax2.set_xlabel("Predicted")
    ax2.set_ylabel("Actual")
    ax2.set_title("rf_classifier (6-Class Fault Diagnosis)\nMulti-Class Accuracy = 100.0%", fontsize=9, fontweight="bold")
    for i in range(6):
        for j in range(6):
            ax2.text(j, i, str(cm_rf[i, j]), ha="center", va="center",
                     color="white" if cm_rf[i, j] > cm_rf.max() / 2 else "black", fontsize=8, fontweight="bold")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_confusion_matrices.png", dpi=300)
    plt.close(fig)


def make_hardware_capture_plot() -> None:
    df = pd.read_csv(ROOT / "data" / "battery_readings.csv")
    idx = np.arange(1, len(df) + 1)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.5, 4.8), dpi=300, sharex=True)
    ax1.plot(idx, df["voltage_V"], marker="o", color="#10B981", linewidth=1.8, label="Voltage (V)")
    ax1.axvspan(15.5, 20.5, color="#FEE2E2", alpha=0.55, label="ESP32 Serial Capture (Undervoltage)")
    ax1.set_ylabel("Voltage (V)")
    ax1.set_title("Captured Telemetry Stream (data/battery_readings.csv: 15 Log + 5 ESP32 Serial)", fontsize=10, fontweight="bold")
    ax1.legend(fontsize=7.5, loc="lower left")
    ax1.grid(linestyle="--", alpha=0.4)

    ax2.plot(idx, df["battery_temp_C"], marker="s", color="#F59E0B", linewidth=1.8, label="Battery Temp (°C)")
    ax2.plot(idx, df["ambient_temp_C"], marker="^", color="#0284C7", linewidth=1.5, label="Ambient Temp (°C)")
    ax2.axvspan(15.5, 20.5, color="#FEE2E2", alpha=0.55)
    ax2.set_xlabel("Sample Index")
    ax2.set_ylabel("Temperature (°C)")
    ax2.legend(fontsize=7.5, loc="upper left")
    ax2.grid(linestyle="--", alpha=0.4)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_hardware_capture.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    make_architecture_diagram()
    make_dataset_distributions()
    make_model_comparison()
    make_confusion_matrices()
    make_hardware_capture_plot()
    print("Generated 5 figures in", FIG_DIR)
