# -*- coding: utf-8 -*-
"""Карта «шляпы»: ширина платы Wb × длина согнутых вибраторов L9f на 4 рабочих, база dip/base_hat.json."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11

FB = np.r_[np.arange(0.880, 0.9601, 0.010), np.arange(1.710, 1.8801, 0.010)]


def score(tag):
    f, s = s11(tag)
    g = np.abs(np.interp(FB, f, np.abs(s)))
    v = (1 + g) / (1 - np.minimum(g, 0.999))
    return float(np.mean(g ** 2)), float(v[FB < 1.3].max()), float(v[FB > 1.3].max())


if __name__ == "__main__":
    B = json.load(open(gl.ROOT / "base_hat.json", encoding="utf-8"))
    des = [("g_W%02d_L%02d" % (W, L), dict(B, Wb=float(W), L9f=float(L))) for W in (30, 40, 50, 60) for L in (25, 40, 55, 70)]
    res = Pool(4).run(des)
    rows = []
    for tag, _ in des:
        if res[tag].get("ok"):
            f, s = s11(tag); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999))
            m = (f >= 0.5) & (f <= 1.35); fr = f[m][np.argmin(v[m])]
            J, v8, v3 = score(tag); rows.append((J, tag, v8, v3, fr))
            print("%s  J=%.3f  B8 %.2f  B3 %.2f  нижний мин %.0f МГц" % (tag, J, v8, v3, fr * 1e3), flush=True)
        else:
            print(tag, "ОТКАЗ", res[tag].get("err"), flush=True)
    rows.sort()
    print("ЛУЧШИЕ:", rows[:4]); print("DONE")
