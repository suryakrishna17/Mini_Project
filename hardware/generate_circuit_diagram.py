"""Generate a clean, orthogonal circuit diagram (SVG + 300-DPI PNG) for the ESP32 2S EV Battery Monitor."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt

OUT_DIR = Path(__file__).resolve().parent

C_BG = "#FFFFFF"
C_COMP_BG = "#F8FAFC"
C_COMP_EDGE = "#1E293B"
C_SENS_BG = "#EFF6FF"
C_SENS_EDGE = "#1D4ED8"
C_MCU_BG = "#ECFDF5"
C_MCU_EDGE = "#047857"

C_PWR_HV = "#DC2626"   # Battery + / 12V motor rail
C_PWR_5V = "#EA580C"   # Regulated 5V
C_PWR_3V = "#E11D48"   # 3.3V logic rail
C_GND = "#0F172A"      # Ground
C_I2C = "#7C3AED"      # I2C (SDA/SCL)
C_SPI = "#2563EB"      # SPI TFT
C_1WIRE = "#059669"    # DS18B20 / DHT22 data
C_CTRL = "#D97706"     # Buzzer / LED / Motor outputs


def draw_box(ax, x, y, w, h, title, subtitle="", fc=C_COMP_BG, ec=C_COMP_EDGE):
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor=fc, edgecolor=ec, linewidth=1.8, zorder=3
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.24, title, ha="center", va="top", fontsize=9.5, fontweight="bold", color="#0F172A", zorder=4)
    if subtitle:
        ax.text(x + w / 2, y + h - 0.50, subtitle, ha="center", va="top", fontsize=7.5, color="#475569", zorder=4)


def wire(ax, pts, color, lw=1.7, ls="-", dot_start=False, dot_end=False):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, linewidth=lw, linestyle=ls, solid_capstyle="round", solid_joinstyle="round", zorder=2)
    if dot_start:
        ax.scatter([xs[0]], [ys[0]], color=color, s=22, zorder=5)
    if dot_end:
        ax.scatter([xs[-1]], [ys[-1]], color=color, s=22, zorder=5)


def pin_label(ax, x, y, text, ha="left", va="center"):
    ax.text(x, y, text, ha=ha, va=va, fontsize=7.2, family="monospace", fontweight="bold", color="#1E293B", zorder=4)


def draw_resistor_h(ax, cx, cy, label):
    rect = patches.Rectangle((cx - 0.26, cy - 0.09), 0.52, 0.18, facecolor="#FEF3C7", edgecolor="#B45309", linewidth=1.2, zorder=4)
    ax.add_patch(rect)
    ax.text(cx, cy + 0.17, label, ha="center", va="bottom", fontsize=6.6, color="#92400E", fontweight="bold", zorder=5)


def build_diagram() -> None:
    fig, ax = plt.subplots(figsize=(16, 10), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # Header
    ax.text(0.4, 9.65, "Edge-Based EV Battery Monitor — Hardware Circuit & Wiring Schematic", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(0.4, 9.35, "ESP32 DevKit v1  •  INA219 High-Side Current/Voltage  •  L298N Dual-Motor Load  •  DS18B20  •  DHT22  •  ILI9341 TFT  •  Alerts", fontsize=9.2, color="#475569")

    # 1) 2S Battery Pack (Top Left)
    draw_box(ax, 0.5, 7.65, 3.1, 1.35, "2S Protected Battery Pack", "6.0–8.4 V Nominal (2x 18650)")
    pin_label(ax, 3.45, 8.20, "+ (VBAT+)", ha="right")
    pin_label(ax, 1.85, 7.80, "- (GND)", ha="center")

    # 2) INA219 Sensor (Top Center-Left)
    draw_box(ax, 4.7, 7.35, 3.3, 1.65, "INA219 Current / Voltage", "I2C Addr: 0x40 (32V / 2A Cal)", fc=C_SENS_BG, ec=C_SENS_EDGE)
    pin_label(ax, 4.82, 8.20, "VIN+")
    pin_label(ax, 4.82, 7.85, "VIN-")
    pin_label(ax, 5.15, 7.50, "VCC", ha="center")
    pin_label(ax, 5.95, 7.50, "GND", ha="center")
    pin_label(ax, 6.75, 7.50, "SDA", ha="center")
    pin_label(ax, 7.55, 7.50, "SCL", ha="center")

    # 3) L298N Motor Driver (Mid Left)
    draw_box(ax, 0.5, 3.05, 3.1, 3.55, "L298N Motor Driver", "Dual H-Bridge Load Stage")
    pin_label(ax, 0.62, 6.00, "12V (Vs)")
    pin_label(ax, 0.62, 5.55, "GND")
    pin_label(ax, 0.62, 5.10, "5V OUT")
    pin_label(ax, 3.48, 5.85, "IN1", ha="right")
    pin_label(ax, 3.48, 5.45, "IN3", ha="right")
    pin_label(ax, 3.48, 5.05, "IN2", ha="right")
    pin_label(ax, 3.48, 4.65, "IN4", ha="right")
    pin_label(ax, 0.85, 3.22, "OUT1", ha="center")
    pin_label(ax, 1.55, 3.22, "OUT2", ha="center")
    pin_label(ax, 2.55, 3.22, "OUT3", ha="center")
    pin_label(ax, 3.25, 3.22, "OUT4", ha="center")

    # 4) Motors (Bottom Left)
    draw_box(ax, 0.5, 0.90, 1.4, 1.15, "Motor 1", "DC Load")
    draw_box(ax, 2.2, 0.90, 1.4, 1.15, "Motor 2", "DC Load")
    wire(ax, [(0.85, 3.05), (0.85, 2.05)], C_CTRL)
    wire(ax, [(1.55, 3.05), (1.55, 2.05)], C_CTRL)
    wire(ax, [(2.55, 3.05), (2.55, 2.05)], C_CTRL)
    wire(ax, [(3.25, 3.05), (3.25, 2.05)], C_CTRL)

    # 5) ESP32 DevKit v1 (Center)
    draw_box(ax, 5.1, 3.05, 4.3, 3.55, "ESP32 DevKit v1", "Edge Isolation Forest + Wi-Fi + Serial", fc=C_MCU_BG, ec=C_MCU_EDGE)
    # Left pins
    pin_label(ax, 5.22, 5.85, "VIN (5V)")
    pin_label(ax, 5.22, 5.40, "3V3")
    pin_label(ax, 5.22, 4.95, "GND")
    pin_label(ax, 5.22, 4.35, "D21 (SDA)")
    pin_label(ax, 5.22, 3.90, "D22 (SCL)")
    # Right pins
    pin_label(ax, 9.28, 5.85, "D4 (1-Wire)", ha="right")
    pin_label(ax, 9.28, 5.15, "D13 (DHT22)", ha="right")
    pin_label(ax, 9.28, 4.25, "D27 (Buzzer)", ha="right")
    pin_label(ax, 9.28, 3.60, "D32 (LED)", ha="right")
    # Bottom pins (SPI TFT)
    tft_pins = [
        (5.45, "D5\nCS"), (6.15, "D2\nRST"), (6.85, "D15\nDC"),
        (7.55, "D23\nMOSI"), (8.25, "D18\nSCK"), (8.95, "D19\nMISO")
    ]
    for px, lbl in tft_pins:
        ax.text(px, 3.18, lbl, ha="center", va="bottom", fontsize=6.4, family="monospace", fontweight="bold", color="#1E293B", zorder=4)

    # 6) ILI9341 TFT Display (Bottom Center — pins on top, title below)
    tft_box = patches.FancyBboxPatch(
        (4.8, 0.55), 5.0, 1.50,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor=C_SENS_BG, edgecolor=C_SENS_EDGE, linewidth=1.8, zorder=3
    )
    ax.add_patch(tft_box)
    ax.text(7.30, 1.25, "2.8\" ILI9341 SPI TFT Display", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#0F172A", zorder=4)
    ax.text(7.30, 0.90, "Local Status & Telemetry Screen", ha="center", va="center", fontsize=7.5, color="#475569", zorder=4)
    tft_targets = [
        (5.05, "VCC"), (5.30, "GND"), (5.60, "CS"), (6.15, "RST"),
        (6.85, "D/C"), (7.55, "MOSI"), (8.25, "SCK"), (8.95, "MISO")
    ]
    for px, lbl in tft_targets:
        ax.text(px, 1.92, lbl, ha="center", va="top", fontsize=6.4, family="monospace", fontweight="bold", color="#1E293B", zorder=4)

    # 7) DS18B20 (Top Right)
    draw_box(ax, 11.4, 7.15, 4.1, 1.75, "DS18B20 Temperature Probe", "Battery Surface Temp (1-Wire)", fc=C_SENS_BG, ec=C_SENS_EDGE)
    pin_label(ax, 11.55, 8.20, "VCC (3V3)")
    pin_label(ax, 11.55, 7.80, "GND")
    pin_label(ax, 11.55, 7.40, "DATA (DQ)")

    # 8) DHT22 (Mid Right)
    draw_box(ax, 11.4, 4.70, 4.1, 1.75, "DHT22 Environmental Sensor", "Ambient Temp & Humidity", fc=C_SENS_BG, ec=C_SENS_EDGE)
    pin_label(ax, 11.55, 5.75, "VCC (3V3)")
    pin_label(ax, 11.55, 5.35, "GND")
    pin_label(ax, 11.55, 4.95, "DATA")

    # 9) Buzzer & Status LED (Lower Right)
    draw_box(ax, 11.4, 2.25, 4.1, 1.95, "Local Alert Stage", "Audio + Visual Indicators", fc="#FFF7ED", ec="#C2410C")
    pin_label(ax, 11.55, 3.25, "Buzzer +  (1.8/2.4 kHz)")
    pin_label(ax, 11.55, 2.90, "Buzzer -  (GND / NPN)")
    pin_label(ax, 11.55, 2.50, "Status LED Anode (+)")

    # 10) Legend & Safety Box (Bottom Right)
    leg = patches.FancyBboxPatch((11.4, 0.50), 4.1, 1.55, boxstyle="round,pad=0.04,rounding_size=0.10", facecolor="#FEFCE8", edgecolor="#CA8A04", linewidth=1.4, zorder=3)
    ax.add_patch(leg)
    ax.text(11.58, 1.88, "Wire Legend & Wiring Notes", fontsize=8.2, fontweight="bold", color="#854D0E", zorder=4)
    legend_items = [
        (11.58, 1.56, C_PWR_HV, "VBAT+ / 12V Motor"),
        (13.55, 1.56, C_PWR_5V, "Regulated 5V"),
        (11.58, 1.32, C_PWR_3V, "3.3V Logic Rail"),
        (13.55, 1.32, C_GND, "Common GND"),
        (11.58, 1.08, C_I2C, "I2C (GPIO 21/22)"),
        (13.55, 1.08, C_SPI, "SPI (TFT)"),
        (11.58, 0.84, C_1WIRE, "1-Wire / DHT22"),
        (13.55, 0.84, C_CTRL, "PWM / LED / Load"),
    ]
    for lx, ly, col, txt in legend_items:
        ax.plot([lx, lx + 0.30], [ly, ly], color=col, linewidth=2.2, zorder=4)
        ax.text(lx + 0.38, ly, txt, va="center", fontsize=6.6, color="#1E293B", zorder=4)
    ax.text(11.58, 0.60, "Keep INA219 in series on VBAT+; never short VIN+ to L298 5V.", fontsize=6.3, color="#92400E", fontweight="bold", zorder=4)

    # ================= ROUTED WIRING =================
    # High-side Battery + -> INA219 VIN+ -> L298N 12V (Vs)
    wire(ax, [(3.6, 8.20), (4.7, 8.20)], C_PWR_HV, lw=2.3)
    wire(ax, [(4.7, 7.85), (4.15, 7.85), (4.15, 6.85), (0.25, 6.85), (0.25, 6.00), (0.5, 6.00)], C_PWR_HV, lw=2.3)

    # Common Ground Bus (Battery - exits bottom cleanly -> x=4.45 vertical spine)
    wire(ax, [(1.85, 7.65), (1.85, 7.05), (4.45, 7.05), (4.45, 2.65)], C_GND, lw=1.9)
    wire(ax, [(5.95, 7.35), (5.95, 7.05), (4.45, 7.05)], C_GND, dot_end=True)  # INA219 GND
    wire(ax, [(0.5, 5.55), (0.12, 5.55), (0.12, 2.65), (4.45, 2.65)], C_GND, dot_end=True)  # L298N GND
    wire(ax, [(3.6, 5.05), (4.45, 5.05)], C_GND, dot_end=True)  # L298N IN2 -> GND
    wire(ax, [(3.6, 4.65), (4.45, 4.65)], C_GND, dot_end=True)  # L298N IN4 -> GND
    wire(ax, [(5.1, 4.95), (4.45, 4.95)], C_GND, dot_end=True)  # ESP32 GND
    wire(ax, [(5.30, 2.05), (5.30, 2.65), (4.45, 2.65)], C_GND)  # TFT GND

    # L298N 5V OUT -> ESP32 VIN (5V)
    wire(ax, [(0.5, 5.10), (0.35, 5.10), (0.35, 6.72), (4.60, 6.72), (4.60, 5.85), (5.1, 5.85)], C_PWR_5V, lw=2.0)

    # 3.3V Logic Power Bus (x=4.75 left, x=9.85 right)
    wire(ax, [(5.1, 5.40), (4.75, 5.40), (4.75, 6.92), (5.15, 6.92), (5.15, 7.35)], C_PWR_3V)  # ESP32 3V3 -> INA219 VCC
    wire(ax, [(3.6, 5.85), (4.75, 5.85)], C_PWR_3V, dot_end=True)  # IN1 -> 3V3
    wire(ax, [(3.6, 5.45), (4.75, 5.45)], C_PWR_3V, dot_end=True)  # IN3 -> 3V3
    wire(ax, [(4.75, 5.40), (4.75, 2.45), (5.05, 2.45), (5.05, 2.05)], C_PWR_3V, dot_start=True)  # 3V3 -> TFT VCC

    # Right-side 3.3V rail from ESP32 3V3 (routed cleanly above ESP32 at y=6.78)
    wire(ax, [(4.75, 6.78), (9.85, 6.78), (9.85, 8.20), (11.4, 8.20)], C_PWR_3V, dot_start=True)  # DS18B20 VCC
    wire(ax, [(9.85, 6.78), (9.85, 5.75), (11.4, 5.75)], C_PWR_3V, dot_start=True)  # DHT22 VCC

    # Right-side GND rail from ESP32 GND spine (routed at y=2.55 -> x=10.10)
    wire(ax, [(4.45, 2.55), (10.10, 2.55), (10.10, 7.80), (11.4, 7.80)], C_GND, dot_start=True)  # DS18B20 GND
    wire(ax, [(10.10, 5.35), (11.4, 5.35)], C_GND, dot_start=True)  # DHT22 GND
    wire(ax, [(10.10, 2.90), (11.4, 2.90)], C_GND, dot_start=True)  # Buzzer - GND

    # INA219 I2C -> ESP32 D21 / D22
    wire(ax, [(6.75, 7.35), (6.75, 7.12), (4.88, 7.12), (4.88, 4.35), (5.1, 4.35)], C_I2C)  # SDA -> D21
    wire(ax, [(7.55, 7.35), (7.55, 7.22), (4.98, 7.22), (4.98, 3.90), (5.1, 3.90)], C_I2C)  # SCL -> D22

    # SPI TFT Display Wires (ESP32 bottom -> TFT top)
    spi_x = [(5.45, 5.60), (6.15, 6.15), (6.85, 6.85), (7.55, 7.55), (8.25, 8.25), (8.95, 8.95)]
    for x_top, x_bot in spi_x:
        wire(ax, [(x_top, 3.05), (x_top, 2.30), (x_bot, 2.30), (x_bot, 2.05)], C_SPI)

    # DS18B20 Data (D4) + 4.7k pull-up to 3V3
    wire(ax, [(9.4, 5.85), (10.45, 5.85), (10.45, 7.40), (11.4, 7.40)], C_1WIRE)
    wire(ax, [(10.45, 7.40), (10.45, 8.60), (9.85, 8.60), (9.85, 8.20)], C_1WIRE, lw=1.2, dot_start=True, dot_end=True)
    draw_resistor_h(ax, 10.15, 8.60, "4.7 kΩ")

    # DHT22 Data (D13) + 10k pull-up to 3V3
    wire(ax, [(9.4, 5.15), (10.65, 5.15), (10.65, 4.95), (11.4, 4.95)], C_1WIRE)
    wire(ax, [(10.65, 5.15), (10.65, 6.20), (9.85, 6.20), (9.85, 5.75)], C_1WIRE, lw=1.2, dot_start=True, dot_end=True)
    draw_resistor_h(ax, 10.25, 6.20, "10 kΩ")

    # Buzzer (D27) & Status LED (D32 + 330 ohm)
    wire(ax, [(9.4, 4.25), (10.85, 4.25), (10.85, 3.25), (11.4, 3.25)], C_CTRL)
    wire(ax, [(9.4, 3.60), (10.40, 3.60), (10.40, 2.50), (11.4, 2.50)], C_CTRL)
    draw_resistor_h(ax, 10.90, 2.50, "330 Ω")

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "circuit_diagram.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT_DIR / "circuit_diagram.svg", bbox_inches="tight")
    plt.close(fig)
    print("Generated circuit_diagram.png and circuit_diagram.svg in", OUT_DIR)


if __name__ == "__main__":
    build_diagram()
