# -*- coding: utf-8 -*-
"""Эскиз исходной конструкции (Stacked Patch 1,5) по истории проекта CST: вид сверху и разрез."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
G, SP, cb, CP, ct, Y, Rcl, H, t = 60.0, 26.67, 3.1, 14.418, 2.2, -4.9, 0.95, 1.5, 0.035


def cham(L, c):                      # квадрат со срезами двух противоположных углов (как в истории: те же рёбра у обоих патчей)
    h = L / 2
    return [(-h + c, -h), (h, -h), (h, h - c), (h - c, h), (-h, h), (-h, -h + c)]


fig, ax = plt.subplots(1, 2, figsize=(15, 7.2), gridspec_kw=dict(width_ratios=[1, 1.15]))
a = ax[0]
a.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#d9ead3", ec="k"))
a.add_patch(Polygon(cham(SP, cb), fc="#e6a23c", ec="#7a4a00", alpha=0.6))
a.add_patch(Polygon(cham(CP, ct), fc="#c0392b", ec="#7a1010", alpha=0.75))
a.add_patch(Circle((0, Y), Rcl, fc="w", ec="k"))
a.add_patch(Circle((0, Y), 0.65, fc="k"))
for sx in (-1, 1):
    for sy in (-1, 1):
        a.add_patch(Circle((27 * sx, 27 * sy), 1.5, fc="w", ec="k"))
a.annotate("нижний патч 26,67 мм, срезы 3,1\n(между платами, вокруг штыря отверстие Ø1,9)", (8, -11), (4, -27), arrowprops=dict(arrowstyle="->"), fontsize=9)
a.annotate("верхний патч 14,42 мм, срезы 2,2\n(сверху, на него приходит штырь)", (5, 5), (3, 20), arrowprops=dict(arrowstyle="->"), fontsize=9)
a.annotate("штырь, y = −4,9", (0, Y), (-27, -15), arrowprops=dict(arrowstyle="->"), fontsize=9)
a.text(-29, 27.5 - 4, "отверстия M3 по углам\n(болты в модели удалены)", fontsize=8)
a.set_xlim(-32, 32); a.set_ylim(-32, 32); a.set_aspect("equal")
a.set_title("Исходная конструкция, вид сверху"); a.set_xlabel("x, мм"); a.set_ylabel("y, мм")

b = ax[1]; sc = 4.0
def box(x0, x1, z0, z1, **kw):
    b.add_patch(Rectangle((x0, z0 * sc), x1 - x0, (z1 - z0) * sc, **kw))
z1, z2, z3, z4 = t, t + H, 2 * t + H, 2 * t + 2 * H
box(-G / 2, G / 2, 0, z1, fc="#c87533", ec="k")
box(-G / 2, G / 2, z1, z2, fc="#d9ead3", ec="k")
box(-SP / 2, SP / 2, z2, z2 + 3 * t, fc="#e6a23c", ec="#7a4a00")
box(-G / 2, G / 2, z3, z4, fc="#cfe2c6", ec="k")
box(-CP / 2, CP / 2, z4, z4 + 3 * t, fc="#c0392b", ec="#7a1010")
box(-2.5, -2.05, -5, 0, fc="#c87533", ec="k"); box(2.05, 2.5, -5, 0, fc="#c87533", ec="k")
box(-2.05, 2.05, -5, z1, fc="#eeeeee", ec="k")
box(-0.65, 0.65, -5, z4, fc="#c87533", ec="k")
box(-0.95, -0.65, z2, z2 + 3 * t, fc="w", ec="w"); box(0.65, 0.95, z2, z2 + 3 * t, fc="w", ec="w")
b.text(-31, z1 * sc + 1.2, "FR4 High Speed 1,5 мм", fontsize=9)
b.text(-31, (z3 + 0.4) * sc + 1.2, "FR4 High Speed 1,5 мм", fontsize=9)
b.annotate("верхний патч (питаемый)", (CP / 2 - 1, (z4 + 0.05) * sc), (12, 22), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.annotate("нижний патч (пассивный, отверстие под штырь)", (SP / 2 - 1, (z2 + 0.05) * sc), (4, -9), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.annotate("земля", (-20, 0.1), (-26, -9), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.annotate("коаксиал, жила насквозь\nдо верхнего патча", (0, -12), (5, -19), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.set_xlim(-33, 33); b.set_ylim(-22, 26); b.set_yticks([])
b.set_title("Разрез через штырь (по высоте растянуто в 4 раза)"); b.set_xlabel("мм")
plt.tight_layout(); plt.savefig(r"C:\WORK\stacked15\Эскиз_исходной.png", dpi=130)
