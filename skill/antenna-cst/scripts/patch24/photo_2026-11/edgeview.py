# -*- coding: utf-8 -*-
"""Контур маски поверх исходника: edgeview.py <фото> <имя> cx0 cy0 x0,y0,x1,y1 [...]
cx0, cy0 - начало вырезки (box u2_cut), окна в координатах вырезки; маска из stage/<имя>_alpha.png или _u2_raw.png"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
src, name, cx0, cy0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
st = r"C:\WORK\patch24\photo_2026-11\stage"
mp = os.path.join(st, name + "_alpha.png")
a = np.asarray(Image.open(mp if os.path.exists(mp) else os.path.join(st, name + "_u2_raw.png"))).astype(np.float32) / 255
im = Image.open(src).convert("RGB")
crop = np.asarray(im.crop((cx0, cy0, cx0 + a.shape[1], cy0 + a.shape[0]))).copy()
m = a > 0.5
edge = m ^ ndi.binary_erosion(m)
crop[edge] = (0, 255, 255)
tiles = []
for s in sys.argv[5:]:
    x0, y0, x1, y1 = [int(v) for v in s.split(",")]
    t = Image.fromarray(crop[y0:y1, x0:x1]); k = 640 / max(t.size)
    tiles.append(t.resize((int(t.width * k), int(t.height * k)), Image.NEAREST))
W = sum(t.width for t in tiles) + 10 * (len(tiles) - 1); H = max(t.height for t in tiles)
out = Image.new("RGB", (W, H), (40, 40, 40)); x = 0
for t in tiles:
    out.paste(t, (x, 0)); x += t.width + 10
out.save(os.path.join(st, name + "_edge.jpg"), quality=92)
print(out.size)
