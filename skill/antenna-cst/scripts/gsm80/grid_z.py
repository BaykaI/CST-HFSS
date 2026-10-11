# -*- coding: utf-8 -*-
"""Z-диполь на плате 100×60: конец плеча 900 загнут вверх, земля у разъёма — вниз."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11
from grid_hat import score

if __name__ == "__main__":
    B = json.load(open(gl.ROOT / "base_hat.json", encoding="utf-8"))
    B = dict(B, Wb=60.0)
    des = [("z1_L10", dict(B, one9=1.0, L9f=10.0)), ("z2_L30", dict(B, one9=1.0, L9f=30.0)),
           ("z3_L10G", dict(B, one9=1.0, L9f=10.0, oneG=1.0, Lgh=6.0, Wgh=60.0)),
           ("z4_L30G", dict(B, one9=1.0, L9f=30.0, oneG=1.0, Lgh=6.0, Wgh=60.0)),
           ("z5_L10G_W50", dict(B, one9=1.0, L9f=10.0, oneG=1.0, Lgh=6.0, Wgh=50.0, Wb=50.0)),
           ("z6_L50", dict(B, one9=1.0, L9f=50.0))]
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
