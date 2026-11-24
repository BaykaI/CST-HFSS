# -*- coding: utf-8 -*-
"""Рисунок ячейки: план L1/L2 (щели, линии, порты, забор, накладки) и разрез стека.
  draw_cell.py '{json параметров}' out.png [подпись]"""
import json
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell

P = dict(cell.DEFAULT)
P.update(json.loads(sys.argv[1]) if sys.argv[1] else {})
out = sys.argv[2]
G = cell.geometry(P)
X, Y = cell.P_LAT / 2, cell.DY / 2


def c(x, n=2):
    s = "%.*f" % (n, x)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",")


fig = plt.figure(figsize=(15, 7.2), dpi=140)
a1 = fig.add_axes([0.03, 0.08, 0.42, 0.82])
a2 = fig.add_axes([0.52, 0.08, 0.46, 0.82])
# --- план
a1.add_patch(Rectangle((-X, -Y), 2 * X, 2 * Y, fc="#d9a066", ec="k", lw=1, alpha=0.55))
# соседи треугольной сетки
for cx, cy in [(cell.P_LAT, 0), (-cell.P_LAT, 0), (X, 2 * Y), (-X, 2 * Y), (X, -2 * Y), (-X, -2 * Y)]:
    a1.add_patch(Circle((cx, cy), P["D2"] / 2, fc="none", ec="0.6", ls="--", lw=0.8))
r_mid = cell.P_LAT / math.sqrt(3)
a1.add_patch(Polygon(cell._hexring_pts(0, 0, r_mid), closed=True, fc="none", ec="#7a7a50", lw=P["wall"] * 4, alpha=0.35))
for (x0, x1, y0, y1) in G["slots"]:
    a1.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="white", ec="k", lw=0.8))
for i, (x0, x1, y0, y1) in enumerate(G["lines"]):
    a1.add_patch(Rectangle((min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0), fc=("#1f4e8c", "#c0392b")[(2 * i) // len(G["lines"])], ec="none"))
for i, (px, py) in enumerate(G["ports"]):
    a1.plot(px, py, "o", ms=8, mfc="yellow", mec="k")
    a1.annotate("порт %d" % (i + 1), (px, py), (px + (0.6 if px >= 0 else -3.2), py - 1.0), fontsize=9)
for k in range(int(P["nv"])):
    a = math.radians(P.get("va", 180.0 / P["nv"])) + 2 * math.pi * k / P["nv"]
    a1.add_patch(Circle((P["rv"] * math.cos(a), P["rv"] * math.sin(a)), P["dv"] / 2, fc="k"))
a1.add_patch(Circle((0, 0), P["D1"] / 2, fc="none", ec="#e07b00", lw=1.6, ls="-"))
a1.add_patch(Circle((0, 0), P["D2"] / 2, fc="none", ec="#8e44ad", lw=1.6, ls="-."))
for D, nd, nw, nn, na, col in ((P["D1"], P["nd1"], P["nw1"], P["nn1"], P["na1"], "#e07b00"),
                               (P["D2"], P["nd2"], P["nw2"], P["nn2"], P["na2"], "#8e44ad")):
    if nd > 0:
        for q in range(int(nn)):
            a1.add_patch(Polygon(cell.notch_poly(D, nd, nw, na + 360.0 * q / nn), closed=True, fc="white", ec=col, lw=1))
if P["gr"] > 0:
    from matplotlib.patches import Wedge
    r1, r2, n = P["D1"] / 2 + P["gr_gp"], P["gr_r2"], int(P["gr_n"])
    for q in range(n):
        a0 = P["gr_a0"] + 360.0 * q / n
        dg = math.degrees(P["gr_g"] / ((r1 + r2) / 2)) / 2
        a1.add_patch(Wedge((0, 0), r2, a0 + dg, a0 + 360.0 / n - dg, width=r2 - r1, fc="#e07b00", ec="none", alpha=0.45))
a1.set_xlim(-X - 1.5, X + 1.5)
a1.set_ylim(-Y - 1.5, Y + 1.5)
a1.set_aspect("equal")
a1.grid(True, color="0.9")
a1.set_xlabel("x, мм")
a1.set_ylabel("y, мм")
a1.set_title("План ячейки %s × %s мм (вариант щелей «%s»)" % (c(2 * X), c(2 * Y), {"T": "Т", "X": "крест", "XD": "крест, 4 линии"}.get(P["lay"], "Г")))
txt = ("щели L1: %s × %s мм (белые)\nлинии L2: %s мм, шлейфы A %s, B %s\nзабор: %d отв. ⌀%s на r %s\n"
       "накладки: ⌀%s (оранж.), ⌀%s (фиол.)\nсоты: шестигранник по оси стенки" %
       (c(P["Ls"]), c(P["Ws"]), c(P["wf"]), c(P["lstA"]), c(P["lstB"]), P["nv"], c(P["dv"]), c(P["rv"]), c(P["D1"]), c(P["D2"])))
a1.text(-X - 1.3, Y + 1.3, txt, fontsize=8, va="top", bbox=dict(fc="white", ec="0.7", alpha=0.9))
# --- разрез
z = 0.0
layers = [("плата ε %s (L1-L5)" % c(P["eps_b"]), P["zL5"], 0, "#2e7d4f")]
layers.append(("прокладка ε %s, t_d %s" % (c(P["eps_d"]), c(P["t_d"])), 0, P["t_d"], "#333333"))
z = P["t_d"]
layers.append(("плёнка %s" % c(P["t_f"]), z, z + P["t_f"], "#b8c8e0"))
z += P["t_f"]
z1 = z
layers.append(("соты %s (ε_эфф %s)" % (c(P["t_a"]), c(P["eps_h"])), z, z + P["t_a"], "#f3eccc"))
z += P["t_a"]
layers.append(("плёнка %s" % c(P["t_f"]), z, z + P["t_f"], "#b8c8e0"))
z += P["t_f"]
z2 = z
layers.append(("соты %s" % c(P["t_rs"]), z, z + P["t_rs"], "#f3eccc"))
z += P["t_rs"]
layers.append(("обтекатель ε %s, %s" % (c(P["eps_r"]), c(P["t_r"])), z, z + P["t_r"], "#c9c9c9"))
z += P["t_r"]
for nm, za, zb, col in layers:
    a2.add_patch(Rectangle((-X, za), 2 * X, zb - za, fc=col, ec="k", lw=0.5, alpha=0.8))
    a2.text(X + 0.3, (za + zb) / 2, nm, va="center", fontsize=8)
a2.plot([-X, X], [0, 0], color="#b87333", lw=3)
for (x0, x1, y0, y1) in G["slots"]:
    if y0 <= 0 <= y1 or True:
        pass
a2.plot([-P["D1"] / 2, P["D1"] / 2], [z1, z1], color="#e07b00", lw=4)
a2.plot([-P["D2"] / 2, P["D2"] / 2], [z2, z2], color="#8e44ad", lw=4)
a2.plot([-X, X], [P["zL2"], P["zL2"]], color="#1f4e8c", lw=1.5, ls=":")
for xv in (-P["rv"], P["rv"]):
    a2.plot([xv, xv], [P["zL5"], 0], color="k", lw=2)
a2.annotate("L1 земля со щелями, z = 0", (-X, 0), (-X + 0.2, -1.6), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
a2.annotate("L2 линии, z = %s" % c(P["zL2"]), (-2, P["zL2"]), (-X + 0.2, -2.4), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
a2.annotate("L5 дно резонатора, z = %s" % c(P["zL5"]), (-X, P["zL5"]), (-X + 0.2, -3.2), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.6))
a2.text(0, z + 0.6, "воздух %s мм, порт Флоке (TE00, TM00)" % c(P["hair"], 0), ha="center", fontsize=9)
a2.set_xlim(-X - 0.5, X + 9)
a2.set_ylim(-3.6, z + 1.6)
a2.set_xlabel("x, мм")
a2.set_ylabel("z, мм")
a2.set_title("Разрез стека (по z масштаб растянут)")
a2.grid(True, color="0.9")
fig.suptitle(sys.argv[3] if len(sys.argv) > 3 else "Ячейка Флоке элемента Starlink Mini (сетка треугольная, шаг 12,3 мм)", fontsize=12)
fig.savefig(out)
print("ok")
