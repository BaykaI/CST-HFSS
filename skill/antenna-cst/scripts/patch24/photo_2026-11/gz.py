# -*- coding: utf-8 -*-
"""Фрагмент исходника с мелкой сеткой: gz.py <фото> <выход> x0 y0 x1 y1 [шаг=20] [ширина=1900]"""
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert("RGB")
x0, y0, x1, y1 = [int(v) for v in sys.argv[3:7]]
st = int(sys.argv[7]) if len(sys.argv) > 7 else 20
Wd = int(sys.argv[8]) if len(sys.argv) > 8 else 1900
c = im.crop((x0, y0, x1, y1)); k = Wd / c.width
t = c.resize((Wd, int(c.height * k)), Image.LANCZOS); d = ImageDraw.Draw(t)
for x in range((x0 // st + 1) * st, x1, st):
    X = (x - x0) * k; big = x % (5 * st) == 0
    d.line([(X, 0), (X, t.height)], fill=(255, 0, 0) if big else (0, 200, 255), width=1)
    if big: d.text((X + 2, 2), str(x), fill=(255, 255, 0))
for y in range((y0 // st + 1) * st, y1, st):
    Y = (y - y0) * k; big = y % (5 * st) == 0
    d.line([(0, Y), (t.width, Y)], fill=(255, 0, 0) if big else (0, 200, 255), width=1)
    if big: d.text((2, Y + 1), str(y), fill=(255, 255, 0))
t.save(sys.argv[2], quality=90); print(t.size)
