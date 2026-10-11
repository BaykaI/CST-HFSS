# -*- coding: utf-8 -*-
"""Z-диполь 100×60: ширина ядра, длина загиба, краевые полосы."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11
from grid_hat import score

if __name__ == "__main__":
    B = json.load(open(gl.ROOT / "runs" / "L_nl11mw06" / "metrics.json", encoding="utf-8"))["params"]
    def fix(P):
        lim = 2 * (P["Wc"] / 2 - P["we"] - 0.8) if P["x_t"] < P["Lge"] else 2 * (P["Wb"] / 2 - P["wf"] - 1)
        P["m_a"] = min(P["m_a"], lim); return P
    V = [("c1_Wc136", dict(Wc=13.6, we=0.9)), ("c2_L9f25", dict(L9f=25.0)), ("c3_Wc136_L25", dict(Wc=13.6, we=0.9, L9f=25.0)),
         ("c4_Wc125_L20", dict(Wc=12.5, we=0.9, L9f=20.0)), ("c5_Wc136_Lge60", dict(Wc=13.6, we=0.9, Lge=60.0)),
         ("c6_Wc136_L25_w9", dict(Wc=13.6, we=0.9, L9f=25.0, w9=10.0))]
    des = [(t, fix(dict(B, **d))) for t, d in V]
    for t, P in des: print(t, "m_a=%.2f" % P["m_a"], flush=True)
    res = Pool(2).run(des)
    for tag, _ in des:
        if not res[tag].get("ok"):
            print(tag, "ОТКАЗ", res[tag].get("err")); continue
        f, s = s11(tag); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999)); z = 50 * (1 + s) / (1 - s)
        m = (f >= 0.6) & (f <= 1.35); i = np.argmin(v[m])
        J, v8, v3 = score(tag)
        print("%s J=%.3f B8 %.2f B3 %.2f | мин %.2f на %.0f МГц Z=%.0f%+.0fj" % (tag, J, v8, v3, v[m][i], f[m][i] * 1e3,
              z[m][i].real, z[m][i].imag), flush=True)
    print("DONE")
