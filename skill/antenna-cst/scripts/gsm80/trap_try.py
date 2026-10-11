# -*- coding: utf-8 -*-
"""S-диполь 100×60 с пробкой L||C 0402 вместо меандра: двухпорт CST + подбор пробки и цепи в обработке."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
import match as MT
from pool import Pool

B = json.load(open(gl.ROOT / "best_S100x60.json", encoding="utf-8"))
xt = B["xb3"] + B["wb3"] + 1.5
base = dict(B, trap2p=1.0, x_t=xt, gt=0.6, wl2=1.0, d_t=3.0, nl=2.0)
V = [("tr_x9a", dict(x9=xt + 1.6)), ("tr_x9b", dict(x9=45.0)), ("tr_x9c", dict(x9=59.0))]
des = [(t, dict(base, **d)) for t, d in V]
res = Pool(2).run(des, timeout=10800)
FB = np.r_[np.arange(0.880, 0.9601, 0.005), np.arange(1.710, 1.8801, 0.005)] * 1e9
for t, P in des:
    if not res[t].get("ok"):
        print(t, "ОТКАЗ", res[t]); continue
    d = np.load(gl.ROOT / "runs" / t / "s11.npz"); f = d["f"] * 1e9
    Z = MT.s2z(d["S"]); Zb = np.array([[np.interp(FB, f, Z[:, i, j].real) + 1j * np.interp(FB, f, Z[:, i, j].imag)
                                        for j in range(2)] for i in range(2)]).transpose(2, 0, 1)
    print("== %s (x9=%.1f)" % (t, P["x9"]), flush=True)
    for topo in ([], ["pC", "pR", "pR"], ["pR", "pT"], ["pC", "pR"]):
        c, v = MT.fit_trap(topo, FB, Zb)
        cs, vs = MT.snap_trap(topo, v, FB, Zb)
        print("  цепь %-16s непрерывно %.3f | стандартные %.3f :: пробка L %.1f нГн || C %.2f пФ; %s" % (
            ",".join(topo) or "нет", c, cs, vs[0], vs[1], MT.fmt(topo, vs[2:]) if topo else ""), flush=True)
print("DONE")
