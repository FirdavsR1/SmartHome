# -*- coding: utf-8 -*-
"""Подготовка картинки плана для сайта.

Берёт JPEG, который автор работы выгрузил из Visio, находит по толстым тёмным
стенам габарит дома (14 550 × 13 580 мм), строит пересчёт «пиксели ↔ миллиметры»,
обрезает лист до плана (без заголовка и легенды) и сохраняет docs/img/plan.jpg
вместе с привязкой в tools/plan_image.json.

  python3 tools/make_plan_image.py "/путь/к/плану.jpg"
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

BLDG_X0, BLDG_Y0, BLDG_X1, BLDG_Y1 = 0, 0, 14521, 13580   # наружные стены, мм
# что оставить в кадре (мм): дом + терраса и зимний сад + небольшой запас
mm_x0, mm_y0, mm_x1, mm_y1 = -500, -2150, 19600, 15350
OUT_DIR = "/home/user/SmartHome/docs/img"
OUT_JSON = "/home/user/SmartHome/tools/plan_image.json"


def find_walls(im):
    a = np.asarray(im.convert("RGB"))
    dark = ((a[:, :, 0] < 95) & (a[:, :, 1] < 95) & (a[:, :, 2] < 105)).astype(np.uint8)
    thick = Image.fromarray(dark * 255).filter(ImageFilter.MinFilter(7))
    arr = np.asarray(thick) > 128
    h, w = arr.shape
    arr[:, int(w * 0.72):] = False        # колонка легенды справа
    ys, xs = np.nonzero(arr)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), a


def main(src):
    im = Image.open(src)
    x0, y0, x1, y1, a = find_walls(im)
    sx = (x1 - x0) / float(BLDG_X1 - BLDG_X0)
    sy = (y1 - y0) / float(BLDG_Y1 - BLDG_Y0)
    print("габарит стен в пикселях:", (x0, y0, x1, y1))
    print("масштаб: %.5f px/мм по X, %.5f px/мм по Y (1 px ≈ %.1f мм)" % (sx, sy, 1 / sx))

    def to_px(mx, my):
        return x0 + (mx - BLDG_X0) * sx, y0 + (my - BLDG_Y0) * sy

    cx0, cy0 = to_px(mm_x0, mm_y0)
    cx1, cy1 = to_px(mm_x1, mm_y1)
    cx0, cy0 = max(0, int(cx0)), max(0, int(cy0))
    cx1, cy1 = min(im.width, int(cx1)), min(im.height, int(cy1))
    crop = im.crop((cx0, cy0, cx1, cy1)).convert("RGB")
    print("обрезка:", (cx0, cy0, cx1, cy1), "->", crop.size)

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "plan.jpg")
    crop.save(path, quality=90, optimize=True, progressive=True)

    # привязка: какой прямоугольник в мм покрывает картинка
    mx0 = BLDG_X0 + (cx0 - x0) / sx
    my0 = BLDG_Y0 + (cy0 - y0) / sy
    mx1 = BLDG_X0 + (cx1 - x0) / sx
    my1 = BLDG_Y0 + (cy1 - y0) / sy
    data = {
        "src": "img/plan.jpg",
        "mm": [round(mx0), round(my0), round(mx1), round(my1)],
        "px": [crop.width, crop.height],
        "scale": round(sx, 6),
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("картинка:", path, os.path.getsize(path), "байт")
    print("привязка (мм):", data["mm"])
    return data


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else \
        "/tmp/arena-coding-uploads/План_1_этажа_Умный_дом (1).jpg"
    main(src)
