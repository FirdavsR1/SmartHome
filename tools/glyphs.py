# -*- coding: utf-8 -*-
"""Пиктограммы устройств: наборы путей в единичном квадрате (-1…1, Y вверх).

Формат пути: (список точек, замкнут ли контур, заливать ли).
Используется и в Visio (фигуры), и в PNG (растр).
"""
import math


def _r(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def _c(cx, cy, r, n=18):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n))
            for i in range(n + 1)]


def _a(cx, cy, r, a0, a1, n=10):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _l(x0, y0, x1, y1):
    return [(x0, y0), (x1, y1)]


def glyph(kind):
    if kind == "camera":
        return [(_r(-0.72, -0.42, 0.72, 0.42), True, False),
                (_c(0, 0, 0.24), True, False),
                (_l(0.5, -0.42, 0.95, -0.95), False, False)]
    if kind == "tablet":
        return [(_r(-0.5, -0.72, 0.5, 0.72), True, False),
                (_l(-0.29, -0.45, 0.29, -0.45), False, False)]
    if kind == "server":
        return [(_r(-0.54, -0.72, 0.54, 0.72), True, False),
                (_l(-0.33, 0.32, 0.33, 0.32), False, False),
                (_l(-0.33, 0, 0.33, 0), False, False),
                (_l(-0.33, -0.32, 0.33, -0.32), False, False)]
    if kind == "router":
        return [(_r(-0.72, -0.07, 0.72, 0.58), True, False),
                (_l(-0.36, 0.58, -0.36, 1.0), False, False),
                (_l(0.36, 0.58, 0.36, 1.0), False, False)]
    if kind == "hub":
        return [(_r(-0.58, -0.58, 0.58, 0.58), True, False),
                (_c(0, 0, 0.2), True, False)]
    if kind == "ap":
        return [(_a(0, 0.32, 0.79, 180, 360), False, False),
                (_l(-0.72, -0.32, 0.72, -0.32), False, False),
                (_a(0, 0.32, 0.4, 180, 360), False, False)]
    if kind == "sensor":
        return [(_r(-0.55, -0.55, 0.3, 0.55), True, False),
                (_a(0.3, 0.28, 0.5, 250, 110), False, False),
                (_a(0.3, -0.34, 0.5, 110, 250), False, False)]
    if kind == "lamp":
        return [(_c(0, 0.24, 0.6), True, False),
                (_l(-0.3, -0.42, 0.3, -0.42), False, False),
                (_l(-0.22, -0.72, 0.22, -0.72), False, False)]
    if kind == "thermo":
        return [(_c(0, 0, 0.62), True, False),
                (_l(0, -0.36, 0.26, 0.26), False, False)]
    if kind == "water":
        return [([(0, 0.95), (0.68, 0.0), (0.4, -0.55), (0, -0.75), (-0.4, -0.55), (-0.68, 0.0), (0, 0.95)],
                 True, False)]
    if kind == "fire":
        return [([(0, 0.98), (0.54, 0.1), (0.78, -0.5), (0, -0.78), (-0.78, -0.5), (-0.4, -0.2), (0, 0.98)],
                 True, False),
                (_l(0, -0.1, 0, 0.5), False, False)]
    if kind == "lock":
        return [(_r(-0.62, -0.62, 0.62, 0.12), True, False),
                (_a(0, 0.12, 0.44, 0, 180), False, False)]
    if kind == "mic":
        return [(_r(-0.32, -0.5, 0.32, 0.35), True, False),
                (_a(0, -0.5, 0.32, 180, 360), False, False),
                (_a(0, 0.1, 0.68, 200, 340), False, False),
                (_l(0, -0.85, 0, -0.98), False, False)]
    if kind == "socket":
        return [(_r(-0.66, -0.66, 0.66, 0.66), True, False),
                (_l(-0.24, -0.16, -0.24, 0.16), False, False),
                (_l(0.24, -0.16, 0.24, 0.16), False, False)]
    if kind == "kitchen":
        return [(_a(-0.2, -0.25, 0.6, 180, 360), False, False),
                (_l(-0.8, -0.25, -0.8, 0.56), False, False),
                (_l(-0.8, 0.56, 0.6, 0.56), False, False),
                (_l(0.4, -0.25, 0.6, -0.5), False, False)]
    # ---- оконечные устройства ----
    if kind == "tv":
        return [(_r(-0.9, -0.52, 0.9, 0.5), True, False),
                (_l(-0.26, -0.86, 0.26, -0.86), False, False),
                (_l(0, -0.52, 0, -0.86), False, False)]
    if kind == "soundbar":
        return [(_r(-0.9, -0.28, 0.9, 0.28), True, False),
                (_l(-0.5, 0.28, -0.5, 0.72), False, False),
                (_a(0, 0.1, 0.62, 30, 150), False, False)]
    if kind == "console":
        return [(_r(-0.85, -0.55, 0.85, 0.15), True, False),
                (_c(-0.45, -0.2, 0.16), True, False),
                (_c(0.45, -0.2, 0.16), True, False),
                (_l(-0.1, 0.15, 0.1, 0.45), False, False),
                (_l(0.1, 0.15, 0.3, 0.45), False, False)]
    if kind == "pc":
        return [(_r(-0.55, -0.85, 0.55, 0.85), True, False),
                (_c(0.2, 0.6, 0.13), True, False),
                (_l(-0.3, -0.1, 0.3, -0.1), False, False),
                (_l(-0.3, -0.4, 0.3, -0.4), False, False)]
    if kind == "monitor":
        return [(_r(-0.85, -0.28, 0.85, 0.72), True, False),
                (_l(0, -0.28, 0, -0.7), False, False),
                (_l(-0.45, -0.7, 0.45, -0.7), False, False)]
    if kind == "laptop":
        return [(_r(-0.72, -0.1, 0.72, 0.62), True, False),
                ([(-0.98, -0.1), (0.98, -0.1), (0.82, -0.45), (-0.82, -0.45), (-0.98, -0.1)], True, False)]
    return []
