# -*- coding: utf-8 -*-
"""Разбор присланного Visio-файла плана в данные для сайта.

Читает visio/pages/page1.xml, восстанавливает абсолютные координаты фигур
(с учётом вложенности), переводит дюймы страницы в миллиметры плана
(масштаб 1:40) и раскладывает фигуры по классам: помещения, стены, окна,
двери, мебель, значки устройств, оконечная техника.

  python3 tools/import_vsdx.py /tmp/new.vsdx            # отчёт, без записи
  python3 tools/import_vsdx.py /tmp/new.vsdx --write    # + tools/plan_vsdx.py
"""
import json
import math
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_data as P

NS = "{http://schemas.microsoft.com/office/visio/2012/main}"
SCALE = 40.0          # чертёж 1:40
IN = 25.4


def cells(sh):
    return {c.get("N"): c.get("V") for c in sh.findall(NS + "Cell")}


def text_of(sh):
    t = sh.find(NS + "Text")
    if t is None:
        return ""
    return " ".join("".join(t.itertext()).split())


def num(c, default=0.0):
    try:
        return float(c)
    except (TypeError, ValueError):
        return default


def color(c):
    v = (c or "").strip()
    if v.startswith("#") and len(v) == 7:
        return v.lower()
    return None


def geometry(sh):
    """Контур фигуры в локальных координатах (от левого нижнего угла габарита)."""
    for sec in sh.findall(NS + "Section"):
        if sec.get("N") != "Geometry":
            continue
        pts = []
        for row in sec.findall(NS + "Row"):
            rc = {c.get("N"): c.get("V") for c in row.findall(NS + "Cell")}
            if "X" in rc and "Y" in rc:
                pts.append((num(rc["X"]), num(rc["Y"])))
        if len(pts) >= 3:
            return pts
    return None


def collect(path):
    z = zipfile.ZipFile(path)
    pages = ET.fromstring(z.read("visio/pages/pages.xml"))
    ps = pages.find(NS + "Page/" + NS + "PageSheet")
    pc = {c.get("N"): c.get("V") for c in ps.findall(NS + "Cell")}
    page_w = num(pc.get("PageWidth"))
    page_h = num(pc.get("PageHeight"))

    root = ET.fromstring(z.read("visio/pages/page1.xml"))
    out = []

    def walk(node, ox, oy, depth):
        for sh in node.findall(NS + "Shape"):
            c = cells(sh)
            # положение габарита в координатах страницы (дюймы, ось Y вверх)
            pinx, piny = num(c.get("PinX")), num(c.get("PinY"))
            w, h = num(c.get("Width")), num(c.get("Height"))
            lpx = num(c.get("LocPinX"), w / 2)
            lpy = num(c.get("LocPinY"), h / 2)
            x0 = ox + pinx - lpx
            y0 = oy + piny - lpy
            name = sh.get("Name") or ""
            out.append({
                "name": name, "depth": depth, "text": text_of(sh),
                "x0": x0, "y0": y0, "w": w, "h": h,
                "fill": color(c.get("FillForegnd")),
                "line": color(c.get("LineColor")),
                "geo": geometry(sh),
                "master": sh.get("Master"),
                "type": sh.get("Type") or "",
            })
            nest = sh.find(NS + "Shapes")
            if nest is not None:
                # координаты детей заданы относительно точки привязки (Pin) родителя
                walk(nest, x0, y0, depth + 1)

    walk(root.find(NS + "Shapes"), 0.0, 0.0, 0)
    return out, page_w, page_h


CAT_COLORS = {"#294f89": "net", "#be3e32": "sec", "#187a8c": "cli", "#2478ba": "wat",
              "#ce6a0c": "gas", "#c68a1e": "lgt", "#6e4ca8": "ui", "#48484e": "lock",
              "#a6467a": "kit", "#3c3c42": "media"}
KINDS = {"lamp", "socket", "thermo", "sensor", "water", "gas", "camera", "lock", "mic",
         "tablet", "hub", "kitchen", "router", "ap", "tv", "soundbar", "console", "pc",
         "monitor", "laptop", "server", "switch", "ont", "nvr", "ups", "valve"}
END_KINDS = {"tv", "soundbar", "console", "pc", "monitor", "laptop"}
SKIP_PREFIX = ("Стена", "Окно", "Стекло", "Проём", "Полотно", "Дуга", "Контур",
               "Направляющая", "Заголовок", "Подзаголовок", "Легенда", "Подпись",
               "Пояснение", "Примечание", "Плашка", "Название", "Площадь", "Количество")
# типы, которыми дорисовываем сеть, когда на плане показаны только значки по схеме
NET_KINDS = {"server", "switch", "ont", "nvr", "ups"}


def pip(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            inside = not inside
        j = i
    return inside


def build_devices(dev_icons, end_icons, badges):
    """Иконки -> устройства с типом и количеством."""
    old = [(k, x, y, q, c) for k, x, y, q, c in P.DEV]
    old_end = [(k, x, y) for k, x, y in P.END_DEV]
    out, ends = [], []

    def nearest(x, y, cat, limit=650):
        best, bd = None, 1e9
        for k, dx, dy, q, c in old:
            d = math.hypot(x - dx, y - dy)
            if c != cat:
                d *= 1.6
            if d < bd:
                bd, best = d, (k, q, c)
        return (best, bd) if bd <= limit else (None, bd)

    def nearest_end(x, y, limit=900):
        best, bd = None, 1e9
        for k, dx, dy in old_end:
            d = math.hypot(x - dx, y - dy)
            if d < bd:
                bd, best = d, k
        return best if bd <= limit else None

    def badge_at(x, y, limit=700):
        best, bd = 0, 1e9
        for bx, by, v in badges:
            d = math.hypot(x - bx, y - by)
            if d < bd:
                bd, best = d, v
        return best if bd <= limit else 0

    for ic in dev_icons:
        x, y, cat, kind = ic["x"], ic["y"], ic["cat"], ic["kind"]
        if cat == "media" or kind in END_KINDS:
            k = kind if kind in END_KINDS else (nearest_end(x, y) or "tv")
            ends.append({"kind": k, "x": x, "y": y})
            continue
        q = badge_at(x, y)
        if not kind:
            match, _d = nearest(x, y, cat)
            if match:
                kind = match[0]
                if not q:
                    q = match[1]
        if not kind:
            room = 0
            for n, nm, ar, c, poly, lx, ly in P.ROOMS:
                if pip(x, y, poly):
                    room = n
            kind = {"cli": "socket", "sec": "sensor", "lgt": "lamp", "wat": "water",
                    "gas": "gas", "ui": "mic", "net": "ap", "lock": "lock",
                    "kit": "kitchen"}.get(cat, "sensor")
            if kind == "socket" and room:
                has_thermo = any(d["kind"] == "thermo" and abs(d["x"] - x) < 2600 and
                                 abs(d["y"] - y) < 2600 for d in out)
                if not has_thermo:
                    kind = "thermo"
        out.append({"kind": kind, "x": x, "y": y, "qty": q or 1, "cat": cat})
    return out, ends


def main(path, write=False):
    shapes, pw, ph = collect(path)
    top = shapes
    print("верхних фигур: %d, вложенных: %d" % (
        len([s for s in shapes if s["depth"] == 0]), len([s for s in shapes if s["depth"] > 0])))

    # ---- нормировка координат: мм, ось Y вниз, начало — левый верхний угол дома
    walls = [s for s in top if s["name"].startswith("Стена ")]
    xs, ys = [], []
    for s in walls:
        xs += [s["x0"], s["x0"] + s["w"]]
        ys += [s["y0"], s["y0"] + s["h"]]
    ox, oy = (min(xs), max(ys)) if xs else (0, max(page_h for _ in [0]))

    def mm(v):
        return (v - ox) * IN * SCALE

    def mmy(v):
        return (oy - v) * IN * SCALE

    def bbox(s):
        return (mm(s["x0"]), mmy(s["y0"] + s["h"]), mm(s["x0"] + s["w"]), mmy(s["y0"]))

    rooms, walls_out, windows, doors, furn, dev, end, terr, labels = [], [], [], [], [], [], [], [], []
    gate = None

    for s in top:
        nm = s["name"]
        if s["depth"] > 0:
            continue          # внутренности составных фигур Visio не нужны
        if nm.startswith("Помещение"):
            n = int(nm.split()[1])
            title = nm.split("—", 1)[1].strip() if "—" in nm else ""
            poly = None
            if s["geo"]:
                poly = [(round(mm(s["x0"] + x)), round(mmy(s["y0"] + y))) for x, y in s["geo"]]
            else:
                poly = [(round(mm(s["x0"])), round(mmy(s["y0"] + s["h"]))),
                        (round(mm(s["x0"] + s["w"])), round(mmy(s["y0"] + s["h"]))),
                        (round(mm(s["x0"] + s["w"])), round(mmy(s["y0"]))),
                        (round(mm(s["x0"])), round(mmy(s["y0"])))]
            rooms.append({"num": n, "name": title, "poly": poly,
                          "fill": s["fill"] or "#faf7ef"})
        elif nm.startswith("Стена"):
            x0, y0, x1, y1 = bbox(s)
            walls_out.append((x0, y0, x1, y1))
        elif nm.startswith("Окно"):
            x0, y0, x1, y1 = bbox(s)
            windows.append((x0, y0, x1, y1))
        elif nm.startswith("Проём двери") or nm.startswith("Полотно двери"):
            x0, y0, x1, y1 = bbox(s)
            doors.append((nm, x0, y0, x1, y1))
        elif nm.startswith("Проём ворот") or nm.startswith("Полотно ворот"):
            x0, y0, x1, y1 = bbox(s)
            gate = (x0, y0, x1, y1) if gate is None else gate
        elif nm.startswith("Контур террасы"):
            x0, y0, x1, y1 = bbox(s)
            terr.append((x0, y0, x1, y1))
        elif nm.startswith("Значок:"):
            x0, y0, x1, y1 = bbox(s)
            dev.append({"kind": nm.split(":", 1)[1].strip(),
                        "x": round((x0 + x1) / 2), "y": round((y0 + y1) / 2),
                        "r": round((x1 - x0) / 2)})
        elif nm.startswith("Оконечное устройство:"):
            x0, y0, x1, y1 = bbox(s)
            end.append({"kind": nm.split(":", 1)[1].strip(),
                        "x": round((x0 + x1) / 2), "y": round((y0 + y1) / 2)})
        elif nm.startswith("Название ") or nm.startswith("Площадь "):
            labels.append((nm, s["text"], s["x0"], s["y0"]))
        elif nm.startswith(("Количество", "Плашка", "Заголовок", "Подзаголовок", "Легенда",
                            "Подпись", "Пояснение", "Примечание", "Стекло", "Дуга двери")):
            continue
        else:
            # всё остальное сверху — мебель и техника со стоковых трафаретов
            x0, y0, x1, y1 = bbox(s)
            if abs(x1 - x0) < 30 or abs(y1 - y0) < 30:
                continue
            furn.append({"name": nm or "Мебель", "box": (x0, y0, x1, y1),
                         "round": nm.lower().startswith(("овальн", "унитаз", "раковин", "кругл"))})

    rooms.sort(key=lambda r: r["num"])

    # ---- значки: устройства и легенда
    CAT = {"#294f89": "net", "#be3e32": "sec", "#187a8c": "cli", "#2478ba": "wat",
           "#ce6a0c": "gas", "#c68a1e": "lgt", "#6e4ca8": "ui", "#48484e": "lock",
           "#a6467a": "kit", "#3c3c42": "media"}
    dev_icons, badges_xy, furn2 = [], [], furn
    for s_ in top:
        w_mm, h_mm = s_["w"] * IN * SCALE, s_["h"] * IN * SCALE
        if 460 <= w_mm <= 640 and abs(w_mm - h_mm) < 50 and (s_["fill"] in CAT):
            nm = s_["name"]
            kind = ""
            if nm.startswith("Значок:"):
                k = nm.split(":", 1)[1].strip()
                kind = k if k in KINDS else ""
            x = round(mm(s_["x0"] + s_["w"] / 2))
            y = round(mmy(s_["y0"] + s_["h"] / 2))
            inside = -400 < x < 19600 and -2200 < y < 15600
            if not inside:
                continue          # значки легенды за пределами плана
            if not kind and nm.startswith("Значок"):
                continue          # подпись легенды кириллицей
            dev_icons.append({"x": x, "y": y, "cat": CAT[s_["fill"]], "kind": kind})
        elif s_["text"].strip().isdigit() and w_mm < 420 and s_["fill"] in ("#ffffff", None):
            badges_xy.append((round(mm(s_["x0"] + s_["w"] / 2)),
                              round(mmy(s_["y0"] + s_["h"] / 2)), int(s_["text"])))

    # площади и подписи из текстовых плашек
    area_of, lab_of = {}, {}
    for nm, txt, x, y in labels:
        n = int(nm.split()[1])
        if nm.startswith("Площадь"):
            area_of[n] = txt
        else:
            lab_of[n] = txt

    report = {
        "страница, мм": [round(pw * IN), round(ph * IN)],
        "фигур всего": len(shapes),
        "помещения": len(rooms),
        "стены": len(walls_out),
        "окна": len(windows),
        "двери (проёмы+полотна)": len(doors),
        "мебель и техника": len(furn),
        "значки устройств": len(dev),
        "оконечная техника": len(end),
        "контуры террас": len(terr),
        "площади найдены": len(area_of),
    }
    kinds = {}
    for d in dev:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    report["устройства по типам"] = kinds
    print(json.dumps(report, ensure_ascii=False, indent=2))

    if rooms:
        r1 = rooms[0]
        print("первое помещение:", r1["num"], r1["name"], r1["poly"][:4])
    print("габарит дома, мм:", round(max(r["poly"][0][0] for r in rooms)),
          "…")

    devices, ends = build_devices(dev_icons, [], badges_xy)
    print("иконок устройств:", len(dev_icons), "| бейджей количества:", len(badges_xy))
    print("устройства по типам:", {k: sum(1 for d in devices if d["kind"] == k)
                                   for k in sorted({d["kind"] for d in devices})})
    print("единиц с количеством:", sum(d["qty"] for d in devices),
          "| оконечной техники:", len(ends))

    if write:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan_vsdx.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"rooms": rooms, "walls": walls_out, "windows": windows,
                       "doors": doors, "furniture": furn2, "devices": devices,
                       "end": ends, "terrace": terr, "gate": gate,
                       "areas": area_of, "labels": lab_of}, f, ensure_ascii=False,
                      indent=1)
        print("записано:", out)
    return rooms, walls_out, windows, doors, furn, dev, end


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    default = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "План_1_этажа_Умный_дом.vsdx")
    main(args[0] if args else default, write="--write" in sys.argv)
