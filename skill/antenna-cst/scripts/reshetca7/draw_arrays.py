# -*- coding: utf-8 -*-
"""Расстановки при шагах 7,2 / 8 / 9 мм: пластина, отверстия ⌀6,2 и трубки ⌀7, габарит, число излучателей, шаг -> итог/решётки.png"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

LAYS = [("p28", "крест"), ("g21", "5×5 без углов"), ("g25", "5×5"), ("g32", "6×6 без углов"), ("g36", "6×6")]
STEPS = [("7p2", "7,2"), ("8", "8"), ("9", "9")]
fig, axs = plt.subplots(3, 5, figsize=(16, 10.5))
for r, (tg, ds) in enumerate(STEPS):
    for c, (lk, ln) in enumerate(LAYS):
        ax = axs[r, c]
        s = json.load(open(r"specs\pp_%s_d%s_K.json" % (lk, tg), encoding="utf-8"))
        L = s["layout"]
        xs, ys = [p[0] for p in L], [p[1] for p in L]
        m, rT = s["plate_margin"], 3.5
        x0, x1, y0, y1 = min(xs) - rT - m, max(xs) + rT + m, min(ys) - rT - m, max(ys) + rT + m
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#d9dde3", ec="#4a5563", lw=1))
        for x, y, *_ in L:
            ax.add_patch(Circle((x, y), 3.5, fc="none", ec="#8a94a3", lw=0.6, ls="--"))
            ax.add_patch(Circle((x, y), 3.1, fc="#f2b968", ec="#a0622a", lw=0.6))
        ax.set_xlim(-40, 40)
        ax.set_ylim(-40, 40)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title("%s, N = %d\nпластина %.0f×%.0f мм, шаг %s мм" % (ln, len(L), x1 - x0, y1 - y0, ds), fontsize=9)
for r, (tg, ds) in enumerate(STEPS):
    axs[r, 0].text(-44, 0, "шаг %s мм" % ds, rotation=90, va="center", ha="right", fontsize=11, weight="bold")
fig.suptitle("Расстановки: отверстия ⌀6,2 мм в пластине (заливка), трубки ⌀7 мм под пластиной (штрих); край пластины "
             "на 3 мм дальше трубок", fontsize=11)
fig.tight_layout()
fig.savefig(r"итог\решётки.png", dpi=130)
