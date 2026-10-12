# -*- coding: utf-8 -*-
"""Увеличенный фрагмент листа для просмотра: python zoom.py <png> x0 y0 x1 y1 (мм листа A3, начало - левый нижний угол)
-> preview/zoom.png (рендер 300 dpi из PNG 110 dpi - просто увеличение)."""
import sys
from PIL import Image

png, x0, y0, x1, y1 = sys.argv[1], *map(float, sys.argv[2:6])
im = Image.open(png)
W, H = im.size
sx = W / 420.0 if W > H else W / 297.0
Hmm = H / sx
box = (int(x0 * sx), int((Hmm - y1) * sx), int(x1 * sx), int((Hmm - y0) * sx))
c = im.crop(box)
f = min(1600 / c.size[0], 1000 / c.size[1])
c.resize((int(c.size[0] * f), int(c.size[1] * f)), Image.LANCZOS).save(r"C:\WORK\gost_redo\rodarr\preview\zoom.png")
print(box, c.size)
