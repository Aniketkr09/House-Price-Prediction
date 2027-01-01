from pathlib import Path
from xml.sax.saxutils import escape
import re

from docx import Document
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                PageBreak, Spacer, Table, TableStyle, Image, KeepTogether)

ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = ROOT / "output" / "docs" / "Aniket_Kumar_Industrial_Training_Project_Report.docx"
PDF_PATH = ROOT / "output" / "pdf" / "Aniket_Kumar_Industrial_Training_Project_Report.pdf"
TMP = ROOT / "tmp" / "report_images"
TMP.mkdir(parents=True, exist_ok=True)
docx = Document(DOCX_PATH)

# Embed Windows Times New Roman and Consolas so the Indian rupee glyph renders
# correctly in both prose and source-code appendices.
font_dir = Path("C:/Windows/Fonts")
for name, filename in (("Times-Roman", "times.ttf"), ("Times-Bold", "timesbd.ttf"),
                       ("Times-Italic", "timesi.ttf"), ("Times-BoldItalic", "timesbi.ttf"),
                       ("Courier", "consola.ttf"), ("Courier-Bold", "consolab.ttf"),
                       ("Courier-Oblique", "consolai.ttf"), ("Courier-BoldOblique", "consolaz.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
pdfmetrics.registerFontFamily("Times-Roman", normal="Times-Roman", bold="Times-Bold",
                              italic="Times-Italic", boldItalic="Times-BoldItalic")
pdfmetrics.registerFontFamily("Courier", normal="Courier", bold="Courier-Bold",
                              italic="Courier-Oblique", boldItalic="Courier-BoldOblique")

styles = getSampleStyleSheet()
body = ParagraphStyle("BodyReport", fontName="Times-Roman", fontSize=9.3, leading=12.1,
                      textColor=colors.HexColor("#161616"), spaceAfter=4, allowWidows=0, allowOrphans=0)
small = ParagraphStyle("SmallReport", parent=body, fontSize=8.3, leading=10.2, spaceAfter=2)
h1 = ParagraphStyle("HeadingOneReport", parent=body, fontName="Times-Bold", fontSize=14.5,
                    leading=17, textColor=colors.HexColor("#173A30"), spaceBefore=5, spaceAfter=6, keepWithNext=True)
h2 = ParagraphStyle("HeadingTwoReport", parent=body, fontName="Times-Bold", fontSize=11,
                    leading=13.2, textColor=colors.HexColor("#173A30"), spaceBefore=6, spaceAfter=4, keepWithNext=True)
kicker = ParagraphStyle("KickerReport", parent=body, fontName="Times-Bold", fontSize=8,
                        leading=9.3, textColor=colors.HexColor("#286A50"), spaceAfter=2, keepWithNext=True)
code = ParagraphStyle("CodeReport", fontName="Courier", fontSize=6.45, leading=7.55,
                      textColor=colors.HexColor("#26362F"), spaceAfter=0, splitLongWords=True, wordWrap="CJK")
cover = ParagraphStyle("CoverReport", parent=body, alignment=TA_CENTER, leading=13, spaceAfter=3)
cover_title = ParagraphStyle("CoverTitleReport", parent=cover, fontName="Times-Bold", fontSize=17, leading=21,
                             textColor=colors.HexColor("#173A30"), spaceAfter=8)
center_title = ParagraphStyle("CenterTitleReport", parent=body, alignment=TA_CENTER, fontName="Times-Bold",
                              fontSize=13, leading=16, spaceAfter=20)


def paragraph_text(p):
    bits = []
    for child in p._p:
        if child.tag == qn("w:r"):
            for node in child:
                if node.tag == qn("w:t"):
                    bits.append(node.text or "")
                elif node.tag == qn("w:tab"):
                    bits.append("    ")
                elif node.tag == qn("w:br"):
                    if node.get(qn("w:type")) == "page":
                        bits.append("\n__PAGE_BREAK__\n")
                    else:
                        bits.append("\n")
        elif child.tag == qn("w:hyperlink"):
            txt = "".join(t.text or "" for t in child.findall(".//" + qn("w:t")))
            bits.append(f'<font color="#286A50"><u>{escape(txt)}</u></font>')
    return "".join(bits)


def extract_images(p):
    result = []
    for blip in p._p.xpath(".//a:blip"):
        rid = blip.get(qn("r:embed"))
        part = p.part.related_parts.get(rid)
        if not part:
            continue
        suffix = ".png" if "png" in part.content_type else ".jpg"
        target = TMP / f"image_{len(list(TMP.iterdir()))}{suffix}"
        target.write_bytes(part.blob)
        img = Image(str(target))
        extents = p._p.xpath(".//wp:extent")
        if extents:
            requested_width = int(extents[0].get("cx")) / 914400 * inch
            requested_height = int(extents[0].get("cy")) / 914400 * inch
            scale = min(1, (6.86 * inch) / requested_width, (9.55 * inch) / requested_height)
            img.drawWidth = requested_width * scale
            img.drawHeight = requested_height * scale
        else:
            img.drawWidth = min(img.drawWidth, 1.1 * inch)
            img.drawHeight = img.drawWidth * img.imageHeight / img.imageWidth
        result.append(img)
    return result


def para_flow(p):
    text = paragraph_text(p)
    if "__PAGE_BREAK__" in text:
        bits = []
        chunks = text.split("__PAGE_BREAK__")
        for i, chunk in enumerate(chunks):
            chunk = chunk.strip()
            if chunk:
                bits.append(Paragraph(chunk.replace("\n", "<br/>"), body))
            if i < len(chunks) - 1:
                bits.append(PageBreak())
        return bits
    imgs = extract_images(p)
    if not text.strip() and imgs:
        return [imgs[0]]
    if not text.strip():
        return [Spacer(1, max(1, p.paragraph_format.space_after.pt if p.paragraph_format.space_after else 2))]

    text = text.replace("&", "&amp;") if "<font " not in text else text
    if "<font " not in text:
        text = escape(text)
    else:
        # Keep hyperlinks while escaping ordinary text segments.
        text = re.sub(r"<font color=\"#286A50\"><u>(.*?)</u></font>", lambda m: "\x00LINK" + m.group(1) + "LINK\x00", text)
        text = escape(text).replace("&amp;", "&")
        text = re.sub(r"\x00LINK(.*?)LINK\x00", r'<font color="#286A50"><u>\1</u></font>', text)
    text = text.replace("\n", "<br/>")
    style_name = p.style.name if p.style else "Normal"
    if style_name == "Heading 1":
        st = h1
    elif style_name == "Heading 2":
        st = h2
    elif style_name.startswith("List"):
        text = "&#8226;  " + text
        st = body
    else:
        st = cover if p.alignment == 1 else body
        if any(r.font.name == "Consolas" for r in p.runs):
            st = code
        if any(r.font.size and r.font.size.pt <= 8.5 for r in p.runs) and st == body:
            st = small
        if any(r.bold for r in p.runs) and len(text) < 55 and not any(c.islower() for c in text):
            st = kicker
    if p.alignment == 1:
        run = p.runs[0] if p.runs else None
        font_size = run.font.size.pt if run and run.font.size else st.fontSize
        font_name = "Times-Bold" if run and run.bold else "Times-Roman"
        color = colors.HexColor(f"#{run.font.color.rgb}") if run and run.font.color.rgb else st.textColor
        st = ParagraphStyle(f"center_{id(p)}", parent=st, alignment=TA_CENTER,
                            fontName=font_name, fontSize=font_size, leading=font_size * 1.2,
                            textColor=color)
    elif p.alignment == 2:
        st = ParagraphStyle(f"right_{id(p)}", parent=st, alignment=TA_RIGHT)
    return [Paragraph(text, st)]


def cell_content(cell):
    parts = []
    for p in cell.paragraphs:
        imgs = extract_images(p)
        text = paragraph_text(p)
        if imgs:
            parts.extend(imgs)
        elif text.strip():
            parts.append(Paragraph(escape(text).replace("\n", "<br/>"), small))
    return parts or [Paragraph("", small)]


def table_flow(t):
    data = []
    for row in t.rows:
        data.append([cell_content(cell) for cell in row.cells])
    raw_widths = []
    for col in t.columns:
        try:
            raw_widths.append(col.width.inches * inch)
        except Exception:
            raw_widths.append(None)
    avail = 8.5 * inch - (0.82 + 0.82) * inch
    if not raw_widths or any(w is None or w <= 0 for w in raw_widths) or sum(raw_widths) > avail * 1.05:
        raw_widths = [avail / len(t.columns)] * len(t.columns)
    else:
        total = sum(raw_widths)
        raw_widths = [w * avail / total for w in raw_widths]
    tbl = Table(data, colWidths=raw_widths, repeatRows=1 if len(data) > 1 else 0, hAlign="CENTER")
    has_pictures = any(p._p.xpath(".//a:blip") for row in t.rows for cell in row.cells for p in cell.paragraphs)
    commands = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if not has_pictures:
        commands.append(("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#CDD4CE")))
    # The report tables use a dark first row for their headers.
    if len(data) > 1 and all(cell._tc.tcPr.find(qn("w:shd")) is not None for cell in t.rows[0].cells):
        commands.extend([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173A30")),
                         ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)])
        # Rebuild header paragraphs in white for legibility.
        for c, cell in enumerate(t.rows[0].cells):
            txt = cell.text
            data[0][c] = Paragraph(f'<font color="white"><b>{escape(txt)}</b></font>', small)
        tbl = Table(data, colWidths=raw_widths, repeatRows=1, hAlign="CENTER")
    for ridx in range(2, len(data), 2):
        commands.append(("BACKGROUND", (0, ridx), (-1, ridx), colors.HexColor("#F1F4F0")))
    tbl.setStyle(TableStyle(commands))
    return tbl


class NumberedDocTemplate(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(filename, pagesize=letter, leftMargin=.82 * inch, rightMargin=.82 * inch,
                         topMargin=.72 * inch, bottomMargin=.68 * inch, title="Aniket Kumar Industrial Training Project Report",
                         author="Aniket Kumar")
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="normal", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates(PageTemplate(id="report", frames=[frame], onPage=self.draw_chrome))

    def draw_chrome(self, canvas, d):
        canvas.saveState()
        canvas.setFont("Times-Roman", 7.5)
        canvas.setFillColor(colors.HexColor("#6B756F"))
        canvas.drawRightString(letter[0] - .82 * inch, letter[1] - .4 * inch, "GGI, INDUSTRIAL TRAINING REPORT")
        canvas.drawCentredString(letter[0] / 2, .36 * inch, f"Aniket Kumar, University Roll No. 2432693, Page {d.page}")
        canvas.restoreState()


story = []
for item in docx.iter_inner_content():
    if item.__class__.__name__ == "Paragraph":
        story.extend(para_flow(item))
    else:
        story.append(table_flow(item))
        story.append(Spacer(1, 5))

pdf = NumberedDocTemplate(str(PDF_PATH))
pdf.build(story)
print(PDF_PATH)
