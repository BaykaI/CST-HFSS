# -*- coding: utf-8 -*-
"""Случайный разброс вокруг лучшей точки S-диполя (поиск другого бассейна)."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11
from grid_hat import score

sys.argv += ["base=dip/base_lmC19.json", "xs=x_t"]           # чтобы импортировать valid/P_of без запуска оптимизатора не нужно
B = json.load(open(gl.ROOT / "runs" / "lmD_019" / "metrics.json", encoding="utf-8"))["params"]
rng = np.random.default_rng(7)
K = ["d_t", "L9f", "Lge", "w9", "wf", "Wc", "Lgb", "wgb", "w_c", "iy1", "xb3", "wb3", "x_t"]
des = []
while len(des) < 20:
    P = dict(B)
    for k in K:
        P[k] = B[k] * (1 + rng.uniform(-0.15, 0.15))
    P["nl"] = float(rng.choice([9, 11, 13])); P["m_w"] = float(rng.choice([0.4, 0.6, 0.8]))
    P["iy1"] = min(P["iy1"], P["rcl"] - 0.2); P["iy1"] = min(P["iy1"], P["iy2"] - 0.4)
    P["xb3"] = max(P["xb3"], P["xcl"] + P["rlob"] + 0.6)
    lim = 2 * (P["Wc"] / 2 - P["we"] - 0.8) if P["x_t"] < P["Lge"] else 2 * (P["Wb"] / 2 - P["wf"] - 1)
    P["m_a"] = lim
    rc = (P["d_t"] - P["m_w"]) / (2 * (P["nl"] - 1))
    if rc < P["m_w"] / 2 + 0.2 or P["x_t"] + P["m_w"] / 2 - rc < P["xb3"] + P["wb3"] + 0.3 or P["x_t"] + P["d_t"] + 3 > 98 \
            or P["w9"] > P["Wb"] - 2 * P["wf"] - 1 or P["Lge"] < P["xb3"] + P["wb3"]:
        continue
    des.append(("rS_%02d" % len(des), P))
res = Pool(2).run(des, timeout=7200)
rows = []
for t, P in des:
    if res[t].get("ok"):
        J, v8, v3 = score(t); rows.append((J, t, v8, v3))
        print("%s J=%.3f B8 %.2f B3 %.2f nl=%d m_w=%.1f" % (t, J, v8, v3, P["nl"], P["m_w"]), flush=True)
rows.sort(); print("ЛУЧШИЕ", rows[:5]); print("DONE")
