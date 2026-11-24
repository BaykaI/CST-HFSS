# -*- coding: utf-8 -*-
"""Чувствительность Jс из scan_eval к положению узлов сетки частот при линейной поляризации в полосе (точка ослепления).
Данные s3_t55_p090 (55°, φ=90°, без цепи, как в запуске с net=0). Комплексные co/x интерполируются сплайном на сетки
с шагом 4,2/1100 ГГц (диапазон 10,5-14,7 ГГц, 1101 точка) и разным сдвигом."""
import os, sys
import numpy as np
from scipy.interpolate import CubicSpline
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
tag = sys.argv[1] if len(sys.argv) > 1 else "s3_t55_p090"
o, m = post.analyze(tag)
f = o["f"]
rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
sR, sL = post.vs(o["eR"])[rx].max(), post.vs(o["eL"])[tx].max()
aR, aL = o["AR_R"][rx].max(), o["AR_L"][tx].max()
print("%s на исходной сетке 5 МГц: K %.3f/%.3f, AR макс %.2f/%.2f дБ, Jс = %.3f" % (tag, sR, sL, aR, aL, 1.5 * max(sR, sL) / 2 + 0.1 * (max(0, aR - 3.74) + max(0, aL - 3.74))))
cs_co = CubicSpline(f, o["co_L"]); cs_x = CubicSpline(f, o["x_L"]); cs_e = CubicSpline(f, o["eL"])
step = 4.2 / 1100
res = []
for d in np.linspace(0, step, 21)[:-1]:
    g = np.arange(10.5 + d, 14.7 + 1e-9, step)
    g = g[(g >= 14.0) & (g <= 14.5)]
    co, xp = np.abs(cs_co(g)), np.abs(cs_x(g))
    ar = 20 * np.log10((co + xp) / np.maximum(np.abs(co - xp), 1e-12))
    k = post.vs(cs_e(g)).max()
    res.append((d * 1000, ar.max(), 1.5 * max(sR, k) / 2 + 0.1 * (max(0, aR - 3.74) + max(0, ar.max() - 3.74)),
                1.5 * max(sR, k) / 2 + 0.1 * (max(0, aR - 3.74) + max(0, min(ar.max(), 15.0) - 3.74))))
res = np.array(res)
print("сдвиг сетки 0..%.2f МГц (20 значений): AR макс от %.1f до %.1f дБ; Jс от %.2f до %.2f (размах %.2f); при ограничении AR 15 дБ Jс от %.3f до %.3f" % (
    step * 1000, res[:, 1].min(), res[:, 1].max(), res[:, 2].min(), res[:, 2].max(), res[:, 2].max() - res[:, 2].min(), res[:, 3].min(), res[:, 3].max()))
print("   значения Jс по сдвигам:", " ".join("%.2f" % v for v in res[:, 2]))
