# -*- coding: utf-8 -*-
"""Раскладки вариантов B_ (вид сверху): земля 55, патч 40,1 со срезами, штырь, стойки, плата МП, медь колец/петли.
Пишет M1/B_variants.json (формат очереди [тег, параметры]) и M1/view_B.png."""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle, Circle  # noqa: E402

sys.path.insert(0, r"C:\WORK\patch24\meta")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
import mslib as M  # noqa: E402
from predict_B import VARIANTS, full  # noqa: E402

json.dump([[t, P] for t, P in VARIANTS], open(r"C:\WORK\patch24\meta\panel\M1\B_variants.json", "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)
a, c = 20.05, 8.9
patch = [(-a, -a), (a - c, -a), (a, -a + c), (a, a), (-a + c, a), (-a, a - c)]
fig, axs = plt.subplots(2, 4, figsize=(16, 8.4))
for ax, (tag, P) in zip(axs.flat, VARIANTS):
    F = full(P)
    S = F["Sm"] / 2
    ax.add_patch(Rectangle((-27.5, -27.5), 55, 55, fc="none", ec="0.5", lw=1, ls="--"))
    ax.add_patch(Rectangle((-S, -S), 2 * S, 2 * S, fc="#dfe9d8", ec="g", lw=1))
    ax.add_patch(Polygon(patch, closed=True, fc="#f3d9a8", ec="#b07a10", lw=1, alpha=0.8))
    for nm, o, i, _ in M.ring_polys(F):
        ax.add_patch(Polygon(o, closed=True, fc="#c06020", ec="k", lw=0.6))
        if i:
            ax.add_patch(Polygon(i, closed=True, fc="#dfe9d8", ec="k", lw=0.6))
    for hx, hy in M.HOLES:
        ax.add_patch(Circle((hx, hy), 1.35, fc="w", ec="k"))
    ax.plot([9.0], [0.0], "ko", ms=3)
    ax.annotate("", xy=(22, 22), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="b", lw=0.8))
    ax.text(22, 24, "u", color="b")
    ax.annotate("", xy=(22, -22), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="r", lw=0.8))
    ax.text(23, -25, "v", color="r")
    ax.set_xlim(-31, 31)
    ax.set_ylim(-31, 31)
    ax.set_aspect("equal")
    ax.set_title("%s\nam %.1f amy %.1f wm %.1f tm %.1f gm %.0f" % (tag, P["am"], P["amy"], P["wm"], P["tm"], P["gm"]), fontsize=9)
    ax.tick_params(labelsize=7)
axs.flat[-1].axis("off")
axs.flat[-1].text(0.0, 0.5, "Земля 55 (штрих), патч со срезами по v,\nштырь (точка), стойки (±23,5; ±23,5),\n"
                  "плата МП (зелёная), медь (коричневая).\nПетля вдоль u = резонатор полюса u;\nB_vL375 - зеркальная проверка знака.",
                  fontsize=10, va="center")
plt.tight_layout()
plt.savefig(r"C:\WORK\patch24\meta\panel\M1\view_B.png", dpi=110)
print("ok")
