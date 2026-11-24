# -*- coding: utf-8 -*-
"""Штраф за выход минимумов (opt_cell.evaluate, net=0): зависимость от диапазона частот расчёта."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
def out_pen(f, eR, eL, lo=10.0, hi=15.5):
    out = 0.0; lst = []
    sel = (f > lo) & (f < hi)
    for nm, g in (("R", eR), ("L", eL)):
        ff, gg = f[sel], g[sel]
        for i in range(1, len(ff) - 1):
            if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < 0.3:
                d = max(0, 10.7 - ff[i]) + max(0, ff[i] - 14.5)
                out += d
                lst.append("%s %.3f%s" % (nm, ff[i], " (вне, %.3f)" % d if d > 0 else ""))
    return out, lst
for tag in sys.argv[1:]:
    o, m = post.analyze(tag)
    f = o["f"]; rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    K = max(post.vs(o["eR"])[rx].max(), post.vs(o["eL"])[tx].max())
    o1, l1 = out_pen(f, o["eR"], o["eL"])
    o2, l2 = out_pen(f, o["eR"], o["eL"], 10.5 - 1e-9, 14.7 + 1e-9)
    print("%s: K %.3f; диапазон 10,0-15,5: out=%.3f -> J=%.3f [%s]" % (tag, K, o1, K + 2.0 * o1, "; ".join(l1)))
    print("      те же данные, обрезанные до 10,5-14,7: out=%.3f -> J=%.3f [%s]" % (o2, K + 2.0 * o2, "; ".join(l2)))
