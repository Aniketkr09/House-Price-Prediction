from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
DOCS = OUT / "docs"
PDFS = OUT / "pdf"
DOCS.mkdir(parents=True, exist_ok=True)
PDFS.mkdir(parents=True, exist_ok=True)
DOCX_PATH = DOCS / "Aniket_Kumar_Industrial_Training_Project_Report.docx"

INK = "173A30"
GREEN = "286A50"
PALE = "EAF0E8"
MID = "6B756F"
BLACK = "161616"


def shade(cell, fill):
    pr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), fill)
    pr.append(el)


def set_cell_margins(cell, top=85, start=100, bottom=85, end=100):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char1, instr, fld_char2])


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    rid = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rid)
    new_run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), GREEN)
    props.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.append(underline)
    new_run.append(props)
    text_node = OxmlElement("w:t")
    text_node.text = text
    new_run.append(text_node)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def set_run_font(run, name="Times New Roman", size=11, bold=None, color=BLACK, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(.72)
section.bottom_margin = Inches(.68)
section.left_margin = Inches(.82)
section.right_margin = Inches(.82)
section.header_distance = Inches(.32)
section.footer_distance = Inches(.32)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Times New Roman"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor.from_string(BLACK)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.08
for style_name, size in (("Heading 1", 15), ("Heading 2", 12), ("Heading 3", 10.5)):
    st = styles[style_name]
    st.font.name = "Times New Roman"
    st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(INK)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.space_before = Pt(8 if style_name != "Heading 1" else 0)
    st.paragraph_format.space_after = Pt(5)

header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = header.add_run("GGI, INDUSTRIAL TRAINING REPORT")
set_run_font(r, size=7.5, bold=True, color=MID)
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(footer.add_run("Aniket Kumar, University Roll No. 2432693, Page "), size=8, color=MID)
add_page_field(footer)


def para(text="", align=None, before=0, after=5, bold=False, italic=False, size=10.5, color=BLACK, keep=False):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.08
    if keep:
        p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return p


def heading(text, level=1):
    return doc.add_heading(text, level=level)


def bullets(items, size=10.5):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(.28)
        p.paragraph_format.first_line_indent = Inches(-.16)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.06
        set_run_font(p.add_run(item), size=size)


def table(headers, rows, widths=None, font=9.2):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    t.autofit = False
    if widths:
        for col, w in zip(t.columns, widths):
            col.width = Inches(w)
    set_repeat_table_header(t.rows[0])
    for i, label in enumerate(headers):
        cell = t.rows[0].cells[i]
        shade(cell, INK)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(str(label)), size=font, bold=True, color="FFFFFF")
    for ridx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, value in enumerate(row):
            if widths:
                cells[i].width = Inches(widths[i])
            if ridx % 2:
                shade(cells[i], "F1F4F0")
            set_cell_margins(cells[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            set_run_font(p.add_run(str(value)), size=font)
    para("", after=2, size=2)
    return t


def newpage():
    doc.add_page_break()


def section_title(kicker, title):
    para(kicker.upper(), before=0, after=4, bold=True, size=8.5, color=GREEN, keep=True)
    heading(title, 1)


def code_listing(title, filepath, max_lines=None, formatter=None, font_size=7.4):
    newpage()
    section_title("Appendix: source code", title)
    source = (ROOT / filepath).read_text(encoding="utf-8")
    if formatter:
        source = formatter(source)
    lines = source.splitlines()
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(.05)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.keep_together = True
        run = p.add_run(line if line else " ")
        set_run_font(run, name="Consolas", size=font_size, color="26362F")


def css_pretty(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = src.replace("}", "}\n\n").replace("{", " {\n    ").replace(";", ";\n    ")
    return "\n".join(line.rstrip() for line in src.splitlines() if line.strip())


# Cover page (matching the supplied training-report structure; names retained without logos)
para("", after=70, size=1)
para("GULZAR GROUP OF INSTITUTES, KHANNA, PUNJAB", WD_ALIGN_PARAGRAPH.CENTER, before=0, after=4, bold=True, size=12, color=INK)
para("I.K. GUJRAL PUNJAB TECHNICAL UNIVERSITY, JALANDHAR", WD_ALIGN_PARAGRAPH.CENTER, after=19, bold=True, size=10)
para("INDUSTRIAL TRAINING PROJECT REPORT", WD_ALIGN_PARAGRAPH.CENTER, after=5, bold=True, size=13, color=GREEN)
para("HOUSE PRICE ESTIMATION USING\nINDIAN CITY MARKET BENCHMARKS", WD_ALIGN_PARAGRAPH.CENTER, after=12, bold=True, size=20, color=INK)
para("Submitted in partial fulfillment of the requirements for the degree of", WD_ALIGN_PARAGRAPH.CENTER, after=3, size=10.5)
para("BACHELOR OF TECHNOLOGY", WD_ALIGN_PARAGRAPH.CENTER, after=1, bold=True, size=12)
para("IN COMPUTER SCIENCE AND ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, after=1, bold=True, size=11)
para("SPECIALISATION: ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING", WD_ALIGN_PARAGRAPH.CENTER, after=18, bold=True, size=9.5)
para("SUBMITTED BY", WD_ALIGN_PARAGRAPH.CENTER, after=5, bold=True, size=10, color=GREEN)
para("ANIKET KUMAR", WD_ALIGN_PARAGRAPH.CENTER, after=2, bold=True, size=13)
para("UNIVERSITY ROLL NUMBER: 2432693", WD_ALIGN_PARAGRAPH.CENTER, after=17, bold=True, size=10.5)
para("GULZAR GROUP OF INSTITUTES\nKHANNA, PUNJAB", WD_ALIGN_PARAGRAPH.CENTER, after=3, bold=True, size=10)
para("AFFILIATED TO I.K. GUJRAL PUNJAB TECHNICAL UNIVERSITY, JALANDHAR", WD_ALIGN_PARAGRAPH.CENTER, after=0, size=9, color=MID)

# Contents page
newpage()
heading("TABLE OF CONTENTS", 1)
contents = [
    ("1", "WhiteHat Coders Python with ML Course Certificate", "3"),
    ("2", "Candidate's Declaration", "4"),
    ("3", "Acknowledgement", "5"),
    ("4", "Abstract", "6"),
    ("5", "Chapter 1 - Introduction", "7"),
    ("6", "Chapter 2 - Problem, Objectives and Scope", "8"),
    ("7", "Chapter 3 - Industry Context", "9"),
    ("8", "Chapter 4 - Requirements and Technology Stack", "10"),
    ("9", "Chapter 5 - Dataset and Data Source", "11"),
    ("10", "Chapter 6 - System Design and Architecture", "12"),
    ("11", "Chapter 7 - Estimation Method and Algorithm", "13"),
    ("12", "Chapter 8 - Application Features and User Flow", "14"),
    ("13", "Chapter 9 - Implementation and File Structure", "15"),
    ("14", "Chapter 10 - Testing and Validation", "16"),
    ("15", "Chapter 11 - Results and Discussion", "17"),
    ("16", "Application Screenshots", "18-20"),
    ("17", "Chapter 12 - Limitations and Future Scope", "21"),
    ("18", "Conclusion", "22"),
    ("19", "References", "23"),
    ("A", "Appendix A - Main Python Application (app.py)", "24"),
    ("B", "Appendix B - Dataset Validation (train.py)", "26"),
    ("C-1", "Appendix C - Web Form (templates/index.html)", "27"),
    ("C-2", "Appendix C - Interactive Logic (static/app.js)", "28"),
    ("D", "Appendix D - City Benchmark Dataset", "30"),
]
table(["S. No.", "Section / File", "Page"], contents, [0.55, 5.8, 0.55], font=8.5)
para("Page numbers are aligned with the report layout. Appendix pages continue after the references.", after=0, italic=True, size=8, color=MID)

# Original WhiteHat Coders course certificate supplied by the student. It is reproduced as provided.
newpage()
para("", after=75, size=1)
cert_p = doc.add_paragraph()
cert_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
cert_p.paragraph_format.space_after = Pt(0)
cert_p.add_run().add_picture(str(ROOT / "tmp" / "whitehat-training-certificate.jpg"), width=Inches(6.75))

# Declaration
newpage()
para("CANDIDATE'S DECLARATION", WD_ALIGN_PARAGRAPH.CENTER, before=5, after=25, bold=True, size=14)
para("I, Aniket Kumar, University Roll Number 2432693, declare that this report titled “House Price Estimation Using Indian City Market Benchmarks” is submitted as part of my B.Tech programme in Computer Science and Engineering (Artificial Intelligence and Machine Learning) at Gulzar Group of Institutes, Khanna, Punjab.", after=12)
para("The report describes the project files, sourced city benchmark data, calculation method, and application behavior. External market data is identified in the report references. The city estimate is presented as an indicative benchmark and not as a formal property valuation.", after=12)
para("I confirm that the information in this report is accurate to the best of my knowledge. My WhiteHat Coders course completion certificate is included as supporting evidence of the training described in this file.", after=25)
signature_p = doc.add_paragraph()
signature_p.paragraph_format.space_before = Pt(2)
signature_p.paragraph_format.space_after = Pt(0)
signature_p.add_run().add_picture(str(ROOT / "tmp" / "report_images" / "student_signature.png"), width=Inches(2.5))
para("Signature of Student", after=10, size=9)
para("Name: Aniket Kumar\nUniversity Roll Number: 2432693\nDate: __________________________", after=0, size=10)

# Acknowledgement
newpage()
para("ACKNOWLEDGEMENT", WD_ALIGN_PARAGRAPH.CENTER, before=5, after=24, bold=True, size=14)
para("I would like to thank the faculty and staff of Gulzar Group of Institutes for the academic guidance and learning environment that supported this project. I am grateful to my project guide and department faculty for their feedback on the report and the application. I also acknowledge WhiteHat Coders for the Python with ML course documented in the attached certificate.", after=14)
para("I also acknowledge the public market research used to prepare the city benchmark dataset. The source and reporting period are identified in the data chapter and references so that the figures can be checked and understood in context.", after=14)
para("Finally, I thank my family and friends for their encouragement during the planning, implementation, and documentation of this work.", after=0)

# Abstract
newpage()
section_title("Project summary", "ABSTRACT")
para("This project is a web-based property estimate tool for eight Indian residential markets. It gives a user a simple way to convert a city-level average sale price per square foot into an indicative property value. A user selects a city, enters the built-up area, bedrooms, bathrooms, floor, and facilities, and then clicks “Estimate my property.” The app displays the estimate and the selected property profile.")
para("The application is built with Python, Flask, pandas, HTML, CSS, and JavaScript. The CSV data contains Q2 and Q3 2026 city benchmarks transcribed from PropTiger's Real Insight Residential report. Flask validates form values, loads the selected market, and calculates the area-based estimate. JavaScript supports the interactive area control, city chart, and profile display.")
para("The form includes an optional user-controlled adjustment from -30% to +30%. Bedrooms, bathrooms, floor, and facilities are included in the profile but do not receive automatic premiums because the published source contains city-level averages rather than property-level comparisons. The result is therefore an exploratory market reference, not a formal valuation or a machine-learning prediction.")
heading("Keywords", 2)
para("House price estimation, Flask, Python, real estate, city benchmark, INR per square foot, web application.")

# Chapter 1
newpage(); section_title("Chapter 1", "INTRODUCTION")
heading("1.1 Background", 2)
para("A home price depends on many details: city, neighbourhood, size, condition, age, property type, floor, amenities, and the date of sale. Buyers and sellers often need a first reference before comparing individual listings or speaking with a property professional. A city average price per square foot can provide that starting point, as long as its limits are explained.")
heading("1.2 Project overview", 2)
para("Northstar is a small web application that uses published average sale prices for eight Indian markets. The user chooses a market and home area. The app multiplies the entered area by the market's Q3 2026 average rate. The user may apply a personal percentage adjustment if they believe their property is above or below the reported city benchmark.")
heading("1.3 Why the project uses a benchmark calculator", 2)
para("The available data contains one aggregate price per market and quarter. It does not contain thousands of individual homes with verified sale prices and property features. Training a machine-learning model on a few city averages would produce misleading precision. The project therefore uses a direct, readable calculation and identifies the data source and period.")
heading("1.4 Intended users", 2)
bullets(["Students learning how a web form can connect to Python calculations and CSV data.", "Home buyers or sellers who want a rough city-level reference before deeper research.", "Reviewers who want to inspect how a price estimate is produced."])

# Chapter 2
newpage(); section_title("Chapter 2", "PROBLEM, OBJECTIVES AND SCOPE")
heading("2.1 Problem statement", 2)
para("A user may find market price information in reports but still need to calculate an approximate value for a home of a particular size. Manually comparing city rates and performing rupee calculations is inconvenient. At the same time, a simple tool must not claim that a city average is the exact price of an individual home.")
heading("2.2 Objectives", 2)
bullets(["Build a responsive website for selecting an Indian city market and entering property details.", "Store quarterly benchmark rates in a clear CSV file that can be reviewed and updated.", "Calculate an indicative property price in Indian rupees using an explicit formula.", "Show Q2 and Q3 prices and quarter-over-quarter movement for market context.", "Validate user inputs and provide helpful error messages.", "Document data provenance, assumptions, limitations, and the source code."])
heading("2.3 Scope", 2)
para("The project covers eight city markets and an area-based estimate. It includes city, area, bedroom, bathroom, floor, and facility selections, plus an optional manual adjustment. The area, market rate, and adjustment determine the numeric result. The other property details are shown as a profile because no verified feature-level price coefficients are available.")
heading("2.4 Out of scope", 2)
bullets(["A bank, legal, tax, or registered valuer appraisal.", "A live property listing feed or transaction database.", "Automated premiums for amenities or machine-learning predictions.", "A guarantee that a specific home can sell for the calculated amount."])

# Chapter 3
newpage(); section_title("Chapter 3", "INDUSTRY CONTEXT")
heading("3.1 Property pricing in practice", 2)
para("Residential price reports summarize activity across a market. A reported average can move because individual prices changed, because the mix of homes sold changed, or both. A market average is useful for comparison, but it does not describe every neighbourhood or every property.")
heading("3.2 Why the app labels its result as indicative", 2)
para("The benchmark rate is a city or metropolitan-market average, not a home-specific quote. In a large market such as Mumbai MMR or Delhi NCR, neighbourhood rates can differ substantially. Saleable-area definitions and property types may also differ between sources. The app therefore displays the quarter and source, and it describes the result as an estimate.")
heading("3.3 Certified training and project scope", 2)
para("The attached WhiteHat Coders certificate records a 120-hour Python with ML course from 15 June 2026 to 30 July 2026. This project applies Python programming, data handling, validation, and web application skills to a housing estimate. Its input CSV contains only eight aggregate city benchmarks, so the app uses a transparent benchmark formula rather than claiming to train a reliable property-level machine-learning model.")

# Chapter 4
newpage(); section_title("Chapter 4", "REQUIREMENTS AND TECHNOLOGY STACK")
heading("4.1 Functional requirements", 2)
table(["ID", "Requirement", "Project behavior"], [
    ("FR-01", "Choose market", "The form lists the eight markets present in the CSV."),
    ("FR-02", "Enter property details", "Area, bedrooms, bathrooms, floor, and facilities can be selected."),
    ("FR-03", "Calculate estimate", "The result appears after the user submits the form."),
    ("FR-04", "Provide market context", "The dashboard compares Q2 and Q3 rates and displays QoQ change."),
    ("FR-05", "Reject invalid inputs", "The server checks numeric ranges and explains invalid values."),
    ("FR-06", "Expose market data", "GET /api/markets returns benchmark records as JSON."),
], [0.55, 1.75, 4.6], font=8.6)
heading("4.2 Non-functional requirements", 2)
bullets(["Usability: the main workflow is visible and works on desktop and mobile layouts.", "Transparency: rates and the estimate formula are shown instead of a black-box model.", "Maintainability: market data is stored separately from application logic.", "Input safety: server-side checks run even when browser controls are bypassed."])
heading("4.3 Technologies", 2)
table(["Technology", "Role"], [
    ("Python 3", "Server-side application and data validation."),
    ("Flask", "Routes, HTML rendering, form handling, and JSON endpoint."),
    ("pandas", "Reading and validating city benchmark CSV data."),
    ("HTML and Jinja", "Page structure and server-rendered form and results."),
    ("CSS", "Responsive visual design and accessible form controls."),
    ("JavaScript", "Live interface updates, slider, chart, and city selection."),
], [1.6, 5.3], font=9)

# Chapter 5
newpage(); section_title("Chapter 5", "DATASET AND DATA SOURCE")
heading("5.1 Dataset description", 2)
para("The file data/housing.csv contains eight rows. Each row represents one city market and includes the quarter, average price per square foot for Q3 2026, the previous quarter, the Q2 2026 rate, the reported quarter-over-quarter percentage, and the source name.")
heading("5.2 City benchmarks", 2)
market_rows = [
    ("Ahmedabad", "5,295", "5,300", "+0.1%"),
    ("Mumbai MMR", "15,422", "15,607", "+1.2%"),
    ("Pune", "8,084", "8,200", "+1.4%"),
    ("Delhi NCR", "9,520", "10,317", "+8.4%"),
    ("Kolkata", "6,533", "6,592", "+0.9%"),
    ("Bengaluru", "9,931", "9,978", "+0.5%"),
    ("Chennai", "7,545", "7,590", "+0.6%"),
    ("Hyderabad", "8,355", "8,400", "+0.5%"),
]
table(["Market", "Q2 2026 (INR/sq ft)", "Q3 2026 (INR/sq ft)", "QoQ"], market_rows, [1.55, 1.9, 1.9, 1.0], font=8.6)
heading("5.3 Source and interpretation", 2)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
set_run_font(p.add_run("The source is PropTiger, Real Insight: Residential, July-September 2026, page 8. The report says the Q3 values reflect homes sold and that the results can reflect both underlying price changes and the mix of properties sold. They should not be interpreted as uniform price movements across all projects. Source report: "), size=9.5)
add_hyperlink(p, "PropTiger Q3 2026 report", "https://im.proptiger.com/pt-web/Insight_report_July_Sep_2026.pdf#page=9")
para("The report's all-India Q3 2026 average is ₹10,321 per sq ft, a sales-weighted figure across the covered markets. The simple average of the eight values in this project is different because it does not apply the report's sales weights.", after=0)

# Chapter 6
newpage(); section_title("Chapter 6", "SYSTEM DESIGN AND ARCHITECTURE")
heading("6.1 Main components", 2)
table(["Component", "Input", "Responsibility"], [
    ("Browser interface", "Form controls and city selection", "Collects details and shows charts and results."),
    ("Flask route", "GET / and POST /", "Loads data, validates the form, calculates the estimate, renders the result."),
    ("CSV dataset", "Eight benchmark rows", "Stores current and previous quarter city rates and source."),
    ("Market API", "GET /api/markets", "Returns market benchmark rows in JSON format."),
    ("Validation script", "python train.py", "Checks the dataset and writes a summary JSON file."),
], [1.35, 1.7, 3.6], font=8.8)
heading("6.2 Request flow", 2)
table(["Step", "What happens"], [
    ("1. Choose", "The browser displays the available markets and property fields."),
    ("2. Submit", "The user clicks Estimate my property; the form sends a POST request."),
    ("3. Validate", "Flask checks area, room counts, floor, and user adjustment."),
    ("4. Read", "Pandas loads the selected market's current price from the CSV."),
    ("5. Calculate", "The app applies the documented estimate formula."),
    ("6. Display", "The result and property profile are rendered on the page."),
], [1.0, 5.7], font=9)
heading("6.3 Data flow", 2)
para("User selections → Flask form handler → validated city rate from housing.csv → area and optional adjustment calculation → formatted INR estimate and property summary.", align=WD_ALIGN_PARAGRAPH.CENTER, before=3, after=5, bold=True, size=10, color=GREEN)

# Chapter 7
newpage(); section_title("Chapter 7", "ESTIMATION METHOD AND ALGORITHM")
heading("7.1 City benchmark lookup", 2)
para("When the page loads, Flask reads data/housing.csv and checks that required columns exist. It converts price columns to numeric values, removes rows without a city or current rate, and confirms that rates are positive. The city chosen in the form selects one record.")
heading("7.2 Estimate formula", 2)
table(["Name", "Calculation"], [
    ("City rate", "Q3 reported average residential sale price, in INR per sq ft."),
    ("Adjusted rate", "City rate × (1 + user adjustment ÷ 100)."),
    ("Estimated value", "Area in sq ft × adjusted rate."),
], [1.55, 5.2], font=9.2)
para("The adjustment slider ranges from -30% to +30% and starts at 0%. It is a personal scenario input, not a premium calculated by the dataset. Bedrooms, bathrooms, floor, and facility selections are saved in the result profile but are not used to alter the rate.")
heading("7.3 Worked example", 2)
table(["Input", "Value"], [
    ("City", "Bengaluru"), ("Area", "1,200 sq ft"),
    ("Reported city rate", "₹9,978 per sq ft"), ("User adjustment", "0%"),
    ("Calculation", "1,200 × ₹9,978"), ("Indicative estimate", "₹1,19,73,600"),
], [2.1, 4.6], font=9.5)
para("With a user-entered +10% adjustment, the calculation becomes 1,200 × ₹9,978 × 1.10 = ₹1,31,70,960. The app labels this clearly as a user-adjusted estimate.", after=0)

# Chapter 8
newpage(); section_title("Chapter 8", "APPLICATION FEATURES AND USER FLOW")
heading("8.1 Property form", 2)
bullets(["City / market: Ahmedabad, Bengaluru, Chennai, Delhi NCR, Hyderabad, Kolkata, Mumbai MMR, or Pune.", "Built-up area: number input from 200 to 20,000 sq ft, plus an area slider.", "Bedrooms and bathrooms: selectable counts from 1 to 10.", "Floor: ground floor or selectable floor number.", "Facilities: covered parking, lift, 24/7 security, power backup, gym, swimming pool, garden / clubhouse, and furnished.", "Optional adjustment: user-controlled percentage from -30% to +30%."], size=10)
heading("8.2 Result and market view", 2)
para("After the user clicks Estimate my property, the app jumps to the calculated price. The result card shows the INR value, selected area and city, adjusted price per square foot, quarter-on-quarter city change, and selected property profile. The market chart compares Q2 and Q3 rates. City cards let the user switch the market quickly.")
heading("8.3 JavaScript role", 2)
para("JavaScript formats the area as the user moves the slider, updates the selected market in the chart, shows the chosen facilities in the profile summary, and recalculates the estimate after the server has returned a submitted result. The server remains responsible for final input validation and calculation.")

# Chapter 9
newpage(); section_title("Chapter 9", "IMPLEMENTATION AND FILE STRUCTURE")
table(["File", "Purpose"], [
    ("app.py", "Flask application, data loader, validation, INR formatter, calculator, and API."),
    ("train.py", "Validates the benchmark CSV and generates data/dataset_summary.json. It does not train a model."),
    ("data/housing.csv", "Quarterly market benchmark data for eight cities."),
    ("templates/index.html", "Application page, form fields, market chart area, result card, and Jinja rendering."),
    ("static/app.js", "Interactive chart, input synchronization, facility profile, and result behavior."),
    ("static/style.css", "Main responsive layout, colors, typography, chart, cards, and mobile styles."),
    ("static/property-form.css", "Form fields, facility checkboxes, prominent estimate button, and result styling."),
    ("requirements.txt", "Flask and pandas runtime dependencies."),
], [1.8, 4.9], font=8.8)
heading("9.1 Run the project", 2)
for line in [
    "python -m venv .venv",
    ".\\.venv\\Scripts\\Activate.ps1",
    "python -m pip install -r requirements.txt",
    "python train.py",
    "python app.py",
    "Open http://127.0.0.1:5000",
]:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(.22)
    p.paragraph_format.space_after = Pt(2)
    set_run_font(p.add_run(line), name="Consolas", size=8.5, color="26362F")

# Chapter 10
newpage(); section_title("Chapter 10", "TESTING AND VALIDATION")
para("The following checks were run against the local Flask test client and the project source files.")
table(["Test", "Input / action", "Expected behavior", "Outcome"], [
    ("Homepage", "GET /", "Page renders with selectors and no estimate before submission.", "Passed"),
    ("Market API", "GET /api/markets", "Returns eight benchmark records as JSON.", "Passed"),
    ("Normal estimate", "Bengaluru, 1,200 sq ft, 0% adjustment", "Shows ₹1,19,73,600 after submit.", "Passed"),
    ("Adjusted estimate", "Same home, +10% adjustment", "Shows ₹1,31,70,960 after submit.", "Passed"),
    ("Invalid adjustment", "+45% adjustment", "Rejects value outside -30% to +30%.", "Passed"),
    ("Syntax checks", "Python compile and Node JavaScript check", "No syntax errors.", "Passed"),
], [1.2, 1.8, 3.2, .75], font=8.1)
heading("10.1 Input checks", 2)
para("Area must be between 200 and 20,000 sq ft. Bedrooms and bathrooms must be between 1 and 10. Floor must be between 0 and 100. The adjustment must be between -30% and +30%. The selected city must match a row in the loaded market data. These checks run in Flask even if a browser form is modified.")
heading("10.2 Data validation", 2)
para("Running python train.py confirms that required columns exist, city names are unique, benchmark values are numeric and non-empty, and current and previous prices are positive. The script writes a summary JSON file for review.")

# Chapter 11
newpage(); section_title("Chapter 11", "RESULTS AND DISCUSSION")
para("The application successfully turns a city benchmark and property area into a formatted rupee estimate. In the Bengaluru example, a 1,200 sq ft property at ₹9,978 per sq ft produces ₹1,19,73,600 at the default 0% adjustment. A +10% user adjustment produces ₹1,31,70,960.")
para("The city comparison panel helps explain why the market selection matters. In the sourced Q3 2026 data, Mumbai MMR has the highest average in the eight-market table, while Ahmedabad has the lowest. Delhi NCR shows the largest reported quarter-on-quarter rise among these eight markets. These figures summarize the report's observed home sales and do not represent every individual property.")
heading("11.1 What the output means", 2)
para("The output is a simple benchmark reference for discussion. It does not include registration fees, taxes, brokerage, financing costs, renovation, legal checks, or a negotiated sale price. Users should compare the estimate with recent transactions and suitable property-specific advice.")
heading("11.2 Machine-learning terminology", 2)
para("Although the project began as a house-price-prediction idea, the final application is not a trained machine-learning model. The included source has aggregate city rates only. The word “prediction” in the interface means an estimate based on the published benchmark and chosen inputs. This distinction keeps the project explanation technically honest.")

# Application screenshots supplied by the student, shown as evidence of the actual interface and output.
screenshots = [
    ("Figure 11.1 - Property form and city benchmark panel", "application_form.png", 6.65),
    ("Figure 11.2 - Bengaluru estimate and city index", "application_estimate.png", 6.65),
    ("Figure 11.3 - Full estimate result and market overview", "application_overview.png", 6.35),
]
for caption, filename, width in screenshots:
    newpage()
    para(caption, WD_ALIGN_PARAGRAPH.CENTER, after=12, bold=True, size=10, color=INK)
    image_p = doc.add_paragraph()
    image_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_p.paragraph_format.space_after = Pt(0)
    image_p.add_run().add_picture(str(ROOT / "tmp" / "report_images" / filename), width=Inches(width))

# Chapter 12
newpage(); section_title("Chapter 12", "LIMITATIONS AND FUTURE SCOPE")
heading("12.1 Current limitations", 2)
bullets(["There are eight city-level records for one reporting quarter, not a large home-by-home training dataset.", "The city average cannot represent all neighbourhoods, property types, or building conditions.", "Bedrooms, bathrooms, floor, and facilities are summarized but not assigned automatic rate changes.", "The market data is quarterly and will become less current as new reports appear.", "The optional adjustment is chosen by the user and is not statistically learned."], size=10)
heading("12.2 Future improvements", 2)
bullets(["Add lawful, recent transaction data at property or locality level with clear licensing and definitions.", "Add property type, age, condition, locality, parking, and amenities with enough examples per group.", "Build a proper train, validation, and test workflow with a chronological split.", "Compare baseline and regression models using MAE and RMSE, then report confidence and residual diagnostics.", "Schedule dataset refreshes and record source, collection date, and measurement basis.", "Deploy behind a production WSGI server with logging, security configuration, and accessibility testing."], size=10)

# Conclusion
newpage(); section_title("Final section", "CONCLUSION")
para("Northstar demonstrates a complete and understandable web workflow for a housing estimate: a responsive form collects home details, Flask validates inputs, pandas reads the market CSV, and the app calculates a rupee estimate from the chosen area and city benchmark. The user sees a clear result only after clicking the estimate button.")
para("The project also demonstrates why data quality matters. The available source supports a city-level benchmark but not a home-specific machine-learning model or amenity premium. By explaining the formula and allowing only a clearly marked user adjustment, the application provides a useful starting point without claiming unsupported precision.")
para("The next major step would be to obtain a large, legally usable dataset of verified residential transactions with consistent property features. That would support a genuine predictive model and a fair evaluation of its error.", after=0)

# References
newpage(); section_title("Sources", "REFERENCES")
refs = [
    ("PropTiger / REA India. Real Insight: Residential, July-September 2026, page 8, city residential price table. ", "PropTiger Q3 2026 report", "https://im.proptiger.com/pt-web/Insight_report_July_Sep_2026.pdf#page=9"),
    ("Flask documentation. Quickstart and application routing. ", "Flask documentation", "https://flask.palletsprojects.com/"),
    ("pandas documentation. CSV input and output. ", "pandas documentation", "https://pandas.pydata.org/docs/"),
    ("I.K. Gujral Punjab Technical University, Jalandhar. University name and report-format reference as shown in the supplied training report. ", "Institute training-format reference", None),
]
for ref_no, (label, link_text, url) in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(9)
    set_run_font(p.add_run(f"{ref_no}. {label}"), size=10)
    if url:
        add_hyperlink(p, link_text, url)
    else:
        set_run_font(p.add_run(link_text), size=10, bold=True)

# Appendices: code listings using exact project sources.
code_listing("app.py - Flask application and estimate calculation", "app.py", font_size=7.1)
code_listing("train.py - dataset validation and summary", "train.py", font_size=7.3)

newpage(); section_title("Appendix C", "WEB FORM SOURCE - templates/index.html")
html_source = (ROOT / "templates" / "index.html").read_text(encoding="utf-8").splitlines()
start = next(i for i, line in enumerate(html_source) if '<form method="post"' in line)
end = next(i for i, line in enumerate(html_source[start:], start) if "</form>" in line)
for line in html_source[start:end + 1]:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    set_run_font(p.add_run(line), name="Consolas", size=6.6, color="26362F")

code_listing("app.js - interactive estimate and market chart", "static/app.js", font_size=7.2)

newpage(); section_title("Appendix D", "CITY BENCHMARK DATA - data/housing.csv")
csv_lines = (ROOT / "data" / "housing.csv").read_text(encoding="utf-8").splitlines()
for line in csv_lines:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    set_run_font(p.add_run(line), name="Consolas", size=8.2, color="26362F")
para("Source file: data/housing.csv. Values are in INR per square foot. Current rates are for Q3 2026; previous rates are for Q2 2026.", before=9, after=4, size=9)
heading("Other interface files", 2)
para("The visual design is implemented in static/style.css and static/property-form.css. Flask page structure, chart panel, data labels, and result card are implemented in templates/index.html. The report includes the complete form block and the JavaScript used for interactive estimates; the complete project files remain in the project directory.")

doc.core_properties.title = "House Price Estimation Using Indian City Market Benchmarks"
doc.core_properties.subject = "Industrial Training Project Report"
doc.core_properties.author = "Aniket Kumar"
doc.core_properties.keywords = "B.Tech, CSE, AI/ML, Flask, housing price estimation"
doc.save(DOCX_PATH)
print(DOCX_PATH)
