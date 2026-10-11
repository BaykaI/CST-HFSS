# -*- coding: utf-8 -*-
"""Диагностика: распределение |a_A|/Тейлор при первом шаге (без аттенюаторов) для реального делителя,
и развязка выходов тройников."""
import sys

import numpy as np

sys.argv = [sys.argv[0]]
import sysmodel2 as sm

for name, T in (("A 5.25", sm.TA), ("B 1.45", sm.TB), ("C 3.34", sm.TC)):
    print(name, " |S11| %.1f  |S22| %.1f  |S33| %.1f  |S23| %.1f дБ  деление %.2f дБ" % tuple(
        20 * np.log10(abs(x)) for x in (T[1, 0, 0], T[1, 1, 1], T[1, 2, 2], T[1, 1, 2], abs(T[1, 1, 0]) / abs(T[1, 2, 0]))))
for th0, ph0 in ((0, 0), (30, 0)):
    m, ma, uu, vv, t = sm.steer(th0, ph0, iters=1)
    a, _, a_ch, S_L = sm.network(m, np.zeros(64), sm.Q["sum"], 1)
    lvl = 20 * np.log10(np.abs(a / sm.TW))
    lvl -= np.median(lvl)
    gam = np.abs(np.diag(S_L))
    print("\nЛуч", th0, ph0, ": уровень отн. медианы, дБ (строки iy, столбцы ix)")
    print(np.round(lvl.reshape(8, 8), 1))
    print("|Γ| нагрузки каналов (диаг. S_L), дБ, макс %.1f" % (20 * np.log10(gam.max())))
