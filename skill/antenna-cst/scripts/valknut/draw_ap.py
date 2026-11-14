# -*- coding: utf-8 -*-
"""Схема антенны с питанием через щель: вид снизу, вид сверху, разрез. python draw_ap.py '{json}' out.png"""
import json
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon as Pg, Rectangle  # noqa: E402

P = dict(GND=100, hf=1.5, h=6, wl=2.9, Ls=30, Ws=1.6, Lst=14, p=16, N=4, fs=0.93, cell="slot")
P.update(json.loads(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else {})
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\WORK\valknut\ap_layout.png"
cell = json.load(open(r"C:\WORK\valknut\cell_%s.json" % P["cell"]))
k = P["p"] / 16 * P["fs"]
G = P["GND"]
N = int(P["N"])
fig = plt.figure(figsize=(17, 5.8))
ax = [fig.add_subplot(1, 3, i + 1) for i in range(3)]
x = ax[0]
x.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#cfe3c4", ec="k"))
x.add_patch(Rectangle((-P["Ls"] / 2, -P["Ws"] / 2), P["Ls"], P["Ws"], fc="white", ec="k", lw=1))
x.add_patch(Rectangle((-P["wl"] / 2, -G / 2), P["wl"], G / 2 + P["Lst"], fc="#c87533", ec="k", alpha=.9))
x.annotate("щель %.1f×%.1f в земле" % (P["Ls"], P["Ws"]), (P["Ls"] / 2, 0), (20, 15), arrowprops=dict(arrowstyle="->"), fontsize=9)
x.annotate("линия 50 Ом, шлейф %.1f" % P["Lst"], (0, -30), (6, -38), arrowprops=dict(arrowstyle="->"), fontsize=9)
x.set_title("Вид снизу: линия питания (FR4 %.1f) и щель в земле" % P["hf"], fontsize=10)
x = ax[1]
x.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#cfe3c4", ec="k"))
for i in range(N):
    for j in range(N):
        ox, oy = (i - (N - 1) / 2) * P["p"], (j - (N - 1) / 2) * P["p"]
        for pg in cell:
            x.add_patch(Pg(np.array(pg["ext"]) * k + [ox, oy], fc="#c87533", ec="k", lw=.3))
            for hl in pg["holes"]:
                x.add_patch(Pg(np.array(hl) * k + [ox, oy], fc="#cfe3c4", ec="k", lw=.3))
x.add_patch(Rectangle((-P["Ls"] / 2, -P["Ws"] / 2), P["Ls"], P["Ws"], fill=False, ec="b", ls="--"))
x.set_title("Вид сверху: %d×%d щелевых валькнута, шаг %.2f, квадрат %.1f мм\n(синий пунктир — щель под ними)"
            % (N, N, P["p"], 14.5 * k), fontsize=10)
for x in ax[:2]:
    x.set_xlim(-52, 52); x.set_ylim(-52, 52); x.set_aspect("equal"); x.grid(alpha=.3)
x = ax[2]
W = G / 2
x.add_patch(Rectangle((-W, -P["hf"]), 2 * W, P["hf"], fc="#9cc98a", ec="k"))
x.text(W + 1, -P["hf"] / 2, "FR4 %.1f" % P["hf"], va="center", fontsize=9)
x.add_patch(Rectangle((-W, 0), 2 * W, 0.25, fc="#c87533"))
x.add_patch(Rectangle((-P["Ws"] / 2, 0), P["Ws"], 0.25, fc="white"))
x.text(W + 1, 0.1, "земля со щелью", va="center", fontsize=9)
x.add_patch(Rectangle((-W, 0.25), 2 * W, P["h"], fc="#b9dcae", ec="k"))
x.text(W + 1, P["h"] / 2, "FR4 %.0f" % P["h"], va="center", fontsize=9)
for j in range(N):
    c = (j - (N - 1) / 2) * P["p"]
    x.add_patch(Rectangle((c - 7.2 * k / 0.93 * 0.93, P["h"] + 0.25), 14.5 * k, 0.3, fc="#c87533"))
x.text(W + 1, P["h"] + 0.4, "валькнуты", va="center", fontsize=9)
x.add_patch(Rectangle((-W, -P["hf"] - 0.3), W + P["Lst"], 0.3, fc="#c87533"))
x.text(-W + 2, -P["hf"] - 1.1, "линия (от края до шлейфа за щелью)", fontsize=9)
x.set_xlim(-W - 2, W + 25); x.set_ylim(-4, P["h"] + 3)
x.set_title("Разрез по линии питания (по высоте растянуто)", fontsize=10)
x.set_xlabel("y, мм"); x.set_ylabel("z, мм")
plt.tight_layout()
plt.savefig(out, dpi=95)
