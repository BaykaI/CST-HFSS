# -*- coding: utf-8 -*-
"""«Весло» вместо Г: широкая пластина плеча 900 + широкая земля у разъёма (симметрично), меандр прежний."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
import match as MT
from pool import Pool, s11
B = json.load(open(gl.ROOT / "runs" / "lmN_042" / "metrics.json", encoding="utf-8"))["params"]
base = dict(B, one9=0.0, oneG=0.0, Lgb=0.0, wf=0.6, L9f=1.5, Wgh=B["Wb"])
V = [("pd_w30_g6", dict(w9=30.0, Lgh=6.0)), ("pd_w45_g6", dict(w9=45.0, Lgh=6.0)), ("pd_w58_g6", dict(w9=58.0, Lgh=6.0)),
     ("pd_w45_g15", dict(w9=45.0, Lgh=15.0)), ("pd_w58_g15", dict(w9=58.0, Lgh=15.0)), ("pd_w58_g3", dict(w9=58.0, Lgh=3.0))]
des = [(t, dict(base, **d)) for t, d in V]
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
    print("%s: резонансы %s | с цепью непрерывно %.3f, стандартные %.3f :: %s" % (t, ", ".join(rz), c, cs, MT.fmt(["pC", "pR", "pR"], vs)), flush=True)
print("DONE")
