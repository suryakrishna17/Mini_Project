"""Generate the 18-slide BMSCE Mini Project presentation (.pptx) matching the official template."""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "report"))

from report_content import (  # noqa: E402
    BIBLIOGRAPHY,
    GUIDE_DESIG,
    GUIDE_NAME,
    HW_TABLE,
    LIT_REVIEWS,
    PROJECT_TITLE,
    RESULTS_TABLE,
    SW_TABLE,
    TEAM,
)

FIG_DIR = ROOT / "docs" / "report" / "figures"
BMSCE_LOGO = ROOT / "docs" / "report" / "bmscelogo.jpg"
OUT_PPTX = Path(__file__).resolve().parent / "Edge_Based_EV_Battery_Monitoring_Presentation.pptx"

CHARCOAL = RGBColor(0x4D, 0x4D, 0x4D)
CHARCOAL_DARK = RGBColor(0x3A, 0x3A, 0x3A)
SKY_BLUE = RGBColor(0x0E, 0x90, 0xD2)
SKY_BLUE_DARK = RGBColor(0x09, 0x77, 0xB3)
BG_LIGHT = RGBColor(0xEE, 0xF0, 0xF3)
TEXT_DARK = RGBColor(0x11, 0x18, 0x27)
TEXT_MUTED = RGBColor(0x37, 0x41, 0x51)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ROW_ALT = RGBColor(0xE2, 0xE8, 0xF0)
ROW_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)


def _add_poly(slide, points_in: list[tuple[float, float]], fill_rgb: RGBColor) -> None:
    builder = slide.shapes.build_freeform(Inches(points_in[0][0]), Inches(points_in[0][1]))
    builder.add_line_segments([(Inches(x), Inches(y)) for x, y in points_in[1:]], close=True)
    shape = builder.convert_to_shape()
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb
    shape.line.fill.background()


def _decorate_slide(slide, slide_num: int | None, *, show_logo: bool = True) -> None:
    # Background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_LIGHT

    # Left folded chevron ribbons matching the BMSCE template
    _add_poly(slide, [(1.18, 0.0), (1.58, 0.0), (0.60, 4.18), (0.22, 4.12)], CHARCOAL)
    _add_poly(slide, [(1.74, 0.0), (2.15, 0.0), (1.06, 4.28), (0.69, 4.20)], SKY_BLUE)
    _add_poly(slide, [(0.0, 4.20), (0.22, 4.12), (0.60, 4.18), (2.05, 7.50), (1.52, 7.50), (0.0, 4.65)], CHARCOAL_DARK)
    _add_poly(slide, [(0.69, 4.20), (1.06, 4.28), (2.32, 7.50), (1.84, 7.50)], SKY_BLUE_DARK)

    if show_logo and BMSCE_LOGO.exists():
        slide.shapes.add_picture(str(BMSCE_LOGO), Inches(8.35), Inches(0.45), width=Inches(0.95))

    if slide_num is not None:
        tb = slide.shapes.add_textbox(Inches(8.95), Inches(6.95), Inches(0.65), Inches(0.35))
        p = tb.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        r = p.add_run()
        r.text = str(slide_num)
        r.font.name = "Calibri"
        r.font.size = Pt(11)
        r.font.color.rgb = TEXT_DARK


def _add_title(slide, text: str, *, top: float = 0.85, size: int = 26) -> None:
    tb = slide.shapes.add_textbox(Inches(2.15), Inches(top), Inches(6.15), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = "Calibri"
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK


def _add_bullets(
    slide,
    items: list[tuple[str, str]],
    *,
    left: float = 1.85,
    top: float = 1.85,
    width: float = 7.55,
    height: float = 4.9,
    font_size: int = 14,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        p.line_spacing = 1.25
        if lead:
            r1 = p.add_run()
            r1.text = f"• {lead}: " if body else f"• {lead}"
            r1.font.name = "Georgia"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = TEXT_DARK
        if body:
            r2 = p.add_run()
            r2.text = body
            r2.font.name = "Georgia"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = TEXT_MUTED


def _add_table(
    slide,
    rows: list[list[str]],
    col_widths_in: list[float],
    *,
    left: float = 1.75,
    top: float = 1.75,
    font_size: int = 10,
    row_height_in: float = 0.4,
    header_rgb: RGBColor = SKY_BLUE_DARK,
) -> None:
    shape = slide.shapes.add_table(
        len(rows),
        len(rows[0]),
        Inches(left),
        Inches(top),
        Inches(sum(col_widths_in)),
        Inches(row_height_in * len(rows)),
    )
    table = shape.table
    for c_idx, w in enumerate(col_widths_in):
        table.columns[c_idx].width = Inches(w)

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = (
                header_rgb if r_idx == 0 else (ROW_LIGHT if r_idx % 2 == 1 else ROW_ALT)
            )
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = "Georgia"
            r.font.size = Pt(font_size)
            r.font.bold = r_idx == 0
            r.font.color.rgb = WHITE if r_idx == 0 else TEXT_DARK


def _add_card(slide, left: float, top: float, width: float, height: float, heading: str, body: str, accent: RGBColor) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = ROW_LIGHT
    box.line.color.rgb = accent
    box.line.width = Pt(1.5)

    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.10)
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = heading
    r1.font.name = "Calibri"
    r1.font.size = Pt(13)
    r1.font.bold = True
    r1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    p2.space_before = Pt(4)
    r2 = p2.add_run()
    r2.text = body
    r2.font.name = "Georgia"
    r2.font.size = Pt(11)
    r2.font.color.rgb = TEXT_MUTED


def build_ppt() -> None:
    prs = Presentation()
    prs.slide_width = Inches(10.0)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- SLIDE 1: TITLE SLIDE ---
    s1 = prs.slides.add_slide(blank)
    _decorate_slide(s1, None, show_logo=True)
    _add_title(s1, PROJECT_TITLE, top=1.45, size=26)

    tb_team = s1.shapes.add_textbox(Inches(2.35), Inches(2.75), Inches(5.6), Inches(2.05))
    tf = tb_team.text_frame
    tf.word_wrap = True
    for i, (_, name, usn) in enumerate(TEAM):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = f"{name}  ({usn})"
        r.font.name = "Georgia"
        r.font.size = Pt(15)
        r.font.color.rgb = TEXT_DARK

    tb_guide = s1.shapes.add_textbox(Inches(2.05), Inches(5.05), Inches(6.2), Inches(1.7))
    tf_g = tb_guide.text_frame
    tf_g.word_wrap = True
    guide_lines = [
        f"Guide: {GUIDE_NAME}",
        "Designation: Professor",
        "Department of Computer Science & Engineering",
        "B.M.S. College of Engineering",
    ]
    for i, line in enumerate(guide_lines):
        p = tf_g.paragraphs[0] if i == 0 else tf_g.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = line
        r.font.name = "Georgia"
        r.font.size = Pt(14)
        r.font.bold = i == 0
        r.font.color.rgb = TEXT_DARK

    # --- SLIDE 2: OUTLINE ---
    s2 = prs.slides.add_slide(blank)
    _decorate_slide(s2, 2, show_logo=True)
    _add_title(s2, "OUTLINE", top=0.95, size=26)
    outline_items = [
        "1.  Introduction",
        "2.  Problem Statement",
        "3.  Literature Survey",
        "4.  High Level Design",
        "5.  Detailed Design",
        "6.  Software and Hardware Requirements",
        "7.  Implementation",
        "8.  Results",
        "9.  Applications",
        "10. References",
    ]
    tb_out = s2.shapes.add_textbox(Inches(2.55), Inches(2.15), Inches(5.5), Inches(4.6))
    tf_out = tb_out.text_frame
    for i, item in enumerate(outline_items):
        p = tf_out.paragraphs[0] if i == 0 else tf_out.add_paragraph()
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = item
        r.font.name = "Georgia"
        r.font.size = Pt(17)
        r.font.color.rgb = TEXT_DARK

    # --- SLIDE 3: INTRODUCTION ---
    s3 = prs.slides.add_slide(blank)
    _decorate_slide(s3, 3, show_logo=True)
    _add_title(s3, "Introduction", top=0.85)
    _add_bullets(
        s3,
        [
            ("Background", "Rapid EV adoption demands continuous lithium-ion battery monitoring to prevent overvoltage, deep undervoltage, overcurrent, and thermal runaway."),
            ("Motivation", "Combining internal sensor metrics (voltage, current, battery temperature) with ambient environment (ambient temperature, humidity) improves fault discrimination."),
            ("Scope", "End-to-end ESP32 edge inference (200-tree Isolation Forest in C++), host supervised 6-class diagnosis (Random Forest & XGBoost), and a React + FastAPI cockpit."),
            ("SDG 7 Justification", "Advances SDG 7 Target 7.3 (energy efficiency) by extending pack lifespan, preventing premature cell waste, and improving EV operational safety."),
        ],
        font_size=14,
    )

    # --- SLIDE 4: PROBLEM STATEMENT ---
    s4 = prs.slides.add_slide(blank)
    _decorate_slide(s4, 4, show_logo=True)
    _add_title(s4, "Problem Statement", top=0.85)
    _add_bullets(
        s4,
        [
            ("Static Threshold Blindness", "Conventional low-cost battery monitors rely on single-variable thresholds and miss multivariate correlations and gradual temporal drift."),
            ("Cloud Connectivity Fragility", "Purely cloud-based ML pipelines suffer from network latency and fail to raise local alerts when vehicles lose connectivity."),
            ("Unlabeled Field Streams", "Live hardware telemetry arrives without fault labels, requiring a safe workflow to adapt baseline models without degrading accuracy."),
            ("Project Objective", "Build an interpretable, low-latency ESP32 edge-to-cloud monitoring prototype uniting on-device C++ anomaly screening, multi-class diagnosis, and dynamic BMS safety alerts."),
        ],
        font_size=14,
    )

    # --- SLIDES 5-8: LITERATURE SURVEY (4 papers per slide across 16 references) ---
    lit_chunks = [
        (5, LIT_REVIEWS[0:4], "Literature Survey (1/4)"),
        (6, LIT_REVIEWS[4:8], "Literature Survey (2/4)"),
        (7, LIT_REVIEWS[8:12], "Literature Survey (3/4)"),
        (8, LIT_REVIEWS[12:16], "Literature Survey (4/4)"),
    ]
    for s_num, chunk, heading in lit_chunks:
        sl = prs.slides.add_slide(blank)
        _decorate_slide(sl, s_num, show_logo=True)
        _add_title(sl, heading, top=0.75, size=24)
        rows = [["Ref", "Summary & Key Findings"]]
        for entry in chunk:
            split_idx = entry.find("]") + 1
            ref_tag = entry[:split_idx].strip()
            body = entry[split_idx:].strip()
            rows.append([ref_tag, body])
        _add_table(sl, rows, [0.85, 6.95], left=1.70, top=1.65, font_size=10.5)

    # --- SLIDE 9: COMPARISON OF EXISTING METHODS ---
    s9 = prs.slides.add_slide(blank)
    _decorate_slide(s9, 9, show_logo=False)
    _add_title(s9, "Comparison of Existing Methods", top=0.65, size=24)
    comp_rows = [
        ["Approach", "Edge Autonomy", "Fault Classification", "Time-Series Rules", "Live Retrain"],
        ["Static BMS Thresholds", "Yes (rules only)", "Single-variable only", "No", "No"],
        ["Cloud-Only Deep Learning", "No (network bound)", "High accuracy", "Windowed", "Manual"],
        ["Standalone TinyML Edge", "Yes (on MCU)", "Limited classes", "Rarely", "Manual reflash"],
        ["Proposed EV FaultGuard", "Yes (ESP32 C++ IForest)", "6-Class RF (100%) + XGB (95%)", "Z-score, dT/dt, MAD, OLS", "Guarded Wi-Fi CSV -> .h"],
    ]
    _add_table(s9, comp_rows, [2.05, 1.50, 1.70, 1.40, 1.30], left=1.65, top=1.75, font_size=10.5)

    # --- SLIDE 10: HIGH LEVEL DESIGN ---
    s10 = prs.slides.add_slide(blank)
    _decorate_slide(s10, 10, show_logo=False)
    _add_title(s10, "High Level Design", top=0.55, size=25)
    s10.shapes.add_picture(str(FIG_DIR / "fig1_architecture.png"), Inches(1.65), Inches(1.40), width=Inches(7.90))
    _add_bullets(
        s10,
        [
            ("Edge Tier", "ESP32 samples INA219, DS18B20, and DHT22 every 2s, running embedded 200-tree Isolation Forest + local TFT/buzzer alerts."),
            ("Host Tier", "FastAPI evaluates RF & XGBoost 6-class classifiers + dynamic BMS safety rules, streaming live telemetry to the React 19 cockpit."),
        ],
        left=1.75,
        top=5.25,
        width=7.75,
        height=1.6,
        font_size=11.5,
    )

    # --- SLIDE 11: DETAILED DESIGN ---
    s11 = prs.slides.add_slide(blank)
    _decorate_slide(s11, 11, show_logo=False)
    _add_title(s11, "Detailed Design", top=0.65, size=25)
    _add_card(
        s11, 1.75, 1.60, 3.75, 2.35,
        "1. Calibrated BMS Thresholds",
        "Aligned to dataset fault envelopes:\n• Undervoltage <= 2.95 V | Overvoltage >= 4.15 V\n• High Battery Temp >= 45.0 °C\n• Thermal Runaway >= 55.0 °C\n• High Current >= 3.0 A | Hot Ambient >= 35.0 °C",
        SKY_BLUE_DARK,
    )
    _add_card(
        s11, 5.75, 1.60, 3.75, 2.35,
        "2. Dynamic Time-Series Safety",
        "• Rolling 5-min Z-Score (|z| > 3.0)\n• Rapid Thermal Rise dT/dt >= 1.0 °C/min\n• MAD Peer-Cell Outlier (|z| > 3.5 x 3 samples)\n• Resting OLS Self-Discharge (< -0.05 V/hr)",
        CHARCOAL,
    )
    _add_card(
        s11, 1.75, 4.20, 3.75, 2.40,
        "3. Bit-Verified C++ Export",
        "• Serializes 200-tree iforest_b to constexpr Node[]\n• Imputer medians & threshold exported cleanly\n• verify_exported_predictor() checks 100% parity with scikit-learn before flashing",
        CHARCOAL,
    )
    _add_card(
        s11, 5.75, 4.20, 3.75, 2.40,
        "4. Security & Telemetry Protocol",
        "• Wi-Fi credentials isolated in gitignored config.h\n• Accepts 3–5 field CSV & JSON (cell_voltages)\n• FastAPI /api/telemetry/ingest appends esp32_readings.csv for guarded retraining",
        SKY_BLUE_DARK,
    )

    # --- SLIDE 12: HARDWARE AND SOFTWARE REQUIREMENTS ---
    s12 = prs.slides.add_slide(blank)
    _decorate_slide(s12, 12, show_logo=False)
    _add_title(s12, "Hardware and Software Requirements", top=0.45, size=23)
    _add_table(s12, SW_TABLE, [1.85, 2.75, 3.20], left=1.70, top=1.18, font_size=9, row_height_in=0.34)
    _add_table(s12, HW_TABLE, [1.85, 2.75, 3.20], left=1.70, top=4.15, font_size=9, row_height_in=0.34)

    # --- SLIDE 13: FUNCTIONALITIES OF THE MODULES ---
    s13 = prs.slides.add_slide(blank)
    _decorate_slide(s13, 13, show_logo=False)
    _add_title(s13, "Functionalities of the Modules", top=0.65, size=24)
    _add_bullets(
        s13,
        [
            ("dataset.py (Data Engine)", "Loads 240 labeled reference rows (CSV + stdlib XLSX fallback) and 20 captured ESP32/log rows (battery_readings.csv)."),
            ("ml_pipeline.py & esp32_export.py", "Trains IForest A/B, Random Forest, and XGBoost; exports bit-verified C++ header esp32_model_data.h."),
            ("safety_engine.py", "Evaluates calibrated cutoffs, rolling z-scores, thermal dT/dt ramps, MAD cell outliers, and OLS rest decay."),
            ("main.py & inference.py", "FastAPI REST API (/api/predict, /api/telemetry/ingest, /api/retrain, /api/serial/*) serving the React SPA."),
            ("React 19 Cockpit & ESP32 Firmware", "Live Simulator, Virtual ILI9341 TFT, Model Arena, Dataset Explorer, and standalone MCU + Wokwi sketches."),
        ],
        font_size=13,
        top=1.65,
    )

    # --- SLIDE 14: IMPLEMENTATION ---
    s14 = prs.slides.add_slide(blank)
    _decorate_slide(s14, 14, show_logo=False)
    _add_title(s14, "Implementation", top=0.65, size=25)
    _add_bullets(
        s14,
        [
            ("Stratified Dataset Split", "240 samples across 6 scenarios (40 each) split 75/25 (180 train / 60 test). Unsupervised Isolation Forests fit solely on 30 normal training rows."),
            ("Dual-Paradigm Models", "iforest_b (200 trees, contamination=0.05) runs on ESP32; Random Forest (200 trees) and XGBoost (150 trees) diagnose 6 fault classes on host."),
            ("Hardware & Wokwi Firmware", "ESP32 firmware (esp32_firmware.ino) drives INA219, DS18B20, DHT22, ILI9341 TFT, buzzer, and LED; Wokwi sketch simulates knobs + OLED."),
            ("Automated Testing", "16 pytest test cases verify CSV/XLSX parity, battery_readings.csv, C++ bit-parity, safety indicators, serial parsing, and API routes."),
        ],
        font_size=13.5,
        top=1.70,
    )

    # --- SLIDE 15: RESULTS ---
    s15 = prs.slides.add_slide(blank)
    _decorate_slide(s15, 15, show_logo=False)
    _add_title(s15, "Results", top=0.45, size=25)
    _add_table(s15, RESULTS_TABLE, [1.55, 1.35, 2.00, 0.95, 0.95, 1.00], left=1.70, top=1.20, font_size=9.5)
    s15.shapes.add_picture(str(FIG_DIR / "fig3_model_comparison.png"), Inches(1.65), Inches(3.35), width=Inches(4.30))
    s15.shapes.add_picture(str(FIG_DIR / "fig4_confusion_matrices.png"), Inches(5.98), Inches(3.35), width=Inches(3.75))
    tb_res = s15.shapes.add_textbox(Inches(1.70), Inches(5.45), Inches(7.80), Inches(1.35))
    tf_r = tb_res.text_frame
    tf_r.word_wrap = True
    p_r = tf_r.paragraphs[0]
    r_r = p_r.add_run()
    r_r.text = (
        "• Adding ambient context raises Isolation Forest accuracy from 80.0% to 85.0% (0.9011 F1).\n"
        "• Random Forest achieves 100.0% 6-class fault accuracy; XGBoost achieves 95.0% (100.0% binary).\n"
        "• All 5 live ESP32 serial readings in battery_readings.csv (0.39 V) were flagged as Undervoltage."
    )
    r_r.font.name = "Georgia"
    r_r.font.size = Pt(11.5)
    r_r.font.color.rgb = TEXT_DARK

    # --- SLIDE 16: APPLICATIONS ---
    s16 = prs.slides.add_slide(blank)
    _decorate_slide(s16, 16, show_logo=False)
    _add_title(s16, "Applications", top=0.75, size=25)
    _add_bullets(
        s16,
        [
            ("Electric Two-Wheelers & Passenger EVs", "Real-time on-vehicle monitoring for early detection of overvoltage, deep discharge, overcurrent, and thermal runaway."),
            ("Commercial EV Fleet Telematics", "Wi-Fi/serial telemetry aggregation and fleet-wide fault classification for preventive maintenance scheduling."),
            ("Charging Stations & Swap Docks", "Pre-charge and fast-charge safety screening to prevent charging damaged or thermally stressed lithium-ion packs."),
            ("Academic & BMS Prototyping Labs", "Reproducible hardware-in-the-loop (ESP32 + Wokwi) testbed for evaluating TinyML and supervised fault classifiers."),
        ],
        font_size=14,
        top=1.75,
    )

    # --- SLIDE 17: REFERENCES ---
    s17 = prs.slides.add_slide(blank)
    _decorate_slide(s17, 17, show_logo=True)
    _add_title(s17, "References", top=0.65, size=25)
    tb_left = s17.shapes.add_textbox(Inches(1.65), Inches(1.50), Inches(3.95), Inches(5.45))
    tf_l = tb_left.text_frame
    tf_l.word_wrap = True
    for i, ref in enumerate(BIBLIOGRAPHY[:8]):
        p = tf_l.paragraphs[0] if i == 0 else tf_l.add_paragraph()
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = ref
        r.font.name = "Georgia"
        r.font.size = Pt(8.5)
        r.font.color.rgb = TEXT_DARK

    tb_right = s17.shapes.add_textbox(Inches(5.72), Inches(1.50), Inches(3.95), Inches(5.45))
    tf_rt = tb_right.text_frame
    tf_rt.word_wrap = True
    for i, ref in enumerate(BIBLIOGRAPHY[8:]):
        p = tf_rt.paragraphs[0] if i == 0 else tf_rt.add_paragraph()
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = ref
        r.font.name = "Georgia"
        r.font.size = Pt(8.5)
        r.font.color.rgb = TEXT_DARK

    # --- SLIDE 18: THANK YOU ---
    s18 = prs.slides.add_slide(blank)
    _decorate_slide(s18, 18, show_logo=True)
    tb_ty = s18.shapes.add_textbox(Inches(2.0), Inches(3.05), Inches(6.6), Inches(1.2))
    p_ty = tb_ty.text_frame.paragraphs[0]
    p_ty.alignment = PP_ALIGN.CENTER
    r_ty = p_ty.add_run()
    r_ty.text = "THANK YOU"
    r_ty.font.name = "Calibri"
    r_ty.font.size = Pt(40)
    r_ty.font.bold = True
    r_ty.font.color.rgb = TEXT_DARK

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Built PPTX: {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_ppt()
