# -*- coding: utf-8 -*-
"""Весло: краевые полосы земли кончаются до меандра -> меандр на всю ширину (большая индуктивность)."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
import match as MT
from pool import Pool, s11
B = json.load(open(gl.ROOT / "runs" / "lmP1_017" / "metrics.json", encoding="utf-8"))["params"]
Lge = B["xb3"] + B["wb3"] + 0.5
V = []
for nl in (7, 11):
    for ma in (15, 22, 30):
        V.append(("wm_n%d_a%d" % (nl, ma), dict(Lge=Lge, m_a=float(ma), nl=float(nl))))
des = [(t, dict(B, **d)) for t, d in V]
res = Pool(2).run(des, timeout=10800)
FB = np.r_[np.arange(0.880, 0.9601, 0.005), np.arange(1.710, 1.8801, 0.005)] * 1e9
for t, P in des:
    if not res[t].get("ok"):
        print(t, "ОТКАЗ", res[t]); continue
    f, s = s11(t); f = f * 1e9; Za = 50 * (1 + s) / (1 - s); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999))
    rz = []
    for lo, hi in ((0.6e9, 1.4e9), (1.4e9, 2.4e9)):
        m = (f >= lo) & (f <= hi); i = np.argmin(v[m]); rz.append("%.0f МГц/%.2f" % (f[m][i] / 1e6, v[m][i]))
    Zb = np.interp(FB, f, Za.real) + 1j * np.interp(FB, f, Za.imag)
    c, val = MT.fit(["pC", "pR", "pR"], FB, Zb); cs, vs = MT.snap(["pC", "pR", "pR"], val, FB, Zb)
    print("%s: резонансы %s | с цепью %.3f / станд. %.3f" % (t, ", ".join(rz), c, cs), flush=True)
print("DONE")
