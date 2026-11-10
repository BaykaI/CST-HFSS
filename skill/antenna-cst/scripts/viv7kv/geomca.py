# -*- coding: utf-8 -*-
"""3D-вид и вид сбоку комбинированной антенны (ca2) с габаритами. python geomca.py <tag> <out.png>"""
import json
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402
import ca2  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
tag, out = sys.argv[1], sys.argv[2]
P = dict(ca2.DEF2)
P.update(json.loads((L.ROOT / (tag + ".json")).read_text(encoding="utf-8")))
ys, hs, ws, zs = ca2.profile(P)
Lh, H, W, Wl, y0 = P["L"], P["H"], P["W"], P["Wl"], P["y0"]
fig = plt.figure(figsize=(12, 5.2))
ax = fig.add_subplot(1, 2, 1, projection="3d")
polys, cols = [], []
polys.append([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, Lh, 0), (-W / 2, Lh, 0)])
cols.append("#9fb3c8")
for i in range(len(ys) - 1):
    polys.append([(-ws[i] / 2, ys[i], hs[i]), (ws[i] / 2, ys[i], hs[i]), (ws[i + 1] / 2, ys[i + 1], hs[i + 1]),
                  (-ws[i + 1] / 2, ys[i + 1], hs[i + 1])])
    cols.append("#d08c5a")
polys.append([(-Wl / 2, 0, H), (Wl / 2, 0, H), (Wl / 2, Lh, H), (-Wl / 2, Lh, H)])
cols.append("#7a9a6a")
polys.append([(-Wl / 2, 0, 0), (Wl / 2, 0, 0), (Wl / 2, 0, H), (-Wl / 2, 0, H)])
cols.append("#7a9a6a")
ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors="k", linewidths=0.3, alpha=0.85))
if float(P.get("pe", 0)) > 0:
    Lpe = P["Lpe"]
    k = int(np.searchsorted(ys, y0 + Lpe))
    hp, wp = hs[min(k, len(hs) - 1)] + 3.5, ws[min(k, len(ws) - 1)] + 10
    x0, x1, y_0, y_1 = -wp / 2, wp / 2, y0 - 3, y0 + Lpe
    box = [[(x0, y_0, 0), (x1, y_0, 0), (x1, y_1, 0), (x0, y_1, 0)], [(x0, y_0, hp), (x1, y_0, hp), (x1, y_1, hp), (x0, y_1, hp)],
           [(x0, y_0, 0), (x1, y_0, 0), (x1, y_0, hp), (x0, y_0, hp)], [(x0, y_1, 0), (x1, y_1, 0), (x1, y_1, hp), (x0, y_1, hp)]]
    ax.add_collection3d(Poly3DCollection(box, facecolors="#f3e3b5", edgecolors="#9a7b2f", linewidths=0.3, alpha=0.6))
ax.plot([0, 0], [y0 + 1.5, y0 + 1.5], [-60, 0], color="k", lw=3)
ax.set_xlim(-max(W, Lh) / 2, max(W, Lh) / 2)
ax.set_ylim(-10, Lh + 10)
ax.set_zlim(-60, H + 10)
ax.set_box_aspect((max(W, Lh), Lh + 20, H + 70))
ax.view_init(elev=22, azim=-58)
ax.set_xlabel("x, мм")
ax.set_ylabel("y, мм (излучение +y)")
ax.set_zlabel("z, мм")
ax.set_title("Комбинированная антенна %s" % tag, fontsize=10)
a2 = fig.add_subplot(1, 2, 2)
a2.plot(ys, hs, color="#d08c5a", lw=2.5, label="электрод (ТЕМ-рупор, Клопфенштейн)")
a2.plot([0, Lh], [0, 0], color="#4f6d8a", lw=3, label="основание (земля)")
a2.plot([0, Lh], [H, H], color="#7a9a6a", lw=2.5, label="виток: верхняя полоса %.0f мм" % Wl)
a2.plot([0, 0], [0, H], color="#7a9a6a", lw=2.5)
a2.plot([y0 + 1.5, y0 + 1.5], [-50, 0], color="k", lw=3, label="кабель RG-213 (N)")
if float(P.get("pe", 0)) > 0:
    a2.add_patch(plt.Rectangle((y0 - 3, 0), P["Lpe"] + 3, hs[min(int(np.searchsorted(ys, y0 + P["Lpe"])), len(hs) - 1)] + 3.5,
                               fc="#f3e3b5", ec="#9a7b2f", label="вкладыш ПЭ"))
a2.annotate("", (0, -20), (Lh, -20), arrowprops=dict(arrowstyle="<->"))
a2.text(Lh / 2, -27, "%.0f мм" % Lh, ha="center", va="top")
a2.annotate("", (Lh + 12, 0), (Lh + 12, H), arrowprops=dict(arrowstyle="<->"))
a2.text(Lh + 15, H / 2, "%.0f мм" % H, rotation=90, va="center")
a2.set_aspect("equal")
a2.set_xlim(-15, Lh + 30)
a2.set_ylim(-60, H + 15)
a2.legend(fontsize=7, loc="upper left")
a2.set_title("вид сбоку; ширина основания %.0f мм" % W, fontsize=10)
a2.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(out, dpi=110)
print("ok", out)
