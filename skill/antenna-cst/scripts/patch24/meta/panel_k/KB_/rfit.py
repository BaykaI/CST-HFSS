# -*- coding: utf-8 -*-
"""Подгонка отношения диагональных мод в зените R(f) = E_d2/E_d1 = C (1 + j Qu xu)/(1 + j Qv xv), x = f/f0 - f0/f.
Эффективные fu, fv, Qu, Qv: расщепление и добротности мод по дальнему полю."""
import json, sys
import numpy as np
from scipy.optimize import least_squares
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))
def fit(r, flo=2.25, fhi=2.65):
    ff = np.array(r["ffq"]); R = np.array(r["Rall"]); Rc = R[:, 0] * np.exp(1j * np.deg2rad(R[:, 1]))
    s = (ff >= flo - 1e-6) & (ff <= fhi + 1e-6); ff, Rc = ff[s], Rc[s]
    def mod(p, f):
        c, a, fu, qu, fv, qv = p
        return c * np.exp(1j * a) * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
    def res(p):
        d = np.log(mod(p, ff) / Rc)           # лог-невязка: модуль и фаза
        return np.concatenate([d.real, d.imag])
    best = None
    for fu0, fv0 in ((2.30, 2.50), (2.35, 2.55), (2.25, 2.45), (2.30, 2.60)):
        for q0 in (8, 15):
            try:
                o = least_squares(res, [1, 0, fu0, q0, fv0, q0], bounds=([0.2, -1.0, 2.0, 2, 2.2, 2], [5, 1.0, 2.7, 60, 3.0, 60]))
            except Exception:
                continue
            if best is None or o.cost < best.cost: best = o
    c, a, fu, qu, fv, qv = best.x
    return dict(C=c, argC=np.rad2deg(a), fu=fu, Qu=qu, fv=fv, Qv=qv, d=(fv - fu) * 1e3, rms=float(np.sqrt(2 * best.cost / len(ff))),
                gu=fu / (2 * qu) * 1e3, gv=fv / (2 * qv) * 1e3)
if __name__ == "__main__":
    from an1 import line, bstr
    for r in T:
        if any(r["tag"].startswith(p) for p in sys.argv[1:]):
            m = fit(r)
            print("%-22s fu %.3f fv %.3f d %4.0f Qu %5.1f Qv %5.1f gu %3.0f gv %3.0f |C| %.2f argC %4.0f rms %.3f | w14 %3.0f ph245 %3.0f | %s" % (
                r["tag"], m["fu"], m["fv"], m["d"], m["Qu"], m["Qv"], m["gu"], m["gv"], m["C"], m["argC"], m["rms"], r["w14"], r.get("ph245", 0), bstr(r)))
