# -*- coding: utf-8 -*-
"""Горло с толстым алюминиевым ободом (как у Dawson: обод 8 мм, зазор 3 мм -> 50 Ом): Z и поле при 12 и 24 кВ."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import es2d as E


def case(g, t, w, rr, ins, U):
    x = E.graded(max(g / 2 + w + 6, 30), 0.025, 400.0)
    z = E.graded(max(t / 2 + 8, 14), 0.025, 400.0)

    def cond(X, Z):
        V = np.full(X.shape, np.nan)
        V[E.rounded_rect(X, Z, g / 2, g / 2 + w, -t / 2, t / 2, rr)] = U / 2
        return V

    def epsf(X, Z):
        e = np.ones_like(X)
        for (x0, x1, z1, ep) in ins:
            e[(X >= x0) & (X <= x1) & (Z <= z1)] = ep
        return e
    r = E.line(x, z, cond, epsf, U)
    Ek = r["E"] / 1e3
    air = r["eps"] < 1.01
    return r["Z0"], Ek[air].max(), (Ek[~air].max() if (~air).any() else 0.0)


print("%-58s %6s %10s %10s" % ("вариант (U = 24 кВ, поля в кВ/мм)", "Z, Ом", "Emax возд", "Emax диэл"))
rows = [
    ("обод 8 мм, зазор 3, R2, воздух", dict(g=3, t=8, w=12, rr=2, ins=[])),
    ("обод 8 мм, зазор 3, R4 (полукруг), воздух", dict(g=3, t=8, w=12, rr=4, ins=[])),
    ("обод 8, зазор 3, R2, ПП/ПЭ 2,3 в зазоре (вставка 3x14)", dict(g=3, t=8, w=12, rr=2, ins=[(0, 1.5, 7, 2.3)])),
    ("обод 8, зазор 3, R2, вставка 3x14 + щёчки 5 мм (14x14)", dict(g=3, t=8, w=12, rr=2, ins=[(0, 7, 7, 2.3)])),
    ("обод 8, зазор 4, R2, блок ПЭ 40x20", dict(g=4, t=8, w=12, rr=2, ins=[(0, 20, 10, 2.3)])),
    ("обод 10, зазор 4, R3, блок ПЭ 40x20", dict(g=4, t=10, w=12, rr=3, ins=[(0, 20, 10, 2.3)])),
    ("обод 10, зазор 5, R3, блок силикон 2,7 40x20", dict(g=5, t=10, w=12, rr=3, ins=[(0, 20, 10, 2.7)])),
    ("лист 3 мм, зазор 2 (статья), PLA 2x6 — для сравнения", dict(g=2, t=3, w=9, rr=0, ins=[(0, 1, 3, 2.75)])),
]
for nm, kw in rows:
    Z, Ea, Ed = case(U=24000.0, **kw)
    print("%-58s %6.1f %10.2f %10.2f" % (nm, Z, Ea, Ed), flush=True)
