# -*- coding: utf-8 -*-
"""Гибридные решётки (шаг 7,2 мм): вид сверху и сбоку -> итог/гибриды.png
А — крест 20 из конусных + 4 угла 2×2 из излучателей с головкой (36 элементов, квадрат 6×6);
Б — крест 20, центральный квадрат 2×2 — излучатели с головкой (широкий луч из центра), остальные 16 — конусные."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon
import numpy as np

d = 7.2
g = (np.arange(6) - 2.5) * d
cross = [(x, y) for x in g for y in g if min(abs(x), abs(y)) < d]       # центральные 2 ряда/столбца
corners = [(x, y) for x in g for y in g if min(abs(x), abs(y)) > d]
centre = [(x, y) for x, y in cross if abs(x) < d and abs(y) < d]

fig = plt.figure(figsize=(12, 8.2))


def top(ax, cone_pts, dome_pts, title):
    m = 3 + 3.5
    ax.add_patch(Rectangle((-2.5 * d - m, -2.5 * d - m), 5 * d + 2 * m, 5 * d + 2 * m, fc="#e3e6ea", ec="#4a5563"))
    for x, y in cone_pts:
        ax.add_patch(Circle((x, y), 3.1, fc="white", ec="k", lw=1.0))
        ax.add_patch(Circle((x, y), 0.6, fc="k"))                     # вершина конуса
    for x, y in dome_pts:
        ax.add_patch(Circle((x, y), 3.1, fc="#9a9a9a", ec="k", lw=1.0, hatch="////"))
    ax.set_xlim(-28, 28)
    ax.set_ylim(-28, 28)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=10)


def side(ax, row):
    """продольный разрез по ряду y = d/2: конусные — треугольник 27 мм, с головкой — полуэллипс 7,4 мм"""
    ax.add_patch(Rectangle((-25, -2), 50, 2, fc="#555"))
    for x, kind in row:
        if kind == "K":
            ax.add_patch(Polygon([(x - 3.1, 0), (x + 3.1, 0), (x + 3.1, 1.7), (x + 0.5, 26.8), (x - 0.5, 26.8), (x - 3.1, 1.7)],
                                 fc="white", ec="k"))
        else:
            t = np.linspace(0, np.pi, 30)
            ax.add_patch(Polygon(np.c_[x + 3.1 * np.cos(t), 0.9 + 6.5 * np.sin(t)].tolist() + [(x - 3.1, 0), (x + 3.1, 0)],
                                 fc="#9a9a9a", ec="k", hatch="////"))
    ax.set_xlim(-26, 26)
    ax.set_ylim(-3, 30)
    ax.set_aspect("equal")
    ax.set_yticks([0, 10, 20])
    ax.set_xlabel("x, мм")
    ax.set_ylabel("z, мм")


axA = fig.add_axes([0.03, 0.36, 0.44, 0.55])
top(axA, cross, corners, "А. Крест 20 (конусные) + углы 2×2 с головкой — 36 элементов\nширокий луч — одной угловой подрешёткой 2×2")
axB = fig.add_axes([0.53, 0.36, 0.44, 0.55])
top(axB, [p for p in cross if p not in centre], centre,
    "Б. Крест 20: центр 2×2 с головкой, плечи — конусные\nширокий луч — центральной подрешёткой 2×2")
row = sorted({x for x, _ in cross + corners})
side(fig.add_axes([0.05, 0.1, 0.4, 0.22]), [(x, "D" if abs(x) > d else "K") for x in row])
side(fig.add_axes([0.55, 0.1, 0.4, 0.22]), [(x, "D" if abs(x) < d else "K") for x in row if True])
fig.text(0.5, 0.33, "разрез по ряду y = d/2 (для А — ряд через угловые подрешётки y = 3d/2)", ha="center", fontsize=9)
h1 = plt.Line2D([], [], marker="o", ls="", mfc="white", mec="k", ms=10, label="конусный (27 мм над пластиной)")
h2 = plt.Line2D([], [], marker="o", ls="", mfc="#9a9a9a", mec="k", ms=10, label="с полуэллипсоидной головкой (7,4 мм)")
fig.legend(handles=[h1, h2], loc="lower center", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01))
fig.savefig("итог/гибриды.png", dpi=140)
print("ok")
