# -*- coding: utf-8 -*-
"""Внешний вид антенны: разнесённый 3D-вид пакета плат + вид сверху. python draw3d.py <params.json> <out.png>"""
import json, math, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Polygon as Pg, Circle
P = json.load(open(sys.argv[1]))["params"]; out = sys.argv[2]
cell = json.load(open("cell_slot.json"))
p, fs, fsy = P["p"], P["fs"], P.get("fsy") or P["fs"]; Lp, Wp = P["Lp"], P["Wp"] or P["Lp"]
pa = P.get("pa", 0.0); msx, msy = P.get("msx", 0.0), P.get("msy", 0.0); G = P["GND"]
a = math.radians(pa); ca, sa = math.cos(a), math.sin(a)
patch = [(u * ca - v * sa, u * sa + v * ca) for u, v in [(-Wp/2, -Lp/2), (Wp/2, -Lp/2), (Wp/2, Lp/2), (-Wp/2, Lp/2)]]
y0 = P["yf"]; feed = (-y0 * sa, y0 * ca) if pa else (0.0, y0)
cells = []
for i in range(4):
    for j in range(4):
        ox, oy = (i - 1.5) * p + msx, (j - 1.5) * p + msy
        for pg in cell:
            cells.append(([(ox + p/16*fs*u, oy + p/16*fsy*v) for u, v in pg["ext"]],
                          [[(ox + p/16*fs*u, oy + p/16*fsy*v) for u, v in h] for h in pg["holes"]]))
CU, FR, FRe = "#c87533", "#b9d89a", "#5e7d3a"
fig = plt.figure(figsize=(17, 10))
ax = fig.add_subplot(1, 2, 1)
H = 1.5; GAP = 30.0   # разнос плат по высоте для наглядности
c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
def pr(x_, y_, z_):      # изометрия
    return ((x_ - y_) * c30, (x_ + y_) * s30 + z_)
sq = [(-G/2, -G/2), (G/2, -G/2), (G/2, G/2), (-G/2, G/2)]
def poly(pts, z_, fc, ec="k", lw=0.3, zo=1, al=1.0):
    ax.add_patch(Pg([pr(x_, y_, z_) for x_, y_ in pts], fc=fc, ec=ec, lw=lw, zorder=zo, alpha=al))
def slab(z_, zo, al=1.0):
    for k_ in (0, 1):      # видимые боковые грани (ближние): y=-G/2 и x=+G/2
        if k_ == 0:
            f = [(-G/2, -G/2, z_), (G/2, -G/2, z_), (G/2, -G/2, z_ + H), (-G/2, -G/2, z_ + H)]
        else:
            f = [(G/2, -G/2, z_), (G/2, G/2, z_), (G/2, G/2, z_ + H), (G/2, -G/2, z_ + H)]
        ax.add_patch(Pg([pr(*q) for q in f], fc="#8fb36a", ec=FRe, lw=0.5, zorder=zo, alpha=al))
    poly(sq, z_ + H, FR, FRe, 0.6, zo + 0.1, al)
zs = [0, H + GAP, 2 * (H + GAP), 3 * (H + GAP)]
zo = 1
# SMA снизу
fl = [(feed[0] - 6.35, feed[1] - 6.35), (feed[0] + 6.35, feed[1] - 6.35), (feed[0] + 6.35, feed[1] + 6.35), (feed[0] - 6.35, feed[1] + 6.35)]
poly(fl, -1.6, "#d4a640", "#8a6a20", 0.6, 0.5)
X0, Y0 = pr(feed[0], feed[1], -14); X1, Y1 = pr(feed[0], feed[1], -1.6)
ax.add_patch(plt.Rectangle((X0 - 3.0, Y0), 6.0, Y1 - Y0, fc="#d4a640", ec="#8a6a20", zorder=0.4))
for n_, z_ in enumerate(zs):
    zo = 2 + 3 * n_
    if n_ == 0:     # земля снизу - видна только кромка медью
        pass
    slab(z_, zo, 1.0 if n_ < 2 else 0.55)
    if n_ == 1:
        poly(patch, z_ + H, CU, "#7a4515", 0.8, zo + 0.5)
        X, Y = pr(feed[0], feed[1], z_ + H)
        ax.add_patch(Circle((X, Y), 0.9, fc="#d4a640", ec="k", zorder=zo + 0.6))
    if n_ == 3:
        for ext, hl in cells:
            poly(ext, z_ + H, CU, "#7a4515", 0.25, zo + 0.5)
            for h in hl:
                poly(h, z_ + H, FR, "#7a4515", 0.2, zo + 0.6)
    if n_ == 0:
        X, Y = pr(feed[0], feed[1], H)
        ax.add_patch(Circle((X, Y), 0.9, fc="#d4a640", ec="k", zorder=zo + 0.6))
# жила между платами (пунктир)
for z_ in (H, zs[1]):
    pass
xa, ya = pr(feed[0], feed[1], H); xb, yb = pr(feed[0], feed[1], zs[1])
ax.plot([xa, xb], [ya, yb], color="#8a6a20", lw=1.5, ls=":", zorder=4.9)
names = ["А  земля (медь снизу)", "Б  узкий патч, повёрнут на %g°" % pa, "В  прокладка с отверстием ⌀4", "Г  16 щелевых валькнутов"]
for z_, txt in zip(zs, names):
    X, Y = pr(G/2, -G/2, z_ + H / 2)
    ax.text(X + 4, Y - 2, txt, fontsize=10, va="center", zorder=50)
ax.set_aspect("equal"); ax.set_axis_off()
X, Y = pr(-G/2, G/2, 0); ax.set_xlim(-G * c30 - 3, G * c30 + 62); ax.set_ylim(-G * s30 - 18, 3 * (H + GAP) + G * s30 + 6)
ax.set_title("Пакет плат, разнесён по высоте (в сборе 6,1 мм)", fontsize=11)
x = fig.add_subplot(1, 2, 2)
x.add_patch(Pg(sq, fc=FR, ec=FRe))
x.add_patch(Pg(patch, fc="none", ec="#1f4e9a", ls="--", lw=1.2, zorder=6))
for ext, hl in cells:
    x.add_patch(Pg(ext, fc=CU, ec="#7a4515", lw=0.3))
    for h in hl:
        x.add_patch(Pg(h, fc=FR, ec="#7a4515", lw=0.3))
for sx, sy in [(-45, -45), (45, -45), (-45, 45), (45, 45), (-45, 0), (45, 0), (0, -45)]:
    x.add_patch(Circle((sx, sy), 1.35, fc="white", ec="k", lw=0.6))
x.add_patch(Circle((0, 45), 0.8, fc="white", ec="k", lw=0.6))
x.add_patch(Circle(feed, 1.0, fc="#d4a640", ec="k", zorder=7))
x.set_xlim(-52, 52); x.set_ylim(-52, 52); x.set_aspect("equal"); x.set_xticks([]); x.set_yticks([])
x.set_title("Вид сверху: валькнуты %.1f × %.1f мм, шаг %.2f мм\nсиним пунктиром — патч %.1f × %.1f мм под ними, жёлтым — штырь" %
            (14.5 * p / 16 * fs, 14.5 * p / 16 * fsy, p, Wp, Lp), fontsize=10)
fig.suptitle("Антенна Wi-Fi 2,4 ГГц с правой круговой поляризацией — метаповерхность из щелевых валькнутов, 100 × 100 × 6,1 мм", fontsize=12, y=0.99)
plt.tight_layout(rect=(0, 0, 1, 0.96)); plt.savefig(out, dpi=110)
