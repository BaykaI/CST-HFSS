# -*- coding: utf-8 -*-
"""Просмотр Z(f) расчётов FD (fdcheck\<имя>\res.npz) и TD (runs\<тег>\s11.npz) на сетке частот.
  python -B zlook.py имя_или_тег [...] [--f=0.80:2.00:0.02]"""
import sys
from pathlib import Path

import numpy as np

FD = Path(r"C:\WORK\cube_ant\fdcheck")
RUNS = Path(r"C:\WORK\cube_ant\runs")


def load(name):
    p = FD / name / "res.npz"
    kind = "FD"
    if not p.exists():
        p = RUNS / name / "s11.npz"
        kind = "TD"
    z = np.load(p)
    f = np.asarray(z["f"], float)
    s = np.asarray(z["s11"], complex)
    return kind, f, s


if __name__ == "__main__":
    fr = "0.80:2.00:0.02"
    names = []
    for a in sys.argv[1:]:
        if a.startswith("--f="):
            fr = a[4:]
        else:
            names.append(a)
    a, b, c = [float(x) for x in fr.split(":")]
    fg = np.round(np.arange(a, b + 1e-9, c), 4)
    data = []
    for nm in names:
        kind, f, s = load(nm)
        Z = 50 * (1 + s) / (1 - s)
        data.append((nm, kind, np.interp(fg, f, Z.real), np.interp(fg, f, Z.imag)))
    print("f      " + "".join("%-24s" % ("%s %s" % (nm, k)) for nm, k, _, _ in data))
    for i, x in enumerate(fg):
        print("%.3f  " % x + "".join("%8.1f %+8.1fj      " % (R[i], X[i]) for _, _, R, X in data))
