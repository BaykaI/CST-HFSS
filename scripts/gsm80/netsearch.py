# -*- coding: utf-8 -*-
"""Поиск цепи (до 6 деталей) с отбором по стандартным номиналам."""
import sys, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\gsm80")
import match as MT
tag = sys.argv[1]
d = np.load(r"C:\WORK\gsm80\dip\runs\%s\s11.npz" % tag); f = d["f"] * 1e9; s = d["s11"]; Za = 50 * (1 + s) / (1 - s)
FB = np.r_[np.arange(0.880, 0.9601, 0.005), np.arange(1.710, 1.8801, 0.005)] * 1e9
Zb = np.interp(FB, f, Za.real) + 1j * np.interp(FB, f, Za.imag)
rows = []
for n in (2, 3):
    for topo in itertools.product(MT.NV.keys(), repeat=n):
        np_ = sum(MT.NV[k] for k in topo)
        if np_ < 4 or np_ > 6:
            continue
        c, v = MT.fit(list(topo), FB, Zb)
        if c > 1.75:
            continue
        cs, vs = MT.snap(list(topo), v, FB, Zb, ncand=3)
        rows.append((cs, c, topo, vs))
        print("%.3f (непр. %.3f) %d дет :: %s" % (cs, c, np_, MT.fmt(list(topo), vs)), flush=True)
rows.sort(key=lambda r: r[0])
print("ЛУЧШИЕ:")
for cs, c, topo, vs in rows[:10]:
    print("%.3f (непр. %.3f) %d дет :: %s" % (cs, c, sum(MT.NV[k] for k in topo), MT.fmt(list(topo), vs)))
print("DONE")
