# -*- coding: utf-8 -*-
"""Перевод растрового логотипа ПРЭСУ в векторные контуры (три цвета)."""
import json, numpy as np
from PIL import Image
from contourpy import contour_generator
from shapely.geometry import LineString

im = Image.open(r'C:\WORK\shirma\logo_src.webp').convert('RGBA')
a = np.asarray(im).astype(float)
H, W = a.shape[:2]
alpha = a[..., 3] / 255.0
rgb = a[..., :3]
cols = dict(navy=(26, 34, 62), blue=(55, 129, 195), grey=(77, 86, 101))
dist = np.stack([((rgb - np.array(c)) ** 2).sum(-1) for c in cols.values()], 0)
cls = dist.argmin(0)
out = dict(w=W, h=H)
for i, name in enumerate(cols):
    m = np.where(cls == i, alpha, 0.0)
    z = np.zeros((H + 2, W + 2)); z[1:-1, 1:-1] = m
    cg = contour_generator(z=z)
    d = []
    n = 0
    for ln in cg.lines(0.5):
        if len(ln) < 8:
            continue
        s = LineString(ln).simplify(0.3)
        pts = np.asarray(s.coords) - 0.5      # сдвиг: рамка 1 px и центр пикселя
        if len(pts) < 4:
            continue
        n += len(pts)
        d.append('M' + ' L'.join('%.1f %.1f' % (x, y) for x, y in pts[:-1]) + ' Z')
    out[name] = ''.join(d)
    print(name, len(d), 'контуров', n, 'точек')
json.dump(out, open(r'C:\WORK\shirma\logo_paths.json', 'w'))
