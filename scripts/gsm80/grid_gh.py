# -*- coding: utf-8 -*-
"""Проверка «шляпы» холодного плеча (широкая земля у разъёма) на плате 100×60."""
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
    des = []
    for L9 in (25, 40):
        for Wg in (30, 60):
            for Lg in (12, 24):
                des.append(("gh_L%02d_W%02d_G%02d" % (L9, Wg, Lg), dict(B, L9f=float(L9), Wgh=float(Wg), Lgh=float(Lg))))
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
