# -*- coding: utf-8 -*-
"""Оформление docx в стандартных стилях Word (ГОСТ-подобная вёрстка).

Всё, что можно, делается стилями Word («Обычный», «Заголовок 1–3», «Название»,
«Подпись»), поэтому документ нормально выглядит в навигации, оглавлении и при
изменении шрифта пользователем.
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Times New Roman"


def _set_style_font(style, size=None, bold=None, italic=None, color=None):
    style.font.name = FONT
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    if size is not None:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    if color is not None:
        style.font.color.rgb = color


def _page(section, landscape=False):
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width, section.page_height = Cm(29.7), Cm(21.0)
        section.top_margin, section.bottom_margin = Cm(1.5), Cm(1.5)
        section.left_margin, section.right_margin = Cm(1.5), Cm(1.5)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width, section.page_height = Cm(21.0), Cm(29.7)
        section.top_margin, section.bottom_margin = Cm(2.0), Cm(2.0)
        section.left_margin, section.right_margin = Cm(3.0), Cm(1.5)


def new_doc():
    doc = Document()
    _page(doc.sections[0])
    doc.sections[0].different_first_page_header_footer = True

    st = doc.styles["Normal"]
    _set_style_font(st, size=14)
    pf = st.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(1.25)
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

    for name, size, before, after, ls in (("Heading 1", 18, 20, 12, 1.2),
                                          ("Heading 2", 15, 16, 8, 1.2),
                                          ("Heading 3", 13.5, 12, 6, 1.2)):
        s = doc.styles[name]
        _set_style_font(s, size=size, bold=True, italic=False, color=RGBColor(0, 0, 0))
        pf = s.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.line_spacing = ls
        pf.keep_with_next = True

    cap = doc.styles["Caption"]
    _set_style_font(cap, size=12, bold=False, italic=False, color=RGBColor(0x33, 0x33, 0x33))
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True

    for nm in ("Title", "Subtitle"):
        try:
            s = doc.styles[nm]
            _set_style_font(s, bold=(nm == "Title"), italic=False, color=RGBColor(0, 0, 0))
        except KeyError:
            pass

    # поля обновляются при открытии — оглавление и номера страниц считаются сами
    settings = doc.settings.element
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    settings.append(uf)
    return doc


# ---------------------------------------------------------------- текст
def title_page(doc, lines):
    """Титульный лист. lines — список (текст, размер, жирный, отступ_сверху_pt, курсив)."""
    for text, size, bold, space_before, italic in lines:
        par = doc.add_paragraph()
        pf = par.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_before = Pt(space_before)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.15
        if text:
            r = par.add_run(text)
            r.bold = bold
            r.italic = italic
            r.font.size = Pt(size)
            r.font.name = FONT


def page_break(doc):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.add_run().add_break(WD_BREAK.PAGE)


def toc(doc, levels="1-3"):
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(0)
    pf.space_after = Pt(14)
    r = par.add_run("СОДЕРЖАНИЕ")
    r.bold = True
    r.font.size = Pt(16)
    r.font.name = FONT

    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    run = par.add_run()
    for el, attr in (("w:fldChar", {"w:fldCharType": "begin", "w:dirty": "true"}),
                     ("w:instrText", None),
                     ("w:fldChar", {"w:fldCharType": "separate"}),
                     ("w:t", None),
                     ("w:fldChar", {"w:fldCharType": "end"})):
        e = OxmlElement(el)
        if el == "w:instrText":
            e.set(qn("xml:space"), "preserve")
            e.text = ' TOC \\o "%s" \\h \\z \\u ' % levels
        elif el == "w:t":
            e.text = "Оглавление обновится при открытии документа (или клавиша F9)."
        else:
            for k, v in attr.items():
                e.set(qn(k), v)
        run._r.append(e)


def set_header(doc, text, size=9):
    """Колонтитул сверху (со 2-й страницы)."""
    par = doc.sections[0].header.paragraphs[0]
    par.text = ""
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    par.paragraph_format.first_line_indent = Cm(0)
    r = par.add_run(text)
    r.font.size = Pt(size)
    r.font.name = FONT
    r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)


def add_page_numbers(doc):
    """Номер страницы по центру внизу; на титульном листе номера нет."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A
    for s in doc.sections:
        if s.different_first_page_header_footer:
            fp = s.first_page_footer.paragraphs[0]
            fp.text = ""
    par = doc.sections[0].footer.paragraphs[0]
    par.text = ""
    par.alignment = A.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    run = par.add_run()
    run.font.size = Pt(11)
    run.font.name = FONT
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)


def h(doc, text, level=1):
    return doc.add_heading(text, level=level)


def p(doc, text, bold=False, italic=False, align="justify", size=14, indent=1.25, space_after=0):
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.first_line_indent = Cm(indent)
    pf.space_after = Pt(space_after)
    par.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                     "center": WD_ALIGN_PARAGRAPH.CENTER,
                     "left": WD_ALIGN_PARAGRAPH.LEFT,
                     "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
    for i, chunk in enumerate(text.split("**")):
        if not chunk:
            continue
        r = par.add_run(chunk)
        r.bold = bold or (i % 2 == 1)
        r.italic = italic
        r.font.size = Pt(size)
        r.font.name = FONT
    return par


def bullet(doc, text, level=0, size=14):
    par = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    pf = par.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(1.25 + 0.6 * level)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.5
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for i, chunk in enumerate(text.split("**")):
        if not chunk:
            continue
        r = par.add_run(chunk)
        r.bold = (i % 2 == 1)
        r.font.size = Pt(size)
        r.font.name = FONT
    return par


def numbered(doc, text, size=14):
    par = doc.add_paragraph(style="List Number")
    pf = par.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(1.25)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.5
    for i, chunk in enumerate(text.split("**")):
        if not chunk:
            continue
        r = par.add_run(chunk)
        r.bold = (i % 2 == 1)
        r.font.size = Pt(size)
        r.font.name = FONT
    return par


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
    rFonts.set(qn("w:ascii"), FONT)
    rFonts.set(qn("w:hAnsi"), FONT)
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
        rPr.append(OxmlElement("w:b"))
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


def _cell_margins(t, top=20, bottom=20, left=70, right=70):
    tblPr = t._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement("w:%s" % side)
        e.set(qn("w:w"), str(val))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tblPr.append(mar)


def _vcenter(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    va = OxmlElement("w:vAlign")
    va.set(qn("w:val"), "center")
    tcPr.append(va)


def table(doc, headers, rows, widths=None, size=10, header_bg="E8EDF3", align_right_cols=(),
          zebra=True):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    _cell_margins(t)

    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)

    for i, txt in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        par = cell.paragraphs[0]
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = par.add_run(txt)
        r.bold = True
        r.font.size = Pt(size)
        r.font.name = FONT
        _set_cell_bg(cell, header_bg)
        _vcenter(cell)

    for ri, row in enumerate(rows):
        r_obj = t.add_row()
        trPr2 = r_obj._tr.get_or_add_trPr()
        trPr2.append(OxmlElement("w:cantSplit"))
        for ci, val in enumerate(row):
            cell = r_obj.cells[ci]
            cell.text = ""
            par = cell.paragraphs[0]
            pf = par.paragraph_format
            pf.first_line_indent = Cm(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.0
            par.alignment = (WD_ALIGN_PARAGRAPH.RIGHT if ci in align_right_cols
                             else WD_ALIGN_PARAGRAPH.LEFT)
            if isinstance(val, tuple):
                add_hyperlink(par, val[1], val[0], size=size)
            else:
                for k, chunk in enumerate(str(val).split("**")):
                    if not chunk:
                        continue
                    r = par.add_run(chunk)
                    r.bold = (k % 2 == 1)
                    r.font.size = Pt(size)
                    r.font.name = FONT
            _vcenter(cell)
            if zebra and ri % 2 == 1:
                _set_cell_bg(cell, "F7F9FC")

    if widths:
        sec = doc.sections[-1]
        avail = (sec.page_width - sec.left_margin - sec.right_margin) / 360000.0
        k = avail / float(sum(widths))
        widths = [w * k for w in widths]
        grid = t._tbl.find(qn("w:tblGrid"))
        if grid is not None:
            for ci, gc in enumerate(grid.findall(qn("w:gridCol"))):
                if ci < len(widths):
                    gc.set(qn("w:w"), str(int(widths[ci] * 567)))
        for ci, w in enumerate(widths):
            for row in t.rows:
                row.cells[ci].width = Cm(w)
    sp = doc.add_paragraph()
    sp.paragraph_format.first_line_indent = Cm(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0
    return t


def caption(doc, text):
    """Подпись таблицы (сверху, слева) или рисунка (снизу, по центру)."""
    par = doc.add_paragraph(style="Caption")
    pf = par.paragraph_format
    pf.first_line_indent = Cm(0)
    is_fig = text.strip().lower().startswith("рисунок")
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if is_fig else WD_ALIGN_PARAGRAPH.LEFT
    pf.keep_with_next = not is_fig
    pf.space_after = Pt(8) if is_fig else Pt(3)
    r = par.add_run(text)
    r.font.size = Pt(12)
    r.font.name = FONT
    return par


def picture(doc, path, width_cm):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.space_after = Pt(4)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(path, width=Cm(width_cm))


def landscape(doc):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    _page(s, landscape=True)
    s.different_first_page_header_footer = False
    return s


def portrait(doc):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    _page(s, landscape=False)
    s.different_first_page_header_footer = False
    return s


def quote_box(doc, title, text, fill="F4F7FB"):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    _cell_margins(t, 60, 60, 110, 110)
    cell = t.rows[0].cells[0]
    _set_cell_bg(cell, fill)
    cell.text = ""
    par = cell.paragraphs[0]
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(title)
    r.bold = True
    r.font.size = Pt(12)
    r.font.name = FONT
    par2 = cell.add_paragraph()
    par2.paragraph_format.first_line_indent = Cm(0)
    par2.paragraph_format.line_spacing = 1.15
    par2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r2 = par2.add_run(text)
    r2.font.size = Pt(11.5)
    r2.font.name = FONT
    sp = doc.add_paragraph()
    sp.paragraph_format.first_line_indent = Cm(0)
    sp.paragraph_format.space_after = Pt(6)


def code_block(doc, lines, size=9):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.autofit = False
    _pr = t._tbl.tblPr
    _lay = OxmlElement("w:tblLayout"); _lay.set(qn("w:type"), "fixed"); _pr.append(_lay)
    _cell_margins(t, 40, 40, 80, 80)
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
        r.font.name = "Consolas"
        r.font.size = Pt(size)
    sp = doc.add_paragraph()
    sp.paragraph_format.first_line_indent = Cm(0)
    sp.paragraph_format.space_after = Pt(4)
