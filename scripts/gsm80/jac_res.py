# -*- coding: utf-8 -*-
"""Резонансы (локальные минимумы КСВН) по точкам якобиана: что двигает резонанс B3.
  jac_res.py prefix n  (точки prefix_001..prefix_n, первая — база)"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

pre, n = sys.argv[1], int(sys.argv[2])
R = gl.ROOT / "runs"


def res(t):
    d = np.load(R / t / "s11.npz"); f = d["f"]; g = np.abs(d["s11"]); v = (1 + g) / (1 - np.minimum(g, 0.999))
    m = (f >= 0.75) & (f <= 1.35); i = np.argmin(v[m]); b8 = (f[m][i] * 1e3, v[m][i])
    m = (f >= 1.4) & (f <= 2.6); fm, vm = f[m], v[m]
    loc = [(int(round(fm[i] * 1e3)), round(float(vm[i]), 2)) for i in range(1, len(fm) - 1) if vm[i] < vm[i - 1] and vm[i] < vm[i + 1]]
    return b8, loc


b = json.load(open(R / (pre + "_001") / "metrics.json", encoding="utf-8"))["params"]
for i in range(1, n + 1):
    t = "%s_%03d" % (pre, i)
    try:
        p = json.load(open(R / t / "metrics.json", encoding="utf-8"))["params"]
    except Exception:
        continue
    dk = " ".join("%s%+.2f" % (k, p[k] - b[k]) for k in b if isinstance(b[k], (int, float)) and abs(p[k] - b[k]) > 1e-9)
    b8, loc = res(t)
    print(t, "%-14s" % dk, "B8 %.0f МГц (%.2f)  минимумы 1,4-2,6 ГГц: %s" % (b8[0], b8[1], loc))
