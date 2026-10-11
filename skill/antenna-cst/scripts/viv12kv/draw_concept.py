# -*- coding: utf-8 -*-
"""Эскиз предлагаемой конструкции: вид сверху (лапы, блок изоляции, кабель с балуном, ферриты) и разрез горла."""
import sys
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import vivfeed as F

P = dict(F.FBASE)
if len(sys.argv) > 1:
    P.update(json.loads(open(sys.argv[1], encoding="utf-8").read()))
Q = dict(P)
Q["Lext"] = 0.0
pr = np.array(V.arm_outline(Q))
fig = plt.figure(figsize=(12, 7.5))
ax = fig.add_axes([0.04, 0.07, 0.55, 0.86])
for s in (1, -1):
    ax.add_patch(Polygon(np.c_[s * pr[:, 0], pr[:, 1]], closed=True, fc="#b8c2cc", ec="k", lw=0.8))
ax.add_patch(Rectangle((-P["Wb"], -P["Lbk"]), 2 * P["Wb"], P["Lbk"] + P["Lb"], fc="#f0c060", ec="#a07010", alpha=0.75, lw=1))
if P.get("rsl", 0) > 0:                                 # кант ПЭ вдоль кромки щели
    Q2 = dict(P); Q2["yre"] = P["ysl"]
    rim = np.array([(x, y) for x, y, r in V.rim_polyline(Q2, 200)])
    for s in (1, -1):
        ax.plot(s * rim[:, 0], rim[:, 1], color="#d08000", lw=4.5, solid_capstyle="round")
    ax.annotate("кант ПЭ (U-профиль) на кромке\nщели до y = %g мм" % P["ysl"], xy=(-rim[-1, 0], rim[-1, 1]),
                xytext=(-330, 300), fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
if P.get("rb", 0) > P["t"] / 2 + 0.1:
    ax.annotate("шины 6 мм R3 в горловине\n(лапа фрезерована из плиты 6 мм)", xy=(P["xe"] + 3, 60), xytext=(60, 20),
                fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
ro = P["ro"]
ax.add_patch(Rectangle((-ro, -P["Lext"]), 2 * ro, P["Lext"] - P["yj"], fc="#4a4a4a", ec="k", lw=0.6))
for k in range(int(max(P["nfer"], 3))):
    ya = -P["fer_y0"] - k * (P["Lfer"] + P["fer_gap"])
    r2 = ro + 1 + P["tfer"]
    ax.add_patch(Rectangle((-r2, ya - P["Lfer"]), 2 * r2, P["Lfer"], fc="#202020", ec="k", lw=0.6))
ax.text(0, 445, "лапы: АМг3 3 мм,\nкромки щели R1,5", fontsize=9, ha="center",
        bbox=dict(fc="white", ec="none", alpha=0.85))
ax.annotate("блок ПЭ-500: корпус + крышка,\nстык на z >= 5 мм, гель в стыках", xy=(18, 160), xytext=(60, 110),
            fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
ax.annotate("коаксиальный кабель 50 Ом;\nв блоке — плавный срез оплётки", xy=(-ro, -60), xytext=(-330, -120),
            fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
ax.annotate("ферритовые трубки\n(синфазный ток < 1 ГГц)", xy=(-ro - 7, -170), xytext=(-330, -230),
            fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
ax.set_xlim(-345, 345)
ax.set_ylim(-260, 500)
ax.set_aspect("equal")
ax.set_xlabel("x, мм")
ax.set_ylabel("y, мм (ось излучения +y)")
ax.set_title("Вид сверху (раскрыв 642 × 480 мм как в статье)", fontsize=10)
ax.grid(alpha=0.25)
# разрез горла
ax2 = fig.add_axes([0.64, 0.55, 0.34, 0.36])
g, t = 2 * P["xe"], P["t"]
rb = P.get("rb", t / 2)
ax2.add_patch(Rectangle((-P["Wb"], -P["Tb"]), 2 * P["Wb"], 2 * P["Tb"], fc="#f0c060", ec="#a07010", alpha=0.75))
from matplotlib.patches import Circle
for s in (1, -1):
    cx = s * (g / 2 + rb)
    ax2.add_patch(Circle((cx, 0), rb, fc="#b8c2cc", ec="k", lw=0.8))
    x0 = cx if s > 0 else cx - 15
    ax2.add_patch(Rectangle((x0, -t / 2), 15, t, fc="#b8c2cc", ec="none"))
ax2.axhline(5.0, color="r", ls="--", lw=0.8)
ax2.text(-19, 5.4, "стык корпус/крышка", fontsize=7, color="r")
ax2.set_xlim(-25, 25)
ax2.set_ylim(-10, 10)
ax2.set_aspect("equal")
ax2.set_title("Разрез горла: зазор %g мм, лапы %g мм в блоке %g × %g мм" % (g, t, 2 * P["Wb"], 2 * P["Tb"]), fontsize=9)
ax2.set_xlabel("x, мм")
ax2.set_ylabel("z, мм")
# узел ввода
ax3 = fig.add_axes([0.64, 0.07, 0.34, 0.38])
ys = np.linspace(-P["yj"] - P["Lbal"], -P["yj"], 60)
u = (ys - ys[0]) / (ys[-1] - ys[0])
xc = -ro - 1.0 + (P["cut_end"] * ro + ro + 1.0) * u ** 1.5
ax3.add_patch(Rectangle((-P["Wb"], -P["Lbk"]), 2 * P["Wb"], P["Lbk"] + 60, fc="#f0c060", ec="#a07010", alpha=0.6))
ax3.add_patch(Rectangle((-ro, -P["Lbk"]), 2 * ro, P["Lbk"] - P["yj"], fc="#e8e8e8", ec="k", lw=0.6))
ax3.fill_betweenx(ys, np.maximum(xc, -ro), ro, color="#555555", alpha=0.85, label="оплётка (после среза)")
ax3.add_patch(Rectangle((-ro, -P["Lbk"]), 2 * ro, P["Lbk"] - P["yj"] - P["Lbal"], fc="#555555", ec="k", lw=0.6))
ax3.add_patch(Rectangle((-P["ri"], -P["Lbk"]), 2 * P["ri"], P["Lbk"] - P["yj"], fc="#c05030", ec="k", lw=0.4, label="центральная жила"))
for s in (1, -1):
    x0 = P["xe"] if s > 0 else -P["xe"] - 15
    ax3.add_patch(Rectangle((x0, 0), 15, 60, fc="#b8c2cc", ec="k", lw=0.8))
xf0 = max(P["cut_end"] * ro + 0.5, P["xe"] + 1.0)
ax3.add_patch(Rectangle((xf0, -P["yj"]), ro + 2 - xf0, P["yj"], fc="#b8c2cc", ec="k", lw=0.6))
ax3.add_patch(Rectangle((-(P["xe"] + 6), -P["yj"]), P["xe"] + 5.5, P["yj"], fc="#c05030", ec="k", lw=0.6))
ax3.set_xlim(-22, 22)
ax3.set_ylim(-P["Lbal"] - 15, 25)
ax3.set_aspect("auto")
ax3.set_title("Узел ввода (вид сверху, масштаб по y сжат)", fontsize=9)
ax3.legend(fontsize=7, loc="lower right")
ax3.set_xlabel("x, мм")
ax3.set_ylabel("y, мм")
fig.savefig(r"C:\WORK\viv12kv\pics_concept.png", dpi=110)
print("сохранено")
