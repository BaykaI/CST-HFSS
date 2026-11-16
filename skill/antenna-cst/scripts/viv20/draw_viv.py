# -*- coding: utf-8 -*-
"""Внешний вид Вивальди варианта 20: вид сверху (медь раскрыва), вид снизу (линия питания), основные размеры,
параметрические уравнения раскрыва.  draw_viv.py params.json out.png"""
import json
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Circle, Rectangle

sys.path.insert(0, r"C:\WORK\viv20")
import viv20 as vv

P = dict(vv.DEFAULT)
P.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
CU, CUE, PCB = "#d08a45", "#7a4310", "#cfe6cd"
c = lambda x, nd=1: ("%.*f" % (nd, x)).rstrip("0").rstrip(".").replace(".", ",")
B, Lb = P["B"], P["Lb"]
ys, xs, c1, c2 = vv.taper(P, 120)

fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(17, 8.5), gridspec_kw=dict(width_ratios=[1, 1, 0.9]))


def board(ax, title):
    ax.add_patch(Rectangle((-B / 2, 0), B, Lb, fc=PCB, ec="0.3"))
    ax.set_xlim(-B / 2 - 25, B / 2 + 25)
    ax.set_ylim(-20, Lb + 22)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=12, weight="bold")


def dim(ax, p, q, txt, off=(0, 0), rot=0):
    ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], txt, ha="center", va="center", rotation=rot,
            fontsize=9, bbox=dict(fc="white", ec="none", pad=0.5))


# --- вид сверху: медь с щелью
board(a1, "Вид сверху: медь с раскрывом")
right = [(B / 2, 0), (B / 2, Lb)] + [(x, y) for x, y in zip(xs[::-1], ys[::-1])] + [(P["s"] / 2, P["y0"]),
                                                                                      (P["s"] / 2, 0)]
for sgn in (1, -1):
    a1.add_patch(Polygon([(sgn * x, y) for x, y in right], closed=True, fc=CU, ec=CUE, lw=0.8))
a1.add_patch(Rectangle((-P["s"] / 2, 0), P["s"], P["yc"], fc=CU, ec="none"))       # медь ниже резонатора
a1.add_patch(Circle((0, P["yc"]), P["Rc"], fc=PCB, ec=CUE, lw=0.8))
a1.add_patch(Rectangle((-P["s"] / 2, P["yc"]), P["s"], P["y0"] - P["yc"], fc=PCB, ec="none"))
dim(a1, (-B / 2, -10), (B / 2, -10), c(B))
dim(a1, (-B / 2 - 12, 0), (-B / 2 - 12, Lb), c(Lb), rot=90)
dim(a1, (-P["Wa"] / 2, Lb + 10), (P["Wa"] / 2, Lb + 10), "раскрыв " + c(P["Wa"]))
a1.annotate("резонатор R %s" % c(P["Rc"]), (P["Rc"] * 0.7, P["yc"] - P["Rc"] * 0.7), (25, 8), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.6))
a1.annotate("щель %s мм" % c(P["s"], 2), (0, (P["yc"] + P["y0"]) / 2), (28, (P["yc"] + P["y0"]) / 2 + 6), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.6))
a1.annotate("начало раскрыва y0 = %s" % c(P["y0"]), (0, P["y0"]), (-B / 2 + 4, P["y0"] + 22), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.6))

# --- вид снизу: линия питания (зеркально не показываем: вид "сквозь плату")
board(a2, "Вид сверху сквозь плату: линия питания (низ)")
for sgn in (1, -1):
    a2.add_patch(Polygon([(sgn * x, y) for x, y in right], closed=True, fc="none", ec="0.6", lw=0.6, ls="--"))
a2.add_patch(Circle((0, P["yc"]), P["Rc"], fc="none", ec="0.6", lw=0.6, ls="--"))
w, xl, yx, xe = P["w"], P["xl"], P["yx"], P["xs"]
cc = 0.9 * w
line = [(xl - w / 2, 0.0), (xl + w / 2, 0.0), (xl + w / 2, yx - w / 2), (xe, yx - w / 2), (xe, yx + w / 2),
        (xl - w / 2 + cc, yx + w / 2), (xl - w / 2, yx + w / 2 - cc)]
a = math.radians(P["ast"]) / 2
stub = [(xe, yx)] + [(xe + P["rs"] * math.cos(t), yx + P["rs"] * math.sin(t)) for t in np.linspace(-a, a, 40)]
lp, l1, l2 = P.get("lp", 3.0), P.get("l1", 0.0), P.get("l2", 0.0)
if l1 + l2 > 0:
    line[0] = (xl - w / 2, lp + l1 + l2)
    line[1] = (xl + w / 2, lp + l1 + l2)
    for ww, ya, yb in ((w, 0, lp), (P["w2"], lp, lp + l2), (P["w1"], lp + l2, lp + l2 + l1)):
        a2.add_patch(Rectangle((xl - ww / 2, ya), ww, yb - ya, fc=CU, ec=CUE, lw=0.6))
    a2.annotate("цепь: %s × %s и %s × %s" % (c(P["w2"], 2), c(l2), c(P["w1"], 2), c(l1)),
                (xl + P["w1"] / 2, lp + l2 + l1 / 2), (xl + 12, lp + l2 + l1 / 2 - 8), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=0.6))
a2.add_patch(Polygon(line, closed=True, fc=CU, ec=CUE))
a2.add_patch(Polygon(stub, closed=True, fc=CU, ec=CUE))
a2.annotate("вход 50 Ом (порт), линия %s мм" % c(w, 2), (xl, 1), (xl - 20, -14), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.6))
a2.annotate("радиальный шлейф R %s, %s°" % (c(P["rs"]), c(P["ast"], 0)), (xe + P["rs"] * 0.6, yx), (10, yx + 30),
            fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.6))
dim(a2, (xl, yx + 12), (0, yx + 12), c(-xl), off=(0, 4))
dim(a2, (0, yx - 10), (xe, yx - 10), c(xe), off=(0, -4))
dim(a2, (-B / 2 + 8, 0), (-B / 2 + 8, yx), c(yx), rot=90)

# --- параметрическое описание и данные
a3.axis("off")
L = Lb - P["y0"]
txt = ("Плата FR4 εr %s, tg δ %s, h = %s мм; медь 35 мкм\n\n"
       "Параметрическое описание раскрыва\n"
       "(правый лепесток, u - вдоль оси, v - поперёк):\n\n"
       "  x(u, v) = (1 − v)·(c₁·e^(R·u) + c₂) + v·B/2\n"
       "  y(u, v) = y₀ + u\n"
       "  z(u, v) = h\n"
       "  u ∈ [0; %s] мм,  v ∈ [0; 1]\n"
       "  левый лепесток: x → −x\n\n"
       "  R = %s 1/мм\n"
       "  c₁ = (Wa/2 − s/2)/(e^(R·Lт) − 1) = %s мм\n"
       "  c₂ = s/2 − c₁ = %s мм\n"
       "  y₀ = %s мм, Lт = %s мм, Wa = %s мм, s = %s мм\n\n"
       "Переход полосковая линия - щель:\n"
       "  резонатор R = %s мм в y = %s мм;\n"
       "  линия пересекает щель в y = %s мм,\n"
       "  поворот со срезом 45° в x = %s мм;\n"
       "  радиальный шлейф R = %s мм, угол %s°\n"
       "  в x = %s мм за щелью."
       % (c(P["eps"]), c(P["tand"], 3), c(P["h"]), c(L), c(P["R"], 4), c(c1, 3), c(c2, 3), c(P["y0"]), c(L),
          c(P["Wa"]), c(P["s"], 2), c(P["Rc"]), c(P["yc"]), c(yx), c(xl), c(P["rs"]), c(P["ast"], 0), c(xe)))
a3.text(0.0, 0.98, txt, va="top", fontsize=10.5, family="DejaVu Sans", linespacing=1.45)
fig.suptitle("Антенна Вивальди L-диапазона (вариант 20): внешний вид и размеры, мм", fontsize=13, weight="bold")
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=140)
print("ok")
