# -*- coding: utf-8 -*-
"""Вид в плане варианта (лапы, вкладыш ПЭ, кабель с трубкой-балуном) с габаритами. python geom7.py <tag> <out.png>"""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402

V, F = L.V, L.F
sys.stdout.reconfigure(encoding="utf-8")
tag, out = sys.argv[1], sys.argv[2]
P = dict(F.FBASE)
P.update(json.loads((L.ROOT / (tag + ".json")).read_text(encoding="utf-8")))
Q = dict(P)
Q["Lext"] = 0.0
pr = np.array(V.arm_outline(Q))
fig, ax = plt.subplots(figsize=(6.2, 7.6))
for sx in (1, -1):
    ax.fill(sx * pr[:, 0], pr[:, 1], color="#b8c4d0", ec="#3b4a5a", lw=1.0)
Wb, Lb, Lbk = P["Wb"], P["Lb"], P["Lbk"]
ax.add_patch(plt.Rectangle((-Wb, -Lbk), 2 * Wb, Lbk + Lb, fc="#f3e3b5", ec="#9a7b2f", lw=1.0, alpha=0.85))
if float(P.get("wl", 0)) > 0:       # плоская рамка (магнитный виток) из того же листа
    xo, hl, wl, ytop = P["xc"], P["hl"], P["wl"], P["yd"] + P.get("wtop", 6.0)
    fr = [(-xo, -hl - wl), (xo, -hl - wl), (xo, ytop), (xo - wl, ytop), (xo - wl, -hl), (-xo + wl, -hl),
          (-xo + wl, ytop), (-xo, ytop), (-xo, -hl - wl)]
    ax.fill([p[0] for p in fr], [p[1] for p in fr], color="#b8c4d0", ec="#3b4a5a", lw=1.0)
    ax.text(xo + 4, -hl, "рамка %g мм" % wl, fontsize=8, va="top")
if float(P.get("rsl", 0)) > 0:      # кант ПЭ на кромках щели до ysl (в плане - полоса +-rsl вокруг оси скругления)
    yy = np.linspace(0, P["ysl"], 200)
    xc = V.xs_curve(yy, P) + P["t"] / 2
    for sx in (1, -1):
        ax.fill(np.r_[sx * (xc - P["rsl"]), sx * (xc + P["rsl"])[::-1]], np.r_[yy, yy[::-1]], color="#f3e3b5",
                ec="#9a7b2f", lw=0.8, alpha=0.9)
    ax.text(xc[-1] + P["rsl"] + 3, P["ysl"], "кант ПЭ ⌀%g" % (2 * P["rsl"]), fontsize=8, va="center")
ro = P["ro"]
ax.add_patch(plt.Rectangle((-ro, -P["Lext"]), 2 * ro, P["Lext"] - P["yj"], fc="#555", ec="k", lw=0.6))
W, H = 2 * P["xg"], P["yh"]
ax.annotate("", (-P["xg"], H + 18), (P["xg"], H + 18), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(0, H + 22, "%.0f мм" % W, ha="center", va="bottom")
ax.annotate("", (P["xg"] + 18, 0), (P["xg"] + 18, H), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(P["xg"] + 22, H / 2, "%.0f мм" % H, rotation=90, va="center")
ax.text(Wb + 4, Lb / 2 - Lbk / 2, "вкладыш ПЭ\n%.0f×%.0f×%.0f" % (2 * Wb, Lbk + Lb, 2 * P["Tb"]), fontsize=8, va="center")
ax.text(ro + 3, -P["Lext"] + 10, "кабель RG-213 (N)\nбалун - трубка с вырезом", fontsize=8)
ax.text(0, H * 0.55, "щель\n(зазор у горла %.1f мм)" % (2 * P["xe"]), ha="center", fontsize=8)
ax.set_aspect("equal")
ax.set_xlim(-P["xg"] - 30, P["xg"] + 45)
ax.set_ylim(-P["Lext"] - 10, H + 45)
ax.set_title("%s: лапы АМг3/латунь 3 мм, кромки щели R1,5" % tag, fontsize=10)
ax.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(out, dpi=110)
print("ok", out)
