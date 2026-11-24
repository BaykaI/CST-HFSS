# -*- coding: utf-8 -*-
"""Активное отражение на входе моста каждого элемента решётки и карта по раскрыву.
Порты элемента i: A = 2i+1, B = 2i+2, активные Г_A, Г_B (одновременное возбуждение). Для моста (вход R при a = (1, ±j)/√2):
  отражение на свой вход b_own = (Г_A - Г_B)/2, утечка в соседний вход моста b_leak = (Г_A + Г_B)/2,
  полное |Г_full|² = |b_own|² + |b_leak|² = (|Г_A|² + |Г_B|²)/2.
  arr_map.py tag f1,f2,... -> map_<tag>.png, map_<tag>.json"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import arr  # noqa: E402
import arr_post  # noqa: E402  (читает tag из argv[1])

tag = sys.argv[1]
fq = [float(x) for x in sys.argv[2].split(",")]
d = arr.ROOT / tag
info = json.load(open(d / "info.json", encoding="utf-8"))
label = info.get("label", "beam")
S = arr_post.active_s()
pts = arr.lattice(info["A"]["sel"])
N = len(pts)
vs = lambda g: (1 + abs(g)) / (1 - np.minimum(abs(g), 0.999))
res = {}
fig, axs = plt.subplots(1, len(fq), figsize=(4.6 * len(fq), 4.4), dpi=120, squeeze=False)
NPE = len(S) // N
NET = info.get("net") or json.loads(sys.argv[3]) if len(sys.argv) > 3 or info.get("net") else None
if NET:
    import post
for j, f0 in enumerate(fq):
    own, leak, full, gA, gB = [], [], [], [], []
    for i in range(N):
        gs = []
        for q in range(NPE):
            fa, sa = S["S%d,%s" % (NPE * i + q + 1, label)]
            k = int(np.argmin(abs(fa - f0)))
            gq = sa[k]
            if NET:
                # одинаковая идеальная цепь на каждом порту; приближение: активное Г порта не зависит от цепей соседей
                n11, n21, n22 = post.net_s(NET, np.array([fa[k]]))
                gq = (n11 + n21 ** 2 * gq / (1 - n22 * gq))[0]
            gs.append(gq)
        if NPE == 4:
            a, b = (gs[0] + gs[1]) / 2, (gs[2] + gs[3]) / 2          # средние по парам (для статистики по щелям A и B)
        else:
            a, b = gs
        gA.append(vs(a)); gB.append(vs(b))
        own.append(vs((a - b) / 2)); leak.append(20 * np.log10(abs(a + b) / 2 + 1e-12))
        full.append(vs(np.sqrt(sum(abs(q) ** 2 for q in gs) / NPE)))
    own, full = np.array(own), np.array(full)
    res["%.3f" % f0] = dict(
        K_A_median=float(np.median(gA)), K_B_median=float(np.median(gB)),
        K_own_median=float(np.median(own)), K_own_p90=float(np.percentile(own, 90)), K_own_max=float(own.max()),
        K_full_median=float(np.median(full)), K_full_p90=float(np.percentile(full, 90)), K_full_max=float(full.max()),
        leak_median_dB=float(np.median(leak)))
    x, y = np.array(pts).T
    sc = axs[0][j].scatter(x, y, c=full, s=22, cmap="viridis_r", vmin=1, vmax=4)
    axs[0][j].set_aspect("equal")
    axs[0][j].set_title("%s ГГц: K_стU полное, медиана %s" % (("%.2f" % f0).replace(".", ","),
                                                            ("%.2f" % np.median(full)).replace(".", ",")), fontsize=9)
    axs[0][j].set_xlabel("x, мм")
    plt.colorbar(sc, ax=axs[0][j], shrink=0.8)
axs[0][0].set_ylabel("y, мм")
fig.suptitle("Решётка Starlink Mini, %s-КП, θ0 = %g°: активное полное отражение на входе моста каждого элемента"
             % (info["A"]["pol"], info["A"]["th0"]))
fig.tight_layout()
fig.savefig(d / ("map_%s.png" % tag))
(d / ("map_%s.json" % tag)).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
for k, v in res.items():
    print(k, " ".join("%s=%.2f" % (a, b) for a, b in v.items()))
