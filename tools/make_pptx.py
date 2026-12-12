# -*- coding: utf-8 -*-
"""Презентация к защите практической работы № 15 (PowerPoint, 16:9).

Стандартное оформление PowerPoint: тема Office, обычные макеты, шрифты и цвета —
из темы. Тему можно сменить в PowerPoint («Дизайн → Тема»), вёрстка не поедет.
План слайдов — по «Практическая работа 16. План презентации».
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

OUT = "/home/user/SmartHome/output/Презентация_Умный_дом.pptx"
IMG_PLAN = "/home/user/SmartHome/output/План_1_этажа_Умный_дом.png"
IMG_NET = "/home/user/SmartHome/output/Схема_сети_Умный_дом.png"
IMG_HOUSE = "/home/user/SmartHome/output/Коттедж_внешний_вид.jpg"

W, H = Inches(13.333), Inches(7.5)
prs = Presentation()
prs.slide_width, prs.slide_height = W, H

L_TITLE, L_CONTENT, L_ONLY, L_PIC = (prs.slide_layouts[i] for i in (0, 1, 5, 8))


def frame(slide, ph, left, top, width, height):
    ph.left, ph.top, ph.width, ph.height = left, top, width, height
    return ph


def title(slide, text, top=Inches(0.42), height=Inches(0.95)):
    ph = frame(slide, slide.shapes.title, Inches(0.6), top, Inches(12.13), height)
    ph.text = text
    for p in ph.text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.size = Pt(32)
            r.font.bold = True
    ph.text_frame.word_wrap = True
    return ph


def slide_number(slide, n):
    box = slide.shapes.add_textbox(Inches(12.35), Inches(6.95), Inches(0.6), Inches(0.3))
    tf = box.text_frame
    tf.text = str(n)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    for r in p.runs:
        r.font.size = Pt(12)


def bullets(slide, items, size=20, top=Inches(1.6), height=Inches(5.3)):
    ph = frame(slide, slide.placeholders[1], Inches(0.6), top, Inches(12.13), height)
    tf = ph.text_frame
    tf.word_wrap = True
    first = True
    for text, level in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.text = text
        p.level = level
        p.space_after = Pt(12 if level == 0 else 8)
        for r in p.runs:
            r.font.size = Pt(size if level == 0 else size - 3)
    return ph


def table_slide(slide, headers, rows, widths, size=14, top=Inches(1.75), row_h=Inches(0.45),
                bold_last=False, head_h=Inches(0.5)):
    n_rows, n_cols = len(rows) + 1, len(headers)
    total_w = Inches(12.13)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(0.6), top, total_w,
                                   head_h + row_h * len(rows))
    tbl = shape.table
    s = sum(widths)
    for i, w in enumerate(widths):
        tbl.columns[i].width = Emu(int(total_w * w / s))
    tbl.rows[0].height = head_h
    for i in range(1, n_rows):
        tbl.rows[i].height = row_h
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.text = h
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(size)
                r.font.bold = True
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.text = str(val)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.RIGHT if (ci == len(row) - 1 and str(val)[:1].isdigit()
                                                 and len(str(val)) > 3) else PP_ALIGN.LEFT
                for r in p.runs:
                    r.font.size = Pt(size)
                    if bold_last and ri == n_rows - 1:
                        r.font.bold = True
    return shape


def cropped(path):
    """Обрезает белые поля картинки (для плана и схемы они большие)."""
    im = Image.open(path).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    from PIL import ImageChops
    bbox = ImageChops.difference(im, bg).getbbox()
    if not bbox:
        return path
    pad = 12
    box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
           min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))
    out = "/tmp/crop_%s" % os.path.basename(path)
    im.crop(box).save(out)
    return out


def image_slide(n, slide, path, caption, max_w=Inches(12.1), top=Inches(1.3),
                max_h=Inches(5.15)):
    path = cropped(path)
    iw, ih = Image.open(path).size
    k = min(max_w / iw, max_h / ih)
    w, h = int(iw * k), int(ih * k)
    left = int((W - w) / 2)
    slide.shapes.add_picture(path, left, top, width=w, height=h)
    box = slide.shapes.add_textbox(Inches(0.6), top + h + Inches(0.05), Inches(12.13),
                                   Inches(0.4))
    tf = box.text_frame
    tf.word_wrap = True
    tf.text = caption
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    for r in p.runs:
        r.font.size = Pt(12.5)


# ============================================================ 1. титул
s = prs.slides.add_slide(L_TITLE)
frame(s, s.shapes.title, Inches(0.9), Inches(2.1), Inches(11.5), Inches(1.6))
s.shapes.title.text = "Проект умного дома"
for p in s.shapes.title.text_frame.paragraphs:
    p.alignment = PP_ALIGN.LEFT
    for r in p.runs:
        r.font.size = Pt(46)
        r.font.bold = True

sub = frame(s, s.placeholders[1], Inches(0.9), Inches(3.75), Inches(11.5), Inches(2.4))
tf = sub.text_frame
tf.word_wrap = True
lines = ["Коттедж 14 550 × 13 580 мм · 14 помещений · 142,1 м²", "",
         "Рахманов Фирдавс · Боровков Мирослав · Ширяев Егор", "Группа СА1-31 · 2026"]
for i, line in enumerate(lines):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line
    p.alignment = PP_ALIGN.LEFT
    p.space_after = Pt(6)
    for r in p.runs:
        r.font.size = Pt(20) if i == 0 else Pt(18)

# ============================================================ 2. внешний вид
s = prs.slides.add_slide(L_PIC)
title(s, "Внешний вид коттеджа")
ph_pic = s.placeholders[1]
iw, ih = Image.open(IMG_HOUSE).size
k = min(Inches(11.0) / iw, Inches(4.95) / ih)
pw, ph_ = int(iw * k), int(ih * k)
pic = ph_pic.insert_picture(IMG_HOUSE)
pic.left, pic.top = int((W - pw) / 2), Inches(1.38)
pic.width, pic.height = pw, ph_
ph_cap = s.placeholders[2]
ph_cap.left, ph_cap.top = Inches(0.6), Inches(6.3)
ph_cap.width, ph_cap.height = Inches(12.13), Inches(0.6)
ph_cap.text = "Один этаж, гараж на автомобиль, терраса 21,12 м² и зимний сад 44,2 м²"
for p_ in ph_cap.text_frame.paragraphs:
    p_.alignment = PP_ALIGN.CENTER
    for r in p_.runs:
        r.font.size = Pt(15)
slide_number(s, 2)

# ============================================================ 3. задача
s = prs.slides.add_slide(L_CONTENT)
title(s, "Задача и решение")
bullets(s, [
    ("Коттедж 14 550 × 13 580 мм, один этаж, 14 помещений", 0),
    ("Под контроль: свет, климат, безопасность, вода и газ", 0),
    ("Основа — Home Assistant на своём сервере, устройства Zigbee и Wi-Fi", 0),
    ("Управление: голос, настенные панели, телефон", 0),
    ("Аварийные сценарии работают без интернета", 0),
    ("В проекте 23 позиции оборудования — всего 114 единиц", 0),
], size=21)
slide_number(s, 3)

# ============================================================ 4. производители
s = prs.slides.add_slide(L_ONLY)
title(s, "Умные устройства и производители")
table_slide(s,
            ["Производитель", "Что выпускает", "Модели в проекте"],
            [["Aqara", "датчики, реле, замки, хаб", "Hub M3, Motion P1, замок A100"],
             ["TP-Link", "точки доступа, коммутатор", "EAP610, TL-SG1008P"],
             ["Keenetic", "роутер, VPN и VLAN", "Giga (KN-1012)"],
             ["EZVIZ / Hikvision", "камеры, видеорегистратор", "C6N, DS-7608NI"],
             ["Home Assistant", "сервер и голосовые модули", "Voice PE, сервер на N100"],
             ["Xiaomi", "настенные панели", "Pad 7"]],
            widths=[3.0, 4.2, 5.0], size=15)
slide_number(s, 4)

# ============================================================ 5. управление
s = prs.slides.add_slide(L_CONTENT)
title(s, "Как управляем домом")
bullets(s, [
    ("Голос: 6 зон — спальни, прихожая, кухня, гостиная", 0),
    ("В каждой зоне микрофон с динамиком и потолочная колонка", 1),
    ("Настенные панели Xiaomi Pad 7: прихожая, кухня, мастер-спальня", 0),
    ("Телефон: удалённый доступ, уведомления, камеры", 0),
    ("Обычные выключатели работают как раньше", 0),
    ("Агент Claude пишет сценарии по просьбе владельца", 0),
], size=21)
slide_number(s, 5)

# ============================================================ 6. план
s = prs.slides.add_slide(L_ONLY)
title(s, "План 1 этажа: где стоят устройства")
image_slide(6, s, IMG_PLAN,
            "14 помещений, 76 точек умного дома и 11 единиц оконечной техники")
slide_number(s, 6)

# ============================================================ 7. сеть
s = prs.slides.add_slide(L_ONLY)
title(s, "Схема сети")
image_slide(7, s, IMG_NET,
            "Провайдер → ONT → роутер → коммутатор PoE → точки доступа, камеры, сервер и хаб")
slide_number(s, 7)

# ============================================================ 8. сетевые устройства
s = prs.slides.add_slide(L_ONLY)
title(s, "Сетевые устройства")
table_slide(s,
            ["Устройство", "Характеристики", "Кол-во"],
            [["Роутер Keenetic Giga", "Wi-Fi 6 AX3000, WireGuard, VLAN", "1"],
             ["Коммутатор TP-Link TL-SG1008P", "8 портов 1 Гбит/с, 4 порта PoE (64 Вт)", "1"],
             ["Точки доступа TP-Link EAP610", "Wi-Fi 6, PoE, роуминг 802.11k/v/r", "3"],
             ["Сервер DEXP MINI ENTRY", "Intel N100, 16 ГБ, SSD 512 ГБ, Ubuntu", "1"],
             ["Хаб Aqara Hub M3", "Zigbee 3.0 + Matter, до 100 устройств", "1"],
             ["ИБП 650 ВА / 375 Вт", "автономия сети и сервера 20–30 мин", "1"]],
            widths=[4.2, 6.9, 1.6], size=14)
slide_number(s, 8)

# ============================================================ 9. умные устройства
s = prs.slides.add_slide(L_ONLY)
title(s, "Умные устройства: характеристики")
table_slide(s,
            ["Устройство", "Модель", "Интерфейс", "Зачем"],
            [["Датчик движения", "Aqara Motion Sensor P1", "Zigbee, батарейка", "свет и охрана"],
             ["Датчик открытия", "Aqara Door & Window T1", "Zigbee", "двери, окна, ворота"],
             ["Датчик протечки", "Aqara Water Leak Sensor", "Zigbee", "перекрытие воды"],
             ["Датчик газа и дыма", "Aqara JT-BZ-03, JY-GZ-03", "Zigbee", "отсечка газа, сирена"],
             ["Термоголовка", "Aqara Radiator Thermostat E1", "Zigbee", "климат по комнатам"],
             ["Замок", "Aqara Door Lock A100", "Zigbee + BLE", "вход без ключа, журнал"],
             ["Камера", "EZVIZ C6N, 4 Мп", "Wi-Fi / Ethernet", "наблюдение, архив"]],
            widths=[3.4, 4.4, 2.6, 3.4], size=13.5, row_h=Inches(0.5))
slide_number(s, 9)

# ============================================================ 10. сценарии
s = prs.slides.add_slide(L_ONLY)
title(s, "Сценарии работы")
table_slide(s,
            ["Сценарий", "Когда срабатывает", "Что происходит"],
            [["Протечка", "любой датчик протечки", "краны закрываются, сирена, уведомление"],
             ["Газ", "датчик газа на кухне и в котельной", "перекрытие газа, вытяжка, сирена"],
             ["Охрана", "кнопка, замок или приложение", "датчики на охране, отопление 16 °C"],
             ["Свет по движению", "датчик движения и освещённость", "свет 30–70 %, ночью 15 %"],
             ["Кино", "кнопка на панели или голос", "свет 15 %, телевизор и саундбар включаются"]],
            widths=[3.2, 4.6, 5.9], size=14, row_h=Inches(0.62))
slide_number(s, 10)

# ============================================================ 11. провайдер
s = prs.slides.add_slide(L_ONLY)
title(s, "Провайдер и тариф")
table_slide(s,
            ["Провайдер", "Тариф", "Скорость", "₽/мес"],
            [["Ростелеком — выбран", "GPON 500 + статический IP", "500 Мбит/с", "1 250"],
             ["МТС", "Домашний интернет 500", "500 Мбит/с", "950"],
             ["Билайн", "Максимум 500", "500 Мбит/с", "1 000"],
             ["МегаФон", "Интернет 500", "500 Мбит/с", "900"]],
            widths=[3.4, 5.2, 2.4, 1.8], size=14, top=Inches(1.7), row_h=Inches(0.5))
box = s.shapes.add_textbox(Inches(0.6), Inches(4.5), Inches(12.13), Inches(2.1))
tf = box.text_frame
tf.word_wrap = True
for i, line in enumerate([
        "Выбран Ростелеком: оптика до дома и статический IP для доступа извне",
        "Резервный канал — 4G-модем, около 300 ₽/мес",
        "VPN работает на роутере: Surfshark ≈ 230 ₽/мес, на устройствах не нужен"]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line
    p.space_after = Pt(10)
    for r in p.runs:
        r.font.size = Pt(18)
slide_number(s, 11)

# ============================================================ 12. стоимость
s = prs.slides.add_slide(L_ONLY)
title(s, "Стоимость проекта")
table_slide(s,
            ["Раздел", "Сумма, ₽"],
            [["Сеть и сервер", "645 984"],
             ["Голос, панели, интерфейсы", "141 003"],
             ["Безопасность и датчики", "197 656"],
             ["Свет и климат", "104 574"],
             ["Вода (краны и приводы)", "28 800"],
             ["Система умного дома", "1 118 017"],
             ["Оконечная техника", "597 962"],
             ["Работы: монтаж и настройка", "115 000"],
             ["Всего по проекту", "1 830 979"]],
            widths=[9.0, 3.1], size=14, top=Inches(1.6), row_h=Inches(0.44),
            head_h=Inches(0.46), bold_last=True)
slide_number(s, 12)

# ============================================================ 13. итоги
s = prs.slides.add_slide(L_CONTENT)
title(s, "Итоги")
bullets(s, [
    ("14 помещений, 76 точек умного дома на плане", 0),
    ("Система 1 118 017 ₽, оконечная техника 597 962 ₽, работы 115 000 ₽", 0),
    ("Всего 1 830 979 ₽, эксплуатация около 11 000 ₽/мес", 0),
    ("Отопление по комнатам экономит 15–20 % газа за сезон", 0),
    ("Аварийные сценарии работают и без интернета", 0),
], size=23, top=Inches(1.75))
slide_number(s, 13)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("saved:", OUT, "| слайдов:", len(prs.slides.__iter__.__self__._sldIdLst))
