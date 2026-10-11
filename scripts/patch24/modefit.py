# -*- coding: utf-8 -*-
"""Разбор двух мод патча по зонду в зените: отношение E_u/E_v (u, v - диагонали)
аппроксимируется двумя резонансами  E_u/E_v = K * (1 + jQv(f/fv - fv/f)) / (1 + jQu(f/fu - fu/f)).
Выдаёт fu, fv, Qu, Qv, |K| -> какой должен быть срез c и сторона патча.
   modefit.py <tag> [hand=1]"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

tag = sys.argv[1]
d = pl.ROOT / "runs" / tag
res = pl.read_1d(d / (tag + ".cst"))
pr = {}
import re
for tp, (x, y) in res["probes"].items():
    mm = re.search(r"\(0 0 100000\)\((\w+)\)", tp)
    if mm:
        pr[mm.group(1)] = (x, y)
f = pr["Theta"][0]
Et, Ep = pr["Theta"][1], pr["Phi"][1]
hand = 1
# при hand=+1 срезаны углы на диагонали (1,-1): мода u вдоль неё короче -> выше
Eu = (Et - hand * Ep) / np.sqrt(2)
Ev = (Et + hand * Ep) / np.sqrt(2)
sel = (f > 2.1) & (f < 2.8)
fs, R = f[sel], (Eu / Ev)[sel]


def model(p, fr):
    fu, fv, Qu, Qv, kr, ki = p
    return (kr + 1j * ki) * (1 + 1j * Qv * (fr / fv - fv / fr)) / (1 + 1j * Qu * (fr / fu - fu / fr))


def resid(p):
    e = (model(p, fs) - R) / (np.abs(R) + 0.3)
    return np.concatenate([e.real, e.imag])


best = None
for fu0 in (2.3, 2.4, 2.5):
    for dv in (0.05, 0.1, 0.15):
        p0 = [fu0, fu0 - dv, 15, 15, 1, 0]
        s = least_squares(resid, p0, bounds=([1.8, 1.8, 2, 2, -10, -10], [3.2, 3.2, 200, 200, 10, 10]))
        if best is None or s.cost < best.cost:
            best = s
fu, fv, Qu, Qv, kr, ki = best.x
print("%s: fu=%.4f fv=%.4f (разнос %.4f, %.2f%%) Qu=%.1f Qv=%.1f K=%.3f/%.1f° cost=%.2e" % (
    tag, fu, fv, fu - fv, 100 * (fu - fv) / np.sqrt(fu * fv), Qu, Qv, abs(kr + 1j * ki),
    np.degrees(np.angle(kr + 1j * ki)), best.cost))
Q = np.sqrt(Qu * Qv)
f0 = np.sqrt(fu * fv)
print("  нужный разнос для КП при Q=%.1f: %.4f ГГц (%.2f%%); центр %.4f ГГц" % (Q, f0 / Q, 100 / Q, f0))
print("  полоса r>=0.6 в зените (идеал) %.1f МГц, r>=0.7 %.1f МГц" % (0.516 / Q * f0 * 1000, 0.3586 / Q * f0 * 1000))
# проверка качества аппроксимации
for fc in np.arange(2.3, 2.61, 0.05):
    i = np.argmin(abs(fs - fc))
    print("   %.2f  |R| %.3f/%.3f  arg %.1f/%.1f" % (fs[i], abs(R[i]), abs(model(best.x, fs[i])),
                                                   np.degrees(np.angle(R[i])), np.degrees(np.angle(model(best.x, fs[i])))))
