# -*- coding: utf-8 -*-
"""Таблицы электростатических ёмкостей ветки F1 (кэш captab.json):
  C_j(r_jr): ёмкость перемычки к шляпе при зазоре окна 0,3 (estat.py ветки S1);
  C_f(r_i): взаимная ёмкость островка ввода (со штырём питания) к диску при зазоре 0,3, а также к шляпе (axcap.py).
  python -B captab.py      пересчитать кэш"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
F1 = Path(r"C:\WORK\cube_ant\panel\F1")
CACHE = F1 / "captab.json"
RJ = [0.70, 0.80, 0.881, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.4, 3.8, 4.2]
RI = [2.0, 2.5, 2.925, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0]
_T = None


def build():
    import estat
    import axcap
    cj = [estat.cj(r_p=0.4, r_a=r, r_b=r + 0.3, h=0.01) for r in RJ]
    cf, ch = [], []
    for r in RI:
        d = axcap.cf_feed(r)
        cf.append(d["Cf"])
        ch.append(d["Ch"])
    T = dict(RJ=RJ, CJ=cj, RI=RI, CF=cf, CH=ch)
    CACHE.write_text(json.dumps(T, indent=1), encoding="utf-8")
    return T


def tab():
    global _T
    if _T is None:
        _T = json.load(open(CACHE, encoding="utf-8")) if CACHE.exists() else build()
    return _T


def cj(r_jr):
    T = tab()
    return float(np.interp(r_jr, T["RJ"], T["CJ"]))


def cf(r_i):
    T = tab()
    return float(np.interp(r_i, T["RI"], T["CF"]))


def ch(r_i):
    T = tab()
    return float(np.interp(r_i, T["RI"], T["CH"]))


def rjr_of(c):
    T = tab()
    return float(np.interp(c, T["CJ"], T["RJ"]))


def ri_of(c):
    T = tab()
    return float(np.interp(c, T["CF"], T["RI"]))


if __name__ == "__main__":
    T = build()
    for r, c in zip(T["RJ"], T["CJ"]):
        print("r_jr %.3f: C_j %.4f пФ" % (r, c))
    for r, c, h in zip(T["RI"], T["CF"], T["CH"]):
        print("r_i %.3f: C_f %.4f пФ, к шляпе %.4f пФ" % (r, c, h))
