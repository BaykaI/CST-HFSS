# -*- coding: utf-8 -*-
"""Увеличенные фрагменты вырезки на пурпурном фоне для проверки края: zoom.py <имя> x0,y0,x1,y1 [...] (координаты вырезки)"""
import sys
from PIL import Image
name = sys.argv[1]
import os
fp = r"C:\WORK\patch24\photo_2026-11\stage\%s_final.png" % name
cut = Image.open(fp if os.path.exists(fp) else fp.replace("_final", "_u2"))
bg = Image.new("RGB", cut.size, (255, 0, 255)); bg.paste(cut, (0, 0), cut)
tiles = []
for s in sys.argv[2:]:
    x0, y0, x1, y1 = [int(v) for v in s.split(",")]
    t = bg.crop((x0, y0, x1, y1)); k = 600 / max(t.size); tiles.append(t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS))
W = sum(t.width for t in tiles) + 10 * (len(tiles) - 1); H = max(t.height for t in tiles)
out = Image.new("RGB", (W, H), (40, 40, 40)); x = 0
for t in tiles:
    out.paste(t, (x, 0)); x += t.width + 10
out.save(r"C:\WORK\patch24\photo_2026-11\stage\%s_zoom.jpg" % name, quality=90)
print(out.size)
