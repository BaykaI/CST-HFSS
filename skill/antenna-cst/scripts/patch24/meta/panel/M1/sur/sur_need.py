# -*- coding: utf-8 -*-
"""Что требуется от пары мод: при заданных Qu, Qv, C (двухполюсная модель polan) перебор fu, fv.
Вывод: наилучший худший КЭ в 2,40-2,50, ширина полосы КЭ>=0,7, нужные fu, fv, центр, разнос, Q*d/f;
и то же при ограничении fv <= fv_max (ёмкостная МП не поднимает fv выше патча)."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from polan import ke_from_rho  # noqa: E402

X = np.linspace(2.25, 2.70, 451)
SB = (X >= 2.40 - 1e-9) & (X <= 2.50 + 1e-9)


def rho(f, fu, qu, fv, qv, ca, cph):
    return ca * np.exp(1j * np.radians(cph)) * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))


def band(km, fc=2.45):
    i0 = int(np.argmin(np.abs(X - fc)))
    ok = km >= 0.7
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(X) - 1 and ok[hi + 1]:
        hi += 1
    return X[lo], X[hi]


def best(qu, qv, ca, cph, fvmax=9.0):
    res = None
    for fu in np.arange(2.15, 2.50, 0.004):
        for fv in np.arange(fu + 0.05, min(fu + 0.50, fvmax + 1e-9), 0.004):
            km = ke_from_rho(rho(X, fu, qu, fv, qv, ca, cph))
            emin = km[SB].min()
            if res is None or emin > res[0]:
                res = (emin, fu, fv, km)
    emin, fu, fv, km = res
    b = band(km)
    qm = np.sqrt(qu * qv)
    return emin, fu, fv, b, qm


if __name__ == "__main__":
    cases = [("b0", 13.7, 9.8, 0.89, 0), ("g3 N3", 14.1, 10.0, 0.88, 0), ("g6 N4", 11.7, 8.5, 0.88, 0),
             ("g10 N4", 9.9, 7.4, 0.86, 3), ("g13 N4", 9.1, 6.5, 0.83, 6), ("Q-20%", 8.0, 6.0, 0.85, 0),
             ("Q-30%", 7.0, 5.2, 0.85, 0)]
    print("%-8s %5s %5s %5s | %-44s | %-44s" % ("случай", "Qu", "Qv", "|C|", "без ограничения fv", "fv <= 2,538 (как b0)"))
    for nm, qu, qv, ca, cph in cases:
        out = []
        for fvm in (9.0, 2.538):
            emin, fu, fv, b, qm = best(qu, qv, ca, cph, fvm)
            c = np.sqrt(fu * fv)
            out.append("КЭmin %.2f fu %.3f fv %.3f ц %.3f d %3.0f Qd/f %.2f %s" % (
                emin, fu, fv, c, 1000 * (fv - fu), qm * (fv - fu) / c,
                ("%.3f-%.3f" % b) if b else "-"))
        print("%-8s %5.1f %5.1f %5.2f | %s | %s" % (nm, qu, qv, ca, out[0], out[1]))
