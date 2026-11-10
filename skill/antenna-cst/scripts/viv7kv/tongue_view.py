# -*- coding: utf-8 -*-
"""Наглядно: язык вкладыша ПЭ вдоль щели (вариант с языком) против кантов без языка.
План горла + сечения поперёк щели. python tongue_view.py <tag_без> <tag_с_языком> <out.png>"""
import json
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle, FancyBboxPatch  # noqa: E402

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402

V, F = L.V, L.F
sys.stdout.reconfigure(encoding="utf-8")
t0, t1, out = sys.argv[1], sys.argv[2], sys.argv[3]
MET, MET_E, PE, PE_E, TG, TG_E = "#b8c4d0", "#3b4a5a", "#f3e3b5", "#9a7b2f", "#e8a25c", "#a5561b"


def load(tag):
    P = dict(F.FBASE)
    P.update(json.loads((L.ROOT / (tag + ".json")).read_text(encoding="utf-8")))
    return P


def xs(P, y):
    return float(V.xs_curve(np.array([max(float(y), 0.0)]), P)[0])


def plan(ax, P, title, xlim, ylim, full=False):
    Q = dict(P)
    Q["Lext"] = 0.0
    pr = np.array(V.arm_outline(Q))
    for sx in (1, -1):
        ax.fill(sx * pr[:, 0], pr[:, 1], color=MET, ec=MET_E, lw=0.9, zorder=1)
    if float(P.get("wl", 0)) > 0:
        xo, hl, wl, ytop = P["xc"], P["hl"], P["wl"], P["yd"] + P.get("wtop", 6.0)
        fr = [(-xo, -hl - wl), (xo, -hl - wl), (xo, ytop), (xo - wl, ytop), (xo - wl, -hl), (-xo + wl, -hl),
              (-xo + wl, ytop), (-xo, ytop), (-xo, -hl - wl)]
        ax.fill([p[0] for p in fr], [p[1] for p in fr], color=MET, ec=MET_E, lw=0.9, zorder=1)
    Wb, Lb, Lbk = P["Wb"], P["Lb"], P["Lbk"]
    ax.add_patch(Rectangle((-Wb, -Lbk), 2 * Wb, Lbk + Lb, fc=PE, ec=PE_E, lw=1.0, alpha=0.9, zorder=2))
    rs = float(P.get("rsl", 0))
    if rs > 0:
        yy = np.linspace(0, P["ysl"], 300)
        xc = V.xs_curve(yy, P) + P["t"] / 2 + 0.02
        for sx in (1, -1):
            ax.fill(np.r_[sx * (xc - rs), sx * (xc + rs)[::-1]], np.r_[yy, yy[::-1]], color=PE, ec=PE_E, lw=0.7,
                    alpha=0.75, zorder=3)
    ytg = float(P.get("ytg", 0))
    if ytg > Lb:
        tp = np.array(L.tongue_pts(P, 120))
        ax.fill(tp[:, 0], tp[:, 1], color=TG, ec=TG_E, lw=1.1, alpha=0.85, zorder=4)
    ro = P["ro"]
    ax.add_patch(Rectangle((-ro, -P["Lext"]), 2 * ro, P["Lext"] - P["yj"], fc="#555", ec="k", lw=0.6, zorder=0))
    ax.set_aspect("equal")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.2)


def section(ax, P, y, title, note=None):
    """Сечение поперёк щели (плоскость x-z) на высоте y: лист, кант, язык."""
    t, rs = P["t"], float(P.get("rsl", 0))
    x0 = xs(P, y)
    tz = float(P.get("tzg", rs or 3.5))
    ytg = float(P.get("ytg", 0))
    if P["Lb"] < y <= ytg:          # язык: пластина 2*tz, до x0 + rsl
        ax.add_patch(Rectangle((-(x0 + rs), -tz), 2 * (x0 + rs), 2 * tz, fc=TG, ec=TG_E, lw=1.1, zorder=2))
    if rs > 0 and y <= P["ysl"]:
        for sx in (1, -1):
            ax.add_patch(Circle((sx * (x0 + t / 2 + 0.02), 0), rs, fc=PE, ec=PE_E, lw=1.0, alpha=0.95, zorder=3))
    for sx in (1, -1):               # лист со скруглённой кромкой R = t/2
        ax.add_patch(FancyBboxPatch((min(sx * (x0 + t / 2), sx * 30), -t / 2), 30 - x0 - t / 2, t,
                                    boxstyle="round,pad=0,rounding_size=%g" % (t / 2 - 0.01), fc=MET, ec=MET_E,
                                    lw=1.0, zorder=4))
        ax.add_patch(Circle((sx * (x0 + t / 2), 0), t / 2, fc=MET, ec=MET_E, lw=1.0, zorder=4))
    ax.axvline(0, color="k", lw=0.4, ls=":")
    ax.set_aspect("equal")
    ax.set_xlim(-14, 14)
    ax.set_ylim(-6.5, 6.5)
    ax.set_xlabel("x, мм (поперёк щели)", fontsize=8)
    ax.set_ylabel("z, мм", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.set_title(title, fontsize=9)
    if note:
        ax.text(0, -5.8, note, ha="center", fontsize=8, color="#b00")


P0, P1 = load(t0), load(t1)
fig = plt.figure(figsize=(15, 7.4))
gs = fig.add_gridspec(2, 4, width_ratios=[1.25, 1.0, 1.0, 1.15], height_ratios=[1, 1])
axA = fig.add_subplot(gs[:, 0])
plan(axA, P1, "%s: вся антенна (язык - оранжевый)" % t1, (-P1["xg"] - 10, P1["xg"] + 10), (-P1["Lext"] - 5, P1["yh"] + 15))
axA.add_patch(Rectangle((-25, -15), 50, 125, fill=False, ec="r", lw=1.0, ls="--", zorder=6))
axB = fig.add_subplot(gs[:, 1])
plan(axB, P0, "Было: %s\nканты ⌀%g без языка" % (t0, 2 * P0["rsl"]), (-25, 25), (-15, 110))
axB.plot([0], [40.5], "o", ms=7, mfc="none", mec="r", mew=1.5, zorder=7)
axB.annotate("зазор между кантами\n0,3 мм: 2,0-3,3 кВ/мм", (0, 40.5), (3, 64), fontsize=8, color="#b00",
             arrowprops=dict(arrowstyle="->", color="#b00", lw=0.8), zorder=8)
axC = fig.add_subplot(gs[:, 2])
plan(axC, P1, "Стало: %s\nязык до y = %g мм" % (t1, P1["ytg"]), (-25, 25), (-15, 110))
axC.annotate("язык ПЭ: щель заполнена,\nкромки закрыты на %g мм" % (P1["rsl"] - P1["t"] / 2), (0, 55), (2, 80),
             fontsize=8, color=TG_E, arrowprops=dict(arrowstyle="->", color=TG_E, lw=0.8), zorder=8)
axC.text(-23, P1["Lb"] - 3, "вкладыш до y = %.0f" % P1["Lb"], fontsize=7, va="top")
axC.text(23, P1["ytg"] + 2, "конец языка", fontsize=7, ha="right", color=TG_E)
for ax in (axB, axC):
    ax.set_xlabel("x, мм", fontsize=8)
axB.set_ylabel("y, мм (вдоль щели)", fontsize=8)
axD = fig.add_subplot(gs[0, 3])
section(axD, P0, 40.5, "Было, сечение y = 40: щель %.1f мм" % (2 * xs(P0, 40.5)), "тонкий воздушный зазор - максимум поля")
axD.annotate("воздух 0,3 мм", (0, 0.6), (4.5, 5.0), fontsize=8, color="#b00",
             arrowprops=dict(arrowstyle="->", color="#b00", lw=0.8), zorder=8)
axE = fig.add_subplot(gs[1, 3])
section(axE, P1, 40.5, "Стало, y = 40: щель залита ПЭ, язык %g мм" % (2 * P1.get("tzg", P1["rsl"])))
fig.suptitle("Язык вкладыша ПЭ вдоль щели: воздух в щели макс. 2,05 (до 3,3 в допусках) -> 1,1-1,2 кВ/мм при 7 кВ",
             fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(out, dpi=115)
print("ok", out)
