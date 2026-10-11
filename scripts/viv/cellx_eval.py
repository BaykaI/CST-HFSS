# -*- coding: utf-8 -*-
"""Кросс-поляризация (Людвиг-3) из комплексных S порт1 -> Флоке TE(1)/TM(2) по результатам cellx.py.
Eθ ∝ S_TM, Eφ ∝ σ·S_TE (нормировка мод по мощности даёт одинаковый множитель).
  cellx_eval.py <метка> [<метка> ...]"""
import json
import sys

import numpy as np

W = r"C:\WORK\viv\cellx\%s.json"
FQ = (13.5, 14.25, 15.0)


def load(tag):
    d = json.load(open(W % tag, encoding="utf-8"))
    S = {k: (np.array(v["f"]), np.array(v["re"]) + 1j * np.array(v["im"])) for k, v in d["S"].items()}
    return d["pars"], S


def xpol(tag, sig=1):
    p, S = load(tag)
    f, te = S["SZmax(1),1(1)"]
    tm = S["SZmax(2),1(1)"][1]
    s11 = S["S1(1),1(1)"][1]
    phi = np.radians(float(p["phi"]))
    Et, Ep = tm, sig * te
    co = Et * np.cos(phi) - Ep * np.sin(phi)
    xp = Et * np.sin(phi) + Ep * np.cos(phi)
    out = []
    for q in FQ:
        i = np.argmin(abs(f - q))
        out.append((20 * np.log10(abs(xp[i]) / abs(co[i]) + 1e-12), 20 * np.log10(abs(s11[i])),
                    np.degrees(np.angle(tm[i] / te[i]))))
    band = (f >= 13.5) & (f <= 15)
    r = abs(s11[band]).max()
    return out, (1 + r) / (1 - r)


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        for sig in (1,):
            o, v = xpol(tag, sig)
            print("%-14s σ=%+d  кросс %s дБ | активный КСВН ≤ %.3f | ∠TM/TE %s" % (
                tag, sig, " ".join("%6.1f" % a for a, b, c in o), v, " ".join("%6.1f" % c for a, b, c in o)))
