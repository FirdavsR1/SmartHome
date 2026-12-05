# -*- coding: utf-8 -*-
"""Вспомогательные функции оформления docx."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format
    pf.space_after = Pt(4)
    pf.line_spacing = 1.15
    pf.first_line_indent = Cm(1.0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for s in doc.sections:
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.top_margin = Cm(2)
        s.bottom_margin = Cm(2)
        s.left_margin = Cm(2.5)
        s.right_margin = Cm(1.5)
    return doc


def add_hyperlink(paragraph, url, text, size=9.5, bold=False):
    part = paragraph.part
    r_id = part.relate_to(url,
                          "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                          is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rPr.append(rFonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1155CC")
    rPr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    rPr.append(sz)
    if bold:
        b = OxmlElement("w:b")
        rPr.append(b)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _set_cell_bg(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def h(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(16 if level == 1 else (13.5 if level == 2 else 12.5))
    r.font.color.rgb = RGBColor(0x1F, 0x33, 0x5A)
    if level == 1:
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return p


def p(doc, text, bold=False, italic=False, align="justify", size=12, indent=1.0, space_after=4):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(indent)
    par.paragraph_format.space_after = Pt(space_after)
    par.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                     "center": WD_ALIGN_PARAGRAPH.CENTER,
                     "left": WD_ALIGN_PARAGRAPH.LEFT,
                     "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
    # поддержка **жирного** внутри текста
    parts = text.split("**")
    for i, chunk in enumerate(parts):
        if not chunk:
            continue
        r = par.add_run(chunk)
        r.bold = bold or (i % 2 == 1)
        r.italic = italic
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
    return par


def bullet(doc, text, level=0, size=12):
    par = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.left_indent = Cm(1.0 + 0.6 * level)
    par.paragraph_format.space_after = Pt(2)
    par.paragraph_format.line_spacing = 1.1
    parts = text.split("**")
    for i, chunk in enumerate(parts):
        if not chunk:
            continue
        r = par.add_run(chunk)
        r.bold = (i % 2 == 1)
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
    return par


def numbered(doc, text, size=12):
    par = doc.add_paragraph(style="List Number")
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.left_indent = Cm(1.0)
    par.paragraph_format.space_after = Pt(2)
    parts = text.split("**")
    for i, chunk in enumerate(parts):
        if not chunk:
            continue
        r = par.add_run(chunk)
        r.bold = (i % 2 == 1)
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
    return par


def table(doc, headers, rows, widths=None, size=9.5, header_bg="DCE6F1", align_right_cols=(), zebra=True):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    hdr = t.rows[0].cells
    for i, txt in enumerate(headers):
        hdr[i].text = ""
        par = hdr[i].paragraphs[0]
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.space_after = Pt(0)
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = par.add_run(txt)
        r.bold = True
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
        _set_cell_bg(hdr[i], header_bg)
    for ri, row in enumerate(rows):
        r_obj = t.add_row()
        trPr2 = r_obj._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr2.append(cant)
        cells = r_obj.cells
        for ci, val in enumerate(row):
            cells[ci].text = ""
            par = cells[ci].paragraphs[0]
            par.paragraph_format.first_line_indent = Cm(0)
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = 1.0
            par.alignment = WD_ALIGN_PARAGRAPH.RIGHT if ci in align_right_cols else WD_ALIGN_PARAGRAPH.LEFT
            if isinstance(val, tuple):
                link_txt, url = val
                add_hyperlink(par, url, link_txt, size=size)
                if zebra and ri % 2 == 1:
                    _set_cell_bg(cells[ci], "F5F8FC")
                continue
            txt = str(val)
            parts = txt.split("**")
            for k, chunk in enumerate(parts):
                if not chunk:
                    continue
                r = par.add_run(chunk)
                r.bold = (k % 2 == 1)
                r.font.size = Pt(size)
                r.font.name = "Times New Roman"
            if zebra and ri % 2 == 1:
                _set_cell_bg(cells[ci], "F5F8FC")
    if widths:
        grid = t._tbl.find(qn("w:tblGrid"))
        if grid is not None:
            for ci, gc in enumerate(grid.findall(qn("w:gridCol"))):
                if ci < len(widths):
                    gc.set(qn("w:w"), str(int(widths[ci] * 567)))
        for ci, w in enumerate(widths):
            for row in t.rows:
                row.cells[ci].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def caption(doc, text):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(10)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = par.add_run(text)
    r.italic = True
    r.font.size = Pt(10.5)
    r.font.name = "Times New Roman"


def picture(doc, path, width_cm):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(path, width=Cm(width_cm))


def landscape(doc):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = Cm(29.7), Cm(21.0)
    s.top_margin, s.bottom_margin = Cm(1.5), Cm(1.5)
    s.left_margin, s.right_margin = Cm(1.5), Cm(1.5)
    return s


def portrait(doc):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    s.orientation = WD_ORIENT.PORTRAIT
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(2), Cm(2)
    s.left_margin, s.right_margin = Cm(2.5), Cm(1.5)
    return s


def quote_box(doc, title, text, fill="FFF4E0"):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    cell = t.rows[0].cells[0]
    _set_cell_bg(cell, fill)
    cell.text = ""
    par = cell.paragraphs[0]
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(title)
    r.bold = True
    r.font.size = Pt(11)
    r.font.name = "Times New Roman"
    par2 = cell.add_paragraph()
    par2.paragraph_format.first_line_indent = Cm(0)
    r2 = par2.add_run(text)
    r2.font.size = Pt(10.5)
    r2.font.name = "Times New Roman"
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_page_numbers(doc):
    """Номер страницы в нижнем колонтитуле (для всех секций)."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A
    s = doc.sections[0]
    par = s.footer.paragraphs[0]
    par.alignment = A.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    pre = par.add_run("стр. ")
    pre.font.size = Pt(10)
    pre.font.name = "Times New Roman"
    run = par.add_run()
    run.font.size = Pt(10)
    run.font.name = "Times New Roman"
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)


def code_block(doc, lines, size=8.5):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.autofit = False
    _pr = t._tbl.tblPr
    _lay = OxmlElement("w:tblLayout"); _lay.set(qn("w:type"), "fixed"); _pr.append(_lay)
    cell = t.rows[0].cells[0]
    _set_cell_bg(cell, "F7F7F9")
    cell.text = ""
    first = True
    for ln in lines:
        par = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        r = par.add_run(ln if ln else " ")
        r.font.name = "Courier New"
        r.font.size = Pt(size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
