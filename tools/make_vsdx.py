# -*- coding: utf-8 -*-
"""План 1 этажа коттеджа в Visio (.vsdx).

Геометрия берётся из plan_data.py (миллиметры, начало координат — левый верхний
угол наружной стены). Лист A1 (841 × 594 мм), масштаб 1:40.
Каждый элемент — отдельная фигура Visio: стены, окна, двери, мебель, значки
устройств, подписи. Всё можно двигать и править вручную.
"""
import math
import os
import zipfile
from xml.sax.saxutils import escape

from PIL import ImageFont

from glyphs import glyph
from plan_data import (ROOMS, WALLS, WINDOWS, DOORS, GATE, TERRACE_LINES, FURN,
                       DEV, END_DEV, CAT, LEGEND, LEGEND_END,
                       C_WALL, C_GLASS, C_FURN, C_FURN_FILL)

OUT = "/home/user/SmartHome/output/План_1_этажа_Умный_дом.vsdx"

# ---------- лист и масштаб ----------
SCALE = 40.0                       # 1:40
MM2IN = 0.0393700787
K = MM2IN / SCALE                  # дюймов на миллиметр плана
XMIN, YMAX = -1100.0, 16100.0      # границы чертежа в мм
PAGE_W, PAGE_H = 33.1102, 23.3858  # A1 альбомный, дюймы
X0, Y0 = 0.95, 0.95                # план на листе, дюймы

R_DEV = 260.0                      # радиус значка, мм
GLYPH_K = 0.66


def PX(x):
    return X0 + (x - XMIN) * K


def PY(y):
    return Y0 + (YMAX - y) * K


def hexc(c):
    return c if isinstance(c, str) else "#%02X%02X%02X" % c


_FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def text_w(text, pt, bold=False):
    try:
        f = ImageFont.truetype(_FONT_B if bold else _FONT_R, 100)
        return f.getlength(text) / 100 * pt / 72
    except Exception:
        return 0.075 * len(text) * pt / 11


def rect_path(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def ellipse_path(cx, cy, rx, ry=None, n=26):
    ry = rx if ry is None else ry
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n))
            for i in range(n + 1)]


def arc_between(cx, cy, r, p0, p1, n=16):
    """Дуга окружности от p0 до p1 (по кратчайшему пути)."""
    a0 = math.atan2(p0[1] - cy, p0[0] - cx)
    a1 = math.atan2(p1[1] - cy, p1[0] - cx)
    d = a1 - a0
    while d > math.pi:
        d -= 2 * math.pi
    while d < -math.pi:
        d += 2 * math.pi
    return [(cx + r * math.cos(a0 + d * i / n), cy + r * math.sin(a0 + d * i / n))
            for i in range(n + 1)]


# ---------- фигуры ----------
SHAPES = []
_id = [0]


def make_shape(bbox, paths, fill=None, line=None, lw=0.006, text=None, size=11,
               bold=False, color="#202020", name="Фигура", rounding=0.0, halign=1):
    x0, y0, x1, y1 = bbox
    w = max(x1 - x0, 0.004)
    h = max(y1 - y0, 0.004)
    _id[0] += 1
    sid = _id[0]

    cells = [
        '<Cell N="PinX" V="%.5f"/>' % (x0 + w / 2),
        '<Cell N="PinY" V="%.5f"/>' % (y0 + h / 2),
        '<Cell N="Width" V="%.5f"/>' % w,
        '<Cell N="Height" V="%.5f"/>' % h,
        '<Cell N="LocPinX" V="%.5f" F="Width*0.5"/>' % (w / 2),
        '<Cell N="LocPinY" V="%.5f" F="Height*0.5"/>' % (h / 2),
        '<Cell N="Angle" V="0"/>',
        '<Cell N="FlipX" V="0"/>',
        '<Cell N="FlipY" V="0"/>',
        '<Cell N="ResizeMode" V="0"/>',
        '<Cell N="LineWeight" V="%.5f"/>' % lw,
        '<Cell N="LineColor" V="%s"/>' % (hexc(line) if line else "#000000"),
        '<Cell N="LinePattern" V="%d"/>' % (1 if line else 0),
        '<Cell N="FillForegnd" V="%s"/>' % (hexc(fill) if fill else "#FFFFFF"),
        '<Cell N="FillBkgnd" V="%s"/>' % (hexc(fill) if fill else "#FFFFFF"),
        '<Cell N="FillPattern" V="%d"/>' % (1 if fill else 0),
        '<Cell N="Rounding" V="%.5f"/>' % rounding,
        '<Cell N="ShapeShdwShow" V="0"/>',
        '<Cell N="ShapeShdwType" V="0"/>',
    ]

    geo = []
    for i, (pts, _closed, do_fill) in enumerate(paths):
        rows = []
        for j, (px_, py_) in enumerate(pts):
            kind = "MoveTo" if j == 0 else "LineTo"
            rows.append('<Row T="%s" IX="%d"><Cell N="X" V="%.5f"/><Cell N="Y" V="%.5f"/></Row>'
                        % (kind, j + 1, px_ - x0, py_ - y0))
        geo.append('<Section N="Geometry" IX="%d">'
                   '<Cell N="NoFill" V="%d"/><Cell N="NoLine" V="%d"/>'
                   '<Cell N="NoShow" V="0"/><Cell N="NoSnap" V="0"/><Cell N="NoQuickDrag" V="0"/>'
                   '%s</Section>'
                   % (i, 0 if (do_fill and fill) else 1, 0 if line else 1, "".join(rows)))

    if text is None:
        SHAPES.append('<Shape ID="%d" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0" '
                      'NameU="Shape.%d" Name="%s">%s</Shape>'
                      % (sid, sid, escape(name), "".join(cells) + "".join(geo)))
        return

    cells += [
        '<Cell N="VerticalAlign" V="1"/>',
        '<Cell N="HorzAlign" V="%d"/>' % halign,
        '<Cell N="LeftMargin" V="0.01"/>',
        '<Cell N="RightMargin" V="0.01"/>',
        '<Cell N="TopMargin" V="0.005"/>',
        '<Cell N="BottomMargin" V="0.005"/>',
        '<Cell N="TextBkgnd" V="0"/>',
        '<Cell N="TextDirection" V="0"/>',
    ]
    char = ('<Section N="Character"><Row IX="0">'
            '<Cell N="Font" V="Calibri"/><Cell N="Color" V="%s"/>'
            '<Cell N="Size" V="%.5f"/><Cell N="Style" V="%d"/>'
            '</Row></Section>' % (color, size / 72.0, 1 if bold else 0))
    para = ('<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="%d"/>'
            '<Cell N="IndFirst" V="0"/><Cell N="IndLeft" V="0"/><Cell N="IndRight" V="0"/>'
            '<Cell N="SpLine" V="-1.2"/><Cell N="SpBefore" V="0"/><Cell N="SpAfter" V="0"/>'
            '</Row></Section>' % halign)

    SHAPES.append('<Shape ID="%d" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0" '
                  'NameU="Shape.%d" Name="%s">%s%s%s%s<Text>%s</Text></Shape>'
                  % (sid, sid, escape(name), "".join(cells), char, para,
                     "".join(geo), escape(text)))


def rect_mm(x0, y0, x1, y1, fill, line=None, lw=0.006, name="Прямоугольник", rounding=0.0):
    bx0, by0, bx1, by1 = PX(x0), PY(y1), PX(x1), PY(y0)
    make_shape((bx0, by0, bx1, by1), [(rect_path(bx0, by0, bx1, by1), True, True)],
               fill=fill, line=line, lw=lw, name=name, rounding=rounding)


def line_mm(x0, y0, x1, y1, color, lw=0.006, name="Линия"):
    ax, ay, bx, by = PX(x0), PY(y0), PX(x1), PY(y1)
    pad = 0.006
    make_shape((min(ax, bx) - pad, min(ay, by) - pad, max(ax, bx) + pad, max(ay, by) + pad),
               [([(ax, ay), (bx, by)], False, False)], fill=None, line=color, lw=lw, name=name)


def poly_mm(pts_mm, color, lw=0.006, fill=None, name="Ломаная", closed=False):
    """Ломаная/фигура по точкам в мм."""
    pts = [(PX(x), PY(y)) for x, y in pts_mm]
    if closed:
        pts.append(pts[0])
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    make_shape((min(xs), min(ys), max(xs), max(ys)), [(pts, closed, bool(fill))],
               fill=fill, line=color, lw=lw, name=name)


# ================== помещения ==================
for n, nm, area, fill, pts, lx, ly in ROOMS:
    poly_mm(pts, hexc(fill), lw=0.004, fill=hexc(fill), name="Помещение %d — %s" % (n, nm),
            closed=True)

# ================== контуры террас ==================
for i, (a, b) in enumerate(TERRACE_LINES):
    line_mm(a[0], a[1], b[0], b[1], "#9A968A", lw=0.02, name="Контур террасы %d" % (i + 1))

# ================== стены ==================
for i, (o, pos, a, b, t) in enumerate(WALLS):
    if o == "v":
        rect_mm(pos - t / 2, a, pos + t / 2, b, hexc(C_WALL), name="Стена %d" % (i + 1))
    else:
        rect_mm(a, pos - t / 2, b, pos + t / 2, hexc(C_WALL), name="Стена %d" % (i + 1))

# ================== окна ==================
for i, (o, a, b, pos, t) in enumerate(WINDOWS):
    if o == "h":
        rect_mm(a, pos - t / 2, b, pos + t / 2, "#FFFFFF", name="Окно %d" % (i + 1))
        line_mm(a, pos - t * 0.28, b, pos - t * 0.28, hexc(C_GLASS), lw=0.008,
                name="Стекло %d.1" % (i + 1))
        line_mm(a, pos + t * 0.28, b, pos + t * 0.28, hexc(C_GLASS), lw=0.008,
                name="Стекло %d.2" % (i + 1))
    else:
        rect_mm(pos - t / 2, a, pos + t / 2, b, "#FFFFFF", name="Окно %d" % (i + 1))
        line_mm(pos - t * 0.28, a, pos - t * 0.28, b, hexc(C_GLASS), lw=0.008,
                name="Стекло %d.1" % (i + 1))
        line_mm(pos + t * 0.28, a, pos + t * 0.28, b, hexc(C_GLASS), lw=0.008,
                name="Стекло %d.2" % (i + 1))

# ================== двери ==================
DOOR_LINE = "#5F6068"
DOOR_ARC = "#7E7E88"
for i, (o, s, wall, w, hinge, swing, fill) in enumerate(DOORS):
    if o == "h":
        rect_mm(s, wall - 250, s + w, wall + 250, hexc(fill), name="Проём двери %d" % (i + 1))
        j1, j2 = (s, wall), (s + w, wall)
    else:
        rect_mm(wall - 250, s, wall + 250, s + w, hexc(fill), name="Проём двери %d" % (i + 1))
        j1, j2 = (wall, s), (wall, s + w)
    hpt = j1 if hinge == 0 else j2
    far = j2 if hinge == 0 else j1
    tip = (hpt[0], wall + swing * w) if o == "h" else (wall + swing * w, hpt[1])
    line_mm(hpt[0], hpt[1], tip[0], tip[1], DOOR_LINE, lw=0.011, name="Полотно двери %d" % (i + 1))
    arc = arc_between(hpt[0], hpt[1], w, tip, far)
    poly_mm(arc, DOOR_ARC, lw=0.008, name="Дуга двери %d" % (i + 1))

# ворота гаража (сдвижные)
gx0, gx1, gy = GATE
rect_mm(gx0 - 60, gy - 230, gx1 + 60, gy + 230, "#E3E7EC", name="Проём ворот гаража")
line_mm(gx0 - 60, gy - 90, gx1 + 60, gy - 90, DOOR_LINE, lw=0.011, name="Полотно ворот")
line_mm(gx0 - 60, gy + 90, gx1 + 60, gy + 90, DOOR_LINE, lw=0.007, name="Направляющая ворот")

# ================== мебель ==================
for i, item in enumerate(FURN):
    nm = "Мебель %d" % (i + 1)
    if item[0] == "rect":
        _, x0, y0, x1, y1 = item
        rect_mm(x0, y0, x1, y1, hexc(C_FURN_FILL), line=hexc(C_FURN), lw=0.005, name=nm)
    elif item[0] == "line":
        _, x0, y0, x1, y1 = item
        line_mm(x0, y0, x1, y1, hexc(C_FURN), lw=0.005, name=nm)
    else:
        _, cx, cy, rx, ry = item
        make_shape((PX(cx - rx), PY(cy + ry), PX(cx + rx), PY(cy - ry)),
                   [(ellipse_path(PX(cx), PY(cy), rx * K, ry * K), True, True)],
                   fill=hexc(C_FURN_FILL), line=hexc(C_FURN), lw=0.005, name=nm)


# ================== значки ==================
def icon_shape(kind, x, y, radius_mm, cat, name=None, with_badge=None):
    cx, cy = PX(x), PY(y)
    r = radius_mm * K
    paths = [(ellipse_path(cx, cy, r, r, 30), True, True)]
    for pts, closed, _ in glyph(kind):
        paths.append(([(cx + px_ * r * GLYPH_K, cy + py_ * r * GLYPH_K) for px_, py_ in pts],
                      closed, False))
    make_shape((cx - r - 0.01, cy - r - 0.01, cx + r + 0.01, cy + r + 0.01), paths,
               fill=hexc(CAT[cat]), line="#FFFFFF", lw=0.011, name=name or ("Значок: " + kind))
    if with_badge and with_badge > 1:
        bx, by = cx + r * 0.7, cy + r * 0.7
        br = r * 0.62
        make_shape((bx - br, by - br, bx + br, by + br),
                   [(ellipse_path(bx, by, br, br, 22), True, True)],
                   fill="#FFFFFF", line=hexc(CAT[cat]), lw=0.008,
                   text=str(with_badge), size=6, bold=True, color=hexc(CAT[cat]),
                   name="Количество: %d" % with_badge)


for kind, x, y, cnt, cat in DEV:
    icon_shape(kind, x, y, R_DEV, cat, with_badge=cnt)

for kind, x, y in END_DEV:
    icon_shape(kind, x, y, R_DEV * 0.92, "media", name="Оконечное устройство: " + kind)

# ================== подписи помещений ==================
for n, nm, area, fill, pts, lx, ly in ROOMS:
    label = "%d. %s" % (n, nm)
    tw = text_w(label, 11, True)
    pw = max(tw + 0.2, 0.9)
    ph = 0.42
    cx, cy = PX(lx), PY(ly)
    rect_mm(lx - (pw / K) / 2, ly - (ph / K) / 2, lx + (pw / K) / 2, ly + (ph / K) / 2,
            "#FFFFFF", line="#CFCFD4", lw=0.008, name="Плашка %d" % n, rounding=0.06)
    make_shape((cx - pw / 2, cy + 0.015, cx + pw / 2, cy + ph / 2 - 0.02), [],
               fill=None, line=None, text=label, size=11, bold=True, color="#26262A",
               name="Название %d" % n)
    make_shape((cx - pw / 2, cy - ph / 2 + 0.02, cx + pw / 2, cy - 0.015), [],
               fill=None, line=None, text=area, size=9, color="#6B6B71",
               name="Площадь %d" % n)

# ================== заголовок ==================
make_shape((0.95, 21.15, 21.0, 22.15), [], fill=None, line=None,
           text="План 1 этажа — устройства умного дома", size=26, bold=True,
           color="#191A1E", name="Заголовок", halign=0)
make_shape((0.95, 20.6, 21.0, 21.05), [], fill=None, line=None,
           text="Коттедж 14 550 × 13 580 мм · 14 помещений · стены 420 мм · "
                "масштаб 1:40 при печати A1",
           size=11, color="#5F6066", name="Подзаголовок", halign=0)

# ================== легенда ==================
LX = 22.0
make_shape((LX, 20.35, LX + 9.5, 20.85), [], fill=None, line=None,
           text="Условные обозначения", size=14, bold=True, color="#1E1E22",
           name="Заголовок легенды", halign=0)
ly = 19.9
for kind, label, cat in LEGEND:
    cx, cy, r = LX + 0.18, ly - 0.11, 0.115
    paths = [(ellipse_path(cx, cy, r, r, 24), True, True)]
    for pts, closed, _ in glyph(kind):
        paths.append(([(cx + px_ * r * GLYPH_K, cy + py_ * r * GLYPH_K) for px_, py_ in pts],
                      closed, False))
    make_shape((cx - r - 0.01, cy - r - 0.01, cx + r + 0.01, cy + r + 0.01), paths,
               fill=hexc(CAT[cat]), line="#FFFFFF", lw=0.011, name="Значок: " + label)
    make_shape((LX + 0.38, cy - 0.11, LX + 9.4, cy + 0.11), [], fill=None, line=None,
               text=label, size=10.5, color="#2D2D32", name="Подпись: " + label, halign=0)
    ly -= 0.365

ly -= 0.34
make_shape((LX, ly - 0.30, LX + 9.4, ly + 0.02), [], fill=None, line=None,
           text="Оконечная техника (не в системе умного дома)",
           size=10.5, bold=True, color="#3A3A40", name="Подзаголовок легенды 2", halign=0)
ly -= 0.62
for kind, label, cat in LEGEND_END:
    cx, cy, r = LX + 0.18, ly - 0.11, 0.115
    paths = [(ellipse_path(cx, cy, r, r, 24), True, True)]
    for pts, closed, _ in glyph(kind):
        paths.append(([(cx + px_ * r * GLYPH_K, cy + py_ * r * GLYPH_K) for px_, py_ in pts],
                      closed, False))
    make_shape((cx - r - 0.01, cy - r - 0.01, cx + r + 0.01, cy + r + 0.01), paths,
               fill=hexc(CAT[cat]), line="#FFFFFF", lw=0.011, name="Значок: " + label)
    make_shape((LX + 0.38, cy - 0.11, LX + 9.4, cy + 0.11), [], fill=None, line=None,
               text=label, size=10.5, color="#2D2D32", name="Подпись: " + label, halign=0)
    ly -= 0.365

ly -= 0.15
make_shape((LX, ly - 0.3, LX + 9.4, ly), [], fill=None, line=None,
           text="Цифра в углу значка — сколько таких устройств в помещении.",
           size=9.5, color="#5A5A60", name="Пояснение 1", halign=0)

for i, ln in enumerate(["Номера помещений:",
                        "1–3 спальни, 4 коридор, 5 санузел, 6 WC,",
                        "7 гараж, 8 котельная, 9 прихожая,",
                        "10 WC, 11 кухня, 12 гостиная-столовая,",
                        "13–14 террасы."]):
    make_shape((LX, ly - 0.62 - i * 0.21, LX + 9.4, ly - 0.42 - i * 0.21), [], fill=None, line=None,
               text=ln, size=9.5, color="#5A5A60", name="Пояснение %d" % (i + 2), halign=0)

make_shape((0.95, 0.35, 21.0, 0.7), [], fill=None, line=None,
           text="Каждый элемент плана — отдельная фигура Visio: стены, окна, двери, мебель и значки "
                "можно двигать, перекрашивать и подписывать.",
           size=9.5, color="#7A7A80", name="Примечание", halign=0)

# ================== пакет VSDX ==================
BASE = "/usr/local/lib/python3.11/dist-packages/vsdx/media/media.vsdx"

PAGES = """<?xml version='1.0' encoding='utf-8' ?>
<Pages xmlns='http://schemas.microsoft.com/office/visio/2012/main'
 xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' xml:space='preserve'>
<Page ID='0' NameU='Page-1' Name='План 1 этажа' ViewScale='-1'
 ViewCenterX='%.4f' ViewCenterY='%.4f'>
<PageSheet LineStyle='0' FillStyle='0' TextStyle='0'>
<Cell N='PageWidth' V='%.5f' U='IN'/>
<Cell N='PageHeight' V='%.5f' U='IN'/>
<Cell N='ShdwOffsetX' V='0.1181'/>
<Cell N='ShdwOffsetY' V='-0.1181'/>
<Cell N='PageScale' V='0.03937' U='MM'/>
<Cell N='DrawingScale' V='0.03937' U='MM'/>
<Cell N='DrawingSizeType' V='3'/>
<Cell N='DrawingScaleType' V='0'/>
<Cell N='InhibitSnap' V='0'/>
<Cell N='PageLockReplace' V='0' U='BOOL'/>
<Cell N='PageLockDuplicate' V='0' U='BOOL'/>
<Cell N='UIVisibility' V='0'/>
<Cell N='ShdwType' V='0'/>
<Cell N='ShdwObliqueAngle' V='0'/>
<Cell N='ShdwScaleFactor' V='1'/>
<Cell N='DrawingResizeType' V='1'/>
<Cell N='PageShapeSplit' V='1'/>
<Cell N='PrintPageOrientation' V='2'/>
<Cell N='PaperKind' V='8'/>
<Cell N='ScaleX' V='1'/><Cell N='ScaleY' V='1'/>
<Section N='Layer'><Row IX='0'><Cell N='Name' V='Connector'/><Cell N='Color' V='255'/>
<Cell N='Status' V='0'/><Cell N='Visible' V='1'/><Cell N='Print' V='1'/><Cell N='Active' V='0'/>
<Cell N='Lock' V='0'/><Cell N='Snap' V='1'/><Cell N='Glue' V='1'/>
<Cell N='NameUniv' V='Connector'/><Cell N='ColorTrans' V='0'/></Row></Section>
</PageSheet>
<Rel r:id='rId1'/>
</Page>
</Pages>""" % (PAGE_W / 2, PAGE_H / 2, PAGE_W, PAGE_H)

PAGE1 = ("<?xml version='1.0' encoding='utf-8' ?>\n"
         "<PageContents xmlns='http://schemas.microsoft.com/office/visio/2012/main' "
         "xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' "
         "xml:space='preserve'>\n<Shapes>\n" + "\n".join(SHAPES) + "\n</Shapes>\n</PageContents>")

WINDOWS_XML = """<?xml version='1.0' encoding='utf-8' ?>
<Windows xmlns='http://schemas.microsoft.com/office/visio/2012/main' xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' ClientWidth='1600' ClientHeight='900'>
<Window ID='0' WindowType='Drawing' WindowState='1073741824' WindowLeft='-8' WindowTop='-8'
 WindowWidth='1616' WindowHeight='916' ContainerType='Page' Page='0' ViewScale='-1'
 ViewCenterX='%.4f' ViewCenterY='%.4f'/>
</Windows>""" % (PAGE_W / 2, PAGE_H / 2)

REPLACE = {"visio/pages/pages.xml": PAGES,
           "visio/pages/page1.xml": PAGE1,
           "visio/pages/_rels/page1.xml.rels": """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>""",
           "visio/windows.xml": WINDOWS_XML}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(BASE) as src, zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as dst:
    for item in src.infolist():
        if item.filename in REPLACE:
            continue
        dst.writestr(item, src.read(item.filename))
    for name, data in REPLACE.items():
        dst.writestr(name, data)

print("saved:", OUT, "shapes:", len(SHAPES))
