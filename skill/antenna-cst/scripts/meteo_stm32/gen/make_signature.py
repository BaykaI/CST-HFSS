# -*- coding: utf-8 -*-
"""Подпись-клеймо «solkon»: буквы нарисованы штрихами (центральные линии — сплайны Катмулла — Рома),
перо с нажимом — толстый штрих на спуске, волосная линия на подъёме, наклон 14°.
Росчерк под словом переходит в запись ЭЭГ (альфа-волны со спайком).
Варианты: A — подпись; B — подпись в овальном клейме (двойная рамка); C — подпись без росчерка (метеостанция).
Запуск: python -I make_signature.py [A|B]  -> art/solkon_src.png (для make_logo.py) и art/solkon_preview_<v>.png"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
VAR = sys.argv[1] if len(sys.argv) > 1 else 'B'
SLANT = math.radians(14)
WMIN, WMAX = 0.055, 0.175            # ширина пера в высотах строчной буквы (x = 1)
PX = 420                              # пикселей на высоту строчной


def catmull(pts, n=60):
    """центростремительный сплайн Катмулла — Рома через точки"""
    P = [np.array(p, float) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]

        def tj(ti, a, b):
            return ti + max(np.linalg.norm(b - a), 1e-6) ** 0.5
        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        for t in np.linspace(t1, t2, n, endpoint=False):
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(P[-2])
    return np.array(out)


def poly(pts, step=0.01):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(2, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k / n for k in range(n)]
    out.append(np.array(pts[-1], float))
    return np.array(out)


def resample(c, step=0.004):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    s = np.arange(0, d[-1], step)
    return np.column_stack((np.interp(s, d, c[:, 0]), np.interp(s, d, c[:, 1]))), d[-1]


STROKES = []          # (точки центральной линии, режим пера)


def pen(curve, mode='press', taper=(0.06, 0.10)):
    STROKES.append((curve, mode, taper))


# ---------------------------------------------------------------- буквы (y вверх, строчная = 1, базовая = 0)
# s — короткий заход снизу, острая вершина, низ закручен в каплю
pen(catmull([(-0.42, -0.06), (-0.12, 0.30), (0.16, 0.86), (0.28, 1.16),
             (0.40, 0.86), (0.62, 0.52), (0.60, 0.18), (0.38, 0.00), (0.10, 0.04), (0.04, 0.17),
             (0.18, 0.19), (0.42, 0.10), (0.74, 0.32), (0.96, 0.74)]))
# o — овал, наверху петля-мостик к l
pen(catmull([(0.96, 0.74), (1.10, 0.97), (0.96, 1.00), (0.80, 0.70), (0.80, 0.22), (0.98, 0.00),
             (1.22, 0.10), (1.33, 0.55), (1.25, 0.94), (1.14, 0.98), (1.13, 0.84), (1.30, 0.82),
             (1.55, 0.94), (1.80, 1.20)]))
# l — высокая петля
pen(catmull([(1.80, 1.20), (2.10, 1.75), (2.22, 2.12), (2.10, 2.22), (1.94, 1.95), (1.80, 1.30),
             (1.72, 0.55), (1.76, 0.10), (1.92, 0.00), (2.12, 0.18), (2.32, 0.62)]))
# k — петля стойки, маленькое кольцо на плече, ножка с откидкой
pen(catmull([(2.32, 0.62), (2.55, 1.45), (2.66, 1.95), (2.55, 2.04), (2.42, 1.70), (2.30, 0.90),
             (2.24, 0.00)]))
pen(catmull([(2.26, 0.22), (2.36, 0.62), (2.56, 0.88), (2.72, 0.86), (2.70, 0.66), (2.52, 0.56),
             (2.42, 0.55), (2.58, 0.46), (2.70, 0.20), (2.84, 0.00), (3.06, 0.10), (3.30, 0.60)]))
# o — второе: круглое, с точкой в центре — «электрод»
pen(catmull([(3.30, 0.60), (3.52, 0.96), (3.36, 1.00), (3.18, 0.70), (3.18, 0.24), (3.38, 0.00),
             (3.66, 0.12), (3.76, 0.52), (3.66, 0.92), (3.52, 0.98), (3.50, 0.84), (3.68, 0.84),
             (3.92, 0.94)]))
ODOT = (3.475, 0.47, 0.085)
# n — острые арки, последний спуск уходит в росчерк
if VAR == 'C':                       # без росчерка: последний спуск n — короткий хвостик вверх
    pen(catmull([(3.92, 0.94), (4.04, 0.80), (4.02, 0.30), (4.00, 0.00), (4.06, 0.42), (4.24, 0.88),
                 (4.42, 0.98), (4.54, 0.80), (4.52, 0.35), (4.58, 0.04), (4.78, 0.00), (4.98, 0.14),
                 (5.10, 0.32)]), taper=(0.06, 0.18))
else:
    pen(catmull([(3.92, 0.94), (4.04, 0.80), (4.02, 0.30), (4.00, 0.00), (4.06, 0.42), (4.24, 0.88),
                 (4.42, 0.98), (4.54, 0.80), (4.52, 0.35), (4.58, 0.04), (4.78, 0.00), (5.10, 0.18),
                 (5.34, 0.10), (5.42, -0.22), (5.14, -0.44), (4.64, -0.50)]))
# росчерк = ЭЭГ: альфа-ритм, спайк-волна, затухающий ритм; заканчивается точкой
eeg = [(4.64, -0.50)]
X_SP = 2.75
for x in np.arange(4.60, X_SP + 0.12, -0.01):
    t = (4.60 - x)
    eeg.append((x, -0.50 + 0.065 * math.sin(t / 0.24 * 2 * math.pi) * (0.6 + 0.4 * math.sin(t * 2.1))))
eeg += [(X_SP + 0.06, -0.50), (X_SP, -0.04), (X_SP - 0.09, -0.90), (X_SP - 0.17, -0.40), (X_SP - 0.26, -0.58)]
for x in np.arange(X_SP - 0.30, 0.20, -0.01):
    t = (X_SP - 0.30 - x)
    eeg.append((x, -0.50 + 0.07 * math.exp(-t / 1.6) * math.sin(t / 0.24 * 2 * math.pi + 0.5)))
eeg.append((0.05, -0.47))
if VAR != 'C':
    pen(poly(eeg, step=0.005), mode='line', taper=(0.0, 0.05))
DOT = (-0.20, -0.42, 0.065)                # точка после подписи


# ---------------------------------------------------------------- клеймо: овал с двойной рамкой
def ellipse(cx, cy, rx, ry, a0=0, a1=360, n=900):
    t = np.radians(np.linspace(a0, a1, n))
    return np.column_stack((cx + rx * np.cos(t), cy + ry * np.sin(t)))


if VAR == 'B':
    # рамка разомкнута сверху там, где петли l и k выходят за неё
    CX, CY, RX, RY = 2.50, 0.66, 3.78, 1.95
    pen(ellipse(CX, CY, RX, RY), mode='frame_out', taper=(0, 0))
    pen(ellipse(CX, CY, RX - 0.16, RY - 0.16), mode='frame_in', taper=(0, 0))


# ---------------------------------------------------------------- растеризация пером
def shear(c):
    return np.column_stack((c[:, 0] + c[:, 1] * math.tan(SLANT), c[:, 1]))


all_pts = []
prepared = []
for curve, mode, taper in STROKES:
    c = curve if mode.startswith('frame') else shear(curve)
    c, L = resample(c)
    prepared.append((c, mode, taper, L))
    all_pts.append(c)
dot = shear(np.array([[DOT[0], DOT[1]]]))[0]
odot = shear(np.array([[ODOT[0], ODOT[1]]]))[0]
P = np.vstack(all_pts + ([dot[None, :]] if VAR != 'C' else []))
m = 0.35
x0, y0 = P[:, 0].min() - m, P[:, 1].min() - m
x1, y1 = P[:, 0].max() + m, P[:, 1].max() + m
Wp, Hp = int((x1 - x0) * PX), int((y1 - y0) * PX)
img = Image.new('L', (Wp, Hp), 255)
dr = ImageDraw.Draw(img)


def to_px(x, y):
    return (x - x0) * PX, (y1 - y) * PX


for c, mode, taper, L in prepared:
    d = np.diff(c, axis=0, prepend=c[:1])
    n = np.hypot(d[:, 0], d[:, 1]) + 1e-12
    down = np.clip(-d[:, 1] / n, 0, 1)                    # доля движения вниз
    if mode == 'press':
        w = WMIN + (WMAX - WMIN) * down ** 1.6
        k = max(1, int(0.08 / 0.004))
        w = np.convolve(np.pad(w, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), mode='same')[k:-k]
    elif mode == 'line':
        w = np.full(len(c), WMIN * 1.15)
    elif mode == 'frame_out':
        w = np.full(len(c), WMIN * 1.6)
    else:
        w = np.full(len(c), WMIN * 1.05)
    s = np.linspace(0, L, len(c))
    if taper[0]:
        w *= np.clip(0.35 + 0.65 * s / (taper[0] * L), 0, 1)
    if taper[1]:
        w *= np.clip(0.35 + 0.65 * (L - s) / (taper[1] * L), 0, 1)
    w = np.maximum(w, WMIN * 0.8)
    for (x, y), ww in zip(c, w):
        px, py = to_px(x, y)
        r = ww * PX / 2
        dr.ellipse((px - r, py - r, px + r, py + r), fill=0)
for (qx, qy), rr in (((dot, DOT[2]),) if VAR != 'C' else ()) + ((odot, ODOT[2]),):
    px, py = to_px(qx, qy)
    r = rr * PX
    dr.ellipse((px - r, py - r, px + r, py + r), fill=0)

img.save(os.path.join(HERE, 'art', 'solkon_src.png'))
pv = img.resize((Wp // 4, Hp // 4), Image.LANCZOS)
pv.save(os.path.join(HERE, 'art', 'solkon_preview_%s.png' % VAR))
print('вариант %s: %.2f × %.2f (в высотах строчной), пропорция %.2f' % (VAR, x1 - x0 - 2 * m, y1 - y0 - 2 * m,
                                                                          (x1 - x0 - 2 * m) / (y1 - y0 - 2 * m)))
