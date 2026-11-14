# -*- coding: utf-8 -*-
"""Продольные разрезы излучателей (текущие лучшие по логам подбора) -> итог/излучатели.png"""
import json
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

sys.argv = [sys.argv[0], "cone"]
import opt_rad as OR  # noqa: E402

FAMS = [("short", "Укороченный конусный"), ("cone", "Конусный"), ("prof3", "Профилированный длинный"),
        ("dome", "Короткий с головкой")]


def best_from_log(fam):
    best = None
    try:
        for ln in open(r"work\opt_%s.log" % fam, encoding="utf-8"):
            m = re.match(r"(\S+) \[(.*?)\] КСВН ([\d.]+) штраф ([\d.]+)", ln)
            if m and (best is None or float(m.group(3)) + float(m.group(4)) < best[2]):
                best = (m.group(1), [float(v) for v in m.group(2).split(",")], float(m.group(3)) + float(m.group(4)), float(m.group(3)))
    except FileNotFoundError:
        pass
    return best


def used(fam):                     # вариант, ушедший в решётки (opt_<тип>.json, best)
    d = json.load(open(r"work\opt_%s.json" % fam, encoding="utf-8"))
    x, v = d["best"]
    i = [h[0] for h in d["hist"]].index(x)
    return ("r_%s_%03d" % (fam, i), x, v, v)


items = [(f, t, used(f)) for f, t in FAMS]
items = [it for it in items if it[2]]
fig, axs = plt.subplots(1, len(items), figsize=(3.0 * len(items), 7.5), sharey=True)
for ax, (fam, title, (name, x, _, vs)) in zip(axs, items):
    el = OR.elem(x, fam)
    # трубка ⌀6,2/7 и пластина 2 мм
    ax.add_patch(Rectangle((-3.5, -34), 0.4, 32, color="0.55"))
    ax.add_patch(Rectangle((3.1, -34), 0.4, 32, color="0.55"))
    ax.add_patch(Rectangle((-9, -2), 5.9, 2, color="0.35"))
    ax.add_patch(Rectangle((3.1, -2), 5.9, 2, color="0.35"))
    for kind, r1, r2, z1, z2 in el["diel"]:
        ra, rb = (r1, r1) if kind == "cyl" else (r1, r2)
        ax.add_patch(Polygon([(-ra, z1), (ra, z1), (rb, z2), (-rb, z2)], closed=True, fc="#f2b968", ec="#a0622a", lw=0.6))
    top = max(z2 for *_, z2 in el["diel"])
    bot = min(z1 for *_, z1, _ in el["diel"])
    ax.set_title("%s\nКСВН ≤ %.2f (33–35 ГГц)" % (title, vs), fontsize=9)
    ax.text(5.2, top, "%.1f мм\nнад пластиной" % top, fontsize=7, va="top")
    ax.text(5.2, bot, "%.1f мм\nв волноводе" % -bot, fontsize=7, va="bottom")
    ax.set_xlim(-9, 9)
    ax.set_aspect("equal")
    ax.axhline(0, color="k", lw=0.4, ls=":")
    ax.set_xlabel("мм")
axs[0].set_ylabel("z, мм (0 — верх пластины)")
axs[0].set_ylim(-36, 56)
fig.suptitle("Излучатели в волноводе ⌀6,2 мм (трубка ⌀7 мм, пластина 2 мм), ε = 2,4", fontsize=10)
fig.tight_layout()
fig.savefig(r"итог\излучатели.png", dpi=150)
print([(f, it[0]) for f, _, it in items])
