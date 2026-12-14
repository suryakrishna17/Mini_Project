"""Build the BMSCE Mini Project Report PDF matching the official 23CS5PWMIP template."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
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

REPORT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(REPORT_DIR))

from report_content import (  # noqa: E402
    ABSTRACT_PARAS,
    BIBLIOGRAPHY,
    CH1_SECTIONS,
    CONCLUSION_PARAS,
    DESIGN_PARAS,
    GUIDE_DESIG,
    GUIDE_NAME,
    HOD_NAME,
    HW_TABLE,
    IMPL_ALGORITHMS,
    IMPL_METHODOLOGY,
    IMPL_TESTING,
    IMPL_TOOLS,
    LIT_REVIEWS,
    PROJECT_TITLE,
    RESULTS_PARAS,
    RESULTS_TABLE,
    SW_TABLE,
    TEAM,
)

FIG_DIR = REPORT_DIR / "figures"
OUT_PDF = REPORT_DIR / "Edge_Based_EV_Battery_Monitoring_Report.pdf"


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
                self.notify("TOCEntry", (0, clean, self.body_page_number()))
            elif style_name == "LeftHeading" and "Appendix A" in text:
                self.notify(
                    "TOCEntry",
                    (0, "I   Appendix A: Similarity report, AI Generated report", self.body_page_number()),
                )
            elif style_name == "SectionHeading":
                self.notify("TOCEntry", (1, text, self.body_page_number()))
            elif style_name == "FigureCaption" and text not in self._seen_figures:
                self._seen_figures.add(text)
                self.figure_entries.append((text, self.body_page_number()))
            elif style_name == "TableCaption" and text not in self._seen_tables:
                self._seen_tables.add(text)
                self.table_entries.append((text, self.body_page_number()))


def draw_front_page(canvas, doc):
    return


def draw_body_page(canvas, doc: BMSCEReportDoc):
    canvas.saveState()
    w, h = A4
    margin_x = 2.4 * cm
    canvas.setFont("Times-Italic", 10)
    canvas.setFillColor(colors.black)
    canvas.drawString(margin_x, h - 1.6 * cm, PROJECT_TITLE)
    canvas.setLineWidth(0.6)
    canvas.line(margin_x, h - 1.75 * cm, w - margin_x, h - 1.75 * cm)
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
    styles.add(ParagraphStyle("ChapterTitle", fontName="Times-Bold", fontSize=18, leading=24, alignment=TA_CENTER, spaceBefore=6, spaceAfter=14, keepWithNext=True))
    styles.add(ParagraphStyle("SectionHeading", fontName="Times-Bold", fontSize=13.5, leading=18, alignment=TA_LEFT, spaceBefore=12, spaceAfter=6, keepWithNext=True))
    styles.add(ParagraphStyle("FigureCaption", fontName="Times-Italic", fontSize=10, leading=13, alignment=TA_CENTER, spaceBefore=4, spaceAfter=12))
    styles.add(ParagraphStyle("TableCaption", fontName="Times-Bold", fontSize=10, leading=13, alignment=TA_LEFT, spaceBefore=8, spaceAfter=4, keepWithNext=True))
    styles.add(ParagraphStyle("CellText", fontName="Times-Roman", fontSize=9.5, leading=12.5, alignment=TA_LEFT))
    styles.add(ParagraphStyle("CellBold", fontName="Times-Bold", fontSize=9.5, leading=12.5, alignment=TA_LEFT))
    styles.add(ParagraphStyle("BibItem", fontName="Times-Roman", fontSize=10.5, leading=15, alignment=TA_JUSTIFY, leftIndent=22, firstLineIndent=-22, spaceAfter=6))
    return styles


def make_table(rows: list[list[str]], col_widths, styles, header_bg="#E2E8F0"):
    pdata = [
        [Paragraph(val, styles["CellBold"] if r_idx == 0 else styles["CellText"]) for val in row]
        for r_idx, row in enumerate(rows)
    ]
    tbl = Table(pdata, colWidths=col_widths, repeatRows=1)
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

    def make_doc():
        d = BMSCEReportDoc(str(OUT_PDF), pagesize=A4)
        d.addPageTemplates(
            [
                PageTemplate(id="FrontMatter", frames=[frame], onPage=draw_front_page),
                PageTemplate(id="BodyMatter", frames=[frame], onPage=draw_body_page),
            ]
        )
        return d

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
        story.append(
            Paragraph(
                f"This is to certify that the mini project report entitled <b>{PROJECT_TITLE}</b> is a bonafide "
                f"work carried out by <b>{names_str}</b> in partial fulfillment of the requirements for the award "
                f"of the degree of <b>Bachelor of Engineering in Computer Science and Engineering</b>, under my "
                f"supervision during the academic year 2026–2027. The project report has been approved as it satisfies "
                f"the academic requirements in respect of Mini Project (23CS5PWMIP) work prescribed for the said degree.",
                styles["BodyJustify"],
            )
        )
        story.append(Spacer(1, 2.2 * cm))
        story.append(
            Table(
                [[
                    Paragraph(f"Guide Signature<br/>({GUIDE_NAME})", styles["BodyLeft"]),
                    Paragraph(f"HoD Signature<br/>{HOD_NAME}", ParagraphStyle("RightSig", parent=styles["BodyLeft"], alignment=TA_RIGHT)),
                ]],
                colWidths=[8.0 * cm, 8.0 * cm],
            )
        )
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
        for p in ABSTRACT_PARAS:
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
        decl_rows = [["SL. NO.", "Student Name", "USN", "Student's Signature"]] + [
            [sl, name, usn, ""] for sl, name, usn in TEAM
        ]
        story.append(make_table(decl_rows, [1.8 * cm, 5.2 * cm, 3.8 * cm, 4.6 * cm], styles, header_bg="#F1F5F9"))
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
            story.append(make_table([["Figure Title", "Page"]] + [[t, str(p)] for t, p in fig_entries], [13.5 * cm, 2.2 * cm], styles))
        story.append(PageBreak())

        # --- PAGE 8: LIST OF TABLES ---
        story.append(Paragraph("List of Tables", styles["LeftHeading"]))
        if tbl_entries:
            story.append(make_table([["Table Title", "Page"]] + [[t, str(p)] for t, p in tbl_entries], [13.5 * cm, 2.2 * cm], styles))

        story.append(NextPageTemplate("BodyMatter"))
        story.append(PageBreak())

        # --- CHAPTER 1 ---
        story.append(Paragraph("Chapter 1<br/>Introduction", styles["ChapterTitle"]))
        for sec_title, paras in CH1_SECTIONS:
            story.append(Paragraph(sec_title, styles["SectionHeading"]))
            for p in paras:
                story.append(Paragraph(p, styles["BodyJustify"]))
        story.append(PageBreak())

        # --- CHAPTER 2 ---
        story.append(Paragraph("Chapter 2<br/>Literature Survey", styles["ChapterTitle"]))
        story.append(Paragraph("2.1 Summarize Literature Review", styles["SectionHeading"]))
        for item in LIT_REVIEWS:
            story.append(Paragraph(item, styles["BodyJustify"]))
        story.append(PageBreak())

        # --- CHAPTER 3 ---
        story.append(Paragraph("Chapter 3<br/>Software and Hardware Requirement Specification", styles["ChapterTitle"]))
        story.append(Paragraph("3.1 Software Requirements", styles["SectionHeading"]))
        story.append(Paragraph("Table 3.1 lists the runtime, ML, web frontend, embedded, and verification software tools used in the project.", styles["BodyJustify"]))
        story.append(Paragraph("Table 3.1: Software Requirements Specification", styles["TableCaption"]))
        story.append(make_table(SW_TABLE, [3.5 * cm, 5.5 * cm, 6.7 * cm], styles))
        story.append(Paragraph("3.2 Hardware Requirements", styles["SectionHeading"]))
        story.append(Paragraph("Table 3.2 details the ESP32 microcontroller, sensors, display, and GPIO pin mapping.", styles["BodyJustify"]))
        story.append(Paragraph("Table 3.2: Hardware Requirements and Pin Mapping", styles["TableCaption"]))
        story.append(make_table(HW_TABLE, [3.6 * cm, 5.2 * cm, 6.9 * cm], styles))
        story.append(PageBreak())

        # --- CHAPTER 4 ---
        story.append(Paragraph("Chapter 4<br/>Design", styles["ChapterTitle"]))
        story.append(Paragraph("4.1 High Level Design", styles["SectionHeading"]))
        story.append(
            Paragraph(
                "Figure 4.1 shows the two-tier edge-to-host pipeline. The ESP32 samples sensors every 2 seconds "
                "and runs local Isolation Forest screening, while FastAPI handles six-class diagnosis, time-series "
                "safety checks, and web visualization.",
                styles["BodyJustify"],
            )
        )
        story.append(Image(str(FIG_DIR / "fig1_architecture.png"), width=15.4 * cm, height=7.1 * cm))
        story.append(Paragraph("Figure 4.1: High-Level Edge-to-Cloud Architecture of EV FaultGuard", styles["FigureCaption"]))
        story.append(Paragraph("4.2 Detailed Design", styles["SectionHeading"]))
        for p in DESIGN_PARAS:
            story.append(Paragraph(p, styles["BodyJustify"]))
        story.append(Image(str(FIG_DIR / "circuit_diagram.png"), width=15.2 * cm, height=9.5 * cm))
        story.append(Paragraph("Figure 4.2: Hardware Circuit and Wiring Schematic (ESP32, INA219, L298N, Sensors, TFT, Alerts)", styles["FigureCaption"]))
        story.append(PageBreak())

        # --- CHAPTER 5 ---
        story.append(Paragraph("Chapter 5<br/>Implementation", styles["ChapterTitle"]))
        story.append(Paragraph("5.1 Proposed Methodology", styles["SectionHeading"]))
        story.append(Paragraph(IMPL_METHODOLOGY, styles["BodyJustify"]))
        story.append(Paragraph("5.2 Algorithm used for Implementation", styles["SectionHeading"]))
        for p in IMPL_ALGORITHMS:
            story.append(Paragraph(p, styles["BodyJustify"]))
        story.append(Paragraph("5.3 Tools and Technologies Used", styles["SectionHeading"]))
        story.append(Paragraph(IMPL_TOOLS, styles["BodyJustify"]))
        story.append(Paragraph("5.4 Testing", styles["SectionHeading"]))
        story.append(Paragraph(IMPL_TESTING, styles["BodyJustify"]))
        story.append(PageBreak())

        # --- CHAPTER 6 ---
        story.append(Paragraph("Chapter 6<br/>Result and Discussion", styles["ChapterTitle"]))
        story.append(Paragraph(RESULTS_PARAS[0], styles["BodyJustify"]))
        story.append(Image(str(FIG_DIR / "fig2_dataset_distributions.png"), width=15.4 * cm, height=9.5 * cm))
        story.append(Paragraph("Figure 6.1: Sensor Distributions Across All 6 Dataset Scenarios (n = 240)", styles["FigureCaption"]))
        story.append(Paragraph("Table 6.1: Evaluated Model Performance on Held-Out Test Split (n = 60)", styles["TableCaption"]))
        story.append(make_table(RESULTS_TABLE, [2.9 * cm, 2.5 * cm, 4.1 * cm, 2.0 * cm, 2.0 * cm, 2.2 * cm], styles))
        story.append(Spacer(1, 0.3 * cm))
        story.append(Image(str(FIG_DIR / "fig3_model_comparison.png"), width=15.4 * cm, height=6.2 * cm))
        story.append(Paragraph("Figure 6.2: Model Benchmark Comparison and Random Forest Feature Importances", styles["FigureCaption"]))
        story.append(Paragraph(RESULTS_PARAS[1], styles["BodyJustify"]))
        story.append(Image(str(FIG_DIR / "fig4_confusion_matrices.png"), width=15.4 * cm, height=6.4 * cm))
        story.append(Paragraph("Figure 6.3: Confusion Matrices for ESP32 Edge Model (iforest_b) and Random Forest", styles["FigureCaption"]))
        story.append(Paragraph(RESULTS_PARAS[2], styles["BodyJustify"]))
        story.append(Image(str(FIG_DIR / "fig5_hardware_capture.png"), width=15.0 * cm, height=7.4 * cm))
        story.append(Paragraph("Figure 6.4: Captured Telemetry Stream (data/battery_readings.csv)", styles["FigureCaption"]))
        story.append(PageBreak())

        # --- CHAPTER 7 ---
        story.append(Paragraph("Chapter 7<br/>Conclusion and Future Work", styles["ChapterTitle"]))
        for p in CONCLUSION_PARAS:
            story.append(Paragraph(p, styles["BodyJustify"]))
        story.append(PageBreak())

        # --- BIBLIOGRAPHY ---
        story.append(Paragraph("Bibliography", styles["ChapterTitle"]))
        for b in BIBLIOGRAPHY:
            story.append(Paragraph(b, styles["BibItem"]))
        story.append(PageBreak())

        # --- APPENDIX A ---
        story.append(Paragraph("I &nbsp;&nbsp; Appendix A: Similarity report, AI Generated report", styles["LeftHeading"]))
        story.append(
            Paragraph(
                "Attach the institutional similarity report and AI-generated content verification report here "
                "prior to final departmental submission for Mini Project (23CS5PWMIP).",
                styles["BodyJustify"],
            )
        )
        return story

    doc1 = make_doc()
    doc1.multiBuild(build_story())
    doc2 = make_doc()
    doc2.multiBuild(build_story(fig_entries=list(doc1.figure_entries), tbl_entries=list(doc1.table_entries)))
    print(f"Built PDF: {OUT_PDF} ({doc2.page} pages)")


if __name__ == "__main__":
    build_pdf()
