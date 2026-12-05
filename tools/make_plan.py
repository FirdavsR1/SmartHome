# -*- coding: utf-8 -*-
"""План 1 этажа: мебель, двери, иконки устройств умного дома (без букв)."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

# ---------- шрифты ----------
def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()

F_TITLE = font(46, True)
F_SUB = font(22)
F_ROOM = font(21, True)
F_AREA = font(17)
F_LEG = font(21)
F_LEGB = font(24, True)
F_NUM = font(15, True)
F_BADGE = font(19, True)
F_NOTE = font(20)

# ---------- геометрия (единицы: пиксели исходного плана 1000x785) ----------
K = 3.0            # масштаб
OX, OY = -470, 150  # смещение плана на холсте
W, H = 3450, 2300

BLDG = (180, 120, 725, 700)

WALL_T = 7          # толщина стены в исходных единицах
COL_WALL = (52, 56, 66)
COL_FILL = (247, 243, 235)
COL_FILL_WET = (231, 239, 245)
COL_FILL_TECH = (238, 233, 224)
COL_FILL_GAR = (227, 231, 236)
COL_TERR = (236, 230, 216)
COL_FURN = (176, 176, 176)
COL_FURN_FILL = (238, 236, 231)

def px(x):
    return OX + x * K

def py(y):
    return OY + y * K

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def rect(x0, y0, x1, y1, fill=None, outline=None, w=1, radius=0):
    box = [px(x0), py(y0), px(x1), py(y1)]
    if radius:
        d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=w)
    else:
        d.rectangle(box, fill=fill, outline=outline, width=w)

def line(x0, y0, x1, y1, fill=COL_FURN, w=2):
    d.line([px(x0), py(y0), px(x1), py(y1)], fill=fill, width=w)

def circle(cx, cy, r, fill=None, outline=None, w=2):
    d.ellipse([px(cx) - r * K, py(cy) - r * K, px(cx) + r * K, py(cy) + r * K], fill=fill, outline=outline, width=w)

# ---------- заливка помещений ----------
ROOMS = {
    1:  (180, 120, 330, 285, COL_FILL, "Спальня", "13,92 м²", 255, 205),
    2:  (180, 285, 330, 425, COL_FILL, "Спальня", "12,0 м²", 255, 360),
    3:  (330, 120, 500, 285, COL_FILL, "Спальня", "16,29 м²", 415, 205),
    4:  (330, 285, 415, 480, COL_FILL_WET, "Коридор", "7,84 м²", 372, 322),
    5:  (415, 285, 500, 390, COL_FILL_WET, "Санузел", "5,96 м²", 452, 348),
    6:  (415, 390, 500, 480, COL_FILL_WET, "WC", "4,6 м²", 455, 435),
    7:  (180, 425, 330, 645, COL_FILL_GAR, "Гараж", "20,28 м²", 250, 600),
    8:  (330, 480, 430, 645, COL_FILL_TECH, "Котельная", "5,4 м²", 378, 600),
    9:  (430, 480, 500, 645, COL_FILL_WET, "Прихожая", "5,0 м²", 465, 575),
    10: (500, 480, 560, 645, COL_FILL_WET, "WC", "3,56 м²", 530, 575),
    11: (560, 480, 725, 645, COL_FILL, "Кухня", "15,6 м²", 640, 585),
    12: (500, 205, 725, 480, COL_FILL, "Гостиная-столовая", "31,65 м²", 600, 340),
    13: (560, 55, 900, 205, COL_TERR, "Терраса", "44,2 м²", 760, 130),
    14: (330, 645, 725, 700, COL_TERR, "Терраса", "21,12 м²", 520, 672),
}


for n, (x0, y0, x1, y1, fill, _, _, _, _) in ROOMS.items():
    rect(x0, y0, x1, y1, fill=fill)

# ---------- стены ----------
WALLS = [
    # наружные
    ((180, 120), (500, 120)), ((500, 120), (500, 205)), ((500, 205), (725, 205)),
    ((725, 205), (725, 645)), ((725, 645), (180, 645)), ((180, 645), (180, 120)),
    # горизонтальные внутренние
    ((180, 285), (500, 285)), ((415, 390), (500, 390)),
    ((180, 425), (330, 425)),
    ((330, 480), (725, 480)),
    # вертикальные внутренние
    ((330, 120), (330, 480)), ((415, 285), (415, 480)), ((500, 285), (500, 480)),
    ((430, 480), (430, 645)), ((500, 480), (500, 645)), ((560, 480), (560, 645)),
]

def wall(seg):
    (x0, y0), (x1, y1) = seg
    d.line([px(x0), py(y0), px(x1), py(y1)], fill=COL_WALL, width=WALL_T)

for w in WALLS:
    wall(w)

# терраса — тонкий контур
for seg in [((560, 55), (900, 55)), ((900, 55), (900, 205)), ((330, 700), (725, 700))]:
    d.line([px(seg[0][0]), py(seg[0][1]), px(seg[1][0]), py(seg[1][1])], fill=(150, 148, 138), width=3)

# ---------- окна ----------
def window_h(xa, xb, y, fill):
    rect(xa, y - WALL_T / 2 / 2.6, xb, y + WALL_T / 2 / 2.6, fill="white")
    d.rectangle([px(xa), py(y) - 7, px(xb), py(y) + 7], fill="white")
    d.line([(px(xa), py(y) - 4), (px(xb), py(y) - 4)], fill=(120, 150, 185), width=2)
    d.line([(px(xa), py(y) + 4), (px(xb), py(y) + 4)], fill=(120, 150, 185), width=2)

def window_v(ya, yb, x):
    d.rectangle([px(x) - 7, py(ya), px(x) + 7, py(yb)], fill="white")
    d.line([(px(x) - 4, py(ya)), (px(x) - 4, py(yb))], fill=(120, 150, 185), width=2)
    d.line([(px(x) + 4, py(ya)), (px(x) + 4, py(yb))], fill=(120, 150, 185), width=2)

def glass_h(xa, xb, y):
    d.rectangle([px(xa), py(y) - 8, px(xb), py(y) + 8], fill="white")
    d.line([(px(xa), py(y) - 5), (px(xb), py(y) - 5)], fill=(120, 150, 185), width=3)
    d.line([(px(xa), py(y) + 5), (px(xb), py(y) + 5)], fill=(120, 150, 185), width=3)

def glass_v(ya, yb, x):
    d.rectangle([px(x) - 8, py(ya), px(x) + 8, py(yb)], fill="white")
    d.line([(px(x) - 5, py(ya)), (px(x) - 5, py(yb))], fill=(120, 150, 185), width=3)
    d.line([(px(x) + 5, py(ya)), (px(x) + 5, py(yb))], fill=(120, 150, 185), width=3)

# спальни 1 и 3 — окна по верхней стене, спальни 1 и 2 — по левой
window_h(205, 250, 120, COL_FILL)
window_h(258, 305, 120, COL_FILL)
window_h(350, 400, 120, COL_FILL)
window_h(410, 465, 120, COL_FILL)
window_v(150, 195, 180)
window_v(215, 260, 180)
window_v(310, 355, 180)
window_v(200, 245, 725)
window_v(300, 345, 725)
window_v(390, 435, 725)
window_v(500, 545, 725)
window_v(560, 605, 725)
# панорамное остекление гостиной на террасу
glass_h(520, 610, 205)
glass_h(620, 715, 205)
# дверь кухни на нижнюю террасу
glass_h(600, 680, 645)

# ---------- двери ----------
def door_h(x, y, w, fill, swing_up=True):
    """дверь в горизонтальной стене; x — начало проёма"""
    d.rectangle([px(x), py(y) - WALL_T // 2 - 1, px(x + w), py(y) + WALL_T // 2 + 1], fill=fill)
    # полотно
    if swing_up:
        d.line([(px(x), py(y)), (px(x), py(y - w))], fill=(90, 90, 95), width=3)
        d.arc([px(x) - w * K, py(y) - w * K, px(x) + w * K, py(y) + w * K], 270, 360, fill=(150, 150, 155), width=2)
    else:
        d.line([(px(x), py(y)), (px(x), py(y + w))], fill=(90, 90, 95), width=3)
        d.arc([px(x) - w * K, py(y) - w * K, px(x) + w * K, py(y) + w * K], 0, 90, fill=(150, 150, 155), width=2)

def door_v(x, y, w, fill, swing_right=True):
    d.rectangle([px(x) - WALL_T // 2 - 1, py(y), px(x) + WALL_T // 2 + 1, py(y + w)], fill=fill)
    if swing_right:
        d.line([(px(x), py(y)), (px(x + w), py(y))], fill=(90, 90, 95), width=3)
        d.arc([px(x) - w * K, py(y) - w * K, px(x) + w * K, py(y) + w * K], 0, 90, fill=(150, 150, 155), width=2)
    else:
        d.line([(px(x), py(y)), (px(x), py(y + w))], fill=(90, 90, 95), width=3)
        d.arc([px(x) - w * K, py(y) - w * K, px(x) + w * K, py(y) + w * K], 90, 180, fill=(150, 150, 155), width=2)

door_h(345, 285, 32, COL_FILL, True)      # спальня 3 -> коридор
door_v(330, 300, 34, COL_FILL_WET, True)    # спальня 1 -> коридор
door_v(330, 350, 34, COL_FILL_WET, True)    # спальня 2 -> коридор
door_h(430, 285, 30, COL_FILL_WET, False)   # коридор -> санузел 5
door_v(415, 430, 30, COL_FILL_WET, True)    # WC 6 -> коридор
door_h(340, 480, 36, COL_FILL_TECH, True)   # коридор -> котельная
door_v(430, 500, 30, COL_FILL_WET, True)    # котельная -> прихожая
door_v(500, 515, 30, COL_FILL_WET, True)    # прихожая -> WC 10
door_v(560, 505, 40, COL_FILL, True)        # прихожая -> кухня
door_h(640, 480, 45, COL_FILL, False)       # кухня -> гостиная
door_h(452, 645, 42, COL_FILL_WET, False)   # входная дверь -> прихожая
door_h(452, 480, 36, COL_FILL_WET, True)    # прихожая -> коридор
# ворота гаража — сдвижные (без дуги)
d.rectangle([px(205), py(645) - 6, px(300), py(645) + 6], fill=COL_FILL_GAR)
d.line([(px(205), py(645) - 3), (px(300), py(645) - 3)], fill=(90, 90, 95), width=3)
d.line([(px(205), py(645) + 3), (px(300), py(645) + 3)], fill=(90, 90, 95), width=2)
door_h(212, 425, 40, COL_FILL_GAR, True)    # гараж -> спальня 2 (тех. дверь)

# ---------- мебель ----------
def bed(x, y, w, h, wide=True):
    rect(x, y, x + w, y + h, fill=COL_FURN_FILL, outline=COL_FURN, w=2)
    rect(x + 2, y + 2, x + w - 2, y + h * 0.22, fill=(228, 226, 220), outline=COL_FURN, w=1)  # подушки
    if wide:
        line(x + w / 2, y + 2, x + w / 2, y + h * 0.22)
    line(x + 2, y + h * 0.55, x + w - 2, y + h * 0.55)  # одеяло

def nightstand(x, y):
    rect(x, y, x + 12, y + 12, fill=COL_FURN_FILL, outline=COL_FURN, w=1)

def wardrobe(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(240, 238, 232), outline=COL_FURN, w=2)
    line(x, y + h / 2, x + w, y + h / 2)
    for i in range(1, 4):
        line(x + i * w / 4, y, x + i * w / 4, y + h)

def sofa(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(236, 233, 226), outline=COL_FURN, w=2)
    rect(x + 3, y + 3, x + w - 3, y + h - 3, fill=None, outline=COL_FURN, w=1)
    n = max(2, int(w / 22))
    for i in range(1, n):
        line(x + i * w / n, y + 3, x + i * w / n, y + h - 3)

def table(x, y, w, h, chairs=0):
    rect(x, y, x + w, y + h, fill=COL_FURN_FILL, outline=COL_FURN, w=2)
    if chairs:
        cw = 11
        step = w / chairs
        for i in range(chairs):
            cx = x + step * (i + 0.5)
            rect(cx - cw / 2, y - cw - 2, cx + cw / 2, y - 2, fill=None, outline=COL_FURN, w=1)
            rect(cx - cw / 2, y + h + 2, cx + cw / 2, y + h + cw + 2, fill=None, outline=COL_FURN, w=1)

def armchair(x, y, s=22):
    rect(x, y, x + s, y + s, fill=(236, 233, 226), outline=COL_FURN, w=2)
    rect(x + 4, y + 4, x + s - 4, y + s - 4, fill=None, outline=COL_FURN, w=1)

def counter(x, y, w, h, divisions=3, cooktop=False, sink=False):
    rect(x, y, x + w, y + h, fill=(242, 240, 235), outline=COL_FURN, w=2)
    for i in range(1, divisions):
        if w > h:
            line(x + i * w / divisions, y, x + i * w / divisions, y + h)
        else:
            line(x, y + i * h / divisions, x + w, y + i * h / divisions)
    if cooktop:
        cx, cy = x + w / 2, y + h / 2
        for dx in (-5, 5):
            for dy in (-5, 5):
                d.ellipse([px(cx + dx) - 4, py(cy + dy) - 4, px(cx + dx) + 4, py(cy + dy) + 4],
                          outline=COL_FURN, width=2)
    if sink:
        rect(x + w * 0.25, y + h * 0.25, x + w * 0.75, y + h * 0.75, fill=None, outline=COL_FURN, w=2)

def car(x, y, w, h):
    d.rounded_rectangle([px(x), py(y), px(x + w), py(y + h)], radius=14,
                        fill=(230, 233, 237), outline=COL_FURN, width=2)
    rect(x + 8, y + h * 0.22, x + w - 8, y + h * 0.42, fill=None, outline=COL_FURN, w=1)
    rect(x + 8, y + h * 0.6, x + w - 8, y + h * 0.8, fill=None, outline=COL_FURN, w=1)

def wc_pan(x, y):
    d.rounded_rectangle([px(x), py(y), px(x + 16), py(y + 12)], radius=6, fill=(245, 245, 245), outline=COL_FURN, width=2)
    d.ellipse([px(x + 3), py(y + 3), px(x + 13), py(y + 9)], outline=COL_FURN, width=1)

def sink(x, y, w=22, h=14):
    d.rounded_rectangle([px(x), py(y), px(x + w), py(y + h)], radius=5, fill=(248, 248, 248), outline=COL_FURN, width=2)
    d.ellipse([px(x + 3), py(y + 3), px(x + w - 3), py(y + h - 3)], outline=COL_FURN, width=1)

def bath(x, y, w, h):
    d.rounded_rectangle([px(x), py(y), px(x + w), py(y + h)], radius=8, fill=(245, 247, 250), outline=COL_FURN, width=2)
    d.rounded_rectangle([px(x + 3), py(y + 3), px(x + w - 3), py(y + h - 3)], radius=6, outline=COL_FURN, width=1)

def boiler(x, y, r=13):
    d.ellipse([px(x - r), py(y - r), px(x + r), py(y + r)], fill=(232, 236, 240), outline=COL_FURN, width=2)
    line(x - r, y, x + r, y)

# спальня 1
bed(192, 138, 62, 74)
nightstand(258, 138)
wardrobe(306, 158, 20, 58)
# спальня 2
bed(192, 300, 55, 66)
nightstand(250, 300)
wardrobe(306, 300, 20, 52)
# спальня 3
bed(342, 138, 70, 74)
nightstand(416, 138)
wardrobe(472, 148, 24, 60)
# гостиная
sofa(506, 212, 104, 26)
armchair(508, 248)
armchair(508, 276)
table(560, 300, 46, 28)
sofa(692, 300, 26, 92)
table(578, 372, 78, 42, chairs=3)
# кухня
counter(566, 486, 152, 20, divisions=4, cooktop=True)
counter(703, 512, 18, 66, divisions=3, sink=True)
rect(676, 620, 716, 641, fill=(240, 240, 242), outline=COL_FURN, w=2)
rect(600, 620, 634, 641, fill=(240, 240, 242), outline=COL_FURN, w=2)
# санузел 5
bath(420, 290, 46, 22)
sink(474, 292)
wc_pan(474, 348)
# WC 6
wc_pan(452, 398)
sink(424, 452, 18, 12)
# WC 10
wc_pan(506, 495)
sink(506, 620, 18, 12)
# котельная
boiler(352, 540, 11)
boiler(352, 575, 11)
rect(386, 560, 426, 580, fill=(235, 236, 240), outline=COL_FURN, w=2)
# прихожая
rect(432, 604, 456, 640, fill=(240, 238, 232), outline=COL_FURN, w=2)
# гараж
car(200, 455, 66, 128)
rect(300, 470, 326, 560, fill=(240, 238, 232), outline=COL_FURN, w=2)   # стеллаж
# гостиная: ТВ-зона и ковёр
rect(690, 215, 720, 285, fill=(238, 236, 231), outline=COL_FURN, w=2)

# ---------- иконки устройств ----------
CAT = {
    "net":  (41, 79, 137),
    "sec":  (190, 62, 50),
    "cli":  (24, 122, 140),
    "wat":  (36, 120, 186),
    "gas":  (206, 106, 12),
    "lgt":  (198, 138, 30),
    "ui":   (110, 76, 168),
    "lock": (72, 72, 78),
    "kit":  (166, 70, 122),
}

def glyph(kind, cx, cy, s=1.0):
    """Рисует пиктограмму белым цветом; cx, cy — пиксельные координаты, размер ~17*s."""
    w = (255, 255, 255)
    lw = max(2, int(2 * s))
    r = 9 * s
    if kind == "camera":
        d.rounded_rectangle([cx - r, cy - r * 0.62, cx + r, cy + r * 0.62], radius=int(3 * s), outline=w, width=lw)
        d.ellipse([cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34], outline=w, width=lw)
        d.line([cx + r * 0.5, cy - r * 0.62, cx + r, cy - r], fill=w, width=lw)
    elif kind == "tablet":
        d.rounded_rectangle([cx - r * 0.7, cy - r, cx + r * 0.7, cy + r], radius=int(2.5 * s), outline=w, width=lw)
        d.line([cx - r * 0.4, cy + r * 0.62, cx + r * 0.4, cy + r * 0.62], fill=w, width=lw)
    elif kind == "server":
        d.rounded_rectangle([cx - r * 0.75, cy - r, cx + r * 0.75, cy + r], radius=int(2 * s), outline=w, width=lw)
        for i in (-0.45, 0, 0.45):
            d.line([cx - r * 0.45, cy + r * i, cx + r * 0.45, cy + r * i], fill=w, width=max(2, int(1.6 * s)))
    elif kind == "router":
        d.rounded_rectangle([cx - r, cy - r * 0.1, cx + r, cy + r * 0.8], radius=int(2 * s), outline=w, width=lw)
        d.line([cx - r * 0.5, cy - r * 0.1, cx - r * 0.5, cy - r], fill=w, width=lw)
        d.line([cx + r * 0.5, cy - r * 0.1, cx + r * 0.5, cy - r], fill=w, width=lw)
    elif kind == "hub":
        d.rounded_rectangle([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8], radius=int(3 * s), outline=w, width=lw)
        d.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28], fill=w)
    elif kind == "ap":
        d.arc([cx - r * 1.1, cy - r * 0.6, cx + r * 1.1, cy + r * 1.2], 180, 360, fill=w, width=lw)
        d.line([cx - r, cy + r * 0.45, cx + r, cy + r * 0.45], fill=w, width=lw)
        d.arc([cx - r * 0.55, cy - r * 0.15, cx + r * 0.55, cy + r * 0.45], 180, 360, fill=w, width=max(2, int(1.5 * s)))
    elif kind == "sensor":
        d.rounded_rectangle([cx - r * 0.8, cy - r * 0.8, cx + r * 0.5, cy + r * 0.8], radius=int(2 * s), outline=w, width=lw)
        d.arc([cx + r * 0.3, cy - r * 0.6, cx + r * 1.1, cy + r * 0.2], 270, 90, fill=w, width=max(2, int(1.5 * s)))
        d.arc([cx + r * 0.5, cy - r * 0.9, cx + r * 1.5, cy + r * 0.5], 270, 90, fill=w, width=max(2, int(1.5 * s)))
    elif kind == "lamp":
        d.ellipse([cx - r * 0.6, cy - r * 0.95, cx + r * 0.6, cy + r * 0.25], outline=w, width=lw)
        d.line([cx - r * 0.4, cy + r * 0.5, cx + r * 0.4, cy + r * 0.5], fill=w, width=lw)
        d.line([cx - r * 0.3, cy + r * 0.85, cx + r * 0.3, cy + r * 0.85], fill=w, width=lw)
    elif kind == "thermo":
        d.ellipse([cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85], outline=w, width=lw)
        d.line([cx, cy + r * 0.5, cx + r * 0.35, cy - r * 0.35], fill=w, width=lw)
    elif kind == "water":
        d.polygon([(cx, cy - r * 1.05), (cx + r * 0.75, cy + r * 0.25), (cx + r * 0.45, cy + r * 0.85),
                   (cx - r * 0.45, cy + r * 0.85), (cx - r * 0.75, cy + r * 0.25)], outline=w, width=lw)
    elif kind == "fire":
        d.polygon([(cx, cy - r * 1.1), (cx + r * 0.6, cy - r * 0.1), (cx + r * 0.85, cy + r * 0.6),
                   (cx, cy + r * 0.95), (cx - r * 0.85, cy + r * 0.6), (cx - r * 0.45, cy - r * 0.25)],
                  outline=w, width=lw)
        d.line([cx, cy - r * 0.1, cx, cy + r * 0.55], fill=w, width=lw)
    elif kind == "lock":
        d.rounded_rectangle([cx - r * 0.75, cy - r * 0.15, cx + r * 0.75, cy + r * 0.85], radius=int(2 * s), outline=w, width=lw)
        d.arc([cx - r * 0.5, cy - r * 1.0, cx + r * 0.5, cy + r * 0.15], 180, 360, fill=w, width=lw)
    elif kind == "mic":
        d.rounded_rectangle([cx - r * 0.38, cy - r * 1.0, cx + r * 0.38, cy + r * 0.25], radius=int(4 * s), outline=w, width=lw)
        d.arc([cx - r * 0.75, cy - r * 0.35, cx + r * 0.75, cy + r * 0.75], 0, 180, fill=w, width=lw)
        d.line([cx, cy + r * 0.75, cx, cy + r * 1.05], fill=w, width=lw)
    elif kind == "speaker":
        d.rounded_rectangle([cx - r * 0.65, cy - r * 1.0, cx + r * 0.65, cy + r * 1.0], radius=int(2 * s), outline=w, width=lw)
        d.ellipse([cx - r * 0.3, cy + r * 0.2, cx + r * 0.3, cy + r * 0.8], outline=w, width=max(2, int(1.5 * s)))
        d.ellipse([cx - r * 0.16, cy - r * 0.72, cx + r * 0.16, cy - r * 0.4], fill=w)
    elif kind == "socket":
        d.rounded_rectangle([cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85], radius=int(3 * s), outline=w, width=lw)
        d.line([cx - r * 0.3, cy - r * 0.2, cx - r * 0.3, cy + r * 0.2], fill=w, width=lw)
        d.line([cx + r * 0.3, cy - r * 0.2, cx + r * 0.3, cy + r * 0.2], fill=w, width=lw)
    elif kind == "kitchen":
        d.arc([cx - r * 0.8, cy - r * 0.85, cx + r * 0.4, cy + r * 0.35], 180, 360, fill=w, width=lw)
        d.line([cx - r * 0.8, cy - r * 0.25, cx - r * 0.8, cy + r * 0.7], fill=w, width=lw)
        d.line([cx - r * 0.8, cy + r * 0.7, cx + r * 0.75, cy + r * 0.7], fill=w, width=lw)
        d.line([cx + r * 0.4, cy - r * 0.25, cx + r * 0.75, cy + r * 0.25], fill=w, width=lw)

ICON = {
    "camera": "camera", "tablet": "tablet", "server": "server", "router": "router",
    "hub": "hub", "ap": "ap", "sensor": "sensor", "lamp": "lamp", "thermo": "thermo",
    "water": "water", "fire": "fire", "lock": "lock", "mic": "mic", "speaker": "speaker",
    "socket": "socket", "kitchen": "kitchen",
}

R_ICON = 15

def draw_icon(kind, ux, uy, count=1, cat="net"):
    cx, cy = px(ux), py(uy)
    r = R_ICON
    d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill="white")
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CAT[cat], outline="white", width=2)
    glyph(kind, cx, cy, s=1.0)
    if count > 1:
        bx, by = cx + r - 1, cy - r + 1
        d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill="white", outline=CAT[cat], width=2)
        t = str(count)
        bb = d.textbbox((0, 0), t, font=F_NUM)
        d.text((bx - (bb[2] - bb[0]) / 2, by - (bb[3] - bb[1]) / 2 - bb[1]), t, font=F_NUM, fill=CAT[cat])

# (тип, x, y, количество, категория)
DEV = [
    # 1 спальня
    ("camera", 197, 150, 1, "sec"), ("sensor", 212, 262, 2, "sec"),
    ("lamp", 252, 262, 1, "lgt"), ("thermo", 292, 262, 1, "cli"),
    # 2 спальня
    ("sensor", 210, 402, 2, "sec"), ("lamp", 250, 402, 1, "lgt"),
    ("thermo", 292, 402, 1, "cli"), ("tablet", 306, 322, 1, "ui"),
    ("mic", 306, 370, 1, "ui"),   # 2 спальня
    # 3 спальня
    ("camera", 345, 140, 1, "sec"), ("ap", 480, 145, 1, "net"),
    ("sensor", 362, 266, 2, "sec"), ("lamp", 402, 266, 1, "lgt"),
    ("thermo", 442, 266, 1, "cli"), ("mic", 478, 266, 1, "ui"),
    # 4 коридор
    ("sensor", 342, 302, 1, "sec"), ("lamp", 400, 302, 1, "lgt"),
    ("mic", 300, 150, 1, "ui"),   # 1 спальня
    # 5 санузел
    ("water", 482, 322, 2, "wat"), ("lamp", 424, 372, 1, "lgt"),
    # 6 WC
    ("water", 424, 400, 1, "wat"), ("lamp", 488, 400, 1, "lgt"),
    ("sensor", 424, 462, 1, "sec"),
    # 7 гараж
    ("lock", 306, 440, 1, "lock"), ("camera", 196, 440, 1, "sec"),
    ("sensor", 240, 440, 1, "sec"), ("socket", 300, 620, 1, "lgt"),
    ("lamp", 196, 620, 1, "lgt"), ("water", 240, 620, 1, "wat"),
    # 8 котельная
    ("hub", 348, 500, 1, "net"), ("fire", 390, 500, 1, "gas"),
    ("sensor", 424, 500, 1, "sec"), ("server", 348, 622, 1, "net"),
    ("router", 392, 622, 1, "net"), ("water", 424, 622, 1, "wat"),
    # 9 прихожая
    ("lock", 440, 498, 1, "lock"), ("tablet", 470, 498, 1, "ui"),
    ("mic", 470, 542, 1, "ui"), ("lamp", 440, 542, 1, "lgt"),
    ("sensor", 442, 612, 1, "sec"),
    # 10 WC
    ("water", 512, 495, 1, "wat"), ("lamp", 546, 495, 1, "lgt"),
    ("sensor", 512, 630, 1, "sec"),
    # 11 кухня
    ("fire", 570, 520, 1, "gas"), ("water", 622, 520, 2, "wat"),
    ("lamp", 570, 560, 1, "lgt"), ("thermo", 690, 560, 1, "cli"),
    ("socket", 645, 560, 1, "lgt"), ("tablet", 576, 626, 1, "ui"),
    ("mic", 650, 626, 1, "ui"), ("kitchen", 700, 626, 3, "kit"),
    # 12 гостиная
    ("ap", 516, 240, 1, "net"), ("lamp", 700, 240, 2, "lgt"),
    ("thermo", 640, 240, 1, "cli"), ("tablet", 516, 330, 1, "ui"),
    ("sensor", 616, 462, 2, "sec"), ("mic", 668, 462, 1, "ui"),   # гостиная
    ("socket", 700, 440, 1, "lgt"),
    # 13 терраса верхняя
    ("camera", 878, 72, 1, "sec"), ("sensor", 700, 72, 1, "sec"),
    ("lamp", 622, 178, 1, "lgt"), ("socket", 858, 180, 1, "lgt"),
    # 14 терраса нижняя
    ("camera", 350, 688, 1, "sec"), ("sensor", 452, 662, 1, "sec"),
    ("lamp", 690, 688, 1, "lgt"), ("lock", 618, 688, 1, "lock"),
]

for kind, x, y, cnt, cat in DEV:
    draw_icon(kind, x, y, cnt, cat)

# ---------- подписи помещений ----------
def room_label(n, name, area, lx, ly):
    cx = px(lx)
    cy = py(ly)
    txt1 = name
    txt2 = area
    b1 = d.textbbox((0, 0), txt1, font=F_ROOM)
    b2 = d.textbbox((0, 0), txt2, font=F_AREA)
    wmax = max(b1[2] - b1[0], b2[2] - b2[0]) + 26
    hgt = 54
    d.rounded_rectangle([cx - wmax / 2, cy - hgt / 2, cx + wmax / 2, cy + hgt / 2],
                        radius=8, fill=(255, 255, 255), outline=(205, 205, 205))
    d.text((cx - (b1[2] - b1[0]) / 2, cy - 20 - b1[1]), txt1, font=F_ROOM, fill=(35, 35, 38))
    d.text((cx - (b2[2] - b2[0]) / 2, cy + 5 - b2[1]), txt2, font=F_AREA, fill=(105, 105, 110))
    # номер комнаты
    r = 15
    d.ellipse([cx - wmax / 2 - r + 2, cy - r, cx - wmax / 2 + r + 2, cy + r], fill=(235, 235, 238),
              outline=(150, 150, 158), width=2)
    t = str(n)
    bb = d.textbbox((0, 0), t, font=F_BADGE)
    d.text((cx - wmax / 2 + 2 - (bb[2] - bb[0]) / 2, cy - (bb[3] - bb[1]) / 2 - bb[1]), t,
           font=F_BADGE, fill=(70, 70, 78))

for n, (x0, y0, x1, y1, fill, name, area, lx, ly) in ROOMS.items():
    room_label(n, name, area, lx, ly)

# ---------- заголовок ----------
d.text((50, 30), "План 1 этажа — устройства умного дома", font=F_TITLE, fill=(25, 26, 30))
d.text((52, 88), "Коттедж 14 550 × 13 580 мм · 14 помещений · управление ИИ-агентом Claude, "
                  "голос — локальные микрофоны и колонки в каждой комнате", font=F_SUB, fill=(95, 96, 102))

# ---------- легенда справа ----------
LX = 2330
d.text((LX, 150), "Условные обозначения", font=F_LEGB, fill=(30, 30, 34))

LEGEND = [
    ("router", "Роутер (Wi-Fi, VPN)", "net"),
    ("server", "Сервер умного дома", "net"),
    ("hub", "Хаб Zigbee", "net"),
    ("ap", "Точка доступа Wi-Fi", "net"),
    ("tablet", "Планшет Xiaomi Pad 7", "ui"),
    ("mic", "Микрофон + колонка (голос)", "ui"),
    ("camera", "Камера", "sec"),
    ("sensor", "Датчик движения / открытия", "sec"),
    ("lock", "Умный замок / ворота", "lock"),
    ("lamp", "Умный свет", "lgt"),
    ("socket", "Умная розетка / реле", "lgt"),
    ("thermo", "Терморегулятор", "cli"),
    ("water", "Датчик протечки / кран", "wat"),
    ("fire", "Датчик газа и дыма", "gas"),
    ("kitchen", "Кухонная техника", "kit"),
]
y = 205
for kind, name, cat in LEGEND:
    cx, cy = LX + 24, y + 16
    r = 17
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CAT[cat], outline="white", width=2)
    glyph(kind, cx, cy, s=1.0)
    d.text((LX + 58, cy - 13), name, font=F_LEG, fill=(45, 45, 50))
    y += 55

# пояснения внизу легенды
d.text((LX, y + 24), "Цифра в углу значка — количество", font=F_LEG, fill=(90, 90, 96))
d.text((LX, y + 58), "таких устройств в помещении.", font=F_LEG, fill=(90, 90, 96))
d.text((LX, y + 110), "Номера комнат: 1–3 спальни, 4 коридор,", font=F_LEG, fill=(90, 90, 96))
d.text((LX, y + 144), "5 санузел, 6 WC, 7 гараж, 8 котельная,", font=F_LEG, fill=(90, 90, 96))
d.text((LX, y + 178), "9 прихожая, 10 WC, 11 кухня, 12 гостиная,", font=F_LEG, fill=(90, 90, 96))
d.text((LX, y + 212), "13–14 террасы.", font=F_LEG, fill=(90, 90, 96))

img.save("/home/user/SmartHome/output/План_1_этажа_Умный_дом.png")
print("saved", img.size)
