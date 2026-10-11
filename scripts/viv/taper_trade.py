# -*- coding: utf-8 -*-
"""Компромисс «УБЛ - КСВН крайнего элемента» для распределений вдоль X (полоса 8 эл.).
УБЛ - множитель решётки с диаграммой элемента cos^0.5 (грубо) при лучах 0 и 30°;
КСВН - по S-матрице полосы (вариант A), луч 0/15/30° в E-плоскости, 13,5-15 ГГц."""
import math
import sys
import numpy as np

sys.path.insert(0, r"C:\WORK\viv")
from taylor import taylor, af_stats

z = np.load(r"C:\WORK\viv\strip\sA_S.npz")
f, S = z["f"], z["S"]
N, D = 8, 11.505
x = (np.arange(N) - (N - 1) / 2) * D
k0 = 2 * math.pi * 14.25e9 / 299792458.0 * 1e-3
band = (f >= 13.5) & (f <= 15.0)
d_lam = D / (299.792458 / 14.25)


def edge_vswr(w):
    worst_e, worst_i = 0, 0
    for th in (0, 15, 30):
        a = np.array(w) * np.exp(-1j * k0 * x * math.sin(math.radians(th)))
        G = np.einsum("fmn,n->fm", S, a) / a[None, :]
        vs = ((1 + abs(G)) / (1 - np.clip(abs(G), 0, .999)))[band].max(axis=0)
        worst_e = max(worst_e, vs[0], vs[-1])
        worst_i = max(worst_i, vs[1:-1].max())
    return worst_e, worst_i


cands = [("равномерное", [1.0] * N)]
for s, n in ((25, 3), (25, 4), (30, 3), (30, 4), (30, 5), (35, 4)):
    cands.append(("Тейлор %d дБ, n=%d" % (s, n), taylor(N, s, n)))
base = taylor(N, 30, 4)
for p in (0.35, 0.40, 0.45, 0.50):                  # Тейлор 30 с поднятым краем («пьедестал»)
    w = [max(v, p) if k in (0, N - 1) else v for k, v in enumerate(base)]
    cands.append(("Тейлор 30, край %.2f" % p, w))
print("распределение          | край  | УБЛ АР 0° | УБЛ АР 30° | ширина 0° | потери, дБ (1D) | КСВН край | КСВН внутр.")
for name, w in cands:
    sll0, bw0, eff = af_stats(w, d_lam, 0)
    sll30, _, _ = af_stats(w, d_lam, 30)
    e, i = edge_vswr(w)
    print("%-23s | %.2f  | %7.1f   | %8.1f   | %6.1f°   | %8.2f        | %.2f      | %.2f"
          % (name, w[0] / max(w), sll0, sll30, bw0, eff, e, i))
