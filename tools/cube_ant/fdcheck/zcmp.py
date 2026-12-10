# -*- coding: utf-8 -*-
"""Разбор Z(f) на зажимах порта: резонансы (X = 0), пики R, K_стU в контрольных точках для нескольких расчётов.
  python -B zcmp.py имя_или_тег [...]   (имя папки в fdcheck с res.npz или тег в runs с s11.npz)"""
import sys
from pathlib import Path

import numpy as np

FD = Path(r"C:\WORK\cube_ant\fdcheck")
RUNS = Path(r"C:\WORK\cube_ant\runs")
PTS = [0.80, 0.84, 0.88, 0.92, 0.96, 1.00, 1.40, 1.50, 1.60, 1.65, 1.71, 1.75, 1.795, 1.84, 1.88, 1.92, 2.00]


def load(name):
    p = FD / name / "res.npz"
    if not p.exists():
        p = RUNS / name / "s11.npz"
    z = np.load(p)
    f = np.asarray(z["f"], float)
    s = np.asarray(z["s11"], complex)
    sel = (f >= 0.8 - 1e-9) & (f <= 2.0 + 1e-9)
    return f[sel], s[sel]


def describe(name):
    f, s = load(name)
    Z = 50 * (1 + s) / (1 - s)
    g = np.abs(s)
    k = (1 + g) / (1 - np.minimum(g, 0.99999))
    R, X = Z.real, Z.imag
    print("==== %s: %d точек %.3f-%.3f ГГц" % (name, len(f), f[0], f[-1]))
    res = []
    for i in range(len(f) - 1):
        if X[i] == 0 or X[i] * X[i + 1] < 0:
            t = X[i] / (X[i] - X[i + 1])
            res.append((f[i] + t * (f[i + 1] - f[i]), R[i] + t * (R[i + 1] - R[i]), "посл" if X[i + 1] > X[i] else "пар"))
    print("  X = 0:", "; ".join("%.4f ГГц R %.1f %s" % r for r in res))
    pk = [i for i in range(1, len(f) - 1) if R[i] > R[i - 1] and R[i] >= R[i + 1] and R[i] > 20]
    print("  пики R:", "; ".join("%.4f ГГц %.0f Ом" % (f[i], R[i]) for i in pk))
    print("  точки:", "; ".join("%.3f: %.1f%+.1fj K %.2f" % (x, np.interp(x, f, R), np.interp(x, f, X), np.interp(x, f, k))
                                 for x in PTS))


if __name__ == "__main__":
    for nm in sys.argv[1:]:
        describe(nm)
