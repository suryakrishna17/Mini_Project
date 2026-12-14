"""Build the BMSCE Mini Project Report PDF matching the official 23CS5PWMIP template."""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = Path(__file__).resolve().parent
FIG_DIR = REPORT_DIR / "figures"
OUT_PDF = REPORT_DIR / "Edge_Based_EV_Battery_Monitoring_Report.pdf"

PROJECT_TITLE = "Edge-Based Electric Vehicle Battery Monitoring And Anomaly Detection"
TEAM = [
    ("1", "Saachi R Katti", "1BF24CS259"),
    ("2", "Surya Krishna", "1BF24CS307"),
    ("3", "Rohan Raghu Prasad", "1BF24CS255"),
    ("4", "Rudra Singh", "1BF24CS257"),
]
GUIDE_NAME = "Dr. Umadevi V"
GUIDE_DESIG = "Professor, Department of CSE, BMSCE"
HOD_NAME = "Dr. Kavitha Sooda"


class BMSCEReportDoc(BaseDocTemplate):
    """Two-template document: unnumbered front matter and numbered body chapters."""

    def __init__(self, filename: str, **kwargs):
        super().__init__(filename, **kwargs)
        self.body_start_page: int | None = None
        self.figure_entries: list[tuple[str, int]] = []
        self.table_entries: list[tuple[str, int]] = []
        self._seen_figures: set[str] = set()
        self._seen_tables: set[str] = set()

    def handle_pageBegin(self):
        super().handle_pageBegin()
        if self.pageTemplate.id == "BodyMatter" and self.body_start_page is None:
            self.body_start_page = self.page

    def body_page_number(self) -> int:
        if self.body_start_page is None:
            return self.page
        return self.page - self.body_start_page + 1

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style_name = flowable.style.name
            text = flowable.getPlainText()
            if style_name == "ChapterTitle":
                clean = re.sub(r"^Chapter\s+(\d+)\s*", r"\1   ", text.strip())
                page_num = self.body_page_number()
                self.notify("TOCEntry", (0, clean, page_num))
            elif style_name == "LeftHeading" and "Appendix A" in text:
                page_num = self.body_page_number()
                self.notify("TOCEntry", (0, "I   Appendix A: Similarity report, AI Generated report", page_num))
            elif style_name == "SectionHeading":
                page_num = self.body_page_number()
                self.notify("TOCEntry", (1, text, page_num))
            elif style_name == "FigureCaption":
                if text not in self._seen_figures:
                    self._seen_figures.add(text)
                    self.figure_entries.append((text, self.body_page_number()))
            elif style_name == "TableCaption":
                if text not in self._seen_tables:
                    self._seen_tables.add(text)
                    self.table_entries.append((text, self.body_page_number()))


def draw_front_page(canvas, doc):
    return


def draw_body_page(canvas, doc: BMSCEReportDoc):
    canvas.saveState()
    w, h = A4
    margin_x = 2.4 * cm
    # Header
    canvas.setFont("Times-Italic", 10)
    canvas.setFillColor(colors.black)
    canvas.drawString(margin_x, h - 1.6 * cm, PROJECT_TITLE)
    canvas.setLineWidth(0.6)
    canvas.line(margin_x, h - 1.75 * cm, w - margin_x, h - 1.75 * cm)
    # Footer
    canvas.setFont("Times-Italic", 10)
    canvas.drawString(margin_x, 1.5 * cm, "Dept. of CSE, BMSCE")
    canvas.drawRightString(w - margin_x, 1.5 * cm, f"Page {doc.body_page_number()}")
    canvas.restoreState()


def build_styles():
    styles = getSampleStyleSheet()
    base = dict(fontName="Times-Roman", fontSize=11.5, leading=17, textColor=colors.black)

    styles.add(ParagraphStyle("TitleMain", fontName="Times-Bold", fontSize=20, leading=26, alignment=TA_CENTER))
    styles.add(ParagraphStyle("SubBoldCenter", fontName="Times-Bold", fontSize=13, leading=18, alignment=TA_CENTER))
    styles.add(ParagraphStyle("SubItalicCenter", fontName="Times-Italic", fontSize=11.5, leading=16, alignment=TA_CENTER))
    styles.add(ParagraphStyle("CenterBody", fontName="Times-Roman", fontSize=11.5, leading=17, alignment=TA_CENTER))
    styles.add(ParagraphStyle("FrontHeading", fontName="Times-Bold", fontSize=18, leading=24, alignment=TA_CENTER, spaceAfter=18))
    styles.add(ParagraphStyle("LeftHeading", fontName="Times-Bold", fontSize=18, leading=24, alignment=TA_LEFT, spaceAfter=14))
    styles.add(ParagraphStyle("BodyJustify", **{**base, "alignment": TA_JUSTIFY, "spaceAfter": 8}))
    styles.add(ParagraphStyle("BodyLeft", **{**base, "alignment": TA_LEFT, "spaceAfter": 6}))
    styles.add(ParagraphStyle("ChapterTitle", fontName="Times-Bold", fontSize=18, leading=24, alignment=TA_CENTER, spaceBefore=6, spaceAfter=14))
    styles.add(ParagraphStyle("SectionHeading", fontName="Times-Bold", fontSize=13.5, leading=18, alignment=TA_LEFT, spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle("FigureCaption", fontName="Times-Italic", fontSize=10, leading=13, alignment=TA_CENTER, spaceBefore=4, spaceAfter=12))
    styles.add(ParagraphStyle("TableCaption", fontName="Times-Bold", fontSize=10, leading=13, alignment=TA_LEFT, spaceBefore=8, spaceAfter=4))
    styles.add(ParagraphStyle("CellText", fontName="Times-Roman", fontSize=9.5, leading=12.5, alignment=TA_LEFT))
    styles.add(ParagraphStyle("CellBold", fontName="Times-Bold", fontSize=9.5, leading=12.5, alignment=TA_LEFT))
    styles.add(ParagraphStyle("BibItem", fontName="Times-Roman", fontSize=10.5, leading=15, alignment=TA_JUSTIFY, leftIndent=22, firstLineIndent=-22, spaceAfter=6))
    return styles


def make_table(data, col_widths, header_bg="#E2E8F0"):
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def build_pdf():
    styles = build_styles()
    w, h = A4
    margin_x = 2.4 * cm
    frame = Frame(margin_x, 2.2 * cm, w - 2 * margin_x, h - 4.4 * cm, id="normal")

    doc = BMSCEReportDoc(str(OUT_PDF), pagesize=A4)
    doc.addPageTemplates(
        [
            PageTemplate(id="FrontMatter", frames=[frame], onPage=draw_front_page),
            PageTemplate(id="BodyMatter", frames=[frame], onPage=draw_body_page),
        ]
    )

    # First pass collects TOC, Figures, Tables; second pass renders final PDF cleanly
    def build_story(fig_entries=None, tbl_entries=None):
        story = []

        # --- PAGE 1: COVER PAGE ---
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph(PROJECT_TITLE, styles["TitleMain"]))
        story.append(Spacer(1, 0.5 * cm))
        vtu_logo = REPORT_DIR / "VTU-Logojpg.jpg"
        if vtu_logo.exists():
            story.append(Image(str(vtu_logo), width=2.8 * cm, height=2.8 * cm))
            story.append(Spacer(1, 0.4 * cm))
        story.append(Paragraph("MINI PROJECT REPORT", styles["SubBoldCenter"]))
        story.append(Spacer(1, 0.15 * cm))
        story.append(Paragraph("Submitted by", styles["SubItalicCenter"]))
        story.append(Spacer(1, 0.25 * cm))
        for _, name, usn in TEAM:
            story.append(Paragraph(f"{name} ({usn})", styles["CenterBody"]))
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph("in partial fulfillment for the award of the degree of", styles["SubItalicCenter"]))
        story.append(Spacer(1, 0.1 * cm))
        story.append(Paragraph("BACHELOR OF ENGINEERING", styles["SubBoldCenter"]))
        story.append(Paragraph("in", styles["CenterBody"]))
        story.append(Paragraph("COMPUTER SCIENCE AND ENGINEERING", styles["SubBoldCenter"]))
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph("Under the Guidance of", styles["CenterBody"]))
        story.append(Paragraph(f"<b>{GUIDE_NAME}</b>", styles["CenterBody"]))
        story.append(Paragraph(GUIDE_DESIG, styles["CenterBody"]))
        story.append(Spacer(1, 0.7 * cm))
        bmsce_logo = REPORT_DIR / "bmscelogo.jpg"
        if bmsce_logo.exists():
            story.append(Image(str(bmsce_logo), width=2.6 * cm, height=2.6 * cm))
            story.append(Spacer(1, 0.3 * cm))
        story.append(Paragraph("<b>B.M.S. COLLEGE OF ENGINEERING</b>", styles["SubBoldCenter"]))
        story.append(Paragraph("(Autonomous Institution under VTU)", styles["CenterBody"]))
        story.append(Paragraph("BENGALURU - 560019", styles["CenterBody"]))
        story.append(Paragraph("Academic Year - 2026–2027", styles["CenterBody"]))
        story.append(PageBreak())

        # --- PAGE 2: CERTIFICATE ---
        story.append(Spacer(1, 1.0 * cm))
        story.append(Paragraph("Certificate", styles["FrontHeading"]))
        story.append(Spacer(1, 0.6 * cm))
        names_str = ", ".join(f"{name} (USN: {usn})" for _, name, usn in TEAM)
        cert_text = (
            f"This is to certify that the mini project report entitled <b>{PROJECT_TITLE}</b> is a bonafide "
            f"work carried out by <b>{names_str}</b> in partial fulfillment of the requirements for the award "
            f"of the degree of <b>Bachelor of Engineering in Computer Science and Engineering</b>, under my "
            f"supervision during the academic year 2026–2027. The project report has been approved as it satisfies "
            f"the academic requirements in respect of Mini Project (23CS5PWMIP) work prescribed for the said degree."
        )
        story.append(Paragraph(cert_text, styles["BodyJustify"]))
        story.append(Spacer(1, 2.2 * cm))
        sig_tbl = Table(
            [
                [
                    Paragraph(f"Guide Signature<br/>({GUIDE_NAME})", styles["BodyLeft"]),
                    Paragraph(f"HoD Signature<br/>{HOD_NAME}", ParagraphStyle("RightSig", parent=styles["BodyLeft"], alignment=TA_RIGHT)),
                ]
            ],
            colWidths=[8.0 * cm, 8.0 * cm],
        )
        story.append(sig_tbl)
        story.append(Spacer(1, 2.4 * cm))
        story.append(Paragraph("Name and signature of Examiners along with date", styles["BodyLeft"]))
        story.append(Spacer(1, 1.0 * cm))
        story.append(Paragraph("Examiner 1: ___________________________________", styles["BodyLeft"]))
        story.append(Spacer(1, 0.8 * cm))
        story.append(Paragraph("Examiner 2: ___________________________________", styles["BodyLeft"]))
        story.append(PageBreak())

        # --- PAGE 3: ABSTRACT ---
        story.append(Spacer(1, 0.8 * cm))
        story.append(Paragraph("Abstract", styles["FrontHeading"]))
        story.append(Spacer(1, 0.3 * cm))
        abstract_paras = [
            "The rapid global transition toward electric vehicles (EVs) places unprecedented reliability demands on lithium-ion battery packs, where electrical and thermal faults—such as overvoltage, deep undervoltage, excessive discharge current, elevated cell temperature, internal short circuits, and accelerated self-discharge—can degrade capacity or trigger thermal runaway. Conventional single-threshold battery management checks often fail to capture multivariate correlations or subtle temporal drift, while purely cloud-dependent monitoring introduces latency and connectivity fragility.",
            "This project presents an <b>Edge-Based Electric Vehicle Battery Monitoring and Anomaly Detection</b> platform (<i>EV FaultGuard</i>) designed for low-cost embedded edge hardware paired with a full-stack diagnostic cockpit. On the edge node, an ESP32 microcontroller samples pack voltage and load current via an INA219 sensor, battery surface temperature via a DS18B20 1-Wire probe, and ambient temperature and relative humidity via a DHT22 sensor, rendering local status on an ILI9341 TFT display with buzzer and LED warnings.",
            "To combine edge autonomy with rich fault explainability, a dual-paradigm machine learning pipeline is trained on a 240-sample reference dataset spanning six operating scenarios (Normal, High Battery Temperature, Overvoltage, Undervoltage, High Current, and Hot Environment). An unsupervised 5-feature Isolation Forest (<code>iforest_b</code>, 200 trees) trained exclusively on normal baseline readings achieves 85.0% binary accuracy and 0.9011 F1-score, and is serialized into a zero-dependency C++ header (<code>esp32_model_data.h</code>) verified for bit-level decision parity with scikit-learn.",
            "On the host FastAPI server and React 19 telemetry cockpit, supervised multi-class classifiers—Random Forest (100.0% 6-class accuracy) and XGBoost (95.0% 6-class accuracy)—identify specific fault categories alongside calibrated time-series safety indicators including rolling z-scores, thermal rise rate (dT/dt), MAD peer-cell outlier persistence, and resting OLS self-discharge slope estimation. Live ESP32 telemetry captured over Wi-Fi or USB serial—demonstrated using 20 real hardware and log samples in <code>battery_readings.csv</code>—supports guarded unsupervised retraining to adapt edge baselines over time. Automated verification across 16 pytest test cases confirms end-to-end correctness across dataset loading, ML inference, C++ export parity, safety rules, and REST APIs.",
        ]
        for p in abstract_paras:
            story.append(Paragraph(p, styles["BodyJustify"]))
        story.append(PageBreak())

        # --- PAGE 4: DECLARATION ---
        story.append(Spacer(1, 0.6 * cm))
        story.append(Paragraph("DECLARATION", styles["FrontHeading"]))
        story.append(Spacer(1, 0.3 * cm))
        story.append(
            Paragraph(
                f"We, hereby declare that the Mini Project work entitled <b>{PROJECT_TITLE}</b> is a bonafide "
                f"work and has been carried out by us under the guidance of <b>{GUIDE_NAME}</b>, {GUIDE_DESIG}, "
                f"B.M.S. College of Engineering, Bengaluru, in partial fulfillment of the requirements of the degree "
                f"of Bachelor of Engineering in Computer Science and Engineering of Visvesvaraya Technological "
                f"University, Belagavi. We further declare that, to the best of our knowledge and belief, this "
                f"project has not been submitted either in part or in full to any other university for the award of any degree.",
                styles["BodyJustify"],
            )
        )
        story.append(Spacer(1, 0.3 * cm))
        story.append(Paragraph("Candidate details:", styles["BodyLeft"]))
        decl_rows = [
            [
                Paragraph("SL. NO.", styles["CellBold"]),
                Paragraph("Student Name", styles["CellBold"]),
                Paragraph("USN", styles["CellBold"]),
                Paragraph("Student's Signature", styles["CellBold"]),
            ]
        ] + [
            [
                Paragraph(sl, styles["CellText"]),
                Paragraph(name, styles["CellText"]),
                Paragraph(usn, styles["CellText"]),
                Paragraph("", styles["CellText"]),
            ]
            for sl, name, usn in TEAM
        ]
        story.append(make_table(decl_rows, [1.8 * cm, 5.2 * cm, 3.8 * cm, 4.6 * cm], header_bg="#F1F5F9"))
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph("Place: Bengaluru<br/>Date:", styles["BodyLeft"]))
        story.append(Spacer(1, 0.3 * cm))
        story.append(
            Paragraph(
                f"Certified that these candidates are students of Computer Science and Engineering Department of "
                f"B.M.S. College of Engineering. They have carried out the mini project work titled "
                f"“{PROJECT_TITLE}” as Mini Project work. It is in partial fulfillment for completing the "
                f"requirement for the award of B.E. degree by VTU.",
                styles["BodyJustify"],
            )
        )
        story.append(Spacer(1, 0.8 * cm))
        story.append(Paragraph(f"Guide Name: {GUIDE_NAME}<br/>Date:<br/>Signature:", styles["BodyLeft"]))
        story.append(PageBreak())

        # --- PAGE 5: ACKNOWLEDGMENT ---
        story.append(Spacer(1, 0.8 * cm))
        story.append(Paragraph("Acknowledgment", styles["FrontHeading"]))
        story.append(Spacer(1, 0.4 * cm))
        story.append(
            Paragraph(
                f"We would like to extend our heartfelt gratitude to all the people involved in completing the "
                f"Mini Project report successfully. Firstly, we thank our project guide <b>{GUIDE_NAME}</b>, "
                f"Professor of the Department of Computer Science and Engineering, B.M.S. College of Engineering, "
                f"for her constant guidance and motivating suggestions throughout the project.",
                styles["BodyJustify"],
            )
        )
        story.append(
            Paragraph(
                f"We would like to show our respect to <b>{HOD_NAME}</b>, Head of the Department of Computer "
                f"Science and Engineering, B.M.S. College of Engineering, for providing us with necessary "
                f"facilities and support in completing the project.",
                styles["BodyJustify"],
            )
        )
        story.append(
            Paragraph(
                "In addition, we would like to acknowledge the valuable suggestions made by other faculties from "
                "the Department of Computer Science and Engineering along with motivation provided by our friends "
                "and colleagues. Lastly, we would like to extend our thanks to our parents for supporting and "
                "guiding us in this process.",
                styles["BodyJustify"],
            )
        )
        story.append(PageBreak())

        # --- PAGE 6: CONTENTS ---
        story.append(Paragraph("Contents", styles["LeftHeading"]))
        toc = TableOfContents()
        toc.levelStyles = [
            ParagraphStyle("TOCL0", fontName="Times-Bold", fontSize=11, leading=16, leftIndent=0, firstLineIndent=0, spaceBefore=4),
            ParagraphStyle("TOCL1", fontName="Times-Roman", fontSize=10.5, leading=15, leftIndent=18, firstLineIndent=0),
        ]
        story.append(toc)
        story.append(PageBreak())

        # --- PAGE 7: LIST OF FIGURES ---
        story.append(Paragraph("List of Figures", styles["LeftHeading"]))
        if fig_entries:
            lof_rows = [[Paragraph("Figure Title", styles["CellBold"]), Paragraph("Page", styles["CellBold"])]]
            for title, pnum in fig_entries:
                lof_rows.append([Paragraph(title, styles["CellText"]), Paragraph(str(pnum), styles["CellText"])])
            story.append(make_table(lof_rows, [13.5 * cm, 2.2 * cm]))
        story.append(PageBreak())

        # --- PAGE 8: LIST OF TABLES ---
        story.append(Paragraph("List of Tables", styles["LeftHeading"]))
        if tbl_entries:
            lot_rows = [[Paragraph("Table Title", styles["CellBold"]), Paragraph("Page", styles["CellBold"])]]
            for title, pnum in tbl_entries:
                lot_rows.append([Paragraph(title, styles["CellText"]), Paragraph(str(pnum), styles["CellText"])])
            story.append(make_table(lot_rows, [13.5 * cm, 2.2 * cm]))

        # Switch to BodyMatter starting at Chapter 1 (Page 1)
        story.append(NextPageTemplate("BodyMatter"))
        story.append(PageBreak())

        # ================= CHAPTER 1 =================
        story.append(Paragraph("Chapter 1<br/>Introduction", styles["ChapterTitle"]))
        story.append(Paragraph("1.1 Background", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "The rapid transition from internal combustion vehicles to electric vehicles (EVs) relies heavily on "
                "lithium-ion battery packs operating safely across diverse thermal and electrical load profiles. "
                "Abnormal events such as overvoltage during charging, deep undervoltage under load, excessive discharge "
                "current, elevated cell temperature, and ambient heat stress accelerate degradation and can initiate "
                "hazardous thermal runaway [1], [8]. While laboratory Battery Management Systems (BMS) monitor basic "
                "limits, low-cost on-vehicle edge systems that combine sensor fusion, machine learning anomaly detection, "
                "and real-time visualization remain limited.",
                styles["BodyJustify"],
            )
        )
        story.append(
            Paragraph(
                "To address this gap, this project implements an edge-to-cloud battery monitoring and fault diagnosis "
                "platform centered on an ESP32 microcontroller and a FastAPI + React web cockpit. An unsupervised "
                "Isolation Forest trained on normal operating baselines executes directly on the ESP32 in C++ without "
                "cloud dependency, while supervised Random Forest and XGBoost classifiers on the host workstation "
                "provide multi-class fault attribution alongside time-series safety heuristics.",
                styles["BodyJustify"],
            )
        )

        story.append(Paragraph("1.2 Motivation", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "Early detection of battery faults protects passengers, prevents irreversible pack damage, and reduces "
                "maintenance costs for EV owners and fleet operators. Furthermore, incorporating both battery-internal "
                "measurements (voltage, current, cell surface temperature) and external environmental context (ambient "
                "temperature and relative humidity) enables models to distinguish true internal faults from harsh "
                "operating environments.",
                styles["BodyJustify"],
            )
        )

        story.append(Paragraph("1.3 Scope of the Project", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "The scope covers end-to-end telemetry acquisition, dual-paradigm machine learning, embedded C++ export, "
                "and interactive fault visualization: (1) ESP32 hardware firmware interfacing INA219, DS18B20, DHT22, "
                "ILI9341 TFT, buzzer, and status LED, plus a Wokwi virtual simulation; (2) offline training and "
                "comparison of Isolation Forest (3-feature and 5-feature), Random Forest, and XGBoost models on 240 "
                "labeled reference samples; (3) bit-verified C++ header serialization for standalone ESP32 inference; "
                "and (4) Wi-Fi/USB serial telemetry ingestion with guarded unsupervised retraining.",
                styles["BodyJustify"],
            )
        )

        story.append(Paragraph("1.4 Problem Statement", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "Conventional low-cost battery monitors rely on static single-variable thresholds that cannot capture "
                "multivariate fault patterns or temporal drift, whereas cloud-only deep learning pipelines require "
                "high bandwidth and fail during connectivity outages. There is a clear need for an interpretable, "
                "edge-capable EV battery monitoring prototype that runs lightweight anomaly detection locally on an "
                "ESP32 while providing multi-class fault diagnosis, time-series safety indicators, and live baseline "
                "retraining on a companion diagnostic dashboard.",
                styles["BodyJustify"],
            )
        )

        story.append(Paragraph("1.5 SDG Justification", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "This project aligns directly with <b>United Nations Sustainable Development Goal 7 (SDG 7): Affordable "
                "and Clean Energy — Target 7.3 (Improve energy efficiency)</b>. By continuously monitoring lithium-ion "
                "battery health, detecting early electrical/thermal anomalies, and enabling timely intervention before "
                "catastrophic cell failure, the system extends battery pack lifespan, reduces premature lithium-ion "
                "waste, and promotes safer, more reliable adoption of clean electric mobility.",
                styles["BodyJustify"],
            )
        )
        story.append(PageBreak())

        # ================= CHAPTER 2 =================
        story.append(Paragraph("Chapter 2<br/>Literature Survey", styles["ChapterTitle"]))
        story.append(Paragraph("2.1 Summarize Literature Review", styles["SectionHeading"]))

        lit_reviews = [
            "<b>[1] Li et al. (2024)</b> proposed an efficient EV battery fault monitoring framework advancing from detection to quantitative severity estimation. Combining correlation-based feature selection, RNN-LSTM-BNN probabilistic thresholds, and DBSCAN unsupervised clustering, they achieved a 42.69% reduction in voltage RMSE and F1-scores exceeding 0.96 across self-discharge and internal short-circuit events.",
            "<b>[2] Li et al. (2025)</b> introduced a feature-engineering-driven multi-scale voltage anomaly detection approach for real-world EV lithium-ion packs. Using dimensionless indicators, Laplacian score selection, and adaptive DBSCAN, the framework reached 96.95% fault detection accuracy with a 3.2% false-positive rate and 97.18% AUC.",
            "<b>[3] Yu et al. (2025)</b> addressed scarce labeled fault data by applying unsupervised learning over time-domain, frequency-domain, and internal-resistance features extracted from real-world EV streams, demonstrating early thermal runaway warning more than seven days ahead of failure.",
            "<b>[4] Sepasiahooyi and Abdollahi (2024)</b> studied battery aging effects on fault diagnosis across cells aged up to seven years, deploying adaptive observers to isolate 0.05 V and 0.1 V voltage-sensor bias faults despite changing capacity and internal resistance.",
            "<b>[5] Sujit et al. (2025)</b> designed an IoT and blockchain-enabled BMS using LightGBM for demand prediction and optimization algorithms for charging control, reporting 96.52% accuracy, 97.93% precision, and 96.11% recall while noting edge compute migration as future work.",
            "<b>[6] Sun et al. (2023)</b> developed a Gated Recurrent Unit Variational Autoencoder (GRU-VAE) over sliding multivariate time-series windows for power battery anomaly detection, achieving 11/11 recall and 11/13 precision on real pack telemetry.",
            "<b>[7] Jia et al. (2025)</b> presented a multidimensional capacity degradation anomaly detection framework using stacking models and mileage-time degradation rates (RoCD) on real-world EV data, achieving a 2.34% capacity prediction error.",
            "<b>[8] Li et al. (2025)</b> published a comprehensive survey of lithium-ion anomaly detection methods across knowledge-based, model-based, statistical, and machine learning paradigms, highlighting cloud-edge collaboration and limited-label learning as key open challenges.",
            "<b>[9] Tang et al. (2025)</b> developed a cloud-based anomaly localization and classification architecture over discharge voltage features validated across 25 real electric vehicles, achieving over 98% detection accuracy across high-, medium-, and low-risk fault tiers.",
            "<b>[10] Zhao et al. (2024)</b> combined CNN-GRU hybrid neural networks with multi-threshold residuals for electric scooter batteries, issuing overvoltage warnings 630 seconds and undervoltage warnings 860 seconds earlier than conventional BMS alarms.",
            "<b>[11] Nisha et al. (2025)</b> demonstrated a TinyML neural health monitor exported as a C header to an ESP32 coupled with INA219 and DS18B20 sensors, achieving 0.0854 MAE within a compact 17.7 KB footprint (31% flash, 10% SRAM).",
            "<b>[12] Crocioni et al. (2020)</b> benchmarked quantized CNN, LSTM, and GRU architectures on STM32 microcontrollers for State-of-Health estimation, showing that 8-bit quantization halves memory and weight footprints with minimal RMSE degradation.",
            "<b>[13] Weng et al. (2024)</b> applied temporal convolutional networks (TCN) with 8-bit quantization on Arduino Nano 33 BLE Sense devices, compressing model memory by 21x to 39x and achieving approximately 5 ms on-device inference latency.",
            "<b>[14] Gozuoglu and Elhattab (2026)</b> introduced a multi-tier edge computing pipeline where an ESP32 senses voltage, current, and temperature using lightweight TinyML trees alongside rule-based causal reasoning, cutting inference latency to 0.2 s versus 0.8–1.2 s for cloud round-trips while achieving 94.8% accuracy.",
            "<b>[15] Avinash and Rammohan (2024)</b> proposed Level-Shift Anomaly Detection validated against MATLAB/Simulink and live temperature sensors, demonstrating superior internal short-circuit threshold sensitivity compared to Elliptical Envelope and baseline Isolation Forest.",
            "<b>[16] Liao et al. (2025)</b> introduced SL-DSVDD, a scale-learning deep support vector data description network for EV anomaly detection, achieving 0.997–1.000 AUC and outperforming DevNet by 0.0863 AUC.",
        ]
        for item in lit_reviews:
            story.append(Paragraph(item, styles["BodyJustify"]))
        story.append(PageBreak())

        # ================= CHAPTER 3 =================
        story.append(Paragraph("Chapter 3<br/>Software and Hardware Requirement Specification", styles["ChapterTitle"]))
        story.append(Paragraph("3.1 Software Requirements", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "The software stack is designed for reproducible offline model training, embedded C++ code generation, "
                "real-time REST inference, and responsive browser visualization without mandatory external cloud dependencies.",
                styles["BodyJustify"],
            )
        )
        story.append(Paragraph("Table 3.1: Software Requirements Specification", styles["TableCaption"]))
        sw_rows = [
            [Paragraph("Layer", styles["CellBold"]), Paragraph("Technology / Package", styles["CellBold"]), Paragraph("Purpose", styles["CellBold"])],
            [Paragraph("Runtime & Language", styles["CellText"]), Paragraph("Python 3.14, Node.js v22", styles["CellText"]), Paragraph("Backend ML/API execution and frontend build tooling", styles["CellText"])],
            [Paragraph("Backend Framework", styles["CellText"]), Paragraph("FastAPI, Uvicorn, Pydantic", styles["CellText"]), Paragraph("REST inference API, Wi-Fi CSV ingestion, SPA serving", styles["CellText"])],
            [Paragraph("ML & Data Processing", styles["CellText"]), Paragraph("scikit-learn 1.9, XGBoost 3.3, Pandas, NumPy, Joblib", styles["CellText"]), Paragraph("Isolation Forest, Random Forest, XGBoost, stdlib XLSX fallback", styles["CellText"])],
            [Paragraph("Frontend Cockpit", styles["CellText"]), Paragraph("React 19, Vite 6, Tailwind CSS 4, Lucide Icons", styles["CellText"]), Paragraph("OLED-dark dashboard, Virtual TFT, SVG trend charts, Model Arena", styles["CellText"])],
            [Paragraph("Embedded & Sim", styles["CellText"]), Paragraph("Arduino IDE / ESP32 Core, Wokwi Simulator", styles["CellText"]), Paragraph("On-device C++ inference and virtual potentiometer demo", styles["CellText"])],
            [Paragraph("Verification", styles["CellText"]), Paragraph("Pytest 9.1, FastAPI TestClient", styles["CellText"]), Paragraph("Automated unit, parity, safety, and integration tests", styles["CellText"])],
        ]
        story.append(make_table(sw_rows, [3.5 * cm, 5.5 * cm, 6.7 * cm]))

        story.append(Paragraph("3.2 Hardware Requirements", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "The physical edge prototype uses a 2S lithium-ion cell pack monitored through isolated current/voltage, "
                "surface thermal, and ambient environmental sensors connected to an ESP32 DevKit v1.",
                styles["BodyJustify"],
            )
        )
        story.append(Paragraph("Table 3.2: Hardware Requirements and Pin Mapping", styles["TableCaption"]))
        hw_rows = [
            [Paragraph("Component", styles["CellBold"]), Paragraph("Interface / GPIO Pins", styles["CellBold"]), Paragraph("Functional Role", styles["CellBold"])],
            [Paragraph("ESP32 DevKit v1", styles["CellText"]), Paragraph("Wi-Fi STA, USB UART (115200 baud)", styles["CellText"]), Paragraph("200-tree Isolation Forest edge inference & HTTP/Serial telemetry", styles["CellText"])],
            [Paragraph("INA219 Sensor", styles["CellText"]), Paragraph("I2C (SDA: GPIO 21, SCL: GPIO 22)", styles["CellText"]), Paragraph("Measures 2S pack bus voltage (divided by 2) and load current", styles["CellText"])],
            [Paragraph("DS18B20 Probe", styles["CellText"]), Paragraph("1-Wire (GPIO 4, 4.7 kΩ pull-up)", styles["CellText"]), Paragraph("Battery cell surface temperature monitoring (°C)", styles["CellText"])],
            [Paragraph("DHT22 Sensor", styles["CellText"]), Paragraph("Digital (GPIO 13, 10 kΩ pull-up)", styles["CellText"]), Paragraph("Ambient temperature (°C) and relative humidity (%)", styles["CellText"])],
            [Paragraph("ILI9341 TFT Display", styles["CellText"]), Paragraph("SPI (SCK 18, MISO 19, MOSI 23, CS 5, DC 15, RST 2)", styles["CellText"]), Paragraph("Local dashboard displaying pack/cell voltage, current, temps, status", styles["CellText"])],
            [Paragraph("Buzzer & Status LED", styles["CellText"]), Paragraph("GPIO 27 (PWM tone), GPIO 32 (LED)", styles["CellText"]), Paragraph("1 Hz (700 Hz) slow alert & 4 Hz (2400 Hz) fast emergency alert", styles["CellText"])],
        ]
        story.append(make_table(hw_rows, [3.6 * cm, 5.2 * cm, 6.9 * cm]))
        story.append(PageBreak())

        # ================= CHAPTER 4 =================
        story.append(Paragraph("Chapter 4<br/>Design", styles["ChapterTitle"]))
        story.append(Paragraph("4.1 High Level Design", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "The architecture follows a decoupled edge-to-cloud design (Figure 4.1). Sensor acquisition and "
                "first-line anomaly screening occur directly on the ESP32 every 2 seconds, ensuring local alerts "
                "remain active even without Wi-Fi or PC connectivity. Simultaneously, telemetry packets flow via "
                "HTTP JSON POST (<code>/api/telemetry/ingest</code>) or USB serial to the FastAPI backend, where "
                "supervised 6-class diagnosis, time-series safety rules, and web visualization execute.",
                styles["BodyJustify"],
            )
        )
        story.append(Image(str(FIG_DIR / "fig1_architecture.png"), width=15.4 * cm, height=7.1 * cm))
        story.append(Paragraph("Figure 4.1: High-Level Edge-to-Cloud Architecture of EV FaultGuard", styles["FigureCaption"]))

        story.append(Paragraph("4.2 Detailed Design", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "<b>1) Calibrated Thresholds and Safety Engine (<code>backend/safety_engine.py</code>):</b> "
                "Analysis of the 240-sample reference dataset revealed that dataset <code>Undervoltage</code> rows "
                "span 2.716–2.934 V and <code>Overvoltage</code> rows span 4.228–4.344 V. Accordingly, single-cell "
                "cutoffs are calibrated to <code>UNDERVOLTAGE_THRESHOLD_V = 2.95 V</code> and "
                "<code>OVERVOLTAGE_THRESHOLD_V = 4.15 V</code>, alongside <code>HIGH_BATTERY_TEMP_C = 45.0 °C</code>, "
                "<code>THERMAL_RUNAWAY_TEMP_C = 55.0 °C</code>, <code>HIGH_CURRENT_A = 3.0 A</code>, and "
                "<code>HOT_AMBIENT_TEMP_C = 35.0 °C</code>.",
                styles["BodyJustify"],
            )
        )
        story.append(
            Paragraph(
                "<b>2) Dynamic Time-Series Indicators:</b> Beyond single-sample thresholds, the safety engine computes: "
                "(a) 5-minute rolling voltage and current z-scores against the last 5 readings (flagging |z| > 3.0); "
                "(b) thermal rise rate dT/dt >= 1.0 °C/min over a 30–60 s span; (c) MAD-based peer-cell z-scores across "
                "multi-cell arrays (flagging |z| > 3.5 for 3 consecutive samples as <code>Possible_Internal_Short_Circuit</code>); "
                "and (d) ordinary least squares resting voltage slope over 1 hour of near-zero current (|I| <= 0.1 A, "
                "temperature spread <= 2.0 °C), flagging decay steeper than -0.05 V/hr as <code>Possible_Self_Discharge</code>.",
                styles["BodyJustify"],
            )
        )
        story.append(
            Paragraph(
                "<b>3) Credential Isolation & Embedded C++ Parity:</b> Hardcoded Wi-Fi credentials were eliminated from "
                "firmware using gitignored <code>config.h</code> (via <code>config.example.h</code>). Model B is "
                "serialized into flat C++ <code>Node</code> structs and verified via <code>verify_exported_predictor()</code> "
                "prior to writing <code>esp32_model_data.h</code>.",
                styles["BodyJustify"],
            )
        )
        story.append(PageBreak())

        # ================= CHAPTER 5 =================
        story.append(Paragraph("Chapter 5<br/>Implementation", styles["ChapterTitle"]))
        story.append(Paragraph("5.1 Proposed Methodology", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "The pipeline partitions the 240-row dataset (<code>data/ev_battery_dataset.csv</code> and "
                "<code>ev_battery_test_data.xlsx</code>) via a stratified 75/25 split (180 training rows, 60 test rows). "
                "To support environments without optional Excel engines, <code>backend/dataset.py</code> implements a "
                "standard-library XML/ZIP XLSX reader fallback. Unsupervised Isolation Forests (<code>iforest_a</code> "
                "and <code>iforest_b</code>) fit exclusively on the 30 normal rows of the training partition, whereas "
                "supervised Random Forest and XGBoost classifiers fit on all 180 training samples across all six classes.",
                styles["BodyJustify"],
            )
        )

        story.append(Paragraph("5.2 Algorithm used for Implementation", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "<b>Isolation Forest (Edge Anomaly Detection):</b> Constructs an ensemble of 200 random isolation trees "
                "(<code>contamination = 0.05</code>, <code>random_state = 42</code>) preceded by a median imputer. "
                "Anomalies require shorter average path lengths h(x) to isolate, yielding anomaly score "
                "s(x, n) = 2^(-E[h(x)] / c(n)) compared against the exported threshold.",
                styles["BodyJustify"],
            )
        )
        story.append(
            Paragraph(
                "<b>Random Forest & XGBoost (Multi-Class Fault Attribution):</b> A 200-tree Random Forest classifier and "
                "a 150-estimator gradient-boosted XGBoost classifier (<code>max_depth = 4</code>, "
                "<code>learning_rate = 0.1</code>) map 4 core sensor readings to the 6 fault classes and produce "
                "calibrated class probabilities displayed in the Live Cockpit.",
                styles["BodyJustify"],
            )
        )

        story.append(Paragraph("5.3 Tools and Technologies Used", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "Backend services are implemented in Python 3.14 with FastAPI, Uvicorn, Pydantic, scikit-learn, "
                "XGBoost, Pandas, and Joblib. The interactive UI is built with React 19, Vite 6, Tailwind CSS 4, "
                "and Lucide SVG icons, compiled into <code>frontend/dist</code> and served directly by FastAPI on "
                "<code>http://127.0.0.1:8000</code> via <code>python run.py</code>. Hardware code targets ESP32 "
                "Arduino C++ and Wokwi virtual simulation.",
                styles["BodyJustify"],
            )
        )

        story.append(Paragraph("5.4 Testing", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "Automated verification is implemented using <code>pytest</code> across 16 test cases covering: "
                "(1) CSV/XLSX dataset parity and loading of the 20-row hardware capture <code>data/battery_readings.csv</code> "
                "(<code>tests/test_dataset_and_ml.py</code>); (2) calibrated thresholds, rapid thermal rise, MAD cell "
                "short-circuit, and OLS self-discharge rules (<code>tests/test_safety_engine.py</code>); (3) bit-level "
                "C++ traversal parity against scikit-learn across 44 vectors including NaN imputation "
                "(<code>tests/test_esp32_export.py</code>); (4) 3–5 column CSV and JSON serial protocol parsing "
                "(<code>tests/test_serial_protocol.py</code>); and (5) FastAPI REST integration and CSV export "
                "(<code>tests/test_api.py</code>). All 16 tests pass without errors.",
                styles["BodyJustify"],
            )
        )
        story.append(PageBreak())

        # ================= CHAPTER 6 =================
        story.append(Paragraph("Chapter 6<br/>Result and Discussion", styles["ChapterTitle"]))
        story.append(
            Paragraph(
                "The reference dataset comprises 240 observations equally distributed across six scenarios (40 samples "
                "each). Figure 6.1 illustrates the clear physical separation across voltage, current, battery temperature, "
                "and ambient temperature, while highlighting why multivariate context matters—for instance, "
                "<code>Hot_Environment</code> elevates battery temperature (32.89–43.04 °C) alongside high ambient "
                "air (39.35–43.91 °C), whereas <code>High_Battery_Temperature</code> reaches 46.62–51.39 °C under "
                "moderate ambient conditions.",
                styles["BodyJustify"],
            )
        )
        story.append(Image(str(FIG_DIR / "fig2_dataset_distributions.png"), width=15.4 * cm, height=9.5 * cm))
        story.append(Paragraph("Figure 6.1: Sensor Distributions Across All 6 Dataset Scenarios (n = 240)", styles["FigureCaption"]))

        story.append(Paragraph("Table 6.1: Evaluated Model Performance on Held-Out Test Split (n = 60)", styles["TableCaption"]))
        res_rows = [
            [
                Paragraph("Model", styles["CellBold"]),
                Paragraph("Paradigm", styles["CellBold"]),
                Paragraph("Features", styles["CellBold"]),
                Paragraph("Binary Acc", styles["CellBold"]),
                Paragraph("Binary F1", styles["CellBold"]),
                Paragraph("6-Class Acc", styles["CellBold"]),
            ],
            [Paragraph("iforest_a", styles["CellText"]), Paragraph("Unsupervised", styles["CellText"]), Paragraph("V, I, T_bat", styles["CellText"]), Paragraph("80.0%", styles["CellText"]), Paragraph("0.8636", styles["CellText"]), Paragraph("—", styles["CellText"])],
            [Paragraph("iforest_b (ESP32)", styles["CellText"]), Paragraph("Unsupervised", styles["CellText"]), Paragraph("V, I, T_bat, T_amb, RH", styles["CellText"]), Paragraph("85.0%", styles["CellText"]), Paragraph("0.9011", styles["CellText"]), Paragraph("—", styles["CellText"])],
            [Paragraph("rf_classifier", styles["CellText"]), Paragraph("Supervised", styles["CellText"]), Paragraph("V, I, T_bat, T_amb", styles["CellText"]), Paragraph("100.0%", styles["CellText"]), Paragraph("1.0000", styles["CellText"]), Paragraph("100.0%", styles["CellText"])],
            [Paragraph("xgb_classifier", styles["CellText"]), Paragraph("Supervised", styles["CellText"]), Paragraph("V, I, T_bat, T_amb", styles["CellText"]), Paragraph("100.0%", styles["CellText"]), Paragraph("1.0000", styles["CellText"]), Paragraph("95.0%", styles["CellText"])],
        ]
        story.append(make_table(res_rows, [2.9 * cm, 2.5 * cm, 4.1 * cm, 2.0 * cm, 2.0 * cm, 2.2 * cm]))
        story.append(Spacer(1, 0.3 * cm))

        story.append(Image(str(FIG_DIR / "fig3_model_comparison.png"), width=15.4 * cm, height=6.2 * cm))
        story.append(Paragraph("Figure 6.2: Model Benchmark Comparison and Random Forest Feature Importances", styles["FigureCaption"]))

        story.append(
            Paragraph(
                "As shown in Table 6.1 and Figure 6.2, adding ambient temperature to the unsupervised Isolation Forest "
                "(<code>iforest_b</code>) raises held-out accuracy from 80.0% to 85.0% and F1-score from 0.8636 to "
                "0.9011. On the supervised side, <code>rf_classifier</code> attains 100.0% 6-class accuracy and "
                "<code>xgb_classifier</code> attains 95.0% 6-class accuracy (100.0% binary fault detection). "
                "Figure 6.3 compares the confusion matrices of the edge-exported <code>iforest_b</code> and host "
                "<code>rf_classifier</code>.",
                styles["BodyJustify"],
            )
        )
        story.append(Image(str(FIG_DIR / "fig4_confusion_matrices.png"), width=15.4 * cm, height=6.4 * cm))
        story.append(Paragraph("Figure 6.3: Confusion Matrices for ESP32 Edge Model (iforest_b) and Random Forest", styles["FigureCaption"]))

        story.append(
            Paragraph(
                "To validate live ingestion, 20 captured readings in <code>data/battery_readings.csv</code> (15 historical "
                "dataset rows and 5 live ESP32 serial readings recorded on 30 Nov 2026) were analyzed (Figure 6.4). All "
                "five live serial packets (0.39 V, 0.0 A, 29.50–29.75 °C, 45.7–47.0% RH) were accurately flagged as "
                "Undervoltage anomalies.",
                styles["BodyJustify"],
            )
        )
        story.append(Image(str(FIG_DIR / "fig5_hardware_capture.png"), width=15.0 * cm, height=7.4 * cm))
        story.append(Paragraph("Figure 6.4: Captured Telemetry Stream (data/battery_readings.csv)", styles["FigureCaption"]))
        story.append(PageBreak())

        # ================= CHAPTER 7 =================
        story.append(Paragraph("Chapter 7<br/>Conclusion and Future Work", styles["ChapterTitle"]))
        story.append(
            Paragraph(
                "This project successfully delivered an end-to-end <b>Edge-Based Electric Vehicle Battery Monitoring "
                "And Anomaly Detection</b> prototype combining embedded ESP32 inference, dual-paradigm machine learning, "
                "calibrated BMS time-series safety indicators, and a modern React/FastAPI telemetry cockpit. By "
                "exporting the 200-tree <code>iforest_b</code> pipeline into verified C++ structures, the microcontroller "
                "operates autonomously while host-side Random Forest (100.0% 6-class accuracy) and XGBoost (95.0% 6-class "
                "accuracy) models provide granular fault classification.",
                styles["BodyJustify"],
            )
        )
        story.append(
            Paragraph(
                "<b>Identified Shortcomings and Future Enhancements:</b> First, the current reference dataset is synthetic "
                "illustrative data (240 rows); validating thresholds against real multi-cycle lithium-ion aging benchmarks "
                "(e.g., NASA or CALCE datasets) will improve real-world generalization. Second, the INA219 hardware "
                "prototype measures 2S pack average voltage rather than per-cell taps; integrating an analog multiplexer "
                "or dedicated BMS AFE (e.g., BQ76920) will enable live on-vehicle MAD peer-cell short-circuit detection. "
                "Third, incorporating State-of-Charge (SoC) and State-of-Health (SoH) Coulomb-counting estimators and "
                "MQTT/OTA firmware updates will support multi-vehicle fleet telemetry.",
                styles["BodyJustify"],
            )
        )
        story.append(PageBreak())

        # ================= BIBLIOGRAPHY =================
        story.append(Paragraph("Bibliography", styles["ChapterTitle"]))
        bib_items = [
            "[1] J. Li, Y. Che, K. Zhang, H. Liu, Y. Zhuang, C. Liu, and X. Hu, \"Efficient battery fault monitoring in electric vehicles: Advancing from detection to quantification,\" <i>Energy</i>, vol. 313, p. 134150, 2024.",
            "[2] S. Li, C. Zhang, J. Du, L. Zhang, and Y. Jiang, \"Feature engineering-driven multi-scale voltage anomaly detection for Lithium-ion batteries in real-world electric vehicles,\" <i>Applied Energy</i>, vol. 377, Part C, p. 124634, 2025.",
            "[3] Q. Yu, Y. Yang, A. Tang, Z. Wu, Y. Xu, W. Shen, and F. Zhou, \"Unsupervised learning for lithium-ion batteries fault diagnosis and thermal runaway early warning in real-world electric vehicles,\" <i>Journal of Energy Storage</i>, vol. 109, p. 115194, 2025.",
            "[4] S. Sepasiahooyi and F. Abdollahi, \"Fault detection of new and aged lithium-ion battery cells in electric vehicles,\" <i>Green Energy and Intelligent Transportation</i>, vol. 3, no. 3, p. 100165, 2024.",
            "[5] K. Sujit, K. C. Ramaswamy, S. R. Mathiyalagan, J. Giri, and M. Kanan, \"An efficient battery management system for electric vehicles using IoT & Blockchain,\" <i>Results in Engineering</i>, vol. 27, p. 106284, 2025.",
            "[6] C. Sun, Z. He, H. Lin, L. Cai, H. Cai, and M. Gao, \"Anomaly detection of power battery pack using gated recurrent units based variational autoencoder,\" <i>Applied Soft Computing</i>, vol. 132, p. 109903, 2023.",
            "[7] Z. Jia, Z. Wang, Z. Sun, X. Chen, P. Liu, F. Sun, C. Zhong, and F. Ruzzenenti, \"A multidimensional anomaly detection framework for battery capacity degradation in electric vehicles using real-world data,\" <i>Energy</i>, vol. 335, p. 138240, 2025.",
            "[8] X. Li, Q. Wang, C. Xu, Y. Wu, and L. Li, \"Survey of Lithium-Ion Battery Anomaly Detection Methods in Electric Vehicles,\" <i>IEEE Transactions on Transportation Electrification</i>, vol. 11, no. 1, pp. 4189–4201, Feb. 2025.",
            "[9] A. Tang, Z. Wu, Y. Xu, K. Liu, and Q. Yu, \"Cloud-Based Li-ion Battery Anomaly Detection, Localization and Classification,\" <i>IEEE Transactions on Industrial Informatics</i>, vol. 21, no. 3, pp. 2650–2658, 2025.",
            "[10] H. Zhao, Z. Zhao, X. Shu, J. Shen, Y. Liu, Y. Zhang, Z. Chen, and Y. Liu, \"Voltage Fault Diagnosis and Prognostic of Lithium-Ion Batteries in Electric Scooters Based on Hybrid Neural Network and Multiple Thresholds,\" <i>Journal of Power Sources</i>, vol. 618, p. 235197, 2024.",
            "[11] K. L. Nisha et al., \"Optimizing battery life: a TinyML approach to lithium-ion battery health monitoring,\" <i>IAES Int. J. Artif. Intell.</i>, vol. 14, no. 5, pp. 3858–3868, 2025.",
            "[12] G. Crocioni, D. Pau, J.-M. Delorme, and G. Gruosso, \"Li-Ion Batteries Parameter Estimation With Tiny Neural Networks Embedded on Intelligent IoT Microcontrollers,\" <i>IEEE Access</i>, vol. 8, pp. 122135–122146, 2020.",
            "[13] Y. Weng, W. Guan, and C. Ababei, \"Prediction of Remaining Useful Life and Cell Temperature for Li-ion Batteries using TinyML,\" in <i>Proc. IEEE Int. Midwest Symp. Circuits and Systems (MWSCAS)</i>, 2024.",
            "[14] A. Gozuoglu and M. Elhattab, \"Lightweight Real-Time Energy Anomaly Detection And Rule-Based Causal Reasoning Using Multi-Tier Edge Computing,\" <i>Bitlis Eren Univ. J. Sci.</i>, vol. 15, no. 2, pp. 515–529, 2026.",
            "[15] D. H. Avinash and A. Rammohan, \"Integrating Level Shift Anomaly Detection for Fault Diagnosis of Battery Management System for Lithium-Ion Batteries,\" <i>IEEE Access</i>, vol. 12, pp. 116071–116084, 2024.",
            "[16] C. Liao, D. Peng, J. Tian, Z. Wang, and C. Liu, \"SL-DSVDD: Scale learning based deep support vector data description network for EV battery anomaly detection,\" <i>Journal of Energy Storage</i>, vol. 134, Part A, p. 118076, 2025.",
        ]
        for b in bib_items:
            story.append(Paragraph(b, styles["BibItem"]))
        story.append(PageBreak())

        # ================= APPENDIX A =================
        story.append(Paragraph("I &nbsp;&nbsp; Appendix A: Similarity report, AI Generated report", styles["LeftHeading"]))
        story.append(
            Paragraph(
                "Attach the institutional plagiarism/similarity report and AI-generated content verification report here "
                "prior to final departmental submission for Mini Project (23CS5PWMIP).",
                styles["BodyJustify"],
            )
        )
        return story

    # First pass to populate figure & table page numbers
    doc.multiBuild(build_story())
    figs = list(doc.figure_entries)
    tbls = list(doc.table_entries)

    # Rebuild cleanly with populated List of Figures and List of Tables
    doc2 = BMSCEReportDoc(str(OUT_PDF), pagesize=A4)
    doc2.addPageTemplates(
        [
            PageTemplate(id="FrontMatter", frames=[frame], onPage=draw_front_page),
            PageTemplate(id="BodyMatter", frames=[frame], onPage=draw_body_page),
        ]
    )
    doc2.multiBuild(build_story(fig_entries=figs, tbl_entries=tbls))
    print(f"Built PDF: {OUT_PDF} ({doc2.page} pages)")


if __name__ == "__main__":
    build_pdf()
