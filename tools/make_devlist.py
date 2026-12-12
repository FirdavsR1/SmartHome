# -*- coding: utf-8 -*-
"""Отдельный перечень устройств «по схеме» — Excel-книга.

Источник — plan_data.py: те же значки, что нарисованы на плане, с теми же
количествами и в тех же помещениях. Цены — из devices.py (декабрь 2026 г.).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins

from plan_data import ROOMS, DEV, END_DEV
from devices import END_DEVICES

OUT = "/home/user/SmartHome/output/Перечень_устройств_по_плану.xlsx"

# ---------------------------------------------------------------- данные
# тип значка: (название, модель, цена)
CATALOG = {
    "router": ("Wi-Fi роутер", "Keenetic Giga (KN-1012)", 14999),
    "ap": ("Точка доступа Wi-Fi", "TP-Link EAP610 (Wi-Fi 6)", 10499),
    "hub": ("Хаб Zigbee", "Aqara Hub M3", 15999),
    "server": ("Сервер умного дома", "DEXP MINI ENTRY (N100 / 16 ГБ / 512 ГБ)", 27999),
    "tablet": ("Панель управления", "Xiaomi Pad 7 (8/128 ГБ) + крепление с зарядкой", 30199),
    "mic": ("Микрофон + колонка (голос)",
            "Home Assistant Voice PE + потолочная колонка 20 Вт + усилитель", 8401),
    "camera": ("Камера", "EZVIZ C6N (4 Мп, поворотная)", 4899),
    "sensor": ("Датчик движения", "Aqara Motion Sensor P1", 2900),
    "lock": ("Умный замок", "Aqara Door Lock A100", 24199),
    "lamp": ("Умный свет (реле в подрозетник)", "Aqara T1 SSM-U02", 2699),
    "socket": ("Умная розетка / реле", "Aqara T1 SSM-U02 + розетка", 2699),
    "thermo": ("Термоголовка на радиатор", "Aqara Radiator Thermostat E1", 6999),
    "water": ("Датчик протечки", "Aqara Water Leak Sensor", 1599),
    "gas": ("Датчик газа и дыма", "Aqara JT-BZ-03AQ/A", 4799),
    "kitchen": ("Управление кухонной техникой", "Умная розетка 16 А + реле", 3299),
}

ROOM_TITLES = {3: "Спальня (мастер)", 13: "Терраса / зимний сад"}


def in_poly(pts, x, y):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


rooms_data = []
for n, name, area, fill, pts, lx, ly in ROOMS:
    agg = {}
    order = []
    for kind, x, y, cnt, cat in DEV:
        if in_poly(pts, x, y):
            if kind not in agg:
                order.append(kind)
                agg[kind] = 0
            agg[kind] += cnt
    rooms_data.append((n, ROOM_TITLES.get(n, name), area, [(k, agg[k]) for k in order]))

end_rooms = []
for n, name, area, fill, pts, lx, ly in ROOMS:
    for e in END_DEVICES:
        if e[0] == n:
            end_rooms.append(e)

# ---------------------------------------------------------------- стили
DARK = "1F3A5F"
HEAD = PatternFill("solid", fgColor=DARK)
GROUP = PatternFill("solid", fgColor="DCE6F1")
TOTAL = PatternFill("solid", fgColor="F2F2F2")
ZEBRA = PatternFill("solid", fgColor="F8FAFC")
FT = Font(name="Calibri", size=11)
FT_H = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
FT_B = Font(name="Calibri", size=11, bold=True)
FT_T = Font(name="Calibri", size=13, bold=True, color="1F3A5F")
THIN = Side(style="thin", color="BFC9D6")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
MONEY = '# ##0 ₽'
WRAP = Alignment(wrap_text=True, vertical="center")
CENTER = Alignment(horizontal="center", vertical="center")
RIGHT = Alignment(horizontal="right", vertical="center")


def money(v):
    return v


def sheet_head(ws, title, subtitle, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=title)
    c.font = FT_T
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 26
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c = ws.cell(row=2, column=1, value=subtitle)
    c.font = Font(name="Calibri", size=9.5, color="5A5A60")
    ws.row_dimensions[2].height = 16


def header_row(ws, row, cols, widths):
    for i, (name, w) in enumerate(zip(cols, widths), start=1):
        c = ws.cell(row=row, column=i, value=name)
        c.fill = HEAD
        c.font = FT_H
        c.alignment = CENTER if i <= 2 else (RIGHT if w < 14 and i >= 6 else WRAP)
        c.border = BOX
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[row].height = 32


def page_setup(ws, landscape=False):
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.6, right=0.4, top=0.6, bottom=0.6)


wb = Workbook()

# ================================================== 1. По помещениям
ws = wb.active
ws.title = "По помещениям"
COLS = ["№", "Помещение", "Площадь", "Устройство", "Модель", "Кол-во", "Цена, ₽", "Сумма, ₽"]
WIDTHS = [5, 22, 10, 27, 40, 8, 12, 14]
sheet_head(ws, "Перечень устройств умного дома по плану 1 этажа",
           "Коттедж 14 550 × 13 580 мм · точки соответствуют значкам на плане "
           "(output/План_1_этажа_Умный_дом) · цены — Москва, декабрь 2026 г.", len(COLS))
header_row(ws, 4, COLS, WIDTHS)
r = 5
total_plan = 0
for n, name, area, items in rooms_data:
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=len(COLS))
    c = ws.cell(row=r, column=1, value="%d. %s" % (n, name))
    c.fill = GROUP
    c.font = FT_B
    c.alignment = Alignment(vertical="center")
    c.border = BOX
    ws.row_dimensions[r].height = 20
    r += 1
    room_sum = 0
    room_qty = 0
    for kind, qty in items:
        nm, model, price = CATALOG[kind]
        s = qty * price
        room_sum += s
        room_qty += qty
        vals = [None, None, None, nm, model, qty, price, s]
        for i, v in enumerate(vals, start=1):
            c = ws.cell(row=r, column=i, value=v)
            c.font = FT
            c.border = BOX
            if i in (6,):
                c.alignment = CENTER
            elif i in (7, 8):
                c.alignment = RIGHT
                c.number_format = MONEY
            else:
                c.alignment = WRAP
        ws.cell(row=r, column=4).font = FT
        r += 1
    vals = ["", "Итого по помещению", area, "", "", room_qty, "", room_sum]
    for i, v in enumerate(vals, start=1):
        c = ws.cell(row=r, column=i, value=v)
        c.fill = TOTAL
        c.font = FT_B
        c.border = BOX
        if i == 8:
            c.alignment = RIGHT
            c.number_format = MONEY
        elif i == 6:
            c.alignment = CENTER
    r += 1
    total_plan += room_sum

ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
c = ws.cell(row=r, column=1, value="ИТОГО оборудование умного дома по плану")
c.fill = HEAD
c.font = FT_H
c.alignment = Alignment(horizontal="right", vertical="center")
c.border = BOX
c = ws.cell(row=r, column=8, value=total_plan)
c.fill = HEAD
c.font = FT_H
c.alignment = RIGHT
c.number_format = MONEY
c.border = BOX
ws.freeze_panes = "A5"
ws.auto_filter.ref = "A4:H%d" % (r - 1)
page_setup(ws, landscape=True)

# ================================================== 2. Сводка по типам
ws2 = wb.create_sheet("Сводка по типам")
C2 = ["Устройство", "Модель", "Кол-во", "Цена, ₽", "Сумма, ₽", "Где стоит"]
W2 = [32, 52, 8, 12, 14, 44]
sheet_head(ws2, "Сводка: сколько каких устройств по всему дому",
           "Количества — сумма по помещениям из листа «По помещениям».", len(C2))
header_row(ws2, 4, C2, W2)
r = 5
by_kind = {}
where = {}
for n, name, area, items in rooms_data:
    for kind, qty in items:
        by_kind[kind] = by_kind.get(kind, 0) + qty
        where.setdefault(kind, []).append("%s — %d" % (name, qty))
total_kind = 0
for kind in CATALOG:
    if kind not in by_kind:
        continue
    nm, model, price = CATALOG[kind]
    qty = by_kind[kind]
    s = qty * price
    total_kind += s
    vals = [nm, model, qty, price, s, ", ".join(where[kind])]
    for i, v in enumerate(vals, start=1):
        c = ws2.cell(row=r, column=i, value=v)
        c.font = FT
        c.border = BOX
        c.alignment = CENTER if i == 3 else (RIGHT if i in (4, 5) else WRAP)
        if i in (4, 5):
            c.number_format = MONEY
    r += 1
ws2.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
c = ws2.cell(row=r, column=1, value="ИТОГО")
c.fill = HEAD
c.font = FT_H
c.alignment = Alignment(horizontal="right", vertical="center")
c.border = BOX
c = ws2.cell(row=r, column=5, value=total_kind)
c.fill = HEAD
c.font = FT_H
c.alignment = RIGHT
c.number_format = MONEY
c.border = BOX
ws2.freeze_panes = "A5"
page_setup(ws2, landscape=True)

# ================================================== 3. Оконечная техника
ws3 = wb.create_sheet("Оконечная техника")
C3 = ["№ пом.", "Помещение", "Устройство", "Модель", "Кол-во", "Цена, ₽", "Сумма, ₽"]
W3 = [7, 24, 22, 52, 8, 12, 14]
sheet_head(ws3, "Оконечная техника по комнатам",
           "Не входит в систему умного дома, но управляется ею (HDMI-CEC, Wake-on-LAN).",
           len(C3))
header_row(ws3, 4, C3, W3)
r = 5
end_total = 0
for n, name, dev, model, qty, price, note in END_DEVICES:
    end_total += qty * price
    vals = [n, ROOM_TITLES.get(n, name), dev, model, qty, price, qty * price]
    for i, v in enumerate(vals, start=1):
        c = ws3.cell(row=r, column=i, value=v)
        c.font = FT
        c.border = BOX
        c.alignment = CENTER if i in (1, 5) else (RIGHT if i in (6, 7) else WRAP)
        if i in (6, 7):
            c.number_format = MONEY
    r += 1
ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
c = ws3.cell(row=r, column=1, value="ИТОГО оконечная техника")
c.fill = HEAD
c.font = FT_H
c.alignment = Alignment(horizontal="right", vertical="center")
c.border = BOX
c = ws3.cell(row=r, column=7, value=end_total)
c.fill = HEAD
c.font = FT_H
c.alignment = RIGHT
c.number_format = MONEY
c.border = BOX
page_setup(ws3, landscape=True)

# ================================================== 4. Итого
ws4 = wb.create_sheet("Итого")
sheet_head(ws4, "Сводная смета проекта", "Сверка с отчётом «Практическая_15_Умный_дом_коттедж.docx».",
           3)
header_row(ws4, 4, ["Раздел", "Сумма, ₽", "Что входит"], [44, 16, 70])
SMART_BUDGET = 577516
WORKS = 115000
extra = SMART_BUDGET - total_plan
rows4 = [
    ("1. Точки умного дома по плану (лист «По помещениям»)", total_plan,
     "все значки на плане: свет и реле, розетки, датчики движения и протечки, камеры, "
     "замки, термоголовки, датчики газа, планшеты, микрофоны, роутер, точки доступа, хаб"),
    ("2. Прочее оборудование системы (по смете отчёта)", extra,
     "сервер, коммутатор PoE, ИБП, видеорегистратор с диском, приводы кранов, датчики "
     "открытия, дыма и температуры, дополнительные панели, микрофоны и точки доступа, запас"),
    ("ИТОГО система умного дома (1 + 2)", SMART_BUDGET, "23 позиции, 114 единиц"),
    ("3. Оконечная техника (лист «Оконечная техника»)", end_total,
     "5 телевизоров, игровой ПК, монитор, консоль, саундбар, 2 ноутбука"),
    ("4. Работы", WORKS, "монтаж, настройка сценариев, обучение"),
]
r = 5
for name, val, note in rows4:
    vals = [name, val, note]
    bold = name.startswith("ИТОГО")
    for i, v in enumerate(vals, start=1):
        c = ws4.cell(row=r, column=i, value=v)
        c.font = FT_B if bold else FT
        c.border = BOX
        if i == 2:
            c.alignment = RIGHT
            c.number_format = MONEY
        else:
            c.alignment = WRAP
        if bold:
            c.fill = TOTAL
    ws4.row_dimensions[r].height = 30
    r += 1
grand = SMART_BUDGET + end_total + WORKS
ws4.merge_cells(start_row=r, start_column=1, end_row=r, end_column=1)
ws4.cell(row=r, column=1, value="ВСЕГО ПО ПРОЕКТУ").font = FT_T
c = ws4.cell(row=r, column=2, value=grand)
c.font = FT_T
c.alignment = RIGHT
c.number_format = MONEY
c.fill = GROUP
r += 2
ws4.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
c = ws4.cell(row=r, column=1,
             value="Проверка: %s ₽ (система) + %s ₽ (оконечная техника) + %s ₽ (работы) = %s ₽"
                   % (f"{SMART_BUDGET:,}".replace(",", " "), f"{end_total:,}".replace(",", " "),
                      f"{WORKS:,}".replace(",", " "), f"{grand:,}".replace(",", " ")))
c.font = Font(name="Calibri", size=10, italic=True, color="5A5A60")
r += 2
ws4.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
c = ws4.cell(row=r, column=1,
             value="Почему суммы 1 и 2 различаются: на плане рисуются типовые точки — один значок "
                   "«свет» может означать группу светильников в комнате, а сервер, коммутатор, ИБП, "
                   "видеорегистратор, приводы кранов и датчики открытия/дыма/температуры на плане "
                   "отдельными значками не показаны. В смете отчёта учтены все единицы.")
c.font = Font(name="Calibri", size=9.5, color="5A5A60")
c.alignment = Alignment(wrap_text=True, vertical="top")
ws4.row_dimensions[r].height = 46
page_setup(ws4, landscape=False)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.save(OUT)
print("saved:", OUT)
print("по плану:", total_plan, "прочее:", extra, "оконечные:", end_total, "всего:", grand)
for k, v in by_kind.items():
    print("  ", k, v, v * CATALOG[k][2])
