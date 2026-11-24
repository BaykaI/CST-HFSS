# -*- coding: utf-8 -*-
"""Предсказания модели prs_ray для вариантов очереди q3 (проверка модели) и кандидатов D_."""
import sys
sys.argv = ["x"]
import numpy as np
import lp_rings as LP
import prs_ray as P
P.TAPER0 = 75.0
M = {f: P.Model(f) for f in (2.40, 2.45, 2.50)}


def cand(nm, Nm, pm, am, wm, tm, gm, Sm):
    hm = 8.035 + gm + tm
    ext = Nm * pm / 2.0
    out = []
    for f in (2.40, 2.45, 2.50):
        fs = f / 2.45
        to45 = lambda B: B / fs if B >= 0 else B * fs
        Br = LP.B_rings(pm, am, wm, f, t=tm)[0]
        sheets = [(Sm / 2.0, to45(LP.B_slab(f, t=tm))), (ext, to45(Br))]
        out.append(M[f].run(hm, sheets, gnd=27.5, nb=12))
    B45 = LP.B_rings(pm, am, wm, 2.45, t=tm)[0] + LP.B_slab(2.45, t=tm)
    print("%-22s hm %4.1f B %+5.2f | dD %s | КЭ45 %s | eta %s | Prad %s" % (
        nm, hm, B45, "/".join("%+.2f" % r["dD"] for r in out), "/".join("%.2f" % r["k45"] for r in out),
        "/".join("%.2f" % r["eta"] for r in out), "/".join("%.2f" % r["Prad"] for r in out)), flush=True)


print("Очередь q3 (ёмкостные решётки):")
cand("m3_g6 (CST dD+0.04)", 4, 14, 12, 1.5, 1.5, 6, 60)
cand("s2_N3_g3 (CST +0.02)", 3, 14, 12, 1.5, 1.5, 3, 60)
cand("s2_N3_g15", 3, 14, 12, 1.5, 1.5, 15, 60)
cand("s2_N3_g25", 3, 14, 12, 1.5, 1.5, 25, 60)
cand("d1_N5_g15", 5, 16, 14, 1.5, 1.5, 15, 84)
cand("d2_N6_g25", 6, 17, 15, 1.5, 1.5, 25, 105)
cand("d3_N7_g40", 7, 17, 15, 1.5, 1.5, 40, 122)
print("Кандидаты D_:")
cand("D1 2x2 p40 g24", 2, 40, 39.4, 0.5, 1.5, 24, 82)
cand("D2 3x3 p30 w0.3 g20", 3, 30, 29.4, 0.3, 1.5, 20, 92)
cand("D3 3x3 p36 g30", 3, 36, 35.4, 0.5, 1.5, 30, 110)
cand("D3b 3x3 p36 g22", 3, 36, 35.4, 0.5, 1.5, 22, 110)
cand("NM 3x3 p28.6 a28 w0.5 g20", 3, 28.6, 28.0, 0.5, 1.5, 20, 88)
cand("NM 3x3 p28.6 a28 w0.3 g20", 3, 28.6, 28.0, 0.3, 1.5, 20, 88)
cand("D5 5x5 p24 a12 g12", 5, 24, 12, 1.0, 1.5, 12, 122)
