# -*- coding: utf-8 -*-
import os, sys, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
R = r"C:\WORK\starlink_mini\cst\runs"
mins = []
for d in sorted(glob.glob(os.path.join(R, "*"))):
    tag = os.path.basename(d)
    if not (os.path.exists(os.path.join(d, "data.npz")) and os.path.exists(os.path.join(d, "metrics.json"))):
        continue
    try:
        o, m = post.analyze(tag)
    except Exception as ex:
        continue
    if "loss_R" not in o:
        continue
    f = o["f"]
    for nm in ("loss_R", "loss_L", "loss_1", "loss_2"):
        i = o[nm].argmin()
        mins.append((float(o[nm][i]), tag, nm, float(f[i]), m["params"].get("theta"), m["params"].get("phi"), m.get("mesh")))
mins.sort()
print("прогонов с модами Флоке:", len(mins) // 4)
print("наименьшие потери (все частоты 10-15,5 ГГц):")
for r in mins[:8]:
    print("   %.4f  %-14s %s на %.3f ГГц θ=%s φ=%s сетка %s" % r)
print("отрицательных значений:", sum(1 for r in mins if r[0] < 0))
