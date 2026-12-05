# -*- coding: utf-8 -*-
"""Генерация Visio-схемы (.vsdx) плана 1 этажа с устройствами умного дома.

Каждый элемент (стена, окно, дверь, мебель, значок устройства, подпись) —
отдельная фигура Visio, поэтому всё можно выделять, двигать и править вручную.
Геометрия берётся из plan_data.py (те же данные, что и у PNG).
"""
import math
import os
import zipfile
from xml.sax.saxutils import escape

from PIL import ImageFont

from plan_data import (ROOMS, WALLS, WALL_T, WINDOWS_H, WINDOWS_V, GLASS_H, DOORS,
                       TERRACE_LINES, FURN, DEV, CAT, LEGEND)

OUT = "/home/user/SmartHome/output/План_1_этажа_Умный_дом.vsdx"

# ---------- система координат ----------
S = 0.021021          # дюймов на единицу плана (≈ 1:50 на A2)
X0 = 1.55             # левый край дома на листе, дюймы
Y0 = 1.3              # низ дома (y = 700), дюймы
PAGE_W, PAGE_H = 23.3858, 16.5354   # A2 альбомный (594 × 420 мм)

R_DEV = 5.0           # радиус значка устройства, единицы плана
GLYPH_K = 0.62        # размер пиктограммы относительно значка

_FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def PX(x):
    return X0 + (x - 180) * S


def PY(y):
    return Y0 + (700 - y) * S


def hexc(c):
    return c if isinstance(c, str) else "#%02X%02X%02X" % c


def text_w(text, pt, bold=False):
    """Ширина строки в дюймах."""
    try:
        f = ImageFont.truetype(_FONT_B if bold else _FONT_R, 100)
        return f.getlength(text) / 100 * pt / 72
    except Exception:
        return 0.075 * len(text) * pt / 11


# ---------- пути ----------
def rect_path(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def ellipse_path(cx, cy, rx, ry=None, n=24):
    ry = rx if ry is None else ry
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n))
            for i in range(n + 1)]


def arc_path(cx, cy, r, a0, a1, n=14):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---------- глифы устройств (единичный квадрат, y вверх) ----------
def _r(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def _c(cx, cy, r, n=18):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n))
            for i in range(n + 1)]


def _a(cx, cy, r, a0, a1, n=10):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _l(x0, y0, x1, y1):
    return [(x0, y0), (x1, y1)]


def glyph(kind):
    """Список путей: (точки, замкнут, заливать)."""
    if kind == "camera":
        return [(_r(-0.72, -0.45, 0.72, 0.45), True, False),
                (_c(0, 0, 0.25), True, False),
                (_l(0.5, -0.45, 1.0, -1.0), False, False)]
    if kind == "tablet":
        return [(_r(-0.5, -0.72, 0.5, 0.72), True, False),
                (_l(-0.29, -0.45, 0.29, -0.45), False, False)]
    if kind == "server":
        return [(_r(-0.54, -0.72, 0.54, 0.72), True, False),
                (_l(-0.33, 0.32, 0.33, 0.32), False, False),
                (_l(-0.33, 0, 0.33, 0), False, False),
                (_l(-0.33, -0.32, 0.33, -0.32), False, False)]
    if kind == "router":
        return [(_r(-0.72, -0.07, 0.72, 0.58), True, False),
                (_l(-0.36, 0.58, -0.36, 1.0), False, False),
                (_l(0.36, 0.58, 0.36, 1.0), False, False)]
    if kind == "hub":
        return [(_r(-0.58, -0.58, 0.58, 0.58), True, False),
                (_c(0, 0, 0.2), True, False)]
    if kind == "ap":
        return [(_a(0, 0.32, 0.79, 180, 360), False, False),
                (_l(-0.72, -0.32, 0.72, -0.32), False, False),
                (_a(0, 0.32, 0.4, 180, 360), False, False)]
    if kind == "sensor":
        return [(_r(-0.58, -0.58, 0.36, 0.58), True, False),
                (_a(0.36, 0.29, 0.58, 250, 110), False, False),
                (_a(0.36, -0.36, 0.58, 110, 250), False, False)]
    if kind == "lamp":
        return [(_c(0, 0.24, 0.6), True, False),
                (_l(-0.3, -0.42, 0.3, -0.42), False, False),
                (_l(-0.22, -0.72, 0.22, -0.72), False, False)]
    if kind == "thermo":
        return [(_c(0, 0, 0.62), True, False),
                (_l(0, -0.36, 0.26, 0.26), False, False)]
    if kind == "water":
        return [([(0, 0.95), (0.68, 0.0), (0.4, -0.55), (0, -0.75), (-0.4, -0.55), (-0.68, 0.0), (0, 0.95)],
                 True, False)]
    if kind == "fire":
        return [([(0, 0.98), (0.54, 0.1), (0.78, -0.5), (0, -0.78), (-0.78, -0.5), (-0.4, -0.2), (0, 0.98)],
                 True, False),
                (_l(0, -0.1, 0, 0.5), False, False)]
    if kind == "lock":
        return [(_r(-0.62, -0.62, 0.62, 0.12), True, False),
                (_a(0, 0.12, 0.44, 0, 180), False, False)]
    if kind == "mic":
        return [(_r(-0.34, -0.55, 0.34, 0.32), True, False),
                (_a(0, -0.55, 0.34, 180, 360), False, False),
                (_a(0, 0.05, 0.72, 200, 340), False, False),
                (_l(0, -0.9, 0, -1.02), False, False)]
    if kind == "socket":
        return [(_r(-0.68, -0.68, 0.68, 0.68), True, False),
                (_l(-0.24, -0.16, -0.24, 0.16), False, False),
                (_l(0.24, -0.16, 0.24, 0.16), False, False)]
    if kind == "kitchen":
        return [(_a(-0.2, -0.25, 0.6, 180, 360), False, False),
                (_l(-0.8, -0.25, -0.8, 0.56), False, False),
                (_l(-0.8, 0.56, 0.6, 0.56), False, False),
                (_l(0.4, -0.25, 0.6, -0.5), False, False)]
    return []


# ---------- сборка фигур ----------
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
        body = "".join(cells) + "".join(geo)
        SHAPES.append('<Shape ID="%d" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0" '
                      'NameU="Shape.%d" Name="%s">%s</Shape>'
                      % (sid, sid, escape(name), body))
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
            '<Cell N="Font" V="%s"/><Cell N="Color" V="%s"/>'
            '<Cell N="Size" V="%.5f"/><Cell N="Style" V="%d"/>'
            '</Row></Section>'
            % ("Calibri", color, size / 72.0, 1 if bold else 0))
    para = ('<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="%d"/>'
            '<Cell N="IndFirst" V="0"/><Cell N="IndLeft" V="0"/><Cell N="IndRight" V="0"/>'
            '<Cell N="SpLine" V="-1.2"/><Cell N="SpBefore" V="0"/><Cell N="SpAfter" V="0"/>'
            '</Row></Section>' % halign)

    SHAPES.append('<Shape ID="%d" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0" '
                  'NameU="Shape.%d" Name="%s">%s%s%s%s<Text>%s</Text></Shape>'
                  % (sid, sid, escape(name),
                     "".join(cells), char, para, "".join(geo), escape(text)))


def rect_shape(x0, y0, x1, y1, fill, line=None, lw=0.006, name="Прямоугольник", rounding=0.0):
    bx0, by0, bx1, by1 = PX(x0), PY(y1), PX(x1), PY(y0)
    make_shape((bx0, by0, bx1, by1), [(rect_path(bx0, by0, bx1, by1), True, True)],
               fill=fill, line=line, lw=lw, name=name, rounding=rounding)


def line_shape(x0, y0, x1, y1, color, lw=0.006, name="Линия"):
    ax, ay, bx, by = PX(x0), PY(y0), PX(x1), PY(y1)
    pad = 0.006
    make_shape((min(ax, bx) - pad, min(ay, by) - pad, max(ax, bx) + pad, max(ay, by) + pad),
               [([(ax, ay), (bx, by)], False, False)], fill=None, line=color, lw=lw, name=name)


def text_shape(cx, cy, w, h, text, size=11, bold=False, color="#202020", name="Надпись"):
    x, y = PX(cx), PY(cy)
    make_shape((x - w / 2, y - h / 2, x + w / 2, y + h / 2), [],
               fill=None, line=None, text=text, size=size, bold=bold, color=color, name=name)


# ================== 1. заливка помещений ==================
for n, (x0, y0, x1, y1, fill, nm, area, lx, ly) in ROOMS.items():
    rect_shape(x0, y0, x1, y1, hexc(fill), name="Помещение %d" % n)

# ================== 2. стены ==================
for i, ((xa, ya), (xb, yb)) in enumerate(WALLS):
    if abs(ya - yb) < 0.01:
        rect_shape(min(xa, xb), ya - WALL_T / 2, max(xa, xb), ya + WALL_T / 2,
                   "#343840", name="Стена %d" % (i + 1))
    else:
        rect_shape(xa - WALL_T / 2, min(ya, yb), xa + WALL_T / 2, max(ya, yb),
                   "#343840", name="Стена %d" % (i + 1))

# ================== 3. контур террас ==================
for i, ((xa, ya), (xb, yb)) in enumerate(TERRACE_LINES):
    line_shape(xa, ya, xb, yb, "#96948A", lw=0.02, name="Контур террасы %d" % (i + 1))

# ================== 4. окна и остекление ==================
for i, (xa, xb, y) in enumerate(WINDOWS_H):
    rect_shape(xa, y - 2.35, xb, y + 2.35, "#FFFFFF", name="Окно %d" % (i + 1))
    line_shape(xa, y - 1.35, xb, y - 1.35, "#7896B9", lw=0.006, name="Стекло %d.1" % (i + 1))
    line_shape(xa, y + 1.35, xb, y + 1.35, "#7896B9", lw=0.006, name="Стекло %d.2" % (i + 1))

for i, (ya, yb, x) in enumerate(WINDOWS_V):
    rect_shape(x - 2.35, ya, x + 2.35, yb, "#FFFFFF", name="Окно В%d" % (i + 1))
    line_shape(x - 1.35, ya, x - 1.35, yb, "#7896B9", lw=0.006, name="Стекло В%d.1" % (i + 1))
    line_shape(x + 1.35, ya, x + 1.35, yb, "#7896B9", lw=0.006, name="Стекло В%d.2" % (i + 1))

for i, (xa, xb, y) in enumerate(GLASS_H):
    rect_shape(xa, y - 2.7, xb, y + 2.7, "#FFFFFF", name="Остекление %d" % (i + 1))
    line_shape(xa, y - 1.7, xb, y - 1.7, "#7896B9", lw=0.01, name="Стекло П%d.1" % (i + 1))
    line_shape(xa, y + 1.7, xb, y + 1.7, "#7896B9", lw=0.01, name="Стекло П%d.2" % (i + 1))

# ================== 5. двери ==================
DOOR_LINE = "#5F5F66"
DOOR_ARC = "#9A9AA2"
for i, (orient, a, b, w, fill, flag) in enumerate(DOORS):
    if orient == "h":
        x, y = a, b
        rect_shape(x, y - WALL_T / 2 - 1, x + w, y + WALL_T / 2 + 1, hexc(fill),
                   name="Проём двери %d" % (i + 1))
        if flag:      # полотно вверх (y − w), дуга 90…0
            line_shape(x, y, x, y - w, DOOR_LINE, lw=0.011, name="Полотно двери %d" % (i + 1))
            pts = arc_path(x, y, w, 90, 0)
        else:         # полотно вниз (y + w), дуга 0…−90
            line_shape(x, y, x, y + w, DOOR_LINE, lw=0.011, name="Полотно двери %d" % (i + 1))
            pts = arc_path(x, y, w, 0, -90)
    else:
        y, x = a, b
        rect_shape(x - WALL_T / 2 - 1, y, x + WALL_T / 2 + 1, y + w, hexc(fill),
                   name="Проём двери %d" % (i + 1))
        if flag:      # полотно вправо (x + w), дуга 0…−90
            line_shape(x, y, x + w, y, DOOR_LINE, lw=0.011, name="Полотно двери %d" % (i + 1))
            pts = arc_path(x, y, w, 0, -90)
        else:         # полотно вверх, дуга −90…−180
            line_shape(x, y, x, y + w, DOOR_LINE, lw=0.011, name="Полотно двери %d" % (i + 1))
            pts = arc_path(x, y, w, -90, -180)

    pts = [(PX(px_), PY(py_)) for px_, py_ in pts]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    make_shape((min(xs), min(ys), max(xs), max(ys)), [(pts, False, False)],
               fill=None, line=DOOR_ARC, lw=0.006, name="Дуга двери %d" % (i + 1))

# ================== 6. мебель ==================
FURN_FILL = "#EEECE7"
FURN_LINE = "#B0B0B0"
for i, item in enumerate(FURN):
    if item[0] == "rect":
        _, x0, y0, x1, y1 = item
        rect_shape(x0, y0, x1, y1, FURN_FILL, line=FURN_LINE, lw=0.006,
                   name="Мебель %d" % (i + 1))
    elif item[0] == "line":
        _, x0, y0, x1, y1 = item
        line_shape(x0, y0, x1, y1, FURN_LINE, lw=0.006, name="Мебель %d" % (i + 1))
    else:
        _, cx, cy, rx, ry = item
        make_shape((PX(cx - rx), PY(cy + ry), PX(cx + rx), PY(cy - ry)),
                   [(ellipse_path(PX(cx), PY(cy), rx * S, ry * S), True, True)],
                   fill=FURN_FILL, line=FURN_LINE, lw=0.006,
                   name="Мебель %d" % (i + 1))

# ================== 6б. сдвижные ворота гаража ==================
rect_shape(205, 645 - 6, 300, 645 + 6, "#E3E7EC", name="Проём ворот гаража")
line_shape(205, 642, 300, 642, DOOR_LINE, lw=0.011, name="Полотно ворот гаража")
line_shape(205, 648, 300, 648, DOOR_LINE, lw=0.007, name="Направляющая ворот")

# ================== 7. устройства ==================
for i, (kind, ux, uy, cnt, cat) in enumerate(DEV):
    cx, cy, r = PX(ux), PY(uy), R_DEV * S
    paths = [(ellipse_path(cx, cy, r, r, 28), True, True)]
    for pts, closed, _ in glyph(kind):
        paths.append(([(cx + px_ * r * GLYPH_K, cy + py_ * r * GLYPH_K) for px_, py_ in pts],
                      closed, False))
    make_shape((cx - r - 0.01, cy - r - 0.01, cx + r + 0.01, cy + r + 0.01), paths,
               fill=hexc(CAT[cat]), line="#FFFFFF", lw=0.012, name="Устройство %d: %s" % (i + 1, kind))
    if cnt > 1:
        bx, by = cx + r * 0.72, cy + r * 0.72
        br = 3.6 * S
        make_shape((bx - br, by - br, bx + br, by + br),
                   [(ellipse_path(bx, by, br, br, 20), True, True)],
                   fill="#FFFFFF", line=hexc(CAT[cat]), lw=0.008,
                   text=str(cnt), size=7.5, bold=True, color=hexc(CAT[cat]),
                   name="Количество %d" % cnt)

# ================== 8. подписи помещений ==================
for n, (x0, y0, x1, y1, fill, nm, area, lx, ly) in ROOMS.items():
    label = "%d. %s" % (n, nm)
    tw = text_w(label, 10.5, True)
    pw = max(tw + 0.16, 0.62)          # ширина плашки
    ph = 0.36
    cx, cy = PX(lx), PY(ly)
    make_shape((cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2),
               [(rect_path(cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2), True, True)],
               fill="#FFFFFF", line="#CDCDD2", lw=0.008, name="Плашка %d" % n, rounding=0.06)
    make_shape((cx - pw / 2, cy + ph / 2 - 0.215, cx + pw / 2, cy + ph / 2 - 0.005), [],
               fill=None, line=None, text=label, size=10.5, bold=True, color="#232326",
               name="Название %d" % n)
    make_shape((cx - pw / 2, cy - ph / 2 + 0.005, cx + pw / 2, cy - ph / 2 + 0.165), [],
               fill=None, line=None, text=area, size=8.5, color="#69696E",
               name="Площадь %d" % n)

# ================== 9. заголовок ==================
make_shape((1.55, 15.55, 17.0, 16.15), [], fill=None, line=None,
           text="План 1 этажа — устройства умного дома", size=23, bold=True, color="#191A1E",
           name="Заголовок", halign=0)
make_shape((1.55, 15.15, 17.0, 15.5), [], fill=None, line=None,
           text="Коттедж 14 550 × 13 580 мм · 14 помещений · управление ИИ-агентом Claude, "
                "голос — локальные микрофоны и колонки в каждой комнате",
           size=10.5, color="#5F6066", name="Подзаголовок", halign=0)

# ================== 10. легенда ==================
LX = 17.2
make_shape((LX, 14.55, LX + 4.9, 15.0), [], fill=None, line=None,
           text="Условные обозначения", size=13, bold=True, color="#1E1E22",
           name="Заголовок легенды", halign=0)
ly = 14.15
for kind, label, cat in LEGEND:
    cx, cy, r = LX + 0.16, ly - 0.1, 0.105
    paths = [(ellipse_path(cx, cy, r, r, 24), True, True)]
    for pts, closed, _ in glyph(kind):
        paths.append(([(cx + px_ * r * GLYPH_K, cy + py_ * r * GLYPH_K) for px_, py_ in pts],
                      closed, False))
    make_shape((cx - r - 0.01, cy - r - 0.01, cx + r + 0.01, cy + r + 0.01), paths,
               fill=hexc(CAT[cat]), line="#FFFFFF", lw=0.012, name="Значок: %s" % label)
    make_shape((LX + 0.34, cy - 0.1, LX + 4.9, cy + 0.1), [], fill=None, line=None,
               text=label, size=10, color="#2D2D32", name="Подпись: %s" % label, halign=0)
    ly -= 0.36

make_shape((LX, 8.45, LX + 4.9, 8.85), [], fill=None, line=None,
           text="Цифра в углу значка — сколько таких устройств в помещении.",
           size=9.5, color="#5A5A60", name="Пояснение 1", halign=0)
for i, ln in enumerate(["Номера комнат:", "1–3 спальни, 4 коридор, 5 санузел, 6 WC,",
                        "7 гараж, 8 котельная, 9 прихожая, 10 WC,",
                        "11 кухня, 12 гостиная-столовая, 13–14 террасы."]):
    make_shape((LX, 7.95 - i * 0.22, LX + 4.9, 8.17 - i * 0.22), [], fill=None, line=None,
               text=ln, size=9.5, color="#5A5A60", name="Комнаты %d" % (i + 1), halign=0)

# ================== пакет VSDX ==================
# За основу берётся настоящий файл Visio (шаблон из пакета vsdx): из него
# сохраняются document.xml со стилями, masters, windows.xml, docProps и типы
# содержимого — заменяются только страницы.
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
<Cell N='PaperKind' V='66'/>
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

WINDOWS = """<?xml version='1.0' encoding='utf-8' ?>
<Windows xmlns='http://schemas.microsoft.com/office/visio/2012/main' xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' ClientWidth='1600' ClientHeight='900'>
<Window ID='0' WindowType='Drawing' WindowState='1073741824' WindowLeft='-8' WindowTop='-8'
 WindowWidth='1616' WindowHeight='916' ContainerType='Page' Page='0' ViewScale='-1'
 ViewCenterX='%.4f' ViewCenterY='%.4f'/>
</Windows>""" % (PAGE_W / 2, PAGE_H / 2)

REPLACE = {"visio/pages/pages.xml": PAGES,
           "visio/pages/page1.xml": PAGE1,
           "visio/pages/_rels/page1.xml.rels": """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>""",
           "visio/windows.xml": WINDOWS}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(BASE) as src, zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as dst:
    for item in src.infolist():
        if item.filename in REPLACE:
            continue
        dst.writestr(item, src.read(item.filename))
    for name, data in REPLACE.items():
        dst.writestr(name, data)

print("saved:", OUT, "shapes:", len(SHAPES))
