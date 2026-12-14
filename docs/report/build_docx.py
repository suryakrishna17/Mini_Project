"""Build the Microsoft Word (.docx) Mini Project Report matching BMSCE 23CS5PWMIP format."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from report_content import (
    ABSTRACT_PARAS,
    BIBLIOGRAPHY,
    CH1_SECTIONS,
    GUIDE_DESIG,
    GUIDE_NAME,
    HOD_NAME,
    HW_TABLE,
    LIT_REVIEWS,
    PROJECT_TITLE,
    RESULTS_TABLE,
    SW_TABLE,
    TEAM,
)

REPORT_DIR = Path(__file__).resolve().parent
FIG_DIR = REPORT_DIR / "figures"
OUT_DOCX = REPORT_DIR / "Edge_Based_EV_Battery_Monitoring_Report.docx"


def _set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _add_page_number_field(run) -> None:
    fld1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instr = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fld2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fld3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    run._r.append(fld3)


def _add_toc_field(doc: Document) -> None:
    p = doc.add_paragraph()
    run = p.add_run()
    fld1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instr = parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls("w"))
    fld2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fld3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    run._r.append(fld3)
    p.add_run("Right-click and select 'Update Field' in Microsoft Word to refresh page numbers.").italic = True


def _add_para(
    doc: Document,
    text: str = "",
    *,
    bold: bool = False,
    italic: bool = False,
    size: int = 12,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_after: int = 6,
    space_before: int = 0,
):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = RGBColor(0, 0, 0)
    return p


def _add_styled_table(doc: Document, rows: list[list[str]], header_bg: str = "E2E8F0") -> None:
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            if r_idx == 0:
                _set_cell_shading(cell, header_bg)
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(val)
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
            run.bold = r_idx == 0


def _add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 5.6) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))
    _add_para(doc, caption, italic=True, size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)


def _configure_section_margins(section) -> None:
    section.page_width = Inches(8.27)   # A4
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)


def build_docx() -> None:
    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)

    for h_level, sz in [("Heading 1", 16), ("Heading 2", 13.5)]:
        st = doc.styles[h_level]
        st.font.name = "Times New Roman"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)

    front_sec = doc.sections[0]
    _configure_section_margins(front_sec)

    # --- PAGE 1: COVER PAGE ---
    _add_para(doc, PROJECT_TITLE, bold=True, size=20, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)

    vtu_logo = REPORT_DIR / "VTU-Logojpg.jpg"
    if vtu_logo.exists():
        p_vtu = doc.add_paragraph()
        p_vtu.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_vtu.add_run().add_picture(str(vtu_logo), width=Inches(1.15))

    _add_para(doc, "MINI PROJECT REPORT", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8, space_after=4)
    _add_para(doc, "Submitted by", italic=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    for _, name, usn in TEAM:
        _add_para(doc, f"{name} ({usn})", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)

    _add_para(doc, "in partial fulfillment for the award of the degree of", italic=True, size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12, space_after=2)
    _add_para(doc, "BACHELOR OF ENGINEERING", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    _add_para(doc, "in", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    _add_para(doc, "COMPUTER SCIENCE AND ENGINEERING", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    _add_para(doc, "Under the Guidance of", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    _add_para(doc, GUIDE_NAME, bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    _add_para(doc, GUIDE_DESIG, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    bmsce_logo = REPORT_DIR / "bmscelogo.jpg"
    if bmsce_logo.exists():
        p_bms = doc.add_paragraph()
        p_bms.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_bms.add_run().add_picture(str(bmsce_logo), width=Inches(1.1))

    _add_para(doc, "B.M.S. COLLEGE OF ENGINEERING", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2)
    _add_para(doc, "(Autonomous Institution under VTU)", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    _add_para(doc, "BENGALURU - 560019", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    _add_para(doc, "Academic Year - 2026–2027", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    doc.add_page_break()

    # --- PAGE 2: CERTIFICATE ---
    _add_para(doc, "Certificate", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12, space_after=18)
    names_str = ", ".join(f"{name} (USN: {usn})" for _, name, usn in TEAM)
    _add_para(
        doc,
        f"This is to certify that the mini project report entitled {PROJECT_TITLE} is a bonafide work "
        f"carried out by {names_str} in partial fulfillment of the requirements for the award of the degree "
        f"of Bachelor of Engineering in Computer Science and Engineering, under my supervision during the "
        f"academic year 2026–2027. The project report has been approved as it satisfies the academic "
        f"requirements in respect of Mini Project (23CS5PWMIP) work prescribed for the said degree.",
        space_after=36,
    )
    sig_tbl = doc.add_table(rows=1, cols=2)
    p_l = sig_tbl.cell(0, 0).paragraphs[0]
    p_l.add_run(f"Guide Signature\n({GUIDE_NAME})").font.name = "Times New Roman"
    p_r = sig_tbl.cell(0, 1).paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_r.add_run(f"HoD Signature\n{HOD_NAME}").font.name = "Times New Roman"

    _add_para(doc, "Name and signature of Examiners along with date", align=WD_ALIGN_PARAGRAPH.LEFT, space_before=48, space_after=20)
    _add_para(doc, "Examiner 1: ___________________________________", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=18)
    _add_para(doc, "Examiner 2: ___________________________________", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=0)
    doc.add_page_break()

    # --- PAGE 3: ABSTRACT ---
    _add_para(doc, "Abstract", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=14)
    for para in ABSTRACT_PARAS:
        _add_para(doc, para, space_after=8)
    doc.add_page_break()

    # --- PAGE 4: DECLARATION ---
    _add_para(doc, "DECLARATION", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8, space_after=14)
    _add_para(
        doc,
        f"We, hereby declare that the Mini Project work entitled {PROJECT_TITLE} is a bonafide work and "
        f"has been carried out by us under the guidance of {GUIDE_NAME}, {GUIDE_DESIG}, B.M.S. College of "
        f"Engineering, Bengaluru, in partial fulfillment of the requirements of the degree of Bachelor of "
        f"Engineering in Computer Science and Engineering of Visvesvaraya Technological University, Belagavi. "
        f"We further declare that, to the best of our knowledge and belief, this project has not been submitted "
        f"either in part or in full to any other university for the award of any degree.",
        space_after=10,
    )
    _add_para(doc, "Candidate details:", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6)
    decl_rows = [["SL. NO.", "Student Name", "USN", "Student's Signature"]] + [
        [sl, name, usn, ""] for sl, name, usn in TEAM
    ]
    _add_styled_table(doc, decl_rows, header_bg="F1F5F9")
    _add_para(doc, "Place: Bengaluru\nDate:", align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12, space_after=10)
    _add_para(
        doc,
        f'Certified that these candidates are students of Computer Science and Engineering Department of '
        f'B.M.S. College of Engineering. They have carried out the mini project work titled “{PROJECT_TITLE}” '
        f'as Mini Project work. It is in partial fulfillment for completing the requirement for the award of '
        f'B.E. degree by VTU.',
        space_after=18,
    )
    _add_para(doc, f"Guide Name: {GUIDE_NAME}\nDate:\nSignature:", align=WD_ALIGN_PARAGRAPH.LEFT)
    doc.add_page_break()

    # --- PAGE 5: ACKNOWLEDGMENT ---
    _add_para(doc, "Acknowledgment", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=14)
    _add_para(
        doc,
        f"We would like to extend our heartfelt gratitude to all the people involved in completing the Mini "
        f"Project report successfully. Firstly, we thank our project guide {GUIDE_NAME}, Professor of the "
        f"Department of Computer Science and Engineering, B.M.S. College of Engineering, for her constant "
        f"guidance and motivating suggestions throughout the project.",
    )
    _add_para(
        doc,
        f"We would like to show our respect to {HOD_NAME}, Head of the Department of Computer Science and "
        f"Engineering, B.M.S. College of Engineering, for providing us with necessary facilities and support "
        f"in completing the project.",
    )
    _add_para(
        doc,
        "In addition, we would like to acknowledge the valuable suggestions made by other faculties from "
        "the Department of Computer Science and Engineering along with motivation provided by our friends "
        "and colleagues. Lastly, we would like to extend our thanks to our parents for supporting and "
        "guiding us in this process.",
    )
    doc.add_page_break()

    # --- PAGE 6: CONTENTS / LOF / LOT ---
    _add_para(doc, "Contents", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=10)
    _add_toc_field(doc)
    doc.add_page_break()

    _add_para(doc, "List of Figures", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=10)
    _add_styled_table(
        doc,
        [
            ["Figure", "Title"],
            ["Figure 4.1", "High-Level Edge-to-Cloud Architecture of EV FaultGuard"],
            ["Figure 6.1", "Sensor Distributions Across All 6 Dataset Scenarios (n = 240)"],
            ["Figure 6.2", "Model Benchmark Comparison and Random Forest Feature Importances"],
            ["Figure 6.3", "Confusion Matrices for ESP32 Edge Model (iforest_b) and Random Forest"],
            ["Figure 6.4", "Captured Telemetry Stream (data/battery_readings.csv)"],
        ],
    )
    doc.add_page_break()

    _add_para(doc, "List of Tables", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=10)
    _add_styled_table(
        doc,
        [
            ["Table", "Title"],
            ["Table 3.1", "Software Requirements Specification"],
            ["Table 3.2", "Hardware Requirements and Pin Mapping"],
            ["Table 6.1", "Evaluated Model Performance on Held-Out Test Split (n = 60)"],
        ],
    )

    # --- BODY SECTION WITH HEADER/FOOTER & ARABIC PAGE NUMBERING ---
    body_sec = doc.add_section()
    _configure_section_margins(body_sec)
    body_sec.header.is_linked_to_previous = False
    body_sec.footer.is_linked_to_previous = False

    pg_num_el = parse_xml(f'<w:pgNumType {nsdecls("w")} w:start="1" w:fmt="decimal"/>')
    body_sec._sectPr.append(pg_num_el)

    hdr_p = body_sec.header.paragraphs[0]
    hdr_run = hdr_p.add_run(PROJECT_TITLE)
    hdr_run.font.name = "Times New Roman"
    hdr_run.font.size = Pt(10)
    hdr_run.italic = True
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="000000"/></w:pBdr>')
    hdr_p._p.get_or_add_pPr().append(pBdr)

    ftr_tbl = body_sec.footer.add_table(rows=1, cols=2, width=Inches(5.77))
    f_left = ftr_tbl.cell(0, 0).paragraphs[0]
    r_fl = f_left.add_run("Dept. of CSE, BMSCE")
    r_fl.font.name = "Times New Roman"
    r_fl.font.size = Pt(10)
    r_fl.italic = True

    f_right = ftr_tbl.cell(0, 1).paragraphs[0]
    f_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_fr1 = f_right.add_run("Page ")
    r_fr1.font.name = "Times New Roman"
    r_fr1.font.size = Pt(10)
    r_fr1.italic = True
    r_fr2 = f_right.add_run()
    r_fr2.font.name = "Times New Roman"
    r_fr2.font.size = Pt(10)
    r_fr2.italic = True
    _add_page_number_field(r_fr2)

    def add_ch(title: str) -> None:
        h = doc.add_heading(title, level=1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def add_sec(title: str) -> None:
        doc.add_heading(title, level=2)

    # CHAPTER 1
    add_ch("Chapter 1: Introduction")
    for sec_title, paras in CH1_SECTIONS:
        add_sec(sec_title)
        for p in paras:
            _add_para(doc, p)
    doc.add_page_break()

    # CHAPTER 2
    add_ch("Chapter 2: Literature Survey")
    add_sec("2.1 Summarize Literature Review")
    for item in LIT_REVIEWS:
        _add_para(doc, item)
    doc.add_page_break()

    # CHAPTER 3
    add_ch("Chapter 3: Software and Hardware Requirement Specification")
    add_sec("3.1 Software Requirements")
    _add_para(
        doc,
        "The software stack is designed for reproducible offline model training, embedded C++ code generation, "
        "real-time REST inference, and responsive browser visualization without mandatory external cloud dependencies.",
    )
    _add_para(doc, "Table 3.1: Software Requirements Specification", bold=True, size=10, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    _add_styled_table(doc, SW_TABLE)

    add_sec("3.2 Hardware Requirements")
    _add_para(
        doc,
        "The physical edge prototype uses a 2S lithium-ion cell pack monitored through isolated current/voltage, "
        "surface thermal, and ambient environmental sensors connected to an ESP32 DevKit v1.",
    )
    _add_para(doc, "Table 3.2: Hardware Requirements and Pin Mapping", bold=True, size=10, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    _add_styled_table(doc, HW_TABLE)
    doc.add_page_break()

    # CHAPTER 4
    add_ch("Chapter 4: Design")
    add_sec("4.1 High Level Design")
    _add_para(
        doc,
        "The architecture follows a decoupled edge-to-cloud design (Figure 4.1). Sensor acquisition and first-line "
        "anomaly screening occur directly on the ESP32 every 2 seconds, ensuring local alerts remain active even "
        "without Wi-Fi or PC connectivity. Simultaneously, telemetry packets flow via HTTP JSON POST "
        "(/api/telemetry/ingest) or USB serial to the FastAPI backend, where supervised 6-class diagnosis, "
        "time-series safety rules, and web visualization execute.",
    )
    _add_figure(doc, FIG_DIR / "fig1_architecture.png", "Figure 4.1: High-Level Edge-to-Cloud Architecture of EV FaultGuard")

    add_sec("4.2 Detailed Design")
    _add_para(
        doc,
        "1) Calibrated Thresholds and Safety Engine (backend/safety_engine.py): Analysis of the 240-sample "
        "reference dataset revealed that dataset Undervoltage rows span 2.716–2.934 V and Overvoltage rows span "
        "4.228–4.344 V. Single-cell cutoffs are calibrated to UNDERVOLTAGE_THRESHOLD_V = 2.95 V and "
        "OVERVOLTAGE_THRESHOLD_V = 4.15 V, alongside HIGH_BATTERY_TEMP_C = 45.0 °C, THERMAL_RUNAWAY_TEMP_C = 55.0 °C, "
        "HIGH_CURRENT_A = 3.0 A, and HOT_AMBIENT_TEMP_C = 35.0 °C.",
    )
    _add_para(
        doc,
        "2) Dynamic Time-Series Indicators: The safety engine computes 5-minute rolling voltage and current z-scores "
        "(|z| > 3.0), thermal rise rate dT/dt >= 1.0 °C/min over 30–60 s, MAD peer-cell z-scores (|z| > 3.5 for 3 "
        "consecutive samples for Possible_Internal_Short_Circuit), and OLS resting voltage slope over 1 hour of "
        "near-zero current (|I| <= 0.1 A, temperature spread <= 2.0 °C, slope < -0.05 V/hr for Possible_Self_Discharge).",
    )
    _add_para(
        doc,
        "3) Credential Isolation & Embedded C++ Parity: Hardcoded Wi-Fi credentials were removed from firmware "
        "using gitignored config.h (copied from config.example.h). Model B is serialized into flat C++ Node "
        "structs and verified via verify_exported_predictor() prior to writing esp32_model_data.h.",
    )
    doc.add_page_break()

    # CHAPTER 5
    add_ch("Chapter 5: Implementation")
    add_sec("5.1 Proposed Methodology")
    _add_para(
        doc,
        "The pipeline partitions the 240-row dataset (data/ev_battery_dataset.csv and ev_battery_test_data.xlsx) via "
        "a stratified 75/25 split (180 training rows, 60 test rows). backend/dataset.py includes a stdlib XML/ZIP "
        "XLSX reader fallback. Unsupervised Isolation Forests (iforest_a and iforest_b) fit exclusively on the 30 "
        "normal rows of the training partition, whereas supervised Random Forest and XGBoost classifiers fit on all "
        "180 training samples across all six classes.",
    )
    add_sec("5.2 Algorithm used for Implementation")
    _add_para(
        doc,
        "Isolation Forest (Edge Anomaly Detection): Builds 200 random isolation trees (contamination = 0.05, "
        "random_state = 42) preceded by a median imputer. Anomalies require shorter average path lengths h(x) to "
        "isolate, yielding score s(x, n) = 2^(-E[h(x)] / c(n)) compared against the exported threshold.",
    )
    _add_para(
        doc,
        "Random Forest & XGBoost (Multi-Class Fault Attribution): A 200-tree Random Forest classifier and a "
        "150-estimator gradient-boosted XGBoost classifier (max_depth = 4, learning_rate = 0.1) map 4 core sensor "
        "readings to the 6 fault classes and produce calibrated class probabilities in the Live Cockpit.",
    )
    add_sec("5.3 Tools and Technologies Used")
    _add_para(
        doc,
        "Backend services use Python 3.14, FastAPI, Uvicorn, Pydantic, scikit-learn, XGBoost, Pandas, and Joblib. "
        "The frontend uses React 19, Vite 6, Tailwind CSS 4, and Lucide SVG icons, compiled into frontend/dist "
        "and served on http://127.0.0.1:8000 via python run.py. Hardware code targets ESP32 Arduino C++ and Wokwi.",
    )
    add_sec("5.4 Testing")
    _add_para(
        doc,
        "Automated verification uses pytest across 16 test cases covering: CSV/XLSX dataset parity and the 20-row "
        "hardware capture data/battery_readings.csv; calibrated thresholds and dynamic safety indicators; bit-level "
        "C++ traversal parity against scikit-learn; 3–5 column CSV and JSON serial protocol parsing; and FastAPI "
        "REST endpoints. All 16 tests pass without errors.",
    )
    doc.add_page_break()

    # CHAPTER 6
    add_ch("Chapter 6: Result and Discussion")
    _add_para(
        doc,
        "The reference dataset contains 240 observations equally distributed across six scenarios (40 each). "
        "Figure 6.1 illustrates sensor distributions across voltage, current, battery temperature, and ambient "
        "temperature.",
    )
    _add_figure(doc, FIG_DIR / "fig2_dataset_distributions.png", "Figure 6.1: Sensor Distributions Across All 6 Dataset Scenarios (n = 240)")
    _add_para(doc, "Table 6.1: Evaluated Model Performance on Held-Out Test Split (n = 60)", bold=True, size=10, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    _add_styled_table(doc, RESULTS_TABLE)
    _add_figure(doc, FIG_DIR / "fig3_model_comparison.png", "Figure 6.2: Model Benchmark Comparison and Random Forest Feature Importances")
    _add_para(
        doc,
        "Adding ambient temperature to the unsupervised Isolation Forest (iforest_b) increases held-out accuracy "
        "from 80.0% to 85.0% and F1-score from 0.8636 to 0.9011. Supervised rf_classifier achieves 100.0% 6-class "
        "accuracy and xgb_classifier achieves 95.0% 6-class accuracy (100.0% binary fault detection). Figure 6.3 "
        "shows the confusion matrices for iforest_b and rf_classifier.",
    )
    _add_figure(doc, FIG_DIR / "fig4_confusion_matrices.png", "Figure 6.3: Confusion Matrices for ESP32 Edge Model (iforest_b) and Random Forest")
    _add_para(
        doc,
        "Live ingestion validation using the 20 captured rows in data/battery_readings.csv (15 dataset rows and 5 "
        "ESP32 serial captures recorded on 30 Nov 2026) confirmed all five serial readings (0.39 V, 0.0 A, "
        "29.50–29.75 °C, 45.7–47.0% RH) are accurately flagged as Undervoltage anomalies (Figure 6.4).",
    )
    _add_figure(doc, FIG_DIR / "fig5_hardware_capture.png", "Figure 6.4: Captured Telemetry Stream (data/battery_readings.csv)")
    doc.add_page_break()

    # CHAPTER 7
    add_ch("Chapter 7: Conclusion and Future Work")
    _add_para(
        doc,
        "This project delivered an end-to-end Edge-Based Electric Vehicle Battery Monitoring And Anomaly Detection "
        "prototype combining embedded ESP32 inference, dual-paradigm ML, calibrated BMS safety indicators, and a "
        "React/FastAPI telemetry cockpit. Exporting the 200-tree iforest_b pipeline into verified C++ structures "
        "enables autonomous microcontroller screening alongside host-side Random Forest (100.0%) and XGBoost (95.0%) "
        "6-class fault classification.",
    )
    _add_para(
        doc,
        "Shortcomings and Future Enhancements: (1) Validate thresholds against real multi-cycle lithium-ion aging "
        "benchmarks such as NASA or CALCE datasets; (2) integrate an analog multiplexer or BMS AFE (e.g., BQ76920) "
        "for per-cell voltage tapping on physical 2S+ packs; and (3) add Coulomb-counting SoC/SoH estimation and "
        "MQTT/OTA firmware updates for fleet telemetry.",
    )
    doc.add_page_break()

    # BIBLIOGRAPHY
    add_ch("References")
    for ref in BIBLIOGRAPHY:
        _add_para(doc, ref, size=11, space_after=5)
    doc.add_page_break()

    # APPENDIX A
    add_sec("I   Appendix A: Similarity report, AI Generated report")
    _add_para(
        doc,
        "Attach the institutional similarity report and AI-generated content verification report here prior to "
        "final departmental submission for Mini Project (23CS5PWMIP).",
    )

    doc.save(OUT_DOCX)
    print(f"Built DOCX: {OUT_DOCX}")


if __name__ == "__main__":
    build_docx()
