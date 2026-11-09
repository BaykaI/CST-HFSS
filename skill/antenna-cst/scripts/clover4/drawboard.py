"""Рисунок платы 200×200 с четырьмя клеверами в осях ПЛАТЫ (расчёт ведётся в осях, повёрнутых на 45°):
верхний слой, нижний слой и трасса кабелей RG405 (вдоль лепестка X-, точка ухода вниз).
python drawboard.py n3_A1.json n3_A2.json n3_A3.json n3_A4.json out.png"""
import sys, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from draw import shapes, rot

POS45 = {1: (-70.7107, 0.0), 2: (70.7107, 0.0), 3: (0.0, 70.7107), 4: (0.0, -70.7107)}
ROTK = {1: 0.0, 2: 180.0, 3: -90.0, 4: 90.0}
NAMES = {1: "А1 1150–1300", 2: "А2 1550–1610", 3: "А3 2300–2500", 4: "А4 5000–5200"}
files = sys.argv[1:5]; out = sys.argv[5]
B = -45.0   # из осей расчёта в оси платы


def to_board(pts, c):
    return rot(pts + np.array(c), B)


fig, axs = plt.subplots(1, 2, figsize=(15, 7.6))
for ax, layer, nm, col in ((axs[0], 0, "Верхний слой (жила) — вид сверху", "#c8902a"),
                           (axs[1], 1, "Нижний слой (оплётка) и кабели RG405 — вид сверху сквозь плату", "#2a6ec8")):
    ax.add_patch(plt.Rectangle((-100, -100), 200, 200, fc="#cfe3c0", ec="k"))
    for x in (-100, 0, 100):
        ax.plot([x, x], [-100, 100], "k--", lw=0.4); ax.plot([-100, 100], [x, x], "k--", lw=0.4)
    for k, fn in zip((1, 2, 3, 4), files):
        P = json.load(open(fn))
        P["rot"] = ROTK[k]
        top, bot = shapes(P)
        for s in (top if layer == 0 else bot):
            q = to_board(s, POS45[k])
            ax.fill(q[:, 0], q[:, 1], fc=col, ec="k", lw=0.4)
        t = np.linspace(0, 2 * np.pi, 60)
        pad = to_board(np.c_[P["rtop" if layer == 0 else "rpad"] * np.cos(t), P["rtop" if layer == 0 else "rpad"] * np.sin(t)], POS45[k])
        ax.fill(pad[:, 0], pad[:, 1], fc=col, ec="k", lw=0.4)
        c = to_board(np.zeros((1, 2)), POS45[k])[0]
        a = math.radians(ROTK[k] + 180)
        dc = P["dcab"] if float(P.get("dtip", 0)) <= 0 else P["rr"] + P["Lx"] + P["dtip"]
        e = to_board(np.array([[dc * math.cos(a), dc * math.sin(a)]]), POS45[k])[0]
        if layer == 1:
            ax.plot([c[0], e[0]], [c[1], e[1]], color="#555", lw=4, alpha=0.8, solid_capstyle="round")
            ax.plot(e[0], e[1], "o", ms=9, mfc="#555", mec="k")
            ax.annotate("кабель вниз", e, xytext=(6, 6), textcoords="offset points", fontsize=8)
        ax.plot(c[0], c[1], "r+", ms=10)
        ax.text(c[0], c[1] - 9 if c[1] > 0 else c[1] + 6, NAMES[k], ha="center", fontsize=9, weight="bold")
    ax.set_aspect("equal"); ax.set_xlim(-105, 105); ax.set_ylim(-105, 105); ax.set_title(nm)
    ax.set_xlabel("x, мм"); ax.set_ylabel("y, мм"); ax.grid(alpha=0.2)
fig.suptitle("Плата 200×200 FR-4 1,5 мм: четыре клевера RHCP; RG405 припаян вдоль нижнего лепестка X- каждой антенны")
fig.tight_layout(); fig.savefig(out, dpi=110)
print("ok", out)
