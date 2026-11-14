# -*- coding: utf-8 -*-
"""Логотип (контурный рисунок мозга) -> многоугольники в мм для шелкографии.

Рисунок переводится в поле знакового расстояния (внутри штриха < 0), штрихи утолщаются на OFFSET_MM с каждой стороны,
чтобы самые тонкие линии (пунктир, мозжечок) не были тоньше нормы шелкографии Резонита 0,15 мм. Контуры строит
contourpy с субпиксельной точностью, затем упрощение Рамера — Дугласа — Пекера.
Запуск (системный Python): python -I make_logo.py [имя ширина_мм утолщение_мм]  ->  art/<имя>_polys.json, art/<имя>_check.png
(по умолчанию brain 35 0.02; надпись: solkon <ширина> <утолщение>, исходник art/solkon_src.png от make_wordmark.py)
Дальше: python KiCad -I logo_fp.py  ->  посадочное место ../eeg.pretty/Logo_Brain_35mm.kicad_mod
"""
import json
import sys
import os

import contourpy
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding="utf-8")
STEM = sys.argv[1] if len(sys.argv) > 1 else 'brain'
SRC = os.path.join(HERE, 'art', STEM + '_src.png')
WIDTH_MM = float(sys.argv[2]) if len(sys.argv) > 2 else 35.0          # ширина рисунка на плате
OFFSET_MM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.02         # утолщение штрихов на сторону
UPSCALE = 2              # для гладкости контуров
SIMPLIFY_MM = 0.008      # допуск упрощения
MIN_LINE_MM = 0.15       # норма шелкографии Резонита

g = Image.open(SRC).convert('L')
a = np.array(g)
ys, xs = np.where(a < 128)
pad = 6
x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad, ys.min() - pad, ys.max() + pad
crop = g.crop((x0, y0, x1 + 1, y1 + 1))
crop = crop.resize((crop.width * UPSCALE, crop.height * UPSCALE), Image.BICUBIC)
dark = np.array(crop) < 128
mm_px = WIDTH_MM / ((xs.max() - xs.min()) * UPSCALE)

# знаковое расстояние: внутри штриха отрицательное, снаружи положительное (в пикселях увеличенного рисунка)
sd = ndimage.distance_transform_edt(~dark) - ndimage.distance_transform_edt(dark)
sd = ndimage.gaussian_filter(sd, 0.8)
level = OFFSET_MM / mm_px

gen = contourpy.contour_generator(z=sd, fill_type=contourpy.FillType.OuterOffset)
points_list, offsets_list = gen.filled(sd.min() - 1.0, level)


def rdp(pts, eps):
    """Рамер — Дуглас — Пекер для замкнутого контура (первая точка = последняя)."""
    if len(pts) < 4:
        return pts
    keep = np.zeros(len(pts), bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        p, q = pts[i], pts[j]
        d = q - p
        n = np.hypot(*d)
        seg = pts[i + 1:j]
        if n == 0:
            dist = np.hypot(*(seg - p).T)
        else:
            dist = np.abs(d[0] * (seg[:, 1] - p[1]) - d[1] * (seg[:, 0] - p[0])) / n
        k = int(np.argmax(dist))
        if dist[k] > eps:
            m = i + 1 + k
            keep[m] = True
            stack += [(i, m), (m, j)]
    return pts[keep]


cx = sd.shape[1] / 2.0
cy = sd.shape[0] / 2.0
polys = []           # [{'outer': [[x,y],...], 'holes': [[...], ...]}], мм, центр рисунка в (0,0), ось Y вниз
npts = 0
for pts, offs in zip(points_list, offsets_list):
    rings = []
    for a_, b_ in zip(offs[:-1], offs[1:]):
        r = pts[a_:b_]
        r = np.column_stack(((r[:, 0] - cx) * mm_px, (r[:, 1] - cy) * mm_px))
        r = rdp(r, SIMPLIFY_MM)
        if len(r) >= 4:
            rings.append(r[:-1] if np.allclose(r[0], r[-1]) else r)
    if not rings:
        continue
    area = 0.5 * abs(np.dot(rings[0][:, 0], np.roll(rings[0][:, 1], 1)) - np.dot(rings[0][:, 1], np.roll(rings[0][:, 0], 1)))
    if area < 0.01:              # пылинки меньше 0,01 мм²
        continue
    npts += sum(len(r) for r in rings)
    polys.append({'outer': np.round(rings[0], 4).tolist(), 'holes': [np.round(h, 4).tolist() for h in rings[1:]]})

# проверка норм: толщина штрихов и просветы по итоговой маске
mask = sd < level
inside = ndimage.distance_transform_edt(mask)
outside = ndimage.distance_transform_edt(~mask)


def ridge_min(d, m):
    """Минимальная толщина по «хребту» поля расстояний: локальные максимумы, удвоенные, в мм (5-й процентиль)."""
    mx = ndimage.maximum_filter(d, size=3)
    r = (d == mx) & m & (d > 0.5)
    v = 2 * d[r] * mm_px
    return float(np.percentile(v, 1)), float(np.percentile(v, 5)), float(np.median(v))


ln = ridge_min(inside, mask)
inner_white = ndimage.binary_erosion(~mask, iterations=1)
gp = ridge_min(outside, inner_white)
w_mm = sd.shape[1] * mm_px
h_mm = sd.shape[0] * mm_px
out = {'width_mm': round(w_mm, 2), 'height_mm': round(h_mm, 2), 'offset_mm': OFFSET_MM, 'polys': polys}
json.dump(out, open(os.path.join(HERE, 'art', STEM + '_polys.json'), 'w'))
print('размер %.1f × %.1f мм, многоугольников %d, точек %d' % (w_mm, h_mm, len(polys), npts))
print('толщина штрихов, мм: 1%% %.3f, 5%% %.3f, медиана %.3f (норма %.2f)' % (ln[0], ln[1], ln[2], MIN_LINE_MM))
print('просветы, мм:        1%% %.3f, 5%% %.3f, медиана %.3f' % gp)

# картинка для проверки: белая шелкография на зелёной маске
S = 12
im = Image.new('RGB', (int(w_mm * S * 2), int(h_mm * S * 2)), (16, 90, 50))
dr = ImageDraw.Draw(im)
for pg in polys:
    def tr(r):
        return [((x + w_mm / 2) * S * 2, (y + h_mm / 2) * S * 2) for x, y in r]
    dr.polygon(tr(pg['outer']), fill=(240, 240, 235))
    for h in pg['holes']:
        dr.polygon(tr(h), fill=(16, 90, 50))
im.save(os.path.join(HERE, 'art', STEM + '_check.png'))
