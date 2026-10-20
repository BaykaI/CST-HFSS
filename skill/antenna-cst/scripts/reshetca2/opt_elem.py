# -*- coding: utf-8 -*-
"""Подстройка элемента (одиночный, плита, сетка 12): x = [dst, hst, prot, h1] -> мин. макс. КСВН в 33–35 ГГц.
  python3.12 opt_elem.py <tag> [env]   env: single | arr  (arr - в окружении «плюса» d8, активный КСВН)"""
import json
import subprocess
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
import layouts as LY  # noqa: E402

BASE = r"C:\Users\koste\HFSS\reshetca2_review"
PY39 = r"C:\Program Files (x86)\Microsoft Visual Studio\Shared\Python39_64\python.exe"
TAG = sys.argv[1]
ENV = sys.argv[2] if len(sys.argv) > 2 else "single"
LAY = [[0, 0, 1]] if ENV == "single" else LY.plus(8)
log = open(BASE + r"\work\opt_%s.log" % TAG, "a", encoding="utf-8")
hist = []


FAM = sys.argv[4] if len(sys.argv) > 4 else "orig"


def elem(x):
    if FAM == "slim":                       # стержень ⌀5,8 прямо в волноводе ⌀5,8: внутренний конус + цилиндр + наружный конус
        lc, lf, prot, rt = x
        return {"guide": [[2.9, -34.1, 0]],
                "diel": [["cone", rt, 2.9, -lf - lc, -lf], ["cyl", 2.9, 0, -lf, prot], ["cone", 2.9, 0.5, prot, prot + 28.0]],
                "wall": 0.25}
    dst, hst, prot, h1 = x
    return {"guide": [[2.9, -34.1, -h1], [3.6, -h1, 0]],
            "diel": [["cyl", dst / 2, 0, -h1, -h1 + hst], ["cyl", 3.6, 0, -h1 + hst, prot], ["cone", 3.6, 0.5, prot, prot + 28.0]],
            "wall": 0.25}


def cost(x):
    x = (np.clip(x, [2.0, 0.5, -2.0, 0.05], [24.0, 10.0, 5.0, 1.5]) if FAM == "slim"
         else np.clip(x, [1.0, 0.5, -3.0, 10.0], [5.5, 8.0, 4.0, 24.0]))
    n = len(hist)
    name = "opt_%s_%03d" % (TAG, n)
    LY.spec(name, LAY, elem=elem(x), mesh=12, plate_margin=(4.4 if ENV == "single" else 0.6))
    subprocess.run([PY39, BASE + r"\gen.py", BASE + r"\specs\%s.json" % name], capture_output=True, cwd=BASE)
    try:
        S = json.load(open(BASE + r"\work\%s_out\summary.json" % name, encoding="utf-8"))
        vmax = 0
        for it, d in S["s"].items():
            if "S-Parameters" in it and isinstance(d, dict):
                f = np.array(d["x"])
                g = np.abs([complex(*z) for z in d["y"]])
                v = (1 + g) / (1 - np.minimum(g, 0.999))
                vmax = max(vmax, v[(f >= 33) & (f <= 35)].max())
    except Exception:  # noqa: BLE001
        vmax = 9.0
    hist.append((list(map(float, x)), float(vmax)))
    log.write("%s %s КСВН %.3f\n" % (name, np.round(x, 3).tolist(), vmax))
    log.flush()
    print(name, np.round(x, 3).tolist(), "КСВН %.3f" % vmax, flush=True)
    return vmax


if FAM == "slim":
    x0 = np.array([12.0, 4.0, 1.0, 0.3])
    simplex = [x0, x0 + [5, 0, 0, 0], x0 + [0, 3, 0, 0], x0 + [0, 0, 1.5, 0], x0 + [0, 0, 0, 0.6]]
else:
    x0 = np.array([2.82, 2.42, 0.4, 16.5])
    simplex = [x0, x0 + [0.8, 0, 0, 0], x0 + [0, 1.0, 0, 0], x0 + [0, 0, 1.0, 0], x0 + [0, 0, 0, 2.0]]
r = minimize(cost, x0, method="Nelder-Mead", options={"maxfev": int(sys.argv[3]) if len(sys.argv) > 3 else 28, "xatol": 0.05,
                                                      "initial_simplex": simplex})
best = min(hist, key=lambda t: t[1])
json.dump({"best": best, "hist": hist}, open(BASE + r"\work\opt_%s.json" % TAG, "w"))
print("ЛУЧШЕЕ", best, flush=True)
