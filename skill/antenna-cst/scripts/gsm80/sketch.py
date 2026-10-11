# -*- coding: utf-8 -*-
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle, Circle

sys.path.insert(0, r"C:\WORK\gsm80")
import gsm80lib as gl

R = gl.ROOT / "runs"
TAG = sys.argv[1] if len(sys.argv) > 1 else "d_W70_Ld62"
P = json.loads((R / TAG / "metrics.json").read_text(encoding="utf-8"))["params"]
g = lambda k: float(P[k])
Wt, Wb, Hs, hg, wl, zt, Ld, xh, wh, Lh, G = (g(k) for k in ("Wt", "Wb", "H_s", "h_gap", "w_l", "z_top", "L_d", "x_h", "w_h", "L_h", "G"))
zs = hg + Hs
CU, FR = "#c8792e", "#e3edd3"


def dim(ax, p1, p2, off, text, vertical=False, fs=8):
    (x1, y1), (x2, y2) = p1, p2
    if vertical:
        xo = x1 + off
        ax.annotate("", (xo, y1), (xo, y2), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.plot([x1, xo], [y1, y1], "k-", lw=0.4); ax.plot([x2, xo], [y2, y2], "k-", lw=0.4)
        ax.text(xo + (0.8 if off > 0 else -0.8), (y1 + y2) / 2, text, rotation=90, va="center",
                ha="left" if off > 0 else "right", fontsize=fs)
    else:
        yo = y1 + off
        ax.annotate("", (x1, yo), (x2, yo), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.plot([x1, x1], [y1, yo], "k-", lw=0.4); ax.plot([x2, x2], [y2, yo], "k-", lw=0.4)
        ax.text((x1 + x2) / 2, yo + (0.6 if off > 0 else -0.6), text, ha="center",
                va="bottom" if off > 0 else "top", fontsize=fs)


fig = plt.figure(figsize=(15, 8.5))
# --- вид спереди на плату излучателя
ax = fig.add_axes([0.02, 0.06, 0.46, 0.86])
bw = Wt + 4
ax.add_patch(Rectangle((-G / 2, -1.5), G, 1.5, fc="#999", ec="k", lw=0.6))
ax.text(-G / 2 + 1, -11, "земля %g×%g (плата FR4 1,5, медь сверху)" % (G, G), fontsize=8, va="top")
ax.add_patch(Rectangle((-bw / 2, 0), bw, zt + 2, fc=FR, ec="k", lw=1))
ax.add_patch(Polygon([(-Wb / 2, hg), (Wb / 2, hg), (Wt / 2, zs), (-Wt / 2, zs)], fc=CU, ec="k", lw=0.6))
ax.add_patch(Rectangle((xh - wh / 2, zs), wh, Lh, fc=CU, ec="k", lw=0.6))
ax.add_patch(Rectangle((-Wt / 2, zs), wl, zt - zs, fc=CU, ec="k", lw=0.6))
ax.add_patch(Rectangle((-Wt / 2, zt - wl), Wt, wl, fc=CU, ec="k", lw=0.6))
ax.add_patch(Rectangle((Wt / 2 - wl, zt - Ld), wl, Ld, fc=CU, ec="k", lw=0.6))
ax.add_patch(Rectangle((-0.8, -8), 1.6, 8 + hg, fc="#777", ec="k", lw=0.4))
ax.text(2.5, -5.5, "SMA снизу, жила к ножке", fontsize=8)
dim(ax, (-bw / 2, zt + 2), (bw / 2, zt + 2), 3.5, "плата %.0f" % bw)
dim(ax, (-Wt / 2, zt), (Wt / 2, zt), 1.2, "")
ax.text(0, zt + 1.6, "%.0f" % Wt, ha="center", fontsize=8, va="bottom")
dim(ax, (-bw / 2, 0), (-bw / 2, zt + 2), -4, "высота %.0f" % (zt + 2), vertical=True)
dim(ax, (-Wb / 2, hg), (Wb / 2, hg), 4.5, "низ ножки %.0f" % Wb)
dim(ax, (Wt / 2 + 2, hg), (Wt / 2 + 2, zs), 3, "ножка %.0f" % Hs, vertical=True)
dim(ax, (Wt / 2 + 2, zt - Ld), (Wt / 2 + 2, zt), 9, "загиб %.0f" % Ld, vertical=True)
dim(ax, (xh + wh / 2, zs), (xh + wh / 2, zs + Lh), 2.5, "%.0f" % Lh, vertical=True)
dim(ax, (0, zs + Lh + 4), (xh, zs + Lh + 4), 2, "%.0f" % xh)
ax.text(xh, zs + Lh / 2, "ветвь\n1800", ha="center", va="center", fontsize=7, rotation=90)
ax.text(-Wt / 2 + wl + 2, (zs + zt) / 2, "ветвь 900 (петля)", fontsize=8, rotation=90, va="center")
ax.text(-Wt / 2 + wl + 8, zt - wl - 3, "полоски %.0f мм" % wl, fontsize=8, va="top")
ax.set_xlim(-G / 2 - 6, G / 2 + 6); ax.set_ylim(-16, zt + 12); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Плата излучателя FR4 1,0 мм, медь одна сторона (вид спереди), мм", fontsize=10)
# --- КСВН
a = fig.add_axes([0.55, 0.22, 0.43, 0.66])
for tag, col, lab in (("d_W70_Ld62", "#2a6fdb", "итог сейчас: ширина 70, загиб 62"),
                      ("d_W60_Ld60", "#e8871e", "ширина 60, загиб 60"),
                      ("c_W60_Ld60", "#999999", "то же со связанным питанием")):
    d = np.load(R / tag / "s11.npz"); gg = np.abs(d["s11"]); v = (1 + gg) / (1 - np.minimum(gg, 0.999))
    a.plot(d["f"] * 1000, v, color=col, lw=2.2 if tag == TAG else 1.2, label=lab)
for lo, hi in ((880, 960), (1710, 1880)):
    a.axvspan(lo, hi, color="#dddddd", alpha=0.6, lw=0)
a.axhline(2, color="#c0392b", ls="--", lw=1); a.text(610, 2.05, "КСВН 2", color="#c0392b", fontsize=9)
a.text(920, 5.6, "B8\n880–960", ha="center", fontsize=9); a.text(1795, 5.6, "B3\n1710–1880", ha="center", fontsize=9)
a.set_xlim(600, 2600); a.set_ylim(1, 6); a.grid(alpha=0.3); a.set_xlabel("Частота, МГц"); a.set_ylabel("КСВН")
a.legend(fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False); a.set_title("КСВН (CST, грубая сетка, модель с SMA)", fontsize=10)
fig.savefig(gl.ROOT / "sketch_vswr.png", dpi=110)
print("ok")
