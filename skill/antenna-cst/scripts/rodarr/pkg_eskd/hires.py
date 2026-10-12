# -*- coding: utf-8 -*-
"""Проверка листов глазами: рендер листа в 300 dpi и вырезка фрагмента (мм листа, начало - левый нижний угол).
  python hires.py <tag> <номер листа 1..> x0 y0 x1 y1 [out.png]
Ничего в пакетах не пишет (только C:\\WORK\\gost_redo\\rodarr\\preview\\hires_*.png)."""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import redraw_gost as RG  # noqa: E402

tag, n = sys.argv[1], int(sys.argv[2])
x0, y0, x1, y1 = map(float, sys.argv[3:7])
out = Path(sys.argv[7]) if len(sys.argv) > 7 else Path(r"C:\WORK\gost_redo\rodarr\preview\hires_zoom.png")
root, pdf, sheets = RG.build(tag)
name, sh = sheets[n - 1]
print(name, sh.check())
full = out.with_name("hires_full.png")
sh.fig.savefig(full, dpi=300)
im = Image.open(full)
W, H = im.size
s = W / sh.W
box = (int(x0 * s), int((sh.H - y1) * s), int(x1 * s), int((sh.H - y0) * s))
c = im.crop(box)
f = min(1.0, 1800 / c.size[0], 1200 / c.size[1])
if f < 1:
    c = c.resize((int(c.size[0] * f), int(c.size[1] * f)), Image.LANCZOS)
c.save(out)
print(box, c.size, out)
