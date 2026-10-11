# -*- coding: utf-8 -*-
"""Весло: меандр с меньшей межвитковой ёмкостью (собств. резонанс выше B3)."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
import match as MT
from pool import Pool, s11
B = json.load(open(gl.ROOT / "runs" / "lmQ_044" / "metrics.json", encoding="utf-8"))["params"]
def lim(P):
    return 2 * (P["Wc"] / 2 - P["we"] - 0.8)
V = [("sm_n13", dict(nl=13.0, m_w=0.4, d_t=30.0)), ("sm_n11", dict(nl=11.0, m_w=0.3, d_t=34.0)),
     ("sm_n13w", dict(nl=13.0, m_w=0.3, d_t=36.0)), ("sm_n15", dict(nl=15.0, m_w=0.3, d_t=36.0)),
     ("sm_n9", dict(nl=9.0, m_w=0.3, d_t=36.0))]
for t, d in V:
    d["m_a"] = lim(dict(B, **d))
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
    zz = 50 * (1 + s) / (1 - s); q = []
    for lo, hi in ((0.8e9, 1.1e9), (1.6e9, 2.0e9)):
        m = (f >= lo) & (f <= hi); ii = np.where(m)[0][np.argmin(v[m])]; dz = (zz[ii + 2] - zz[ii - 2]) / (f[ii + 2] - f[ii - 2])
        q.append("%.0f МГц Q=%.1f" % (f[ii] / 1e6, f[ii] * abs(dz) / (2 * zz[ii].real)))
    print("%s: резонансы %s | Q: %s | с цепью %.3f / станд. %.3f" % (t, ", ".join(rz), ", ".join(q), c, cs), flush=True)
print("DONE")
