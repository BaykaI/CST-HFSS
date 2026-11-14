# -*- coding: utf-8 -*-
"""Безгильзовый излучатель Т под волновод ⌀6,2 (вместо ⌀5,8): подстройка внутренней части стержня.
  python opt62.py <tag> <fam> [maxfev] [env]      (запускать из C:\\WORK\\reshetca62)
fam: o58 - внутри канала стержень ⌀6,2, снаружи прежний Т (⌀5,8, конус 28 мм до ⌀1); ступенька 6,2->5,8 на срезе
     o62 - стержень ⌀6,2 целиком, наружный конус 28 мм 6,2 -> 1
     u58 - как o58, но наружный конус 16 мм до ⌀2 (ТУ)
x = [lc (длина внутреннего конуса), lf (глубина цилиндра ⌀6,2 в канале), prot (вынос цилиндра над срезом), rt (радиус острия)]
env: single | arr (крест 8 мм, активный КСВН)."""
import json
import os
import subprocess
import sys
import time

import numpy as np
from scipy.optimize import minimize

BASE = r"C:\WORK\reshetca62"
sys.path.insert(0, BASE)
os.chdir(BASE)
import layouts as LY  # noqa: E402

PY39 = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
TAG, FAM = sys.argv[1], sys.argv[2]
NF = int(sys.argv[3]) if len(sys.argv) > 3 else 24
ENV = sys.argv[4] if len(sys.argv) > 4 else "single"
LAY = [[0, 0, 1]] if ENV == "single" else LY.plus(8)
RG = 3.1
log = open(BASE + r"\work\opt62_%s.log" % TAG, "a", encoding="utf-8")
hist = []


def elem(x):
    lc, lf, prot, rt = x
    di = [["cone", rt, RG, -lf - lc, -lf]]
    if FAM == "o62":
        di += [["cyl", RG, 0, -lf, prot], ["cone", RG, 0.5, prot, prot + 28.0]]
    else:
        ro, L, rtip = (2.9, 28.0, 0.5) if FAM == "o58" else (2.9, 16.0, 1.0)
        di += [["cyl", RG, 0, -lf, 0.0], ["cyl", ro, 0, 0.0, prot], ["cone", ro, rtip, prot, prot + L]]
    return {"guide": [[RG, -34.1, 0]], "diel": di, "wall": 0.25}


def vswr(name):
    S = json.load(open(BASE + r"\work\%s_out\summary.json" % name, encoding="utf-8"))
    vmax = 0
    for it, d in S["s"].items():
        if "S-Parameters" in it and isinstance(d, dict):
            f = np.array(d["x"])
            g = np.abs([complex(*z) for z in d["y"]])
            v = (1 + g) / (1 - np.minimum(g, 0.999))
            vmax = max(vmax, v[(f >= 33) & (f <= 35)].max())
    return vmax


def cost(x):
    x = np.clip(x, [4.0, 0.2, 0.05, 0.05], [28.0, 12.0, 5.0, 1.5])
    name = "o62_%s_%03d" % (TAG, len(hist))
    LY.spec(name, LAY, elem=elem(x), mesh=12, plate_margin=(4.4 if ENV == "single" else 0.6), fr=[33, 33.5, 34, 34.5, 35])
    t = time.time()
    subprocess.run([PY39, BASE + r"\gen.py", BASE + r"\specs\%s.json" % name], capture_output=True, cwd=BASE, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    try:
        v = vswr(name)
    except Exception:  # noqa: BLE001
        v = 9.0
    hist.append((list(map(float, x)), float(v)))
    log.write("%s %s КСВН %.3f  %.0f с\n" % (name, np.round(x, 3).tolist(), v, time.time() - t))
    log.flush()
    print(name, np.round(x, 3).tolist(), "КСВН %.3f" % v, "%.0f с" % (time.time() - t), flush=True)
    return v


x0 = np.array([float(a) for a in sys.argv[5].split(",")]) if len(sys.argv) > 5 else np.array([24.0, 5.0, 1.07, 0.05])
if NF == 1:
    cost(x0)
else:
    simplex = [x0, x0 + [4, 0, 0, 0], x0 + [0, 2.5, 0, 0], x0 + [0, 0, 1.0, 0], x0 + [0, 0, 0, 0.5]]
    minimize(cost, x0, method="Nelder-Mead", options={"maxfev": NF, "xatol": 0.05, "fatol": 0.003, "initial_simplex": simplex})
best = min(hist, key=lambda t: t[1])
json.dump({"fam": FAM, "env": ENV, "best": best, "hist": hist}, open(BASE + r"\work\opt62_%s.json" % TAG, "w"))
print("ЛУЧШЕЕ", best, flush=True)
