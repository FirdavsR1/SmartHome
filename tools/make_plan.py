# -*- coding: utf-8 -*-
"""План 1 этажа коттеджа: PNG по данным plan_data.py."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

from glyphs import glyph
from plan_data import (ROOMS, WALLS, WINDOWS, DOORS, GATE, TERRACE_LINES, FURN,
                       DEV, END_DEV, CAT, LEGEND, LEGEND_END,
                       C_WALL, C_GLASS, C_FURN, C_FURN_FILL)


def font(sz, bold=False):
    p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
         else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()


F_TITLE = font(44, True)
F_SUB = font(20)
F_ROOM = font(21, True)
F_AREA = font(17)
F_LEG = font(20)
F_LEGB = font(25, True)
F_BADGE = font(18, True)
F_NOTE = font(18)

# ---------- масштаб и холст ----------
K = 0.108            # пикселей на миллиметр плана
XMIN, YMIN = -1250, -2300
W, H = 3410, 2135
OX, OY = 95, 150


def px(x):
    return OX + (x - XMIN) * K


def py(y):
    return OY + (y - YMIN) * K


def hexc(c):
    return "#%02X%02X%02X" % c


img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)


def poly_mm(pts, fill=None, outline=None, w=1):
    d.polygon([(px(x), py(y)) for x, y in pts], fill=fill, outline=outline, width=w)


def rect_mm(x0, y0, x1, y1, fill=None, outline=None, w=1):
    ax, bx = sorted((px(x0), px(x1)))
    ay, by = sorted((py(y0), py(y1)))
    d.rectangle([ax, ay, bx, by], fill=fill, outline=outline, width=w)


def line_mm(x0, y0, x1, y1, fill, w=2):
    d.line([(px(x0), py(y0)), (px(x1), py(y1))], fill=fill, width=w)


# ---------- помещения ----------
for n, name, area, fill, pts, lx, ly in ROOMS:
    poly_mm(pts, fill=hexc(fill))

# ---------- контуры террас ----------
for a, b in TERRACE_LINES:
    line_mm(a[0], a[1], b[0], b[1], (150, 148, 138), 2)

# ---------- стены ----------
for o, pos, a, b, t in WALLS:
    if o == "v":
        rect_mm(pos - t / 2, a, pos + t / 2, b, fill=hexc(C_WALL))
    else:
        rect_mm(a, pos - t / 2, b, pos + t / 2, fill=hexc(C_WALL))

# ---------- окна ----------
for o, a, b, pos, t in WINDOWS:
    if o == "h":
        rect_mm(a, pos - t / 2, b, pos + t / 2, fill="white")
        for k in (-0.28, 0.28):
            line_mm(a, pos + t * k, b, pos + t * k, hexc(C_GLASS), 2)
        line_mm(a, pos - t / 2, a, pos + t / 2, (200, 200, 205), 1)
        line_mm(b, pos - t / 2, b, pos + t / 2, (200, 200, 205), 1)
    else:
        rect_mm(pos - t / 2, a, pos + t / 2, b, fill="white")
        for k in (-0.28, 0.28):
            line_mm(pos + t * k, a, pos + t * k, b, hexc(C_GLASS), 2)
        line_mm(pos - t / 2, a, pos + t / 2, a, (200, 200, 205), 1)
        line_mm(pos - t / 2, b, pos + t / 2, b, (200, 200, 205), 1)

# ---------- двери ----------
DOOR_LINE = (72, 73, 80)
DOOR_ARC = (150, 150, 158)
for o, s, wall, w, hinge, swing, fill in DOORS:
    if o == "h":
        rect_mm(s, wall - 235, s + w, wall + 235, fill=hexc(fill))
        j1, j2 = (s, wall), (s + w, wall)
    else:
        rect_mm(wall - 235, s, wall + 235, s + w, fill=hexc(fill))
        j1, j2 = (wall, s), (wall, s + w)
    hpt = j1 if hinge == 0 else j2
    far = j2 if hinge == 0 else j1
    tip = (hpt[0], wall + swing * w) if o == "h" else (wall + swing * w, hpt[1])
    line_mm(hpt[0], hpt[1], tip[0], tip[1], DOOR_LINE, 3)
    a0 = math.degrees(math.atan2(-(tip[1] - hpt[1]), tip[0] - hpt[0]))
    a1 = math.degrees(math.atan2(-(far[1] - hpt[1]), far[0] - hpt[0]))
    dd = a1 - a0
    while dd > 180:
        dd -= 360
    while dd < -180:
        dd += 360
    lo, hi = (a0, a0 + dd) if dd >= 0 else (a0 + dd, a0)
    d.arc([px(hpt[0]) - w * K, py(hpt[1]) - w * K, px(hpt[0]) + w * K, py(hpt[1]) + w * K],
          -hi, -lo, fill=DOOR_ARC, width=2)

# ворота гаража (сдвижные)
gx0, gx1, gy = GATE
rect_mm(gx0 - 60, gy - 120, gx1 + 60, gy + 120, fill=(226, 231, 237))
line_mm(gx0 - 60, gy - 45, gx1 + 60, gy - 45, DOOR_LINE, 3)
line_mm(gx0 - 60, gy + 45, gx1 + 60, gy + 45, DOOR_LINE, 2)

# ---------- мебель ----------
for item in FURN:
    if item[0] == "rect":
        _, x0, y0, x1, y1 = item
        rect_mm(x0, y0, x1, y1, fill=hexc(C_FURN_FILL), outline=hexc(C_FURN), w=2)
    elif item[0] == "line":
        _, x0, y0, x1, y1 = item
        line_mm(x0, y0, x1, y1, hexc(C_FURN), 2)
    else:
        _, cx, cy, rx, ry = item
        d.ellipse([px(cx - rx), py(cy - ry), px(cx + rx), py(cy + ry)],
                  fill=hexc(C_FURN_FILL), outline=hexc(C_FURN), width=2)

# ---------- значки устройств ----------
R_ICON = 15
GLYPH_K = 0.66


def draw_glyph(kind, cx, cy, r, test):
    for pts, closed, _ in glyph(kind):
        p = [(cx + x * r * GLP, cy - y * r * GLP) for x, y in pts]
        if closed:
            d.polygon(p, outline=test, width=2)
        else:
            d.line(p, fill=test, width=2)


GLP = GLYPH_K


def draw_icon(kind, ux, uy, count=1, cat="net"):
    cx, cy = px(ux), py(uy)
    r = R_ICON
    d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill="white")
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CAT[cat], outline="white", width=2)
    draw_glyph(kind, cx, cy, r, "white")
    if count > 1:
        bx, by = cx + r - 2, cy - r + 2
        d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill="white", outline=CAT[cat], width=2)
        t = str(count)
        bb = d.textbbox((0, 0), t, font=F_BADGE)
        d.text((bx - (bb[2] - bb[0]) / 2, by - (bb[3] - bb[1]) / 2 - bb[1]), t,
               font=F_BADGE, fill=CAT[cat])


for kind, x, y, cnt, cat in DEV:
    draw_icon(kind, x, y, cnt, cat)
for kind, x, y in END_DEV:
    draw_icon(kind, x, y, 1, "media")

# ---------- подписи помещений ----------
def room_label(n, name, area, lx, ly):
    cx, cy = px(lx), py(ly)
    t1 = "%d. %s" % (n, name)
    b1 = d.textbbox((0, 0), t1, font=F_ROOM)
    b2 = d.textbbox((0, 0), area, font=F_AREA)
    wmax = max(b1[2] - b1[0], b2[2] - b2[0]) + 24
    hgt = 48
    d.rounded_rectangle([cx - wmax / 2, cy - hgt / 2, cx + wmax / 2, cy + hgt / 2],
                        radius=8, fill=(255, 255, 255), outline=(205, 205, 208), width=2)
    d.text((cx - (b1[2] - b1[0]) / 2, cy - 19 - b1[1]), t1, font=F_ROOM, fill=(35, 35, 38))
    d.text((cx - (b2[2] - b2[0]) / 2, cy + 2 - b2[1]), area, font=F_AREA, fill=(105, 105, 112))


for n, name, area, fill, pts, lx, ly in ROOMS:
    room_label(n, name, area, lx, ly)

# ---------- заголовок ----------
d.text((95, 34), "План 1 этажа — устройства умного дома", font=F_TITLE, fill=(25, 26, 30))
d.text((97, 92), "Коттедж 14 550 × 13 580 мм · 14 помещений · стены 420 мм · "
                 "тёмные значки — оконечная техника", font=F_SUB, fill=(95, 96, 102))

# ---------- легенда ----------
LX = 2400
d.text((LX, 150), "Условные обозначения", font=F_LEGB, fill=(30, 30, 34))
y = 205
for kind, name, cat in LEGEND:
    cx, cy = LX + 22, y + 15
    r = 16
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CAT[cat], outline="white", width=2)
    draw_glyph(kind, cx, cy, r, "white")
    d.text((LX + 54, cy - 12), name, font=F_LEG, fill=(45, 45, 50))
    y += 52

y += 6
d.text((LX, y), "Оконечная техника", font=font(22, True), fill=(55, 55, 60))
y += 44
for kind, name, cat in LEGEND_END:
    cx, cy = LX + 22, y + 15
    r = 16
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CAT[cat], outline="white", width=2)
    draw_glyph(kind, cx, cy, r, "white")
    d.text((LX + 54, cy - 12), name, font=F_LEG, fill=(45, 45, 50))
    y += 52

d.text((LX, y + 16), "Цифра в углу значка — количество", font=F_NOTE, fill=(90, 90, 96))
d.text((LX, y + 44), "таких устройств в помещении.", font=F_NOTE, fill=(90, 90, 96))
notes = ["Номера помещений:",
         "1–3 спальни, 4 коридор, 5 санузел,",
         "6 WC, 7 гараж, 8 котельная, 9 прихожая,",
         "10 WC, 11 кухня, 12 гостиная-столовая,",
         "13 зимний сад, 14 терраса."]
for i, ln in enumerate(notes):
    d.text((LX, y + 92 + i * 26), ln, font=F_NOTE, fill=(90, 90, 96))

img.save("/home/user/SmartHome/output/План_1_этажа_Умный_дом.png")
print("saved", img.size)
