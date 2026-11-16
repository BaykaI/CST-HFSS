# -*- coding: utf-8 -*-
"""Понятный чертёж трёхслойной антенны на FR4: экран / пакет FR4 / патч с полосковой линией / воздух /
плата FR4 с пассивным патчем. Разнесённая изометрия + вид сбоку + вид сверху на среднюю медь с размерами.
  draw_clear_ms.py params.json -> out\\чертёж\\Антенна_FR4_наглядно.png/.pdf"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

P = dict(dl.DEFAULT)
P.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
OUT = Path(r"C:\WORK\bilet15\out\чертёж")
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
CU, CUE, PCB, PCBE = "#d08a45", "#7a4310", "#a9d3a6", "#3d6b3c"


def c(x, nd=2):
    s = "%.*f" % (nd, x)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",")


BX, BY = P["Bx"] / 2, P["By"] / 2
yp = P["yp"]
ye0 = yp - P["Ly1"] / 2 - P["lt"] - P.get("lsp", 0.0)   # плоскость цепи (отступ lsp от края патча)
ys1, ys2 = ye0 - P["l1"], ye0 - P["l1"] - P["l2"]
yin = yp - P["Ly1"] / 2 + P["ins"]                # конец вставки
h1, h2, tb = P["h1"], P["h2"], P["tb2"]
MAT1 = "FR4" if P["eps1"] < 10 else "керамика εr %g" % P["eps1"]
MAT2 = "FR4" if P["epsb"] < 10 else "керамика εr %g" % P["epsb"]
SO = (BX - 8, BY - 8)
C30, S30 = np.cos(np.radians(30)), np.sin(np.radians(30))


def pr(x, y, z):
    return ((x + y) * C30, (y - x) * S30 + z)


def quad(ax, x0, x1, y0, y1, z, fc, ec, alpha=1.0, lw=0.8, zo=1):
    ax.add_patch(Polygon([pr(x0, y0, z), pr(x1, y0, z), pr(x1, y1, z), pr(x0, y1, z)], closed=True, fc=fc, ec=ec,
                         alpha=alpha, lw=lw, zorder=zo))


def board(ax, z, t, zo):
    for (xa, ya), (xb, yb) in (((BX, -BY), (BX, BY)), ((-BX, -BY), (BX, -BY))):
        ax.add_patch(Polygon([pr(xa, ya, z - t), pr(xb, yb, z - t), pr(xb, yb, z), pr(xa, ya, z)], closed=True,
                             fc="#7fb77c", ec=PCBE, lw=0.6, zorder=zo))
    quad(ax, -BX, BX, -BY, BY, z, PCB, PCBE, 0.55, 0.8, zo + 0.1)


def feed_polys():
    """Средняя медь: патч с вырезом вставки + линия с цепью (прямоугольники в координатах x, y)."""
    w, gi = P["w"], P["gi"]
    rects = [(-w / 2, w / 2, -BY, ys2), (-P["w2"] / 2, P["w2"] / 2, ys2, ys1), (-P["w1"] / 2, P["w1"] / 2, ys1, ye0),
             (-w / 2, w / 2, ye0, yin)]
    x0, x1 = -P["Wx1"] / 2, P["Wx1"] / 2
    yb, yt = yp - P["Ly1"] / 2, yp + P["Ly1"] / 2
    patch = [(x0, yb), (-w / 2 - gi, yb), (-w / 2 - gi, yin), (w / 2 + gi, yin), (w / 2 + gi, yb), (x1, yb), (x1, yt),
             (x0, yt)]
    return rects, patch


fig = plt.figure(figsize=(18, 10))
ax = fig.add_axes([0.0, 0.0, 0.52, 1.0])
ax.set_aspect("equal")
ax.axis("off")
ZG, ZM, ZU = 0, 110, 230
T = 6
rects, patch = feed_polys()
# плата 1 (пакет FR4) с экраном снизу (показан краем) и средней медью сверху
quad(ax, -BX, BX, -BY, BY, ZG - T - 0.5, CU, CUE, 1, 0.8, 1)
board(ax, ZG, T, 2)
for x0, x1, y0, y1 in rects:
    quad(ax, x0, x1, y0, y1, ZG + 0.2, CU, CUE, 1, 0.6, 3)
ax.add_patch(Polygon([pr(x, y, ZG + 0.2) for x, y in patch], closed=True, fc=CU, ec=CUE, lw=0.8, zorder=3))
for sx in (-1, 1):
    for sy in (-1, 1):
        ax.plot(*zip(pr(sx * SO[0], sy * SO[1], ZG), pr(sx * SO[0], sy * SO[1], ZM - T)), color="0.3", lw=3, zorder=4)
board(ax, ZM, T, 5)
quad(ax, -P["Wx2"] / 2, P["Wx2"] / 2, yp - P["Ly2"] / 2, yp + P["Ly2"] / 2, ZM + 0.2, CU, CUE, 1, 0.9, 6)
px, py = pr(0, -BY, ZG)
ax.annotate("Вход 50 Ом (порт на краю дорожки)", (px, py), (px + 30, py - 75), fontsize=11,
            arrowprops=dict(arrowstyle="->", lw=0.9), zorder=10)
XT = pr(BX, BY, 0)[0] + 30
lab = [(pr(P["Wx2"] / 2 - 10, yp, ZM), ZM + 40, "Плата 2 (" + MAT2 + " %s мм) с пассивным\nпатчем %s × %s мм сверху"
        % (c(tb), c(P["Wx2"]), c(P["Ly2"]))),
       (pr(SO[0], SO[1], (ZG + ZM) / 2), (ZG + ZM) / 2 + 20, "Стойки диэлектрические, воздух %s мм" % c(h2 - tb)),
       (pr(P["Wx1"] / 2 - 6, yp + 5, ZG), ZG + 45, "Патч %s × %s мм с полосковой\nлинией и цепью (средний слой)"
        % (c(P["Wx1"]), c(P["Ly1"]))),
       (pr(BX, BY - 30, ZG - T / 2), ZG - 25, "Плата 1: " + MAT1 + " %s мм" % c(h1)),
       (pr(BX - 20, -BY + 10, ZG - T - 0.5), ZG - 70, "Экран (сплошная медь снизу платы 1)")]
for (tx, ty), yt, s in lab:
    ax.annotate(s, (tx, ty), (XT, yt), fontsize=11, va="center", ha="left",
                arrowprops=dict(arrowstyle="-", lw=0.7, color="0.2", shrinkA=0, shrinkB=0), zorder=10)
ax.text(pr(-BX, -BY, 0)[0], ZU + 40, "Разнесённый вид (слои раздвинуты по высоте)", fontsize=13, weight="bold")
xs = [pr(x, y, 0)[0] for x in (-BX, BX) for y in (-BY, BY)]
ax.set_xlim(min(xs) - 30, XT + 260)
ax.set_ylim(ZG - 170, ZU + 60)

# ---------------------------------------------------- вид сверху на среднюю медь (размеры)
a3 = fig.add_axes([0.52, 0.04, 0.24, 0.9])
a3.set_aspect("equal")
a3.axis("off")
a3.add_patch(Rectangle((-BX, -BY), 2 * BX, 2 * BY, fc=PCB, ec=PCBE, alpha=0.5))
a3.add_patch(Polygon(patch, closed=True, fc=CU, ec=CUE))
for x0, x1, y0, y1 in rects:
    a3.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=CU, ec=CUE, lw=0.5))
a3.add_patch(Rectangle((-P["Wx2"] / 2, yp - P["Ly2"] / 2), P["Wx2"], P["Ly2"], fc="none", ec="k", ls="--", lw=1))


def dimv(x, y0, y1, s, side=1):
    a3.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a3.text(x + side * 2, (y0 + y1) / 2, s, rotation=90, va="center", ha="left" if side > 0 else "right", fontsize=9)


def dimh(y, x0, x1, s):
    a3.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a3.text((x0 + x1) / 2, y + 2, s, ha="center", va="bottom", fontsize=9)


dimh(BY + 6, -BX, BX, c(2 * BX))
dimv(BX + 6, -BY, BY, c(2 * BY))
dimh(yp + P["Ly1"] / 2 + 4, -P["Wx1"] / 2, P["Wx1"] / 2, c(P["Wx1"]))
dimv(P["Wx1"] / 2 + 4, yp - P["Ly1"] / 2, yp + P["Ly1"] / 2, c(P["Ly1"]))
x_ = 14
dimv(x_, -BY, ys2, c(ys2 + BY))
dimv(x_, ys2, ys1, c(P["l2"]))
dimv(x_, ys1, ye0, c(P["l1"]))
for (yy, w) in (((-BY + ys2) / 2, P["w"]), ((ys2 + ys1) / 2, P["w2"]), ((ys1 + ye0) / 2, P["w1"])):
    a3.annotate("ширина %s" % c(w), (-w / 2, yy), (-BX + 3, yy), fontsize=9, va="center",
                arrowprops=dict(arrowstyle="->", lw=0.6))
a3.annotate("вставка %s" % c(P["ins"]), (0, yin), (-BX + 3, yp - P["Ly1"] / 2 + 12), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.6))
a3.text(0, yp + P["Ly2"] / 2 + 3, "контур верхнего патча (штрих)", ha="center", fontsize=9)
a3.set_xlim(-BX - 4, BX + 18)
a3.set_ylim(-BY - 6, BY + 16)
a3.set_title("Средний слой меди (вид сверху), мм", fontsize=12, weight="bold")

# ---------------------------------------------------- вид сбоку
a2 = fig.add_axes([0.77, 0.52, 0.22, 0.42])
k = 3.0
a2.add_patch(Rectangle((-BY, -1.0), 2 * BY, 1.0, fc=CU))
a2.add_patch(Rectangle((-BY, 0), 2 * BY, h1 * k, fc=PCB, ec=PCBE))
a2.add_patch(Rectangle((yp - P["Ly1"] / 2, h1 * k), P["Ly1"], 1.0, fc=CU))
a2.add_patch(Rectangle((-BY, h1 * k), BY + yp - P["Ly1"] / 2, 0.8, fc=CU))
a2.add_patch(Rectangle((-BY, (h1 + h2 - tb) * k), 2 * BY, tb * k, fc=PCB, ec=PCBE))
a2.add_patch(Rectangle((yp - P["Ly2"] / 2, (h1 + h2) * k), P["Ly2"], 1.0, fc=CU))
for y in (-SO[1], SO[1]):
    a2.add_patch(Rectangle((y - 3, h1 * k + 1), 6, (h2 - tb) * k - 1, fc="0.55"))
for z0, z1, s in ((0, h1, "εr %g, %s" % (P["eps1"], c(h1))), (h1, h1 + h2 - tb, "воздух %s" % c(h2 - tb)),
                  (h1 + h2 - tb, h1 + h2, "εr %g, %s" % (P["epsb"], c(tb)))):
    a2.annotate("", (BY + 6, z0 * k), (BY + 6, z1 * k), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a2.text(BY + 9, (z0 + z1) / 2 * k, s, va="center", fontsize=9)
a2.text(-BY, -8, "экран", fontsize=9, va="top")
a2.text(0, (h1 + h2) * k + 4, "пассивный патч", ha="center", fontsize=9)
a2.text(yp, h1 * k + 4, "патч + линия", ha="center", fontsize=9)
a2.set_xlim(-BY - 5, BY + 50)
a2.set_ylim(-14, (h1 + h2) * k + 12)
a2.set_aspect("equal")
a2.axis("off")
a2.set_title("Вид сбоку (высота ×3), мм", fontsize=12, weight="bold")

txt = ("Как работает\n"
       "1. Сигнал входит по полоске на краю платы 1.\n"
       "2. Узкие отрезки линии (согласующая цепь)\n"
       "    подстраивают вход к 50 Ом во всей полосе.\n"
       "3. Линия входит в патч через вставку и\n"
       "    возбуждает его; поле патча через воздух\n"
       "    возбуждает верхний пассивный патч.\n"
       "4. Два связанных патча + цепь дают\n"
       "    широкую полосу; излучение вверх,\n"
       "    поляризация линейная вдоль линии.")
fig.text(0.775, 0.05, txt, fontsize=10.5, va="bottom", linespacing=1.4,
         bbox=dict(boxstyle="round,pad=0.6", fc="#f4f4f4", ec="0.6"))
fig.savefig(OUT / "Антенна_FR4_наглядно.png", dpi=140)
fig.savefig(OUT / "Антенна_FR4_наглядно.pdf")
print("ok")
