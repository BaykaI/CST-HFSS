"""Плата 200x200 с четырьмя клеверами и MMCX в центре каждой антенны (cab=6), в осях платы.
python drawboard6.py A1.json A2.json A3.json A4.json out.png"""
import sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from draw import shapes, rot

POS45 = {1: (-70.7107, 0.0), 2: (70.7107, 0.0), 3: (0.0, 70.7107), 4: (0.0, -70.7107)}
ROTK = {1: 0.0, 2: 180.0, 3: -90.0, 4: 90.0}
NAMES = {1: "А1 1150-1300", 2: "А2 1550-1610", 3: "А3 2300-2500", 4: "А4 5000-5200"}
files = sys.argv[1:5]; out = sys.argv[5]
B = -45.0
BG, CT, CB = "#cfe3c0", "#c8902a", "#2a6ec8"


def fill(ax, g, **kw):
    for p in getattr(g, "geoms", [g]):
        q = rot(np.array(p.exterior.coords), B)
        ax.fill(q[:, 0], q[:, 1], **kw)
        for h in p.interiors:
            q = rot(np.array(h.coords), B)
            ax.fill(q[:, 0], q[:, 1], fc=BG, ec="k", lw=0.3)


fig, axs = plt.subplots(1, 2, figsize=(16, 8.2))
for ax, layer, title in ((axs[0], 0, "Верхний слой, вид сверху"), (axs[1], 1, "Нижний слой, вид сверху сквозь плату")):
    ax.add_patch(plt.Rectangle((-100, -100), 200, 200, fc=BG, ec="k"))
    for x in (-100, 0, 100):
        ax.plot([x, x], [-100, 100], "k--", lw=0.4); ax.plot([-100, 100], [x, x], "k--", lw=0.4)
    for k, fn in zip((1, 2, 3, 4), files):
        P = json.load(open(fn))
        P["rot"] = ROTK[k]
        top, bot = shapes(P)
        c = np.array(POS45[k])
        if layer == 0:
            g = unary_union([Polygon(s + c) for s in top] + [Point(*c).buffer(P["rtop"])])
            fill(ax, g, fc=CT, ec="k", lw=0.3)
        else:
            g = unary_union([Polygon(s + c) for s in bot] + [Point(*c).buffer(P.get("frnd", 1.8))])
            g = g.difference(Point(*c).buffer(P.get("ra", 0.84)))
            fill(ax, g, fc=CB, ec="k", lw=0.3)
            q = rot(c[None, :], B)[0]
            ax.add_patch(plt.Circle(q, P.get("frnd", 1.8), fc="#909090", ec="k", lw=0.6, zorder=6))
        q = rot(c[None, :], B)[0]
        ax.add_patch(plt.Circle(q, 0.6, fc="#e05030", ec="k", lw=0.4, zorder=7))
        ax.text(q[0], q[1] - (12 if k != 4 else 9), NAMES[k], ha="center", fontsize=9,
                bbox=dict(fc="white", ec="none", alpha=0.7))
    ax.set_xlim(-103, 103); ax.set_ylim(-103, 103); ax.set_aspect("equal")
    ax.set_title(title); ax.set_xlabel("мм")
fig.suptitle("Плата FR-4 1,5 мм 200×200, четыре клевера RHCP, разъём MMCX снизу в центре каждой антенны (серый круг)")
fig.tight_layout()
fig.savefig(out, dpi=110)
