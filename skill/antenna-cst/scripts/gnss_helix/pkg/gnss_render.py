# -*- coding: utf-8 -*-
"""Картинки 3D-моделей (VTK через viv7kv/parts/render.py): общий вид, под обтекателем, ввод крупно.
Системный Python: python gnss_render.py -> pkg/img/*.png"""
import sys
from pathlib import Path

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\viv7kv\parts")
import render as R  # noqa: E402

D = Path(r"C:\WORK\gnss_helix\pkg")
CAD = D / "cad"
STL = D / "stl"
IMG = D / "img"
STL.mkdir(exist_ok=True)
IMG.mkdir(exist_ok=True)
for k in ("former", "plate", "wire", "radome"):
    if not (STL / (k + ".stl")).exists():
        w = cq.importers.importStep(str(CAD / (k + ".step")))
        cq.exporters.export(w, str(STL / (k + ".stl")), tolerance=0.03, angularTolerance=0.12)
R.STL = STL
R._cache.clear()
FOR, PLATE = (0.96, 0.94, 0.86), (0.78, 0.80, 0.84)
shots = [("model_open.png", [("plate", PLATE), ("former", FOR), ("wire", "copper")], dict(view=(0.55, -0.75, 0.45), up=(0, 0, 1), zoom=1.15)),
         ("model_radome.png", [("plate", PLATE), ("former", FOR), ("wire", "copper"), ("radome", (0.85, 0.9, 1.0), 0.35)],
          dict(view=(0.55, -0.75, 0.45), up=(0, 0, 1), zoom=1.0)),
         ("model_feed.png", [("plate", PLATE), ("former", FOR), ("wire", "copper")],
          dict(view=(-0.75, -0.45, 0.55), up=(0, 0, 1), zoom=3.2, focus=(-27, 8, 3))),
         ("model_top.png", [("plate", PLATE), ("former", FOR), ("wire", "copper")], dict(view=(0, 0, 1), up=(0, 1, 0), zoom=1.1))]
for fn, items, kw in shots:
    img, _ = R.render(items, size=(1400, 1100), **kw)
    plt.imsave(IMG / fn, img)
    print(fn)
