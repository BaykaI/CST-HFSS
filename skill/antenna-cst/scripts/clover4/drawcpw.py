"""Эскиз антенны с печатным фидером (cab=5): верхний и нижний слой одной антенны, лепесток X- вправо-влево как в модели.
python drawcpw.py params.json out.png [заголовок]"""
import sys, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
from draw import shapes
import re, ast
src = open("clover.py", encoding="utf-8").read()
CPW_DEF = ast.literal_eval(re.search(r"CPW_DEF = (\{.*?\})", src, re.S).group(1))
P = json.load(open(sys.argv[1]))
P["rot"] = 0.0
for k_, v_ in CPW_DEF.items():
    P.setdefault(k_, v_)
if float(P.get("dtip", 0)) > 0:
    P["dcab"] = P["rr"] + P["Lx"] + P["dtip"]
P["dcab"] = min(P["dcab"], P["dmax"])
top, bot = shapes(P)
d, dv = P["dcab"], P["dv"]
cs, cg, cw = P["cs"], P["cg"], P["cw"]
sp = cs / 2 + cg + cw
uv = d - dv
spi = cs / 2 + cg + P["cwi"]
u1 = P["rr"] + P["wr"] / 2 + P["du1"]
# в осях модели при rot=0 лепесток X- смотрит в -x
B = unary_union([Polygon(s) for s in bot] + [Point(0, 0).buffer(P["rpad"]), box(-d, -sp, -u1, sp), box(-u1, -spi, 0, spi), Point(-d, 0).buffer(P["rgp"])])
cut = unary_union([box(-uv - cg, -(cs / 2 + cg), cg, cs / 2 + cg), Point(0, 0).buffer(P["rvp"] + P["cga"]),
                   Point(-uv, 0).buffer(P["rvp"] + P["cga"]), Point(-d, 0).buffer(P["ra"])])
B = B.difference(cut)
S = unary_union([box(-uv, -cs / 2, 0, cs / 2), Point(0, 0).buffer(P["rvp"]), Point(-uv, 0).buffer(P["rvp"])])
T = unary_union([Polygon(s) for s in top] + [Point(0, 0).buffer(P["rtop"])])
TT = unary_union([box(-d, -P["wt"] / 2, -uv, P["wt"] / 2), Point(-uv, 0).buffer(P["rvp"]), Point(-d, 0).buffer(P["rpp"])])


def fill(ax, g, **kw):
    gs = getattr(g, "geoms", [g])
    for p in gs:
        x, y = p.exterior.xy
        ax.fill(x, y, **kw)
        for h in p.interiors:
            x, y = h.xy
            ax.fill(x, y, fc="#cfe3c0", ec=kw.get("ec", "k"), lw=kw.get("lw", 0.3))


R = P["rr"] + max(P["Lx"], P["Ly"]) + 2
lim = (-max(d + P["rgp"] + 2, R), R)
fig, axs = plt.subplots(1, 3, figsize=(17, 6.2), gridspec_kw={"width_ratios": [1, 1, 0.8]})
for ax, nm in zip(axs[:2], ("Верхний слой", "Нижний слой (копланарная линия в лепестке X-)")):
    ax.add_patch(plt.Rectangle((lim[0], lim[0]), lim[1] - lim[0], lim[1] - lim[0], fc="#cfe3c0"))
    ax.set_title(nm); ax.set_aspect("equal"); ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel("мм"); ax.grid(lw=0.3)
fill(axs[0], T, fc="#c8902a", ec="k", lw=0.3); fill(axs[0], TT, fc="#e05030", ec="k", lw=0.3)
fill(axs[1], B, fc="#2a6ec8", ec="k", lw=0.3); fill(axs[1], S, fc="#e05030", ec="k", lw=0.3)
for ax in axs[:2]:
    ax.add_patch(plt.Circle((-d, 0), P["rsh"], fc="none", ec="k", ls="--", lw=0.8))
    ax.plot([0, -uv], [0, 0], "k+", ms=8)
axs[1].text(-d, P["rgp"] + 1, "SMA снизу", ha="center", fontsize=9)
# крупно: центр и разъём
ax = axs[2]
ax.add_patch(plt.Rectangle((-d - 5, -6), d + 11, 12, fc="#cfe3c0"))
fill(ax, B.intersection(box(-d - 5, -6, 6, 6)), fc="#2a6ec8", ec="k", lw=0.3, alpha=0.6)
fill(ax, S, fc="#e05030", ec="k", lw=0.3)
fill(ax, TT, fc="#e05030", ec="k", lw=0.3, alpha=0.5)
ax.set_xlim(-d - 5, 6); ax.set_ylim(-6, 6); ax.set_aspect("equal"); ax.grid(lw=0.3)
ax.set_title(f"Линия: {cs:g}/{cg:g} мм, земли {cw:g} мм; разъём в {d:.1f} мм от центра")
fig.suptitle(sys.argv[3] if len(sys.argv) > 3 else "")
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
