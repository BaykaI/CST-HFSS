# -*- coding: utf-8 -*-
"""S-диполь 100×60: длина нижней ветви земли Lgb."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11
from grid_hat import score

if __name__ == "__main__":
    B = json.load(open(gl.ROOT / "runs" / "lmS_038" / "metrics.json", encoding="utf-8"))["params"]
    def fix(P):
        return P
    V = [("sb40", dict(Lgb=40.0)), ("sb55", dict(Lgb=55.0)), ("sb70", dict(Lgb=70.0)), ("sb90", dict(Lgb=90.0)),
         ("sb70_L20", dict(Lgb=70.0, L9f=20.0)), ("sb90_L30", dict(Lgb=90.0, L9f=30.0))]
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
