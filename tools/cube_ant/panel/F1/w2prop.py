# -*- coding: utf-8 -*-
"""Доводка варианта с зазорами колец 0,6: суррогат зазоров 0,3 с опорой на расчёт с зазорами 0,6 (размеры которого
подобраны по электростатике на те же ёмкости, что у опорной точки с зазорами 0,3), поиск поправки в эквивалентных
размерах (кольцо и островок как при зазоре 0,3) и перевод их в радиусы при зазоре 0,6 по электростатике.
  python -B w2prop.py"""
import sys

import numpy as np
from scipy.optimize import brentq, minimize

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import axcap  # noqa: E402
import captab as CT  # noqa: E402
import estat  # noqa: E402
import f1opt as O  # noqa: E402

M = O.Model()
M.fit_q()
ANCH = sys.argv[1] if len(sys.argv) > 1 else "F1_w1_fd"
p_eq = (np.array([float(x) for x in sys.argv[2].split(",")]) if len(sys.argv) > 2
        else np.array(M.pts["F1_c2_fd"], float))   # эквивалентные размеры варианта с зазорами 0,6
M.pts["W1"] = list(p_eq)
M.Z["W1"] = O.F.zg(ANCH, O.FGM)
print("опора с зазорами 0,6:", O.objective(M.Z["W1"], detail=True))
best = None
rng = np.random.default_rng(1)
for tr in (0.4, 0.7):
    for s in range(12):
        x0 = np.zeros(6) if s == 0 else rng.uniform(-tr, tr, 6)

        def fun(x):
            if np.any(np.abs(x) > tr):
                return 1e3
            p = p_eq + x * O.STEP
            return O.objective(M.predict(p, "W1"))
        r = minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-5, maxiter=3000))
        if best is None or r.fun < best[0]:
            best = (r.fun, p_eq + r.x * O.STEP, tr)
J, p, tr = best
Zp = M.predict(p, "W1")
print("поправка (эквивалентные размеры при зазоре 0,3):", np.round(p, 3), O.objective(Zp, detail=True), "tr", tr)
cj_t = CT.cj(p[3])
cf_t = CT.cf(p[2]) + CT.ch(p[2])
# радиусы при зазоре 0,6 на те же ёмкости; масштаб по опоре: у W1 ёмкости равны ёмкостям c2 по электростатике
r_jr6 = brentq(lambda r: estat.cj(r_p=0.4, r_a=r, r_b=r + 0.6, h=0.01) - cj_t, 1.5, 4.5, xtol=5e-4)
r_i6 = brentq(lambda r: (lambda d: d["Cf"] + d["Ch"])(axcap.cf_feed(r, s_f=0.6)) - cf_t, 4.0, 11.0, xtol=5e-4)
print("C_j %.4f пФ -> кольцо %.3f при окне 0,6; C_f + C_ш %.4f пФ -> островок %.3f при зазоре 0,6" % (cj_t, r_jr6, cf_t, r_i6))
print("p для зазоров 0,6:", [round(float(p[0]), 3), round(float(p[1]), 3), round(r_i6, 3), round(r_jr6, 3),
                              round(float(p[4]), 3), round(float(p[5]), 3)])

