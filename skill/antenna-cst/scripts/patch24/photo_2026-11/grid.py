# -*- coding: utf-8 -*-
"""Уменьшенное фото с сеткой координат исходника (шаг 200 px): grid.py <фото> <имя>"""
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert("RGB"); s = 0.4
t = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); d = ImageDraw.Draw(t)
for x in range(0, im.width, 200):
    d.line([(x * s, 0), (x * s, t.height)], fill=(0, 255, 255) if x % 1000 else (255, 0, 0), width=1)
    d.text((x * s + 2, 2), str(x), fill=(255, 255, 0))
for y in range(0, im.height, 200):
    d.line([(0, y * s), (t.width, y * s)], fill=(0, 255, 255) if y % 1000 else (255, 0, 0), width=1)
    d.text((2, y * s + 2), str(y), fill=(255, 255, 0))
t.save(r"C:\WORK\patch24\photo_2026-11\stage\%s_grid.jpg" % sys.argv[2], quality=85)
