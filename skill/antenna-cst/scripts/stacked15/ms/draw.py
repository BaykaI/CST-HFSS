# -*- coding: utf-8 -*-
"""Эскиз антенны с метаповерхностью: вид сверху (решётка поверх патча) и разрез."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
G, Lp, c, d, p, w, H, t = 60.0, 12.388, 3.821, 4.887, 7.762, 6.378, 1.5, 0.035
fig, ax = plt.subplots(1, 2, figsize=(15, 7.2), gridspec_kw=dict(width_ratios=[1, 1.15]))

a = ax[0]
a.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#d9ead3", ec="k", lw=1.2))
for i in range(4):
    for j in range(4):
        a.add_patch(Rectangle(((i - 1.5) * p - w / 2, (j - 1.5) * p - w / 2), w, w, fc="#e6a23c", ec="#7a4a00", lw=1, alpha=0.75))
h = Lp / 2
pts = [(-h + c, -h), (h, -h), (h, h - c), (h - c, h), (-h, h), (-h, -h + c)]
a.add_patch(Polygon(pts, closed=True, fc="none", ec="#b03030", lw=2.2, ls="--"))
a.add_patch(Circle((0, -d), 0.65, fc="k"))
a.annotate("штырь (питание)\n4,89 мм от центра", (0, -d), (12, -24), arrowprops=dict(arrowstyle="->"), fontsize=9)
a.annotate("патч 12,39 мм со срезами 3,82 мм\n(нижняя плата, под решёткой)", (h, -h + 2), (16, 6), arrowprops=dict(arrowstyle="->", color="#b03030"),
           fontsize=9, color="#b03030")
a.annotate("пластины 6,38×6,38 мм,\nшаг 7,76 мм (зазор 1,38)", ((1.5) * p, (1.5) * p), (14, 24), arrowprops=dict(arrowstyle="->"), fontsize=9)
a.text(-29, 27.5, "земля / плата 60×60 мм", fontsize=9)
a.set_xlim(-32, 32); a.set_ylim(-32, 32); a.set_aspect("equal")
a.set_title("Вид сверху (верхняя плата — решётка 4×4; пунктир — патч на нижней плате)")
a.set_xlabel("x, мм"); a.set_ylabel("y, мм")

b = ax[1]
sc = 4.0                                   # растяжение по высоте для наглядности
def box(x0, x1, z0, z1, **kw):
    b.add_patch(Rectangle((x0, z0 * sc), x1 - x0, (z1 - z0) * sc, **kw))
z1, z2, z3, z4 = t, t + H, 2 * t + H, 2 * t + 2 * H
box(-G / 2, G / 2, 0, z1, fc="#c87533", ec="k")
box(-G / 2, G / 2, z1, z2, fc="#d9ead3", ec="k")
box(-h, h, z2, z2 + t * 3, fc="#c87533", ec="#c87533")
box(-G / 2, G / 2, z2 + t, z4, fc="#cfe2c6", ec="k")
for i in range(4):
    x = (i - 1.5) * p
    box(x - w / 2, x + w / 2, z4, z4 + t * 3, fc="#e6a23c", ec="#7a4a00")
box(-2.5, -2.05, -5, 0, fc="#c87533", ec="k"); box(2.05, 2.5, -5, 0, fc="#c87533", ec="k")
box(-2.05, 2.05, -5, z1, fc="#eeeeee", ec="k")
box(-0.65, 0.65, -5, z2, fc="#c87533", ec="k")
b.text(-31, z1 * sc + 1.2, "FR-4 1,5 мм (ε 3,9)", fontsize=9)
b.text(-31, (z2 + 0.4) * sc + 1.6, "FR-4 1,5 мм", fontsize=9)
b.annotate("решётка 4×4", (2 * p - w / 2 + 1, (z4 + 0.1) * sc), (16, 22), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.annotate("патч со срезами", (h - 1, (z2 + 0.05) * sc), (14, 2.5), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.annotate("земля", (20, 0.1), (22, -9), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.annotate("коаксиал (вход)\nжила до патча", (0, -12), (6, -19), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.set_xlim(-33, 33); b.set_ylim(-22, 26)
b.set_title("Разрез через штырь (по высоте растянуто в 4 раза)")
b.set_xlabel("мм"); b.set_yticks([])
plt.tight_layout()
plt.savefig(r"C:\WORK\stacked15\ms\Эскиз_антенны.png", dpi=130)
