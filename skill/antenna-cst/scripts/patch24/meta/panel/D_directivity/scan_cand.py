# -*- coding: utf-8 -*-
"""Модель prs_ray для конкретных кандидатов: B колец по Langley-Parker + подложка FR4 (вложенные окна).
hm = 8,035 + gm + tm (кольца сверху платы)."""
import numpy as np
import prs_ray as P
import lp_rings as LP

P.TAPER0 = 75.0
M = {f: P.Model(f) for f in (2.40, 2.45, 2.50)}


def cand(nm, Nm, pm, am, wm, tm, gm, Sm):
    hm = 8.035 + gm + tm
    ext = Nm * pm / 2.0                          # полуширина области колец (по шагу)
    out = []
    for f in (2.40, 2.45, 2.50):
        Br = LP.B_rings(pm, am, wm, f, t=tm)[0] if Nm > 0 else 0.0
        Bs = LP.B_slab(f, t=tm)
        # в модели B задаётся на 2,45 и масштабируется; здесь подаём уже частотные значения -> пересчёт к 2,45
        fs = f / 2.45
        def to45(B):
            return B / fs if B >= 0 else B * fs
        sheets = [(Sm / 2.0, to45(Bs))]
        if Nm > 0:
            sheets.append((ext, to45(Br)))
        out.append(M[f].run(hm, sheets, gnd=27.5, nb=12))
    B45 = (LP.B_rings(pm, am, wm, 2.45, t=tm)[0] if Nm > 0 else 0) + LP.B_slab(2.45, t=tm)
    print("%-26s hm %4.1f B(центр) %+5.2f | dD %s | КЭ45 %s | eta %s | Prad %s" % (
        nm, hm, B45, "/".join("%+.2f" % r["dD"] for r in out), "/".join("%.2f" % r["k45"] for r in out),
        "/".join("%.2f" % r["eta"] for r in out), "/".join("%.2f" % r["Prad"] for r in out)), flush=True)


print("b0: КЭ45 0.47/0.60/0.40 (2,40/2,45/2,50), D 7.43/7.49/7.57")
print("-- индуктивные сетки (почти касающиеся петли)")
for gm in (12, 18, 24, 30, 36):
    cand("3x3 p30 a29.4 w0.6 g%d" % gm, 3, 30, 29.4, 0.6, 1.5, gm, 92)
for gm in (12, 18, 24, 30, 36):
    cand("2x2 p40 a39.4 w0.5 g%d" % gm, 2, 40, 39.4, 0.5, 1.5, gm, 82)
for gm in (18, 24, 30, 36):
    cand("3x3 p40 a39.4 w0.5 g%d" % gm, 3, 40, 39.4, 0.5, 1.5, gm, 122)
for gm in (18, 24, 30):
    cand("4x4 p25 a24.4 w0.6 g%d" % gm, 4, 25, 24.4, 0.6, 1.5, gm, 102)
print("-- слабые ёмкостные большие (мелкие кольца, большие зазоры) и голая плата")
for gm in (6, 12, 18, 24):
    cand("6x6 p20 a10 w1 g%d" % gm, 6, 20, 10, 1.0, 1.5, gm, 122)
for gm in (6, 12, 18, 24):
    cand("5x5 p24 a12 w1 g%d" % gm, 5, 24, 12, 1.0, 1.5, gm, 122)
for gm in (6, 12, 18):
    cand("плата 120 FR4 2.0 g%d" % gm, 0, 20, 10, 1.0, 2.0, gm, 120)
for gm in (6, 12, 18):
    cand("4x4 p22 a12 w1 g%d (S90)" % gm, 4, 22, 12, 1.0, 1.5, gm, 90)
