# -*- coding: utf-8 -*-
"""Во сколько раз гекса-сетка TD ошибалась в ёмкостях кольцевых зазоров варианта S1_e2.
Модель FD (дробно-линейная по C_j по трём расчётам + последовательная ёмкость ввода C_f + C_ш) подбирает такие C_j и
C_вв = C_f + C_ш, при которых Z(f) FD повторяет Z(f) TD (S1_e2, гекса 20/20/30): по частоте моды центра шляпы и по Z в
B8 и B3 (МНК по комплексному Z). Отношение к электростатическим ёмкостям геометрии S1_e2 = ошибка TD.
  python -B tdeq.py"""
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import captab as CT  # noqa: E402
import fdlib as F  # noqa: E402

FG = F.FG
W = 2 * np.pi * FG * 1e9
names = ["S1_e2_fd", "F1_a1_fd", "F1_a2_fd"]
RJ = [0.881, 1.7, 2.6]
ys = [1j * W * CT.cj(r) * 1e-12 for r in RJ]
coef = F.mobius_fit(ys, [F.zg(n) for n in names])
C0 = CT.cf(2.925) + CT.ch(2.925)


def Zm(cj, ctot):
    return F.mobius_eval(coef, 1j * W * cj * 1e-12) + 1.0 / (1j * W * ctot * 1e-12) - 1.0 / (1j * W * C0 * 1e-12)


Ztd = F.zg("S1_e2")
for nm, sel in (("B8", (FG >= 0.84) & (FG <= 1.00)), ("B3", (FG >= 1.69) & (FG <= 1.90)),
                ("B8+B3", ((FG >= 0.84) & (FG <= 1.00)) | ((FG >= 1.69) & (FG <= 1.90)))):
    def fun(x):
        return float(np.mean(np.abs(Zm(x[0], x[1]) - Ztd)[sel] ** 2))
    best = min((minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-6))
                for x0 in ([0.5, 1.6], [0.6, 2.0], [0.7, 2.4])), key=lambda r: r.fun)
    cj, ct = best.x
    print("%-6s C_j %.3f пФ (в FD у S1_e2 %.3f, x%.2f), C_вв %.3f пФ (у S1_e2 %.3f, x%.2f), невязка %.1f Ом" % (
        nm, cj, CT.cj(0.881), cj / CT.cj(0.881), ct, C0, ct / C0, np.sqrt(best.fun)))
# мода центра шляпы: f = k / sqrt(C_j + C0') по трём расчётам FD (параллельный резонанс ниже B3)
fh = {"F1_a1_fd": None, "F1_a2_fd": None}
for n in fh:
    res, pk = F.res_list(F.zg(n))
    fh[n] = [r[0] for r in res if r[2] == "пар" and 1.2 < r[0] < 1.7][0]
c1, c2 = CT.cj(1.7), CT.cj(2.6)
f1, f2 = fh["F1_a1_fd"], fh["F1_a2_fd"]
c0 = (f2 ** 2 * c2 - f1 ** 2 * c1) / (f1 ** 2 - f2 ** 2)
k = f1 * np.sqrt(c1 + c0)
print("мода центра шляпы: f = %.4f / sqrt(C_j + %.4f) ГГц; у S1_e2 в FD %.3f ГГц" % (k, c0, k / np.sqrt(CT.cj(0.881) + c0)))
for ftd in (1.479, 1.464):
    cj = (k / ftd) ** 2 - c0
    print("  мода TD %.3f ГГц -> C_j %.3f пФ, x%.2f" % (ftd, cj, cj / CT.cj(0.881)))
