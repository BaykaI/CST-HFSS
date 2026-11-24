# -*- coding: utf-8 -*-
"""Окно третьего полюса в канале u (мода МП с поляризацией вдоль длинной диагонали), канал v не тронут (k_v = 0).
Карта худшего КЭ в 2,40-2,50 по (f_bu, k_u) при разных Q_b и z, знак связи -1 («яркая нижняя»).
Дополнительно: что делает небольшая нагрузка v (k_v 0,05-0,10 при f_bv 2,9) и сдвиг частоты v."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
from cmt4 import channel, ke, band, FA, f, SEL  # noqa: E402

CV = 1.093
FBU = np.round(np.arange(2.30, 2.71, 0.025), 3)
KU = (0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.2)


def kmin(fbu, ku, qb, z, fbv=3.0, kv=0.0, sgn=-1.0, fa_v=None):
    fav = FA["v"] if fa_v is None else fa_v
    Eu = channel(*FA["u"], fbu, qb, ku, z, sgn)[0]
    Ev = CV * channel(*fav, fbv, qb, kv, z, sgn)[0]
    kk = ke(Ev / Eu)
    return kk[SEL].min(), band(f, kk), Eu, Ev


for qb in (4.0, 6.0, 9.0, 14.0):
    for z in (0.0, 0.5, 1.0):
        print("\nQ_b %.0f, z %.1f: худший КЭ в 2,40-2,50 (строки k_u, столбцы f_bu)" % (qb, z))
        print("  k_u\\f_bu " + " ".join("%5.3f" % x for x in FBU))
        for ku in KU:
            print("   %.2f    " % ku + " ".join("%5.2f" % kmin(fb, ku, qb, z)[0] for fb in FBU))
# лучший в каждом Q_b, z и его полоса
print("\nЛучшие точки:")
for qb in (4.0, 6.0, 9.0, 14.0):
    for z in (0.0, 0.5, 1.0):
        best = max(((kmin(fb, ku, qb, z)[0], fb, ku) for fb in FBU for ku in KU))
        m, fb, ku = best
        _, bb, Eu, Ev = kmin(fb, ku, qb, z)
        P = 0.5 * (np.abs(Eu) ** 2 + np.abs(Ev) ** 2)
        Eu0 = channel(*FA["u"], 3.0, 5.0, 0.0, 0.0, -1)[0]
        Ev0 = CV * channel(*FA["v"], 3.0, 5.0, 0.0, 0.0, -1)[0]
        P0 = 0.5 * (np.abs(Eu0) ** 2 + np.abs(Ev0) ** 2)
        print("  Q_b %4.1f z %.1f: КЭmin %.2f при f_bu %.3f k_u %.2f, полоса КЭ>=0,7 %s, |E|^2/b0 2,40/2,45/2,50 %s" % (
            qb, z, m, fb, ku, "-" if bb is None else "%.3f-%.3f (%d МГц)" % (bb[0], bb[1], round(1000 * (bb[1] - bb[0]))),
            "/".join("%.2f" % (np.interp(q, f, P) / np.interp(q, f, P0)) for q in (2.40, 2.45, 2.50))))
# чувствительность к нагрузке v и сдвигу f_v
print("\nВлияние нагрузки v (ёмкостная мода v на 2,9 ГГц) при лучшей точке Q_b 6, z 0,5:")
best = max(((kmin(fb, ku, 6.0, 0.5)[0], fb, ku) for fb in FBU for ku in KU))
_, fb, ku = best
for kv in (0.0, 0.05, 0.08, 0.12):
    m, bb, _, _ = kmin(fb, ku, 6.0, 0.5, fbv=2.9, kv=kv)
    print("  k_v %.2f: КЭmin %.2f, полоса %s" % (kv, m, "-" if bb is None else "%.3f-%.3f" % bb))
print("Влияние сдвига f_v (сама мода v патча) при той же точке:")
for dfv in (-0.06, -0.04, -0.02, 0.0, 0.02):
    m, bb, _, _ = kmin(fb, ku, 6.0, 0.5, fa_v=(FA["v"][0] + dfv, FA["v"][1]))
    print("  f_v %+.0f МГц: КЭmin %.2f, полоса %s" % (1000 * dfv, m, "-" if bb is None else "%.3f-%.3f" % bb))
print("Влияние Q_v патча (яркость v):")
for qv in (7.0, 8.5, 9.8, 11.0):
    m, bb, _, _ = kmin(fb, ku, 6.0, 0.5, fa_v=(FA["v"][0], qv))
    print("  Q_v %.1f: КЭmin %.2f, полоса %s" % (qv, m, "-" if bb is None else "%.3f-%.3f" % bb))
