# -*- coding: utf-8 -*-
"""Сверка геометрии меди (полигоны из DXF_corr) с телами модели CST (info\\info.txt: габариты и объёмы тел).
  geom_vs_cst.py -> res\\geom_check.txt"""
import re
from pathlib import Path

import numpy as np

import dxfgeom as dg
import pkg_geom as pg

H, HD = 0.035, 1.93
info = Path(r"C:\WORK\prod\viv24\info\info.txt").read_text(errors="replace").replace(",", ".")
S = {}
for ln in info.splitlines():
    if ln.startswith("SOLID "):
        p = [s.strip() for s in ln[6:].split("|")]
        nums = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", " ".join(p[2:5]))]
        S[p[0]] = dict(mat=p[1], bb=nums, V=float(p[5].split("=")[1]))
G = pg.build()
out = []


def bb(poly):
    a = np.array(poly); return a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()


def cmp(label, poly_list, solid, z):
    A = sum(abs(dg.area(p)) for p in poly_list)
    b = np.array([bb(p) for p in poly_list]); bx = (b[:, 0].min(), b[:, 1].max(), b[:, 2].min(), b[:, 3].max())
    s = S[solid]; sb = s["bb"]
    out.append("%-34s DXF: x %.3f..%.3f y %.3f..%.3f S=%.2f мм2 | CST %s: x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f S=V/h=%.2f мм2 (%+.3f %%)"
               % (label, bx[0], bx[1], bx[2], bx[3], A, solid, sb[0], sb[1], sb[2], sb[3], sb[4], sb[5], s["V"] / z,
                  100 * (s["V"] / z - A) / A))


top_main = max(G["top"]["dark"], key=lambda p: abs(dg.area(p)))
pads = [p for p in G["top"]["dark"] if p is not top_main]
pads.sort(key=lambda p: bb(p)[0])
cmp("Top: плечо + микрополоска", [top_main], "copper (annealed):solid2", H)
cmp("Top: площадка SMA левая", [pads[0]], "copper (annealed):solid5", H)
cmp("Top: площадка SMA правая", [pads[1]], "copper (annealed):solid5_1", H)
cmp("Bot: плечо + земля", G["bot"]["dark"], "copper (annealed)_top:solid1", H)
out.append("Внимание: в модели CST нижний слой (Bottom.dxf) - компонент 'copper (annealed)_top' (z %.3f..%.3f), верхний (Top.dxf) -"
           " 'copper (annealed)' (z %.3f..%.3f)." % (S["copper (annealed)_top:solid1"]["bb"][4], S["copper (annealed)_top:solid1"]["bb"][5],
                                                    S["copper (annealed):solid2"]["bb"][4], S["copper (annealed):solid2"]["bb"][5]))
vias_cst = []
for k, s in S.items():
    if ":solid3" in k or ":solid4" in k:
        b = s["bb"]; vias_cst.append(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[1] - b[0], b[5] - b[4]))
vd = {(round(x, 2), round(y, 2)) for x, y, d in G["vias"]}
vc = {(round(x, 2), round(y, 2)) for x, y, d, hz in vias_cst}
out.append("Переходы: DXF %d (круги D1,0 в обоих слоях), CST %d цилиндров D%.3f высотой %.3f; совпадение центров: %s"
           % (len(vd), len(vc), np.mean([v[2] for v in vias_cst]), np.mean([v[3] for v in vias_cst]), vd == vc))
fr = S["fr4_lab:import_1"]["bb"]
out.append("Плата: KeepOut.dxf x %.3f..%.3f y %.3f..%.3f | CST fr4_lab: x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f (диэлектрик %.3f мм)"
           % (G["x0"], G["x1"], G["y0"], G["y1"], fr[0], fr[1], fr[2], fr[3], fr[4], fr[5], fr[5] - fr[4]))
out.append("Единицы: DXF в мм (контур 91 x 170,88 = брусок в CST -45,5..45,5 x 0..170,88); начало координат DXF = модели CST "
           "(середина торца разъёма); импорт без смещений.")
txt = "\n".join(out)
Path(r"C:\WORK\prod\viv24\res\geom_check.txt").write_text(txt + "\n", encoding="utf-8")
print(txt)
