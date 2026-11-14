# -*- coding: utf-8 -*-
# Копия draw_hex.py под ширину текста статьи (запускать из корня проекта) -> paper/fig/f_hex.png
"""Треугольная сетка 37 (шаг 7,2 мм, ряды через 6,3 мм): узкий луч — все элементы, широкий — центральная семёрка."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
import numpy as np

pos = np.array([p[:2] for p in json.load(open(r"specs\pp_hex37_d7p2_G.json", encoding="utf-8"))["layout"]])
pos19 = np.array([p[:2] for p in json.load(open(r"specs\pp_hex19_d7p2_G.json", encoding="utf-8"))["layout"]])
fig, axs = plt.subplots(1, 2, figsize=(6.0, 3.3))
for ax, P, ttl in ((axs[0], pos19, "сетка 19, пластина %.0f×%.0f мм"), (axs[1], pos, "сетка 37, пластина %.0f×%.0f мм")):
    m = 3 + 3.1
    x0, x1, y0, y1 = P[:, 0].min() - m, P[:, 0].max() + m, P[:, 1].min() - m, P[:, 1].max() + m
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#e3e6ea", ec="#4a5563"))
    for x, y in P:
        c = np.hypot(x, y) < 7.5
        ax.add_patch(Circle((x, y), 3.1, fc="#9a9a9a" if c else "white", ec="k", lw=1.0, hatch="////" if c else None))
        ax.add_patch(Circle((x, y), 0.5, fc="k"))
    yb = P[:, 1].min()                                          # размер шага — под нижним рядом
    xb = np.sort(P[np.abs(P[:, 1] - yb) < 0.1, 0])[:2]
    ax.annotate("", xy=(xb[1], yb - 5.0), xytext=(xb[0], yb - 5.0), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(xb.mean(), yb - 7.6, "7,2 мм", ha="center", fontsize=7)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xlim(-28, 28)
    ax.set_ylim(-30, 26)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(ttl % (x1 - x0, y1 - y0) + ", N = %d" % len(P), fontsize=7)
h1 = plt.Line2D([], [], marker="o", ls="", mfc="white", mec="k", ms=8, label="узкий луч: все элементы")
h2 = plt.Line2D([], [], marker="o", ls="", mfc="#9a9a9a", mec="k", ms=8, label="широкий луч: центральные 7 (остальные выключены)")
fig.legend(handles=[h1, h2], loc="lower center", ncol=2, frameon=False, fontsize=7.5)
fig.tight_layout(rect=(0, 0.06, 1, 0.95))
fig.savefig("paper/fig/f_hex.png", dpi=300)
print("ok")
