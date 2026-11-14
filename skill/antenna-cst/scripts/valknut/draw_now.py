# -*- coding: utf-8 -*-
"""Эскиз антенны с воздушным зазором: вид сверху и разрез. python draw_now.py <params.json> <out.png>"""
import json
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Pg, Circle, Rectangle, PathPatch
from matplotlib.path import Path

P = json.load(open(sys.argv[1], encoding="utf-8"))
P = P.get("params", P)
out = sys.argv[2]
cell = json.load(open(r"C:\WORK\valknut\cell_slot.json"))
p, fs, fsy = P["p"], P["fs"], P.get("fsy") or P["fs"]
Lp, Wp, pa, G = P["Lp"], P["Wp"], P.get("pa", 0.0), P["GND"]
msx, msy = P.get("msx", 0.0), P.get("msy", 0.0)
h1, h2, ag2 = P["h1"], P["h2"], P.get("ag2", 0.0)
a = math.radians(pa)
ca, sa = math.cos(a), math.sin(a)
rot = lambda u, v: (u * ca - v * sa, u * sa + v * ca)  # noqa: E731
patch = [rot(u, v) for u, v in [(-Wp / 2, -Lp / 2), (Wp / 2, -Lp / 2), (Wp / 2, Lp / 2), (-Wp / 2, Lp / 2)]]
feed = rot(0, P["yf"])
CU, FR, FRE, PT = "#c87533", "#cfe3b4", "#5e7d3a", "#1f4e9c"
fm = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",")  # noqa: E731

fig = plt.figure(figsize=(18, 10.5))
ax = fig.add_axes([0.03, 0.05, 0.56, 0.88])
ax.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc=FR, ec=FRE, lw=1.2))


def ring(pts):
    return [Path.MOVETO] + [Path.LINETO] * (len(pts) - 2) + [Path.CLOSEPOLY]


for i in range(4):
    for j in range(4):
        ox, oy = (i - 1.5) * p + msx, (j - 1.5) * p + msy
        for pg in cell:
            V, C = [], []
            for r in [pg["ext"]] + pg["holes"]:
                pts = [(ox + p / 16 * fs * u, oy + p / 16 * fsy * v) for u, v in r]
                if pts[0] != pts[-1]:
                    pts.append(pts[0])
                V += pts
                C += ring(pts)
            ax.add_patch(PathPatch(Path(V, C), fc=CU, ec="k", lw=0.3, zorder=3))
ax.add_patch(Pg(patch, fc="none", ec=PT, lw=2.0, ls="--", zorder=5))
ax.add_patch(Circle(feed, 1.6, fc="red", ec="k", lw=0.6, zorder=6))
ax.plot([-G / 2, G / 2], [0, 0], color="gray", lw=0.5, ls="-.", zorder=2)
ax.plot([0, 0], [-G / 2, G / 2], color="gray", lw=0.5, ls="-.", zorder=2)
# размеры
sx, sy = 14.5 * p / 16 * fs, 14.5 * p / 16 * fsy


def dim_h(x1, x2, y, txt, dy=1.5):
    ax.annotate("", (x1, y), (x2, y), arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax.text((x1 + x2) / 2, y + dy, txt, ha="center", va="bottom", fontsize=12)


def dim_v(y1, y2, x, txt, dx=-1.5):
    ax.annotate("", (x, y1), (x, y2), arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax.text(x + dx, (y1 + y2) / 2, txt, ha="right" if dx < 0 else "left", va="center", fontsize=12, rotation=90)


dim_h(-G / 2, G / 2, -G / 2 - 7, "%s" % fm(G, 0), 1)
dim_v(-G / 2, G / 2, -G / 2 - 6, "%s" % fm(G, 0))
x0, y0 = -1.5 * p + msx, 1.5 * p + msy
dim_h(x0, x0 + p, G / 2 - 5.5, "шаг %s" % fm(p, 2), 0.4)
dim_h(x0 + 2 * p - sx / 2, x0 + 2 * p + sx / 2, y0 + sy / 2 + 3.0, fm(sx, 2), 0.4)
for k in (-1, 1):
    ax.plot([x0 + 2 * p + k * sx / 2] * 2, [y0 + sy / 2, y0 + sy / 2 + 3.0], color="k", lw=0.4)
xr = 1.5 * p + msx + sx / 2 + 3.0
dim_v(y0 - sy / 2, y0 + sy / 2, xr, fm(sy, 2), 1.2)
for k in (0, 1):  # выносные линии
    ax.plot([x0 + k * p] * 2, [y0, G / 2 - 5.5], color="k", lw=0.4)
ax.annotate("патч %s × %s\nпод платой с валькнутами,\nповёрнут на %s°" % (fm(Lp, 2), fm(Wp, 2), fm(abs(pa), 1)),
            patch[1], (G / 2 + 6, -46), fontsize=12, color=PT, arrowprops=dict(arrowstyle="->", color=PT), va="center")
ax.annotate("штырь SMA ⌀1,27\nв %s от центра патча" % fm(abs(P["yf"]), 2), feed, (G / 2 + 6, -22), fontsize=12, color="red",
            arrowprops=dict(arrowstyle="->", color="red"), va="center")
ax.annotate("4 × 4 щелевых валькнута\n(медь, сторона к зениту)", (1.5 * p + msx + 2, 0.5 * p + msy + 4), (G / 2 + 6, 40), fontsize=12,
            arrowprops=dict(arrowstyle="->"), va="center")
ax.annotate("сетка сдвинута от центра\nна %s по x и y" % fm(msx, 2), (msx, msy), (G / 2 + 6, 6), fontsize=12,
            arrowprops=dict(arrowstyle="->"), va="center")
ax.plot([msx], [msy], "k+", ms=12, zorder=7)
ax.set_xlim(-G / 2 - 14, G / 2 + 62)
ax.set_ylim(-G / 2 - 12, G / 2 + 6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Вид сверху, размеры в мм", fontsize=14)

# разрез (по высоте увеличено в 6 раз)
bx = fig.add_axes([0.62, 0.50, 0.36, 0.40])
K = 6.0
z1, z2, z3 = h1 * K, (h1 + ag2) * K, (h1 + ag2 + h2) * K
bx.add_patch(Rectangle((-G / 2, 0), G, z1, fc=FR, ec=FRE, lw=1))
bx.add_patch(Rectangle((-G / 2, z2), G, z3 - z2, fc=FR, ec=FRE, lw=1))
bx.plot([-G / 2, G / 2], [0, 0], color=CU, lw=4, solid_capstyle="butt")
bx.plot([-Lp / 2, Lp / 2], [z1, z1], color=PT, lw=4, solid_capstyle="butt")
for i in range(4):
    cx = (i - 1.5) * p + msx
    bx.plot([cx - sx / 2, cx + sx / 2], [z3, z3], color=CU, lw=4, solid_capstyle="butt")
fx = -abs(P["yf"])
bx.add_patch(Rectangle((fx - 0.8, -22), 1.6, 22 + z1, fc="red", ec="k", lw=0.4, zorder=5))
bx.add_patch(Rectangle((fx - 3.2, -22), 6.4, 22, fc="#d9d9d9", ec="k", lw=0.6, zorder=4))
for sxp in (-G / 2 + 6, G / 2 - 6):
    bx.add_patch(Rectangle((sxp - 2, z1), 4, z2 - z1, fc="#f2f2f2", ec="k", lw=0.6, hatch="///"))
xr = G / 2 + 5
for za, zb, t in ((0, z1, "FR4 %s" % fm(h1)), (z1, z2, "воздух %s" % fm(ag2)), (z2, z3, "FR4 %s" % fm(h2))):
    bx.annotate("", (xr, za), (xr, zb), arrowprops=dict(arrowstyle="<->", lw=0.9))
    bx.text(xr + 3, (za + zb) / 2, t, va="center", fontsize=12)
bx.text(-G / 2, z3 + 4, "валькнуты (медь сверху)", fontsize=11, color=CU)
bx.text(Lp / 2 + 3, z1 + 2, "патч", fontsize=11, color=PT)
bx.text(-G / 2, -9, "земля (медь снизу)", fontsize=11, color=CU)
bx.text(fx + 5, -19, "разъём SMA", fontsize=11)
bx.text(-G / 2 + 10, (z1 + z2) / 2 - 2, "стойки", fontsize=11, ha="left")
bx.set_xlim(-G / 2 - 6, G / 2 + 42)
bx.set_ylim(-26, z3 + 12)
bx.axis("off")
bx.set_title("Разрез (высота увеличена в 6 раз)", fontsize=14)

cx = fig.add_axes([0.62, 0.05, 0.36, 0.40])
cx.axis("off")
rows = [("Материал плат", "FR4 Резонит, ε 4,5, tgδ 0,022"),
        ("Земля и платы", "%s × %s мм" % (fm(G, 0), fm(G, 0))),
        ("Плата патча", "%s мм, патч %s × %s мм" % (fm(h1), fm(Lp, 2), fm(Wp, 2))),
        ("Поворот патча", "%s° от оси y" % fm(pa, 1)),
        ("Воздушный зазор", "%s мм" % fm(ag2)),
        ("Плата валькнутов", "%s мм, 4 × 4, шаг %s мм" % (fm(h2), fm(p, 2))),
        ("Ячейка (медь)", "%s × %s мм" % (fm(sx, 2), fm(sy, 2))),
        ("Зазор между ячейками", "%s по x, %s по y" % (fm(p - sx, 2), fm(p - sy, 2))),
        ("Полная высота", "%s мм" % fm(h1 + ag2 + h2)),
        ("Питание", "штырь SMA ⌀1,27 сквозь плату патча")]
tb = cx.table(cellText=rows, colWidths=[0.42, 0.58], loc="upper center", cellLoc="left")
tb.auto_set_font_size(False)
tb.set_fontsize(12)
tb.scale(1, 1.9)
fig.suptitle("Антенна на метаповерхности из щелевых валькнутов, 2,38-2,50 ГГц, правая круговая поляризация (эскиз, расчётный вариант)",
             fontsize=15)
fig.savefig(out, dpi=110)
print("ok")
