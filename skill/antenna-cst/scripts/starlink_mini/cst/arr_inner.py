# -*- coding: utf-8 -*-
"""Полное K_стU на входах мостов: центр решётки против краёв. arr_inner.py tag f0"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import arr  # noqa: E402
import arr_post  # noqa: E402

tag, f0 = sys.argv[1], float(sys.argv[2])
info = json.load(open(arr.ROOT / tag / "info.json", encoding="utf-8"))
label = info.get("label", "beam")
S = arr_post.active_s()
pts = np.array(arr.lattice(info["A"]["sel"]))
full = []
for i in range(len(pts)):
    fa, sa = S["S%d,%s" % (2 * i + 1, label)]
    fb, sb = S["S%d,%s" % (2 * i + 2, label)]
    k = int(np.argmin(abs(fa - f0)))
    g = np.sqrt((abs(sa[k]) ** 2 + abs(sb[k]) ** 2) / 2)
    full.append((1 + g) / (1 - min(g, 0.999)))
full = np.array(full)
x, y = pts[:, 0], pts[:, 1]
inner = (abs(x) < 60) & (abs(y) < 50)
edge = (abs(x) > 110) | (abs(y) > 85)
print("%s %.2f ГГц: все %d медиана %.2f | центр (%d эл.) медиана %.2f, мин %.2f, макс %.2f | края (%d эл.) медиана %.2f" % (
    tag, f0, len(full), np.median(full), inner.sum(), np.median(full[inner]), full[inner].min(), full[inner].max(),
    edge.sum(), np.median(full[edge])))
# профиль вдоль x по центральным рядам
for a, b in ((-140, -100), (-100, -50), (-50, 0), (0, 50), (50, 100), (100, 140)):
    s = (x >= a) & (x < b) & (abs(y) < 50)
    print("   x %4d..%4d: медиана %.2f" % (a, b, np.median(full[s])))
