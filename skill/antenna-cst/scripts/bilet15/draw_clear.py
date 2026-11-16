# -*- coding: utf-8 -*-
"""Понятный (наглядный) чертёж антенны: разнесённая изометрия слоёв (рисуется строго снизу вверх) с выносками,
вид сбоку с реальными высотами и короткое пояснение работы.
  draw_clear.py params.json -> out\\чертёж\\Антенна_наглядно.png/.pdf"""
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


B = P["Bx"] / 2
ys0 = P["yp"] + P["ys"] - P["lt"]
y1, y2, yst = ys0 - P["l1"], ys0 - P["l1"] - P["l2"], P["ys"] + P["Lst"]
SO = 82.0
C30, S30 = np.cos(np.radians(30)), np.sin(np.radians(30))


def pr(x, y, z):
    """Изометрия: x вправо-вниз, y (ось питания) вправо-вверх, z вверх."""
    return ((x + y) * C30, (y - x) * S30 + z)


def quad(ax, x0, x1, y0, y1, z, fc, ec, alpha=1.0, lw=0.8, zo=1):
    pts = [pr(x0, y0, z), pr(x1, y0, z), pr(x1, y1, z), pr(x0, y1, z)]
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, alpha=alpha, lw=lw, zorder=zo))


def board(ax, z, t, zo):
    """Плата: видимые боковые грани (передние) + верх."""
    for (xa, ya), (xb, yb) in (((B, -B), (B, B)), ((-B, -B), (B, -B))):
        pts = [pr(xa, ya, z - t), pr(xb, yb, z - t), pr(xb, yb, z), pr(xa, ya, z)]
        ax.add_patch(Polygon(pts, closed=True, fc="#7fb77c", ec=PCBE, lw=0.6, zorder=zo))
    quad(ax, -B, B, -B, B, z, PCB, PCBE, 0.55, 0.8, zo + 0.1)


fig = plt.figure(figsize=(17, 9.5))
ax = fig.add_axes([0.0, 0.0, 0.60, 1.0])
ax.set_aspect("equal")
ax.axis("off")
ZL, ZF, Z2, Z3 = -125, 0, 150, 300                # условные высоты разнесённого вида
T = 6                                          # условная толщина плат на рисунке
zo = 1
# линия питания и цепь (медь снизу платы 1) - вынесена вниз
for w, a, b in ((P["w"], -B, y2), (P["w2"], y2, y1), (P["w1"], y1, ys0), (P["wt"], ys0, yst)):
    quad(ax, -w / 2, w / 2, a, b, ZL, CU, CUE, 1, 0.8, zo)
# разъём SMA
quad(ax, -7, 7, -B - 16, -B, ZL, "0.7", "k", 1, 0.8, zo)
ax.add_patch(Polygon([pr(-7, -B - 16, ZL), pr(7, -B - 16, ZL), pr(7, -B - 16, ZL + 10), pr(-7, -B - 16, ZL + 10)],
                     fc="0.6", ec="k", lw=0.8, zorder=zo))
# пунктир: линия под щелью
ax.plot(*zip(pr(0, 0, ZL), pr(0, 0, ZF)), color=CUE, ls=":", lw=1.2, zorder=zo)
zo = 2
board(ax, ZF, T, zo)
# экран со щелью (медь сверху платы 1)
quad(ax, -B, B, -B, B, ZF + 0.2, CU, CUE, 0.9, 0.8, zo + 0.3)
quad(ax, -P["Ls"] / 2, P["Ls"] / 2, -P["Ws"] / 2 - 1, P["Ws"] / 2 + 1, ZF + 0.3, "#5f8f5c", "k", 1, 0.8, zo + 0.4)
zo = 3
for sx in (-1, 1):                               # стойки нижнего яруса
    for sy in (-1, 1):
        ax.plot(*zip(pr(sx * SO, sy * SO, ZF), pr(sx * SO, sy * SO, Z2 - T)), color="0.3", lw=3, zorder=zo)
zo = 4
board(ax, Z2, T, zo)
quad(ax, -P["Wx1"] / 2, P["Wx1"] / 2, -P["Ly1"] / 2, P["Ly1"] / 2, Z2 + 0.2, CU, CUE, 1, 0.9, zo + 0.3)
zo = 5
for sx in (-1, 1):
    for sy in (-1, 1):
        ax.plot(*zip(pr(sx * SO, sy * SO, Z2), pr(sx * SO, sy * SO, Z3 - T)), color="0.3", lw=3, zorder=zo)
zo = 6
board(ax, Z3, T, zo)
quad(ax, -P["Wx2"] / 2, P["Wx2"] / 2, -P["Ly2"] / 2, P["Ly2"] / 2, Z3 + 0.2, CU, CUE, 1, 0.9, zo + 0.3)

# выноски справа
XT = pr(B, B, 0)[0] + 40
lab = [(pr(P["Wx2"] / 2 - 10, P["Ly2"] / 2 - 10, Z3), Z3 + 30,
        "3  Верхняя плата с пассивным патчем\n    %s × %s мм" % (c(P["Wx2"]), c(P["Ly2"]))),
       (pr(SO, SO, (Z2 + Z3) / 2), (Z2 + Z3) / 2 + 30, "4  Стойки диэлектрические (8 шт.)"),
       (pr(P["Wx1"] / 2 - 10, P["Ly1"] / 2 - 10, Z2), Z2 + 20,
        "2  Нижняя плата с патчем\n    %s × %s мм (питается через щель)" % (c(P["Wx1"]), c(P["Ly1"]))),
       (pr(P["Ls"] / 2 - 8, 0, ZF), ZF + 25, "Экран (медь сверху платы 1)\nсо щелью %s × %s мм" % (c(P["Ls"]), c(P["Ws"]))),
       (pr(B, B - 30, ZF - T / 2), ZF - 18, "1  Плата питания RO4003C 0,813 мм"),
       (pr(P["w1"] / 2, (y1 + ys0) / 2, ZL), ZL - 30,
        "Линия 50 Ом и согласующая цепь\n(медь снизу платы 1, показана отдельно)")]
for (tx, ty), yt, s in lab:
    ax.annotate(s, (tx, ty), (XT, yt), fontsize=11, va="center", ha="left",
                arrowprops=dict(arrowstyle="-", lw=0.7, color="0.2", shrinkA=0, shrinkB=0), zorder=10)
sx_, sy_ = pr(0, -B - 16, ZL + 5)
ax.annotate("5  Разъём SMA (вход 50 Ом)", (sx_, sy_), (sx_ + 25, sy_ - 60), fontsize=11, ha="left",
            arrowprops=dict(arrowstyle="-", lw=0.7, color="0.2"), zorder=10)
ax.text(pr(-B, -B, 0)[0] - 20, Z3 + 125, "Разнесённый вид: слои раздвинуты по высоте для наглядности",
        fontsize=13, weight="bold")
xs = [pr(x, y, 0)[0] for x in (-B, B) for y in (-B, B)]
ax.set_xlim(min(xs) - 40, XT + 280)
ax.set_ylim(ZL - 120, Z3 + 140)

# ------------------------------------------------------------- вид сбоку с реальными высотами
a2 = fig.add_axes([0.62, 0.43, 0.36, 0.5])
hf, h1, h2, tb = P["hf"], P["h1"], P["h2"], P["tb1"]
k = 3.0
a2.add_patch(Rectangle((-B, -hf * k), 2 * B, hf * k, fc=PCB, ec=PCBE))
a2.add_patch(Rectangle((-B, 0), B - P["Ws"] / 2, 0.7, fc=CU))
a2.add_patch(Rectangle((P["Ws"] / 2, 0), B - P["Ws"] / 2, 0.7, fc=CU))
a2.add_patch(Rectangle((-B, -hf * k - 0.7), B + yst, 0.7, fc=CU))
a2.add_patch(Rectangle((-B, (h1 - tb) * k), 2 * B, tb * k, fc=PCB, ec=PCBE))
a2.add_patch(Rectangle((-P["Ly1"] / 2, h1 * k), P["Ly1"], 0.9, fc=CU))
a2.add_patch(Rectangle((-B, (h1 + h2 - tb) * k), 2 * B, tb * k, fc=PCB, ec=PCBE))
a2.add_patch(Rectangle((-P["Ly2"] / 2, (h1 + h2) * k), P["Ly2"], 0.9, fc=CU))
for y in (-SO, SO):
    a2.add_patch(Rectangle((y - 2.5, 0.7), 5, (h1 - tb) * k - 0.7, fc="0.55"))
    a2.add_patch(Rectangle((y - 2.5, h1 * k + 0.9), 5, (h2 - tb) * k - 0.9, fc="0.55"))
a2.add_patch(Rectangle((-B - 12, -hf * k - 5), 12, 9, fc="0.7", ec="k"))
for z0, z1, s in ((0, h1, "%s мм" % c(h1)), (h1, h1 + h2, "%s мм" % c(h2))):
    a2.annotate("", (B + 8, z0 * k), (B + 8, z1 * k), arrowprops=dict(arrowstyle="<->", lw=1))
    a2.text(B + 11, (z0 + z1) / 2 * k, s, va="center")
a2.annotate("", (-B, -22), (B, -22), arrowprops=dict(arrowstyle="<->", lw=1))
a2.text(0, -25, "%s мм" % c(P["By"]), ha="center", va="top")
a2.text(-B + 12, (h1 - tb) * k / 2, "воздух", fontsize=10, va="center")
a2.text(-B + 12, (h1 + h2 / 2) * k, "воздух", fontsize=10, va="center")
a2.text(0, (h1 + h2) * k + 4, "верхний патч", ha="center", fontsize=10)
a2.text(0, h1 * k + 4, "нижний патч", ha="center", fontsize=10)
a2.annotate("щель", (0, 0.4), (22, 9), fontsize=10, arrowprops=dict(arrowstyle="-", lw=0.7))
a2.annotate("линия питания", (-30, -hf * k - 0.5), (-20, -9), fontsize=10, va="top",
            arrowprops=dict(arrowstyle="-", lw=0.7))
a2.text(-B - 6, -hf * k - 7, "SMA", ha="center", va="top", fontsize=10)
a2.set_xlim(-B - 20, B + 40)
a2.set_ylim(-36, (h1 + h2) * k + 12)
a2.set_aspect("equal")
a2.axis("off")
a2.set_title("Вид сбоку, реальные размеры (высота растянута в 3 раза)", fontsize=12, weight="bold")

# ------------------------------------------------------------- как работает
txt = ("Как работает\n"
       "1. Сигнал с разъёма идёт по полоске под платой 1.\n"
       "    Ступени разной ширины согласуют антенну с трактом 50 Ом.\n"
       "2. Полоска проходит под щелью в экране и возбуждает её.\n"
       "3. Щель возбуждает нижний патч, нижний через воздух\n"
       "    возбуждает верхний. Три связанных резонатора дают\n"
       "    широкую полосу.\n"
       "4. Излучение вверх, поляризация линейная вдоль линии питания.\n\n"
       "Полоса 1365-1635 МГц, КСВН не более 1,4 (расчёт 1,15)\n"
       "КУ 8,8-9,5 дБи, размер 180 × 180 × 26 мм")
fig.text(0.635, 0.04, txt, fontsize=11, va="bottom", linespacing=1.45,
         bbox=dict(boxstyle="round,pad=0.7", fc="#f4f4f4", ec="0.6"))
fig.savefig(OUT / "Антенна_наглядно.png", dpi=150)
fig.savefig(OUT / "Антенна_наглядно.pdf")
print("ok")
