"""
Convert reports/PROJECT_REPORT.md into a clean, human-style Word document.

Design choices for a natural, non-"AI-looking" report:
  - ALL text is black (Word's default heading colours are overridden).
  - A proper title page (edit the [bracketed] fields with your details).
  - Plain black-bordered tables (Table Grid), not coloured accent tables.
  - Justified body text, Times New Roman, 12pt, 1.5 line spacing.
  - Figures collected in a labelled appendix.

Run from the project root:
    py -3.14 -c "exec(open('src/make_docx.py',encoding='utf-8').read())"
"""
import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

MD_PATH = "reports/PROJECT_REPORT.md"
DOCX_PATH = "reports/PROJECT_REPORT.docx"
BLACK = RGBColor(0, 0, 0)
BODY_FONT = "Times New Roman"


def _black(paragraph):
    for r in paragraph.runs:
        r.font.color.rgb = BLACK


def add_inline(paragraph, text):
    """Render **bold** and `code` spans; everything stays black."""
    for part in re.split(r"(\*\*.+?\*\*|`.+?`)", text):
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2]); run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1]); run.font.name = "Consolas"
        else:
            run = paragraph.add_run(part)
        run.font.color.rgb = BLACK


def add_toc(doc):
    """Insert a Word Table-of-Contents field (Word builds it on 'Update Field')."""
    h = doc.add_heading("", level=1)
    r = h.add_run("Table of Contents"); r.bold = True
    r.font.color.rgb = BLACK; r.font.name = BODY_FONT
    p = doc.add_paragraph()
    run = p.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "Right-click here and choose 'Update Field' to generate the contents."
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    for e in (f1, instr, f2, t, f3):
        run._r.append(e)
    doc.add_page_break()


def title_page(doc):
    def centred(text, size, bold=False, space_before=0, space_after=6):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
        r.font.color.rgb = BLACK; r.font.name = BODY_FONT
        return p

    for _ in range(3):
        doc.add_paragraph()
    centred("Enterprise AI-Powered Customer Support", 22, bold=True)
    centred("Ticket Intelligence System", 22, bold=True, space_after=24)
    centred("A Capstone Project Report", 14)
    centred("submitted in partial fulfilment of the requirements of the", 12)
    centred("Capstone in AI/ML, Context Engineering and Harness Engineering",
            12, space_after=36)
    centred("Submitted by", 12)
    centred("[ Your Name ]", 13, bold=True)
    centred("[ Roll Number / ID ]", 12, space_after=24)
    centred("[ Department / Course ]", 12)
    centred("[ Institution Name ]", 12)
    centred("[ Month, Year ]", 12)
    doc.add_page_break()


def build():
    lines = open(MD_PATH, encoding="utf-8").read().splitlines()
    doc = Document()

    # base styles: black Times New Roman body, 1.5 spacing
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.space_after = Pt(6)

    # heading hierarchy: chapter (H1) larger than subsection (H2)
    for name, size, before in [("Heading 1", 15, 14), ("Heading 2", 13, 10),
                               ("Heading 3", 12, 8)]:
        s = doc.styles[name]
        s.font.name = BODY_FONT; s.font.size = Pt(size); s.font.bold = True
        s.font.color.rgb = BLACK
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(4)

    i = 0
    while i < len(lines):
        ln = lines[i]

        if ln.strip() == "%%TITLEPAGE%%":
            title_page(doc)
            i += 1
            continue

        if ln.strip() == "%%TOC%%":
            add_toc(doc)
            i += 1
            continue

        # fenced code block
        if ln.strip().startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i]); i += 1
            i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Pt(14)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            run = p.add_run("\n".join(code))
            run.font.name = "Consolas"; run.font.size = Pt(9.5)
            run.font.color.rgb = BLACK
            continue

        # table
        if ln.strip().startswith("|") and i + 1 < len(lines) and set(lines[i+1].strip()) <= set("|-: "):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i]); i += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in block]
            header, body = rows[0], rows[2:]
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"          # plain black borders
            table.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for j, cell in enumerate(header):
                cp = table.rows[0].cells[j].paragraphs[0]
                add_inline(cp, cell)
                for r in cp.runs:
                    r.bold = True
            for row in body:
                cells = table.add_row().cells
                for j, val in enumerate(row[:len(header)]):
                    add_inline(cells[j].paragraphs[0], val)
            doc.add_paragraph()
            continue

        # headings: #=chapter (H1), ##=subsection (H2), ###=H3 (all black)
        m = re.match(r"^(#{1,4})\s+(.*)", ln)
        if m:
            level, text = len(m.group(1)), m.group(2)
            h = doc.add_heading("", level=min(level, 3))
            r = h.add_run(text); r.font.color.rgb = BLACK; r.font.name = BODY_FONT
            r.bold = True
            i += 1
            continue

        if ln.strip() == "---":
            i += 1
            continue

        if re.match(r"^\s*[-*]\s+", ln):
            p = doc.add_paragraph(style="List Bullet")
            add_inline(p, re.sub(r"^\s*[-*]\s+", "", ln)); _black(p)
            i += 1
            continue

        if re.match(r"^\s*\d+\.\s+", ln):
            p = doc.add_paragraph(style="List Number")
            add_inline(p, re.sub(r"^\s*\d+\.\s+", "", ln)); _black(p)
            i += 1
            continue

        if not ln.strip():
            i += 1
            continue

        # normal justified paragraph
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, ln)
        i += 1

    # ---- figure appendix ----
    figs = [
        ("01_category_distribution.png", "Figure 1. Ticket category distribution"),
        ("02_priority_distribution.png", "Figure 2. Priority distribution"),
        ("03_correlation_heatmap.png", "Figure 3. Correlation heatmap"),
        ("04_resolution_time_distribution.png", "Figure 4. Resolution-time distribution"),
        ("05_top_products.png", "Figure 5. Top products by ticket volume"),
        ("06_monthly_trends.png", "Figure 6. Monthly ticket trend"),
        ("08_model_comparison.png", "Figure 7. Model comparison on the test set"),
        ("07_confusion_matrix.png", "Figure 8. Confusion matrix of the final model"),
        ("09_rag_architecture.png", "Figure 9. Retrieval-augmented generation architecture"),
        ("10_harness_scores.png", "Figure 10. Evaluation-harness scores per ticket"),
    ]
    doc.add_page_break()
    h = doc.add_heading("", level=1)
    r = h.add_run("Appendix: Figures"); r.font.color.rgb = BLACK; r.bold = True
    r.font.name = BODY_FONT
    for fname, caption in figs:
        path = os.path.join("reports", "figures", fname)
        if os.path.exists(path):
            doc.add_picture(path, width=Inches(6.0))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cr = cap.add_run(caption); cr.italic = True; cr.font.size = Pt(10)
            cr.font.color.rgb = BLACK; cr.font.name = BODY_FONT

    doc.save(DOCX_PATH)
    print("Saved ->", DOCX_PATH)


build()
