# -*- coding: utf-8 -*-
"""Четырёхполюсная модель: каждая диагональная мода патча (f_i, g_i) связана с модой кольца (f_r, g_r) связью k2 (компл.).
R = C * D_u / D_v,  D_i = (j(f-f_i)+g_i)(j(f-f_r)+g_r) + k2.  Подгонка f_r, g_r, k2 при f_i, g_i, C от варианта без кольца."""
import json, sys
import numpy as np
from scipy.optimize import least_squares
T = {r["tag"]: r for r in json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))}
def getR(tag):
    r = T[tag]; ff = np.array(r["ffq"]); R = np.array(r["Rall"]); return ff, R[:, 0] * np.exp(1j * np.deg2rad(R[:, 1]))
def D(f, fi, gi, fr, gr, k2): return (1j * (f - fi) + gi) * (1j * (f - fr) + gr) + k2
def model(f, p, base):
    fr, gr, k2r, k2i = p[:4]
    fu, gu, fv, gv, C = base
    if len(p) > 4: fu, fv = fu + p[4], fv + p[5]
    return C * D(f, fu, gu, fr, gr, k2r + 1j * k2i) / D(f, fv, gv, fr, gr, k2r + 1j * k2i)
def fit(tag, base, free_shift=False):
    ff, Rc = getR(tag)
    def res(p):
        d = np.log(model(ff, p, base) / Rc); return np.concatenate([d.real, d.imag])
    best = None
    for fr0 in (2.6, 2.7, 2.8):
        for k0 in (0.005, 0.02):
            for ki in (-0.01, 0.0, 0.01):
                p0 = [fr0, 0.1, k0, ki] + ([0, 0] if free_shift else [])
                lb = [2.3, 0.01, -0.2, -0.2] + ([-0.1, -0.1] if free_shift else []); ub = [3.3, 1.0, 0.2, 0.2] + ([0.1, 0.1] if free_shift else [])
                o = least_squares(res, p0, bounds=(lb, ub))
                if best is None or o.cost < best.cost: best = o
    return best.x, float(np.sqrt(2 * best.cost / len(ff)))
if __name__ == "__main__":
    BASES = {"L3": (2.308, 0.082, 2.499, 0.125, 0.88), "P": (2.363, 0.086, 2.554, 0.132, 0.88)}
    for tag, bk in [a.split(":") for a in sys.argv[1:]]:
        for fs in (False, True):
            p, rms = fit(tag, BASES[bk], fs)
            ff, Rc = getR(tag)
            print(tag, "своб.сдвиг" if fs else "", "fr %.3f gr %.3f k2 %.4f%+.4fj" % tuple(p[:4]), ("dfu %+.3f dfv %+.3f" % tuple(p[4:])) if fs else "", "rms %.3f" % rms)
            M = model(ff, p, BASES[bk])
            print("   расчёт |R|", " ".join("%5.2f" % abs(v) for v in Rc), "\n   модель |R|", " ".join("%5.2f" % abs(v) for v in M))
            print("   расчёт фаза", " ".join("%5.0f" % np.rad2deg(np.angle(v)) for v in Rc), "\n   модель фаза", " ".join("%5.0f" % np.rad2deg(np.angle(v)) for v in M))
