# -*- coding: utf-8 -*-
"""Грубый рендер .pptx в PNG — чтобы проверить вёрстку без PowerPoint.

Рисует подложку, картинки, таблицы и текст (с переносом) приблизительно так,
как это покажет PowerPoint. Нужен только для проверки переполнений и наложений.
"""
import sys
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Emu

PPI = 96.0
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(sz, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, max(6, int(round(sz))))


def emu2px(v):
    return int(round(v / 914400.0 * PPI))


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render(path, out_prefix):
    prs = Presentation(path)
    W, H = emu2px(prs.slide_width), emu2px(prs.slide_height)
    files = []
    for idx, slide in enumerate(prs.slides, start=1):
        img = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(img)
        for sh in slide.shapes:
            l, t = emu2px(sh.left), emu2px(sh.top)
            w, h = emu2px(sh.width), emu2px(sh.height)
            if sh.shape_type == 13 or getattr(sh, "image", None) is not None:
                try:
                    pic = Image.open(sh.image.blob and __import__("io").BytesIO(sh.image.blob))
                    img.paste(pic.convert("RGB").resize((w, h)), (l, t))
                    continue
                except Exception:
                    pass
            if getattr(sh, "has_table", False) and sh.has_table:
                tbl = sh.table
                y = t
                cx = []
                x = l
                for c in tbl.columns:
                    cw = emu2px(c.width)
                    cx.append((x, cw))
                    x += cw
                for ri, row in enumerate(tbl.rows):
                    rh = emu2px(row.height)
                    for ci, cell in enumerate(row.cells):
                        x0, cw = cx[ci]
                        head = ri == 0
                        d.rectangle([x0, y, x0 + cw, y + rh],
                                    fill=(68, 114, 196) if head else
                                    ((242, 242, 242) if ri % 2 == 0 else "white"),
                                    outline=(150, 150, 150))
                        size = 14
                        bold = head
                        for p in cell.text_frame.paragraphs:
                            for r in p.runs:
                                if r.font.size:
                                    size = r.font.size.pt
                                bold = bold or bool(r.font.bold)
                        fnt = f(size * PPI / 72.0, bold)
                        txt = cell.text
                        lines = wrap(d, txt, fnt, cw - 12)
                        ty = y + (rh - len(lines) * (size * 1.25 * PPI / 72)) / 2 + 2
                        for ln in lines:
                            d.text((x0 + 6, ty), ln, font=fnt,
                                   fill="white" if head else (30, 30, 30))
                            ty += size * 1.25 * PPI / 72
                    y += rh
                continue
            if sh.has_text_frame and sh.text_frame.text.strip():
                y = t
                for p in sh.text_frame.paragraphs:
                    size, bold = 18, False
                    for r in p.runs:
                        if r.font.size:
                            size = r.font.size.pt
                        bold = bold or bool(r.font.bold)
                    fnt = f(size * PPI / 72.0, bold)
                    lines = wrap(d, p.text, fnt, w - 8)
                    indent = p.level * 20
                    for ln in lines:
                        d.text((l + indent, y), ln, font=fnt, fill=(30, 30, 30))
                        y += size * 1.3 * PPI / 72
                    y += 6
                if y > t + h + 4:
                    d.rectangle([l, t + h, l + 6, y], fill=(255, 0, 0))
        fn = "%s_%02d.png" % (out_prefix, idx)
        img.save(fn)
        files.append(fn)
    return files


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "/home/user/SmartHome/output/Презентация_Умный_дом.pptx"
    pref = sys.argv[2] if len(sys.argv) > 2 else "/tmp/slide"
    for p in render(src, pref):
        print(p)
