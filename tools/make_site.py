# -*- coding: utf-8 -*-
"""Сборка данных для сайта-симулятора дома (docs/data/house.js).

Источник — tools/plan_data.py: те же помещения, стены, окна, двери и точки
устройств, что на плане этажа в отчёте. Каждая точка с количеством > 1
разворачивается в отдельные устройства (со сдвигом), чтобы каждое можно было
настроить по отдельности.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_data as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/home/user/SmartHome/docs/data/house.js"

# План, который прислал автор работы (Visio). Если файла нет — берём plan_data.
IMG_PATH = os.path.join(HERE, "plan_image.json")
PLAN_IMG = None
if os.path.exists(IMG_PATH):
    with open(IMG_PATH, encoding="utf-8") as f:
        PLAN_IMG = json.load(f)

VD_PATH = os.path.join(HERE, "plan_vsdx.json")
VD = None
if os.path.exists(VD_PATH):
    with open(VD_PATH, encoding="utf-8") as f:
        VD = json.load(f)

# ---------------------------------------------------------------- типы
# код для значка на плане, название, модель, интерфейс, категория
TYPES = {
    "lamp":    ("РС", "Свет (реле)",        "Aqara Relay T1 в подрозетнике",      "Zigbee 3.0",      "lgt"),
    "socket":  ("РР", "Умная розетка",      "Aqara Smart Plug EU",                "Zigbee 3.0",      "cli"),
    "thermo":  ("ТГ", "Термоголовка",       "Aqara Radiator Thermostat E1",       "Zigbee 3.0",      "cli"),
    "sensor":  ("ДД", "Датчик движения",    "Aqara Motion Sensor P1",             "Zigbee 3.0",      "sec"),
    "water":   ("ДП", "Датчик протечки",    "Aqara Water Leak Sensor T1",         "Zigbee 3.0",      "wat"),
    "gas":     ("ГЗ", "Датчик газа",        "Aqara JT-BZ-03",                     "Zigbee 3.0",      "gas"),
    "camera":  ("КМ", "Камера",             "EZVIZ C6N 4 Мп",                     "Wi-Fi 2.4 / PoE", "sec"),
    "lock":    ("ЗК", "Умный замок",        "Aqara Door Lock A100",               "Zigbee + BLE",    "lock"),
    "mic":     ("МК", "Голосовой модуль",   "Home Assistant Voice PE",            "Wi-Fi 2.4",       "ui"),
    "tablet":  ("ПЛ", "Панель управления",  "Xiaomi Pad 7",                       "Wi-Fi 5 ГГц",     "ui"),
    "hub":     ("ХБ", "Хаб Zigbee",         "Aqara Hub M3",                       "Ethernet + Zigbee", "net"),
    "kitchen": ("КХ", "Кухонная техника",   "Вытяжка + ИК-реле",                  "Zigbee 3.0",      "kit"),
    "router":  ("РТ", "Роутер",             "Keenetic Giga KN-1012",              "Ethernet, PoE-in", "net"),
    "ap":      ("ТЧ", "Точка доступа",      "TP-Link EAP610",                     "PoE 802.3af",     "net"),
    "server":  ("СР", "Сервер умного дома", "DEXP MINI ENTRY N100",               "Ethernet 1 Гбит/с", "net"),
    "switch":  ("СВ", "PoE-коммутатор",     "TP-Link TL-SG1008P",                 "8 × 1 Гбит/с",    "net"),
    "ont":     ("ОН", "ONT-терминал",       "Ростелеком GPON",                    "GPON → Ethernet", "net"),
    "nvr":     ("ВР", "Видеорегистратор",   "Hikvision DS-7608NI-K1",             "Ethernet + PoE",  "net"),
    "ups":     ("ИБ", "ИБП сети и сервера", "APC Back-UPS 650 ВА",               "220 В",           "net"),
    "valve":   ("КР", "Привод крана",       "Aqara Valve Controller T1",          "Zigbee 3.0",      "wat"),
    "tv":      ("ТВ", "Телевизор",          "HDMI-CEC",                           "Ethernet / Wi-Fi", "media"),
    "pc":      ("ПК", "Игровой ПК",         "Wake-on-LAN",                        "Ethernet 1 Гбит/с", "media"),
    "laptop":  ("НБ", "Ноутбук",            "Wi-Fi",                              "Wi-Fi 5/6",       "media"),
    "console": ("КН", "Игровая консоль",    "HDMI-CEC",                           "Ethernet / Wi-Fi", "media"),
    "soundbar":("СБ", "Саундбар",           "HDMI-CEC / eARC",                    "Ethernet / BT",   "media"),
    "monitor": ("МН", "Монитор",            "—",                                  "HDMI / DP",       "media"),
}

CAT_COLOR = {k: "#%02x%02x%02x" % v for k, v in P.CAT.items()}

# ---------------------------------------------------------------- мебель
if VD:
    P.FURN = []
    for it in VD["furniture"]:
        x0, y0, x1, y1 = it["box"]
        if (x1 - x0) < 70 or (y1 - y0) < 70:
            continue
        if it.get("round"):
            P.FURN.append(["ellipse", (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2])
        else:
            P.FURN.append(["rect", x0, y0, x1, y1])

# ---------------------------------------------------------------- помещения
rooms = []
for num, name, area, _c, poly, lx, ly in P.ROOMS:
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    box = [min(xs), min(ys), max(xs), max(ys)]
    w, h = box[2] - box[0], box[3] - box[1]
    # у прямоугольных комнат подпись ставим по центру, у Г-образных — как на плане
    label = [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2] if len(poly) == 4 else [lx, ly]
    # три тесных помещения подряд: подписи вразбежку, иначе наезжают друг на друга
    for rn, (dx, dy) in {8: (0, -560), 9: (60, 520), 10: (0, 520)}.items():
        if num == rn:
            label = [label[0] + dx, label[1] + dy]
    rooms.append({
        "num": num, "name": name, "area": area, "poly": poly,
        "label": label, "fill": "#%02x%02x%02x" % _c,
        "lfs": int(min(300, max(190, w / 9.5))),
        "box": box,
    })


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def room_of(x, y):
    for r in rooms:
        if point_in_poly(x, y, r["poly"]):
            return r["num"]
    # ближайшая комната, если точка на стене
    best, bd = rooms[0]["num"], 1e18
    for r in rooms:
        cx = sum(p[0] for p in r["poly"]) / len(r["poly"])
        cy = sum(p[1] for p in r["poly"]) / len(r["poly"])
        d = (cx - x) ** 2 + (cy - y) ** 2
        if d < bd:
            bd, best = d, r["num"]
    return best


ROOM_NAME = {r["num"]: r["name"] for r in rooms}


def near_door(x, y, limit=1300):
    """Датчик у двери логичнее считать датчиком открытия."""
    for orient, start, coord, width, *_ in P.DOORS:
        if orient == "h":
            dx = max(start - x, 0, x - (start + width))
            dy = abs(coord - y)
        else:
            dx = abs(coord - x)
            dy = max(start - y, 0, y - (start + width))
        if (dx * dx + dy * dy) ** 0.5 < limit:
            return True
    return False

devices = []
counter = {}
ip_host = {"camera": 10, "mic": 40, "tablet": 30, "ap": 10, "hub": 20}
zigbee_n = 0
cam_n = 0
mic_n = 0
tab_n = 0


def add(kind, x, y, room=None, label=None, extra_cfg=None, suffix=""):
    code, name, model, proto, cat = TYPES[kind]
    room = room or room_of(x, y)
    key = (room, kind)
    counter[key] = counter.get(key, 0) + 1
    n = counter[key]
    did = "%s-%02d-%02d" % (kind, room, n)
    cfg = {}
    global zigbee_n, cam_n, mic_n, tab_n

    # --- сеть / радио
    if kind in ("camera",):
        cam_n += 1
        cfg.update(vlan=30, ip="192.168.30.%d" % (10 + cam_n), mask="255.255.255.0",
                   gw="192.168.30.1", poe="PoE 802.3af", onvif=1, rtsp="/stream1")
    elif kind == "mic":
        mic_n += 1
        cfg.update(vlan=20, ip="192.168.20.%d" % (40 + mic_n), mask="255.255.255.0",
                   gw="192.168.20.1", ssid="HOME-DOM", band="2.4 ГГц", channel=6)
    elif kind == "tablet":
        tab_n += 1
        cfg.update(vlan=20, ip="192.168.20.%d" % (30 + tab_n), mask="255.255.255.0",
                   gw="192.168.20.1", ssid="HOME-DOM", band="5 ГГц", channel=44)
    elif kind in ("lamp", "socket", "thermo", "sensor", "water", "gas", "lock", "kitchen", "valve"):
        zigbee_n += 1
        cfg.update(ieee="0x00158D00%06X" % (0xA10000 + zigbee_n * 7), channel=15,
                   lqi=90 - zigbee_n % 25, battery=100 - (zigbee_n * 13) % 45)

    # --- функциональные настройки и состояние
    if kind == "lamp":
        cfg.update(on=0, level=100, ct=3000, mode="авто", delay=0)
    elif kind == "socket":
        cfg.update(on=0, power=0, energy=0, timer=0, protect=1200)
    elif kind == "thermo":
        cfg.update(target=21, current=20.5, mode="авто", window=1, boost=0)
    elif kind == "sensor":
        cfg.update(motion=0, sensitivity=2, hold=60,
                   role="открытие" if near_door(x, y) else "движение")
    elif kind == "water":
        cfg.update(leak=0, sensitivity=2, siren=1)
    elif kind == "gas":
        cfg.update(role="газ" if room in (8, 11) else "дым", alarm=0, threshold=10,
                   valve_link=1 if room == 8 else 0)
    elif kind == "camera":
        cfg.update(on=1, res="2560×1440", fps=20, night="авто", detect=1, record=1,
                   privacy=0, audio=1)
    elif kind == "lock":
        cfg.update(locked=1, autolock=1, pin="", battery=78, open_count=0, tamper=0)
    elif kind == "mic":
        cfg.update(on=1, volume=45, wake="«Джарвис»", mute=0, lang="ru-RU", tts="локально")
    elif kind == "tablet":
        cfg.update(on=1, bright=70, sleep=120, dash="Дом", kiosk=1, user="владелец")
    elif kind == "hub":
        cfg.update(vlan=10, ip="192.168.10.20", mask="255.255.255.0", gw="192.168.10.1",
                   zigbee_ch=15, pan="0x1A2B", fw="4.3.1", matter=1, paired=0)
    elif kind == "kitchen":
        cfg.update(on=0, speed=2, light=0)
    elif kind == "router":
        cfg.update(vlan=10, ip="192.168.10.1", mask="255.255.255.0", gw="—",
                   dns1="8.8.8.8", dns2="1.1.1.1", nat=1, upnp=0, fw="5.1.2")
    elif kind == "ap":
        cfg.update(vlan=10, ip="192.168.10.11", mask="255.255.255.0", gw="192.168.10.1",
                   ssid="HOME-DOM", band="5 ГГц", channel=44, power=17, poe="PoE 802.3af")
    elif kind == "valve":
        cfg.update(closed=0, auto=1)

    if extra_cfg:
        cfg.update(extra_cfg)

    devices.append({
        "id": did, "code": code, "type": kind, "cat": cat,
        "room": room, "name": "%s — %s%s" % (name, ROOM_NAME.get(room, "?"), suffix),
        "model": model, "proto": proto, "x": x, "y": y,
        "grp": None, "gq": 1, "gx": x, "gy": y, "icon": 0,
        "cfg": cfg,
    })
    return devices[-1]


# ---------------------------------------------------------------- точки схемы
if VD is None:
  for kind, x, y, qty, _cat in P.DEV:
      if qty == 1:
          add(kind, x, y)
      else:
          r = 300
          for i in range(qty):
              a = -math.pi / 2 + 2 * math.pi * i / qty
              add(kind, int(x + r * math.cos(a)) if qty > 1 else x,
                  int(y + r * math.sin(a)) if qty > 1 else y)

# устройства из присланного плана Visio: значок + количество на значке
if VD is not None:
    for gi, it in enumerate(VD["devices"]):
        q = int(it.get("qty") or 1)
        x, y = it["x"], it["y"]
        made = []
        if q == 1:
            made.append(add(it["kind"], x, y))
        else:
            r = 300
            for k in range(q):
                a = -math.pi / 2 + 2 * math.pi * k / q
                made.append(add(it["kind"], int(x + r * math.cos(a)),
                                int(y + r * math.sin(a))))
        for d in made:
            d.update(grp="g%d" % gi, gq=q, gx=x, gy=y, icon=1)
    for gi, it in enumerate(VD["end"]):
        d = add(it["kind"], it["x"], it["y"])
        d.update(grp="e%d" % gi, gq=1, gx=it["x"], gy=it["y"], icon=1)

# три привода крана в котельной (группа E сметы) — у ввода воды
VALVES = []
for x, y in [(4750, 11250), (4750, 11600), (4750, 11950)]:
    VALVES.append(add("valve", x, y, room=8, suffix=" (ввод воды)"))

# четвёртый привод крана (группа E сметы)
VALVES.append(add("valve", 5100, 11950, room=8, suffix=" (ввод воды)"))
for d in VALVES:
    d.update(grp="valves", gq=len(VALVES), gx=4620, gy=11600)

# сетевое оборудование, которого нет на плане, но без него нет сети
net_extra = [
    ("switch", 5950, 11250, 8, " (шкаф автоматики)"),
    ("ups",    5950, 11600, 8, " (шкаф автоматики)"),
    ("server", 5950, 11950, 8, " (шкаф автоматики)"),
    ("ont",    6300, 11250, 8, " (шкаф автоматики)"),
    ("nvr",    6300, 11600, 8, " (шкаф автоматики)"),
]
RACK = []
for kind, x, y, room, suf in net_extra:
    d = add(kind, x, y, room=room, suffix=suf)
    RACK.append(d)
    d["cfg"].update(vlan=10, ip="", mask="255.255.255.0", gw="192.168.10.1")
for d in RACK:
    d.update(grp="rack", gq=len(RACK), gx=5800, gy=11700)

NET_CFG = {
    "switch": dict(ip="192.168.10.2", ports=8, poe_budget=64, poe_used=41,
                   fw="3.0.4", managed=0),
    "ont": dict(ip="192.168.1.1", mode="bridge", gpon="GPON 2.5G/1.25G", fw="V5.0"),
    "ups": dict(ip="", load=118, runtime=24, battery=96, line=230),
    "server": dict(ip="192.168.10.10", cpu=18, ram=42, disk=31, uptime=912,
                   ha="2026.11.4", docker=1, backup="в 03:00, 7 копий"),
    "nvr": dict(ip="192.168.30.2", hdd=2, channels=8, keep=30, fw="4.30.1"),
    "ap": dict(ip="192.168.10.11"),
}
for d in devices:
    for k, v in NET_CFG.items():
        if d["type"] == k:
            d["cfg"].update(v)

# три точки доступа: одна на плане, две добавлены по схеме сети
ap1 = next(d for d in devices if d["type"] == "ap")
ap1["cfg"].update(ip="192.168.10.11", room_name="гостиная", placement="потолок, центр дома")
for i, (x, y, room, ip) in enumerate([(4730, 5300, 4, "192.168.10.12"),
                                      (16200, 600, 13, "192.168.10.13")]):
    d = add("ap", x, y, room=room, suffix=" (по схеме сети)")
    d["cfg"].update(ip=ip, vlan=10, mask="255.255.255.0", gw="192.168.10.1",
                    ssid="HOME-DOM", band="5 ГГц", channel=44 if i else 36, power=17,
                    poe="PoE 802.3af")

# оконечная техника без плана (если Visio не загружен)
if VD is None:
    for kind, x, y in P.END_DEV:
        d = add(kind, x, y)
        d["cfg"].update(vlan=20, ip="192.168.20.%d" % (100 + len([q for q in devices if q["type"] == kind])),
                        mask="255.255.255.0", gw="192.168.20.1", on=0)

# ---------------------------------------------------------------- разведение значков
# Точки в плотных помещениях (котельная, гостиная) слегка расталкиваем, чтобы
# каждый значок на плане был отдельно кликабельным.
MIN_D = 600
LABEL_R = 880
for room in rooms:
    ds = [d for d in devices if d["room"] == room["num"]]
    if len(ds) < 2:
        continue
    bx0, by0, bx1, by1 = room["box"]
    bx0, by0, bx1, by1 = bx0 + 420, by0 + 420, bx1 - 420, by1 - 420
    ghosts = [(room["label"][0], room["label"][1])]
    for _ in range(200):
        moved = False
        for i in range(len(ds)):
            for j in range(i + 1, len(ds)):
                a, b = ds[i], ds[j]
                dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                dist = math.hypot(dx, dy)
                if dist < 1e-6:
                    dx, dy, dist = 1.0, 0.0, 1.0
                if dist < MIN_D:
                    push = (MIN_D - dist) / 2 + 1
                    ux, uy = dx / dist, dy / dist
                    a["x"] -= ux * push
                    a["y"] -= uy * push
                    b["x"] += ux * push
                    b["y"] += uy * push
                    moved = True
        for d in ds:
            for gx, gy in ghosts:
                dx, dy = d["x"] - gx, d["y"] - gy
                dist = math.hypot(dx, dy)
                if dist < LABEL_R:
                    if dist < 1e-6:
                        dx, dy, dist = 1.0, 0.0, 1.0
                    push = LABEL_R - dist + 1
                    d["x"] += dx / dist * push
                    d["y"] += dy / dist * push
                    moved = True
        for d in ds:
            ox, oy = d["x"], d["y"]
            nx = min(max(d["x"], bx0), bx1)
            ny = min(max(d["y"], by0), by1)
            if point_in_poly(nx, ny, room["poly"]):
                d["x"], d["y"] = nx, ny
            else:
                d["x"], d["y"] = ox, oy
        if not moved:
            break

for d in devices:
    d["x"], d["y"] = int(round(d["x"])), int(round(d["y"]))

# сетевые настройки оконечной техники
n_end = 0
for d in devices:
    if d["type"] in ("tv", "pc", "console", "soundbar", "monitor", "laptop") and "vlan" not in d["cfg"]:
        n_end += 1
        d["cfg"].update(vlan=20, ip="192.168.20.%d" % (100 + n_end), mask="255.255.255.0",
                        gw="192.168.20.1", on=0, cec=1)

# ---------------------------------------------------------------- глобальная сеть
PROVIDER = {
    "name": "Ростелеком", "tech": "GPON, оптика до дома", "tariff": "GPON 500 + статический IP",
    "speed": 500, "price": 1250, "static_ip": "95.84.12.37", "gw": "95.84.12.1",
    "dns1": "8.8.8.8", "dns2": "1.1.1.1", "reserve": "4G-модем, ~300 ₽/мес",
    "alts": [["МТС", 950, 500], ["Билайн", 1000, 500], ["МегаФон", 900, 500]],
}
VLANS = [
    {"id": 10, "name": "Управление", "net": "192.168.10.0/24", "gw": "192.168.10.1",
     "dhcp": "100–199", "internet": 1, "isolated": 0, "note": "роутер, коммутатор, AP, сервер, хаб"},
    {"id": 20, "name": "Дом", "net": "192.168.20.0/24", "gw": "192.168.20.1",
     "dhcp": "100–199", "internet": 1, "isolated": 0, "note": "панели, голосовые модули, медиа"},
    {"id": 30, "name": "Камеры", "net": "192.168.30.0/24", "gw": "192.168.30.1",
     "dhcp": "—", "internet": 0, "isolated": 1, "note": "видеонаблюдение, без выхода в интернет"},
    {"id": 40, "name": "Гостевая", "net": "192.168.40.0/24", "gw": "192.168.40.1",
     "dhcp": "100–150", "internet": 1, "isolated": 1, "note": "только интернет, без доступа к дому"},
]
WIFI = [
    {"ssid": "HOME-DOM", "vlan": 20, "band": "5 ГГц", "ch": 44, "hidden": 0, "sec": "WPA2/WPA3", "on": 1},
    {"ssid": "HOME-DOM-2.4", "vlan": 20, "band": "2.4 ГГц", "ch": 6, "hidden": 0, "sec": "WPA2", "on": 1},
    {"ssid": "HOME-CAM", "vlan": 30, "band": "2.4 ГГц", "ch": 11, "hidden": 1, "sec": "WPA2", "on": 1},
    {"ssid": "HOME-GUEST", "vlan": 40, "band": "5 ГГц", "ch": 36, "hidden": 0, "sec": "WPA2", "on": 1},
]
VPN = {"on": 1, "provider": "Surfshark", "proto": "WireGuard", "endpoint": "nl.ams.surfshark.net:51820",
       "price": 230, "route": "весь трафик дома, кроме VLAN 30", "killswitch": 1}
SCENARIOS = [
    {"id": "leak", "name": "Протечка", "cat": "авария", "on": 1,
     "when": "любой датчик протечки сработал дольше 3 с",
     "then": ["приводы кранов закрывают воду", "сирена 100 %", "уведомление на телефон", "свет в санузле и котельной включается"],
     "tags": ["water", "valve", "lamp"]},
    {"id": "gas", "name": "Газ", "cat": "авария", "on": 1,
     "when": "датчик газа в котельной или на кухне",
     "then": ["отсечка газа, привод на вводе", "вытяжка на 3 скорости", "сирена", "уведомление + звонок"],
     "tags": ["gas", "valve", "kitchen"]},
    {"id": "fire", "name": "Пожар", "cat": "авария", "on": 1,
     "when": "дым в котельной или на кухне",
     "then": ["свет во всех комнатах 100 %", "замки открываются", "сирена", "уведомление"],
     "tags": ["gas", "lock", "lamp"]},
    {"id": "guard", "name": "Охрана", "cat": "безопасность", "on": 1,
     "when": "кнопка охраны, замок или приложение",
     "then": ["датчики движения на охране", "камеры пишут в архив", "отопление 16 °C", "свет выключен"],
     "tags": ["sensor", "camera", "thermo"]},
    {"id": "motion", "name": "Свет по движению", "cat": "свет", "on": 1,
     "when": "датчик движения в комнате, освещённость ниже порога",
     "then": ["свет 70 % днём и 15 % ночью", "выключается через 2 минуты после движения"],
     "tags": ["sensor", "lamp"]},
    {"id": "morning", "name": "Утро", "cat": "сценарий", "on": 1,
     "when": "будни 07:00",
     "then": ["свет в спальнях 40 %", "термоголовки 22 °C", "кофеварка на кухне", "новости голосом"],
     "tags": ["lamp", "thermo", "mic"]},
    {"id": "cinema", "name": "Кино", "cat": "сценарий", "on": 1,
     "when": "кнопка на панели гостиной или голос",
     "then": ["свет 15 %, шторы", "телевизор и саундбар по HDMI-CEC", "уведомления тихо"],
     "tags": ["lamp", "tv", "soundbar"]},
    {"id": "game", "name": "Игра", "cat": "сценарий", "on": 1,
     "when": "включение консоли или ПК",
     "then": ["свет 20 %, подсветка стола 40 %", "режим «не беспокоить»"],
     "tags": ["lamp", "console", "pc"]},
    {"id": "silence", "name": "Тишина", "cat": "сценарий", "on": 1,
     "when": "поздравление «тишина» или время после 23:00",
     "then": ["голосовые ответы шёпотом", "уведомления только тревоги", "свет 5 %"],
     "tags": ["mic", "lamp"]},
    {"id": "voice", "name": "Голосом", "cat": "управление", "on": 1,
     "when": "обращение к агенту в голосовых зонах дома",
     "then": ["понимает просьбы вида «свет на кухне 50 %»", "сложные сценарии пишет Claude", "ответ вслух"],
     "tags": ["mic"]},
    {"id": "away", "name": "Отпуск", "cat": "сценарий", "on": 1,
     "when": "уход из дома дольше 30 минут",
     "then": ["свет по случайному расписанию вечером", "отопление 16 °C", "камеры в режим «все события»", "имитация присутствия"],
     "tags": ["lamp", "thermo", "camera"]},
]
BUDGET = [
    ["Сеть и сервер", 645984, "роутер, коммутатор, 3 × AP, хаб, сервер, ИБП"],
    ["Голос, панели, интерфейсы", 141003, "6 × Voice PE, 6 колонок и усилителей, 3 × Xiaomi Pad 7"],
    ["Безопасность и датчики", 197656, "движение, открытие, протечка, температура, дым, газ, замки, камеры"],
    ["Свет и климат", 104574, "18 реле света, 8 термоголовок"],
    ["Вода", 28800, "4 привода крана"],
]
BUDGET_TOTAL = {"system": 1118017, "end": 597962, "works": 115000, "all": 1830979,
                "month": 11000, "claude": 9200, "vpn": 230, "isp": 1250}

HOUSE = {
    "meta": {
        "title": "Умный дом — коттедж 142,1 м²",
        "size": "14 550 × 13 580 мм",
        "rooms": 14,
        "authors": "Рахманов Фирдавс · Боровков Мирослав · Ширяев Егор",
        "group": "СА1-31 · 2026",
    },
    "bldg": P.BLDG, "ext": P.EXT, "part": P.PART,
    "rooms": rooms,
    "walls": P.WALLS, "windows": P.WINDOWS, "doors": P.DOORS,
    "gate": P.GATE, "terrace": P.TERRACE_LINES,
    "furniture": [list(f) for f in P.FURN],
    "devices": devices,
    "types": {k: {"code": v[0], "name": v[1], "model": v[2], "proto": v[3], "cat": v[4]}
              for k, v in TYPES.items()},
    "colors": CAT_COLOR,
    "legend": [[a, b, c] for a, b, c in P.LEGEND],
    "planImg": ({"src": PLAN_IMG["src"], "mm": PLAN_IMG["mm"]} if PLAN_IMG else None),
    "provider": PROVIDER, "vlans": VLANS, "wifi": WIFI, "vpn": VPN,
    "scenarios": SCENARIOS, "budget": BUDGET, "budget_total": BUDGET_TOTAL,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
body = json.dumps(HOUSE, ensure_ascii=False, separators=(",", ":"))
with open(OUT, "w", encoding="utf-8") as f:
    f.write("/* Данные дома. Сгенерировано tools/make_site.py — правьте план там. */\n")
    f.write("window.HOUSE = ")
    f.write(body)
    f.write(";\n")

by_type = {}
for d in devices:
    by_type[d["type"]] = by_type.get(d["type"], 0) + 1
print("устройств:", len(devices))
print(", ".join("%s=%d" % (k, v) for k, v in sorted(by_type.items(), key=lambda x: -x[1])))
print("файл:", OUT, os.path.getsize(OUT), "байт")
