# -*- coding: utf-8 -*-
"""План 1 этажа: нумерация комнат + устройства УД. v3 — аккуратная раскладка без наложений."""
from PIL import Image, ImageDraw, ImageFont
import os

W, H = 2800, 2150
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if os.path.exists(p):
        return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

f_title, f_sub = font(46, True), font(29)
f_room, f_room2 = font(27, True), font(22)
f_small, f_leg, f_legb, f_num = font(21), font(22), font(23, True), font(25, True)

WALL = (45, 50, 60); FILL = (245, 240, 230); FILL2 = (232, 238, 245); TERR = (235, 229, 216)
BADGE = (30, 90, 180)

HX0, HY0, HX1, HY1 = 340, 260, 2020, 1240
d.rectangle([HX0, HY0, HX1, HY1], fill=FILL)
d.rectangle([1320, 120, 2320, 260], fill=TERR)          # 13
d.rectangle([820, 1240, 2020, 1540], fill=TERR)          # 14
d.rectangle([340, 780, 820, 1240], fill=(224, 230, 236)) # 7 гараж
d.rectangle([820, 540, 1320, 780], fill=FILL2)           # 4/5
d.rectangle([1080, 540, 1320, 880], fill=FILL2)          # 5/6
d.rectangle([1080, 880, 1320, 1240], fill=FILL2)         # 9
d.rectangle([1320, 1000, 1520, 1240], fill=FILL2)        # 10
d.rectangle([820, 1000, 1080, 1240], fill=(236, 230, 219)) # 8

# комнаты: n, name, area, x0,y0,x1,y1, label_v ('c'=по центру, 't'=сверху)
rooms = [
    (1,  "Спальня", "13,92 м²", 340, 260, 820, 540, "c"),
    (2,  "Спальня", "12,0 м²", 340, 540, 820, 780, "c"),
    (3,  "Спальня (мастер)", "16,29 м²", 820, 260, 1320, 540, "c"),
    (4,  "Коридор", "7,84 м²", 820, 540, 1080, 780, "c"),
    (5,  "Санузел", "5,96 м²", 1080, 540, 1320, 720, "t"),
    (6,  "WC", "4,6 м²", 1080, 720, 1320, 880, "t"),
    (7,  "Гараж", "20,28 м²", 340, 780, 820, 1240, "c"),
    (8,  "Котельная", "5,4 м²", 820, 1000, 1080, 1240, "t"),
    (9,  "Прихожая", "5,0 м²", 1080, 880, 1320, 1240, "t"),
    (10, "WC", "3,56 м²", 1320, 1000, 1520, 1240, "t"),
    (11, "Кухня", "15,6 м²", 1520, 780, 2020, 1240, "c"),
    (12, "Гостиная-столовая", "31,65 м²", 1320, 260, 2020, 780, "c"),
    (13, "Терраса верхняя", "44,2 м²", 1320, 120, 2320, 260, "c"),
    (14, "Терраса нижняя", "21,12 м²", 820, 1240, 2020, 1540, "c"),
]

def wall(x0, y0, x1, y1, w=10):
    d.line([(x0, y0), (x1, y1)], fill=WALL, width=w)

wall(HX0, HY0, HX1, HY0); wall(HX0, HY0, HX0, HY1); wall(HX0, HY1, HX1, HY1); wall(HX1, HY0, HX1, HY1)
wall(820, 260, 820, 1240); wall(340, 540, 1320, 540); wall(1080, 540, 1080, 1240); wall(1320, 260, 1320, 1240)
wall(340, 780, 1320, 780); wall(1080, 720, 1320, 720); wall(1320, 1000, 2020, 1000); wall(1520, 780, 1520, 1240)
wall(820, 1000, 1080, 1000); wall(1320, 780, 2020, 780)
for (a, b, c, e) in [(1320, 120, 2320, 120), (2320, 120, 2320, 260), (1320, 120, 1320, 260),
                     (820, 1240, 820, 1540), (2020, 1240, 2020, 1540), (820, 1540, 2020, 1540)]:
    d.line([(a, b), (c, e)], fill=(120, 120, 110), width=4)

# --- окна (двойная линия на наружных стенах) и двери (проёмы) ---
def window_h(xa, xb, y):
    d.rectangle([xa, y - 13, xb, y + 13], fill="white")
    d.line([(xa, y - 7), (xb, y - 7)], fill=(90, 120, 160), width=3)
    d.line([(xa, y + 7), (xb, y + 7)], fill=(90, 120, 160), width=3)

def window_v(ya, yb, x):
    d.rectangle([x - 13, ya, x + 13, yb], fill="white")
    d.line([(x - 7, ya), (x - 7, yb)], fill=(90, 120, 160), width=3)
    d.line([(x + 7, ya), (x + 7, yb)], fill=(90, 120, 160), width=3)

for xa, xb in [(410, 550), (610, 750)]:
    window_h(xa, xb, 260)
for xa, xb in [(870, 1010), (1090, 1230)]:
    window_h(xa, xb, 260)
for ya, yb in [(320, 450), (600, 730)]:
    window_v(ya, yb, 340)
for ya, yb in [(340, 470), (560, 690)]:
    window_v(ya, yb, 2020)
for ya, yb in [(860, 980), (1060, 1180)]:
    window_v(ya, yb, 2020)
# панорамное остекление гостиной в сторону террасы 13
for xa, xb in [(1380, 1700), (1740, 2000)]:
    d.rectangle([xa, 260 - 14, xb, 260 + 14], fill="white")
    d.line([(xa, 250), (xb, 250)], fill=(90, 120, 160), width=3)
    d.line([(xa, 270), (xb, 270)], fill=(90, 120, 160), width=3)

# дверные проёмы (прямоугольник цвета комнаты поверх стены) + дуга открывания
def door(x, y, w, horiz=True, fill=(245, 240, 230)):
    if horiz:
        d.rectangle([x, y - 7, x + w, y + 7], fill=fill)
        d.arc([x, y - w, x + 2 * w, y + w], 270, 360, fill=(120, 120, 120), width=2)
    else:
        d.rectangle([x - 7, y, x + 7, y + w], fill=fill)
        d.arc([x - w, y, x + w, y + 2 * w], 0, 90, fill=(120, 120, 120), width=2)

door(470, 540, 70, True)          # спальня 1 -> коридор
door(690, 540, 70, True)          # спальня 3 -> коридор
door(690, 780, 70, True)          # спальня 2 -> коридор
door(1120, 720, 60, True, FILL2)  # санузел 5 -> WC 6
door(1080, 790, 60, False, FILL2) # WC 6 -> коридор
door(1080, 1010, 60, False, FILL2)# прихожая 9 -> котельная
door(1600, 780, 120, True)        # кухня -> гостиная
door(1150, 1240, 90, True, FILL2) # входная дверь -> прихожая
door(420, 1240, 300, True)        # ворота гаража
door(1800, 1240, 120, True)       # кухня -> терраса 14

# --- метки комнат с белой подложкой; резервируем прямоугольники под них ---
label_rects = {}
for n, name, area, x0, y0, x1, y1, va in rooms:
    cx = (x0 + x1) // 2
    compact = (x1 - x0) < 340 or (y1 - y0) < 210
    if compact:
        txt = name + " · " + area
        fcmp = font(19)
        tw = d.textbbox((0, 0), txt, font=fcmp)[2]
        pw, ph = tw + 68, 46
        cy = y0 + 40
        px0, py0, px1, py1 = cx - pw // 2, cy - ph // 2, cx + pw // 2, cy + ph // 2
        label_rects[n] = (px0, py0, px1, py1)
        d.rounded_rectangle([px0, py0, px1, py1], radius=10, fill="white", outline=(205, 205, 205))
        r = 19
        bx = px0 + 24
        d.ellipse([bx - r, cy - r, bx + r, cy + r], fill=BADGE, outline="white", width=2)
        bb = d.textbbox((0, 0), str(n), font=f_num)
        d.text((bx - (bb[2]-bb[0])/2, cy - (bb[3]-bb[1])/2 - bb[1]), str(n), font=f_num, fill="white")
        bb = d.textbbox((0, 0), txt, font=fcmp)
        d.text((px0 + 50, cy - (bb[3]-bb[1])/2 - bb[1]), txt, font=fcmp, fill=(35, 35, 35))
    else:
        wmax = max(d.textbbox((0, 0), name, font=f_room)[2], d.textbbox((0, 0), area, font=f_room2)[2])
        pw, ph = wmax + 24, 74
        cy = y0 + 46 if va == "t" else (y0 + y1) // 2 - 10
        px0, py0, px1, py1 = cx - pw // 2, cy - ph // 2, cx + pw // 2, cy + ph // 2
        label_rects[n] = (px0, py0, px1, py1)
        d.rounded_rectangle([px0, py0, px1, py1], radius=10, fill="white", outline=(205, 205, 205))
        r = 22
        d.ellipse([cx - r, py0 - r - 6, cx + r, py0 + r - 6], fill=BADGE, outline="white", width=3)
        bb = d.textbbox((0, 0), str(n), font=f_num)
        d.text((cx - (bb[2]-bb[0])/2, py0 - 6 - (bb[3]-bb[1])/2 - bb[1]), str(n), font=f_num, fill="white")
        bb = d.textbbox((0, 0), name, font=f_room)
        d.text((cx - (bb[2]-bb[0])/2, py0 + 8 - bb[1]), name, font=f_room, fill=(35, 35, 35))
        bb = d.textbbox((0, 0), area, font=f_room2)
        d.text((cx - (bb[2]-bb[0])/2, py0 + 42 - bb[1]), area, font=f_room2, fill=(90, 90, 90))

COL = {"R": (200, 30, 30), "N": (120, 30, 140), "A": (30, 120, 200), "H": (0, 140, 120),
       "P": (230, 140, 0), "C": (95, 95, 95), "S": (0, 150, 60), "L": (235, 180, 0),
       "T": (0, 100, 180), "W": (0, 130, 200), "G": (200, 60, 0), "D": (150, 30, 30),
       "K": (180, 60, 120), "E": (105, 105, 105), "V": (70, 70, 90)}

# устройства по комнатам
plan = {
    1: ["C", "S", "S", "L", "T", "E", "A"],
    2: ["S", "L", "T", "E", "P"],
    3: ["C", "S", "S", "L", "T", "E", "A"],
    4: ["S", "L", "P", "E"],
    5: ["W", "W", "L", "E"],
    6: ["W", "L", "S"],
    7: ["D", "C", "S", "G", "E", "W", "L"],
    8: ["N", "R", "H", "G", "W", "S", "T"],
    9: ["V", "D", "P", "S", "L", "E"],
    10: ["W", "L", "S", "E"],
    11: ["K", "K", "K", "W", "G", "T", "L", "E", "S"],
    12: ["P", "A", "S", "S", "L", "L", "T", "E"],
    13: ["C", "S", "L", "E"],
    14: ["C", "S", "L", "D"],
}

R = 17
for n, name, area, x0, y0, x1, y1, va in rooms:
    codes = plan[n]
    lr = label_rects[n]
    small = (x1 - x0) < 340 or (y1 - y0) < 210
    r_use = 15 if small else R
    pad_x, pad_y = (30, 30) if small else (40, 40)
    step_x, step_y = (52, 48) if small else (64, 60)
    cand = []
    yy = y0 + pad_y + 10
    while yy <= y1 - pad_y + 6:
        xx = x0 + pad_x + 6
        while xx <= x1 - pad_x + 6:
            if not (lr[0] - r_use - 6 < xx < lr[2] + r_use + 6 and
                    lr[1] - r_use - 6 < yy < lr[3] + r_use + 6):
                cand.append((xx, yy))
            xx += step_x
        yy += step_y
    free = cand
    used = []
    if free:
        for i in range(len(codes)):
            k = int(round(i * (len(free) - 1) / max(1, len(codes) - 1))) if len(codes) > 1 else len(free) // 2
            p = free[k]
            if p in used:
                rem = [q for q in free if q not in used]
                p = rem[0] if rem else p
            used.append(p)
    fs = f_small if not small else font(18)
    for code, (px, py) in zip(codes, used):
        d.ellipse([px - r_use, py - r_use, px + r_use, py + r_use], fill=COL[code], outline="white", width=2)
        bb = d.textbbox((0, 0), code, font=fs)
        d.text((px - (bb[2]-bb[0])/2, py - (bb[3]-bb[1])/2 - bb[1]), code, font=fs, fill="white")

d.text((50, 22), "План 1 этажа коттеджа 14550 × 13580 мм — устройства «Умного дома»", font=f_title, fill=(25, 25, 25))
d.text((50, 80), "Единая система с ИИ-агентом Claude во главе. VPN — на роутере, на самих устройствах VPN не нужен.", font=f_sub, fill=(80, 80, 80))

lx, ly = 50, 1620
d.text((lx, ly), "Легенда устройств:", font=f_legb, fill=(25, 25, 25))
legend = [
    ("R", "Роутер (VPN WireGuard)"), ("A", "Точка доступа Wi-Fi"), ("H", "Хаб Zigbee / Matter"),
    ("N", "Мини-ПК агента Claude"), ("P", "Планшет управления"), ("C", "Камера / видеодомофон"),
    ("S", "Датчик движения/открытия"), ("L", "Умный свет"), ("T", "Климат / термостат"),
    ("W", "Вода / протечка"), ("G", "Газ / дым / CO"), ("D", "Умный замок / ворота"),
    ("K", "Кухня (чайник, кофе, плита)"), ("E", "Умная розетка / реле"), ("V", "Видеодомофон / вызов"),
]
x, y = lx, ly + 42
for code, txt in legend:
    d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=COL[code], outline="white", width=2)
    bb = d.textbbox((0, 0), code, font=f_small)
    d.text((x - (bb[2]-bb[0])/2, y - (bb[3]-bb[1])/2 - bb[1]), code, font=f_small, fill="white")
    d.text((x + 22, y - 12), txt, font=f_leg, fill=(40, 40, 40))
    x += 380
    if x > 2400:
        x, y = lx, y + 44

d.text((lx, y + 34), "Комнаты: 1–3 спальни, 4 коридор, 5 санузел, 6 WC, 7 гараж, 8 котельная (серверная), 9 прихожая, 10 WC, 11 кухня, 12 гостиная-столовая, 13–14 террасы.", font=f_sub, fill=(70, 70, 70))
d.text((lx, y + 74), "Управление: голос/текст → Claude (планшет, мобильное приложение) → скрипты → устройства. Локальные сценарии работают и без интернета.", font=f_sub, fill=(70, 70, 70))

img.save("/home/user/SmartHome/output/План_1_этажа_Умный_дом.png")
print("saved", img.size)
