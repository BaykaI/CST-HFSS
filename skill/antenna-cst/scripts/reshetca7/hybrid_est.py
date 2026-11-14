# -*- coding: utf-8 -*-
"""Оценка гибрида «крест 20 из конусных + углы 2×2 из излучателей с головкой» без нового расчёта CST:
ДН угловых элементов — из решётки 6×6 с головками, остальных — из 6×6 с конусными (шаг 7,2 мм). Первое приближение:
соседство разнотипных излучателей учтено не полностью. Ширина по −3 дБ в плоскости сканирования, строгий УБЛ."""
import numpy as np

from synth import Array, steer, TH
from wide_lib import pattern, cut
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES

K, D = Array("pp_g36_d7p2_K"), Array("pp_g36_d7p2_D")
kd = {(round(x, 2), round(y, 2)): i for i, (x, y) in enumerate(D.pos)}
corner = np.array([abs(x) > 7 and abs(y) > 7 for x, y in K.pos])          # углы 2×2: |x|,|y| ∈ {10,8; 18}
H = K
for f in ("33", "34", "35"):
    Et, Ep = K.E[f]
    Et2, Ep2 = Et.copy(), Ep.copy()
    for i, (x, y) in enumerate(K.pos):
        if corner[i]:
            j = kd[(round(x, 2), round(y, 2))]
            Et2[i], Ep2[i] = D.E[f][0][j], D.E[f][1][j]
    H.E[f] = (Et2, Ep2)
print("элементов:", K.N, "углов:", corner.sum())


def scan(mask, label, angs=(0, 10, 20)):
    for pl, (ph0, ip) in PLANES.items():
        row = []
        for t in angs:
            a = steer(H.pos, mask.astype(float), float(t), ph0)
            Ws, Ss = [], []
            for f in ("33", "34", "35"):
                Dp = pattern(H, a, f)
                W, s, dip, rp, Dt = wide_metrics(Dp, float(t), ph0, ip)
                Ws.append(W)
                Ss.append(sll_strict(Dp, float(t), ph0))
            row.append("%2d°: W %4.1f УБЛ %5.1f" % (t, min(Ws), max(Ss)))
        print("%-34s %s  %s" % (label, pl, " | ".join(row)), flush=True)


x, y = H.pos[:, 0], H.pos[:, 1]
one = corner & (x > 0) & (y > 0)
scan(~corner, "крест 20 (узкий луч)")
scan(one, "одна угловая подрешётка 2×2")
scan(corner, "все 4 угловые синфазно")
scan(np.ones(H.N, bool), "весь квадрат 6×6 (гибрид)")
