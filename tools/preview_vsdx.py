# -*- coding: utf-8 -*-
"""Предпросмотр .vsdx: растеризует фигуры прямо из page1.xml (проверка того,
что реально записано в файл, без Visio)."""
import math
import sys
import zipfile
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

NS = "{http://schemas.microsoft.com/office/visio/2012/main}"
DPI = 150
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def col(v, default=None):
    if not v:
        return default
    v = v.strip()
    if v.startswith("#"):
        h = v[1:]
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return default


def main(path, out):
    z = zipfile.ZipFile(path)
    pages = ET.fromstring(z.read("visio/pages/pages.xml"))
    ps = pages.find(NS + "Page/" + NS + "PageSheet")
    cells = {c.get("N"): c.get("V") for c in ps.findall(NS + "Cell")}
    W = int(float(cells["PageWidth"]) * DPI)
    H = int(float(cells["PageHeight"]) * DPI)
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    root = ET.fromstring(z.read("visio/pages/page1.xml"))
    n_shapes = 0
    for sh in root.find(NS + "Shapes").findall(NS + "Shape"):
        n_shapes += 1
        cs = {c.get("N"): c.get("V") for c in sh.findall(NS + "Cell")}
        FLIP = True
        pw, ph = float(cs["PinX"]) * DPI, float(cs["PinY"]) * DPI
        w, h = float(cs["Width"]) * DPI, float(cs["Height"]) * DPI
        x0 = pw - float(cs["LocPinX"]) * DPI
        y0 = H - (ph + float(cs["LocPinY"]) * DPI)     # Visio: ось Y снизу вверх
        x1, y1 = x0 + w, y0 + h
        px, py = x0, y0

        fillv = cs.get("FillForegnd")
        fill = col(fillv) if cs.get("FillPattern", "1") != "0" else None
        line = col(cs.get("LineColor")) if cs.get("LinePattern", "1") != "0" else None
        lw = max(1, int(round(float(cs.get("LineWeight", "0.01)")) * DPI / 1.0))) \
            if False else max(1, int(round(float(cs.get("LineWeight", "0.006")) * DPI)))
        rounding = float(cs.get("Rounding", "0")) * DPI

        secs = sh.findall(NS + "Section[@N='Geometry']")
        for sec in secs:
            sc = {c.get("N"): c.get("V") for c in sec.findall(NS + "Cell")}
            nofill = sc.get("NoFill", "0") == "1"
            noline = sc.get("NoLine", "0") == "1"
            pts = []
            for row in sec.findall(NS + "Row"):
                rc = {c.get("N"): c.get("V") for c in row.findall(NS + "Cell")}
                pts.append((x0 + float(rc["X"]) * DPI, y0 + (h - float(rc["Y"]) * DPI)))
            if len(pts) < 2:
                continue
            f = None if nofill else fill
            l = None if noline else line
            closed = len(pts) > 3 and abs(pts[0][0] - pts[-1][0]) < 0.6 and abs(pts[0][1] - pts[-1][1]) < 0.6
            if closed and rounding > 1:
                d.rounded_rectangle([min(p[0] for p in pts), min(p[1] for p in pts),
                                     max(p[0] for p in pts), max(p[1] for p in pts)],
                                    radius=rounding, fill=f, outline=l, width=lw)
                continue
            if f:
                d.polygon(pts, fill=f)
            if l:
                d.line(pts, fill=l, width=lw, joint="curve")

        txt = sh.find(NS + "Text")
        if txt is not None and (txt.text or "").strip():
            size = 11.0
            color = (32, 32, 32)
            bold = False
            ch = sh.find(NS + "Section[@N='Character']")
            if ch is not None:
                row = ch.find(NS + "Row")
                rc = {c.get("N"): c.get("V") for c in row.findall(NS + "Cell")}
                size = float(rc.get("Size", 11 / 72)) * 72
                color = col(rc.get("Color"), (32, 32, 32))
                bold = rc.get("Style") == "1"
            fnt = ImageFont.truetype(FONT_B if bold else FONT, max(6, int(size * DPI / 72)))
            t = (txt.text or "").strip()
            bb = d.textbbox((0, 0), t, font=fnt)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            ha = cs.get("HorzAlign", "1")
            if ha == "0":
                tx0 = px + 0.01 * DPI
            elif ha == "2":
                tx0 = px + w - tw - 0.01 * DPI
            else:
                tx0 = px + (w - tw) / 2
            d.text((tx0 - bb[0], py + (h - th) / 2 - bb[1]), t, font=fnt, fill=color)

    img.save(out)
    print("preview:", out, img.size, "shapes:", n_shapes)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else
         "/home/user/SmartHome/output/План_1_этажа_Умный_дом.vsdx",
         sys.argv[2] if len(sys.argv) > 2 else "/tmp/prev.png")
