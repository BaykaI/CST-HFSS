# -*- coding: utf-8 -*-
"""Рисунки для статьи (формат IEEE, ширина колонки 8,6 см, Times 8 пт, ч/б-различимые линии)."""
import json
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
OUT = r"C:\Users\koste\HFSS\reshetca2_review\paper\fig"
import os
os.makedirs(OUT, exist_ok=True)
D = json.load(open(r"C:\Users\koste\HFSS\reshetca2_review\article\data.json", encoding="utf-8"))
des = {d["key"]: d for d in D["designs"]}
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "lines.linewidth": 1.1, "legend.fontsize": 7, "legend.frameon": False,
                     "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "mathtext.fontset": "stix"})
ru = lambda s: s.replace(".", ",")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)).replace("-", "−"))
W1 = 3.38            # дюймы, ширина колонки
K = ["#000000", "#5a5a5a", "#1f4e8c", "#a33a1a"]
LS = ["-", "--", "-.", ":"]


def fmt(a):
    a.xaxis.set_major_formatter(C)
    a.yaxis.set_major_formatter(C)
    a.grid(alpha=0.25, lw=0.4)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300)
    plt.close(fig)


# ---------- рис. 1: осевые сечения излучателей
ELS = [("а", "исходный (A0)", [[2.9, -34.1, -16.5], [3.6, -16.5, 0]],
        [["cyl", 1.41, 0, -16.5, -14.08], ["cyl", 3.6, 0, -14.08, 0.4], ["cone", 3.6, 0.5, 0.4, 28.4]]),
       ("б", "E1", [[2.9, -34.1, -17.28], [3.6, -17.28, 0]],
        [["cyl", 1.115, 0, -17.28, -14.68], ["cyl", 3.6, 0, -14.68, 1.38], ["cone", 3.6, 0.5, 1.38, 29.38]]),
       ("в", "S (тонкий)", [[2.9, -34.1, 0]],
        [["cone", 0.05, 2.9, -29.0, -5.0], ["cyl", 2.9, 0, -5.0, 1.07], ["cone", 2.9, 0.5, 1.07, 29.07]])]
fig, axs = plt.subplots(1, 3, figsize=(W1, 2.15), sharey=True)
for a, (lt, nm, G, DI) in zip(axs, ELS):
    pitch_half = 4.0 if lt != "в" else 3.25
    for sgn in (1, -1):
        for R, z1, z2 in G:                                  # металл: плита вокруг отверстия
            a.add_patch(Rectangle((sgn * R if sgn > 0 else -pitch_half, z1), pitch_half - R, z2 - z1, fc="#d9d9d9", ec="k", lw=0.5, hatch="////"))
    for kind, r1, r2, z1, z2 in DI:
        pts = [(-r1, z1), (r1, z1), (r2 if kind == "cone" else r1, z2), (-(r2 if kind == "cone" else r1), z2)]
        a.add_patch(Polygon(pts, closed=True, fc="#9fb8d6", ec="k", lw=0.5))
    a.plot([-pitch_half, pitch_half], [0, 0], "k", lw=0.6)
    a.annotate("", xy=(G[0][0], -33), xytext=(-G[0][0], -33), arrowprops=dict(arrowstyle="<->", lw=0.5))
    a.text(0, -31.5, "Ø5,8", ha="center", fontsize=6.5)
    a.set_xlim(-pitch_half - 0.3, pitch_half + 0.3)
    a.set_ylim(-35, 31)
    a.set_aspect("equal")
    a.set_title("%s) %s" % (lt, nm), fontsize=7.5)
    a.set_xticks([])
    a.yaxis.set_major_formatter(C)
    for s in ("top", "right", "bottom"):
        a.spines[s].set_visible(False)
axs[0].set_ylabel("z, мм")
fig.tight_layout(w_pad=0.2)
save(fig, "fig1_elements.png")

# ---------- рис. 2: КСВН одиночных элементов
fig, a = plt.subplots(figsize=(W1, 1.9))
a.axvspan(33, 35, color="#ececec", lw=0)
for e, k, ls, lab in zip(D["elements"], K, LS, ("исходный", "E1", "S")):
    a.plot(e["f"], e["v"], color=k, ls=ls, label=lab)
a.set_xlim(32, 35)
a.set_ylim(1, 1.6)
a.set_xlabel("Частота, ГГц")
a.set_ylabel("КСВН")
fmt(a)
a.legend(loc="upper left", ncol=3)
fig.tight_layout()
save(fig, "fig2_vswr_elem.png")

# ---------- рис. 3: расстановки
order = ["A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4"]
fig, axs = plt.subplots(2, 4, figsize=(W1, 1.95))
for a, k in zip(axs.flat, order):
    d = des[k]
    rr = 3.85 if d["pitch"] == 8 else 3.15
    fw, fh = d["footprint"]
    a.add_patch(Rectangle((-fw / 2, -fh / 2), fw, fh, fc="none", ec="#777", lw=0.4, ls="--"))
    for x, y, am in d["layout"]:
        a.add_patch(Circle((x, y), rr, fc=plt.cm.Greys(0.25 + 0.65 * am), ec="k", lw=0.3))
    a.set_xlim(-25, 25)
    a.set_ylim(-25, 25)
    a.set_aspect("equal")
    a.axis("off")
    a.set_title("%s: N = %d, %s мм" % (k, d["N"], ru("%.1f" % fw)), fontsize=6.3, pad=2)
fig.tight_layout(pad=0.3, h_pad=0.4, w_pad=0.2)
save(fig, "fig3_layouts.png")

# ---------- рис. 4: площадь раскрыва — КНД
fig, a = plt.subplots(figsize=(W1, 2.2))
lam = 299.792458 / 34
A = np.linspace(8, 25, 60)
a.plot(A, 10 * np.log10(4 * np.pi * A * 100 / lam ** 2), "k:", lw=0.8, label="предел 4πS/λ²")
mk = {"ref": ("*", "k"), "A": ("o", "k"), "B": ("s", "#1f4e8c")}
done = set()
for k in ["ref"] + order:
    d = des[k]
    Ar = d["footprint"][0] * d["footprint"][1] / 100
    Dv = np.mean([d["cases"]["bs"]["f"][f]["D"] for f in ("33", "34", "35")])
    g = "ref" if k == "ref" else d["group"]
    m, c = mk[g]
    lab = {"ref": "A0 (исходная)", "A": "группа A (8 мм)", "B": "группа B (6,5 мм)"}[g]
    a.plot(Ar, Dv, m, color=c, ms=7 if m == "*" else 4.5, mfc=c if g != "A" else "white", label=lab if g not in done else None, zorder=6 if g == "ref" else 3)
    done.add(g)
    off = {"B4": (-13, -8), "A3": (5, -4), "A1": (-14, -10), "ref": (5, 2)}.get(k, (4, -2))
    a.annotate("A0" if k == "ref" else k, (Ar, Dv), textcoords="offset points", xytext=off, fontsize=6.5)
a.set_xlim(8, 25)
a.set_ylim(19, 26)
a.set_xlabel("Площадь раскрыва, см²")
a.set_ylabel("КНД, дБи")
fmt(a)
a.legend(loc="lower right", ncol=2, columnspacing=0.8, handletextpad=0.4)
fig.tight_layout()
save(fig, "fig4_area_D.png")

# ---------- рис. 5: сечения ДН при 20° в H-плоскости, 34 ГГц
fig, a = plt.subplots(figsize=(W1, 2.15))
x = np.array(D["x"])
for k, col, ls, lab in (("ref", K[0], "-", "A0"), ("A4", K[3], "--", "A4"), ("B3", K[2], "-", "B3"), ("B3s", K[1], "-.", "B3, стержень 16 мм")):
    y = np.array(des[k]["cases"]["H20"]["f"]["34"]["cut"])
    a.plot(x, y - y.max(), color=col, ls=ls, lw=1.0 if k != "B3" else 1.2, label=lab)
a.axvline(20, color="#999", lw=0.5, ls=":")
a.set_xlim(-90, 90)
a.set_ylim(-30, 1)
a.set_xticks(range(-90, 91, 30))
a.set_xlabel("θ, град (плоскость φ = 0°)")
a.set_ylabel("Нормированная ДН, дБ")
fmt(a)
a.legend(loc="lower center", ncol=2, bbox_to_anchor=(0.5, 1.0), handlelength=2.2, columnspacing=1.0)
fig.tight_layout()
save(fig, "fig5_cut_H20.png")

# ---------- рис. 6: худший УБЛ по направлениям луча
keys = ["ref"] + order
cases = [("bs", "нормаль"), ("E20", "20° E"), ("H20", "20° H"), ("D20", "20°+20°")]
fig, a = plt.subplots(figsize=(W1, 2.1))
w = 0.2
hat = ["", "////", "....", "xxxx"]
for i, (c, nm) in enumerate(cases):
    vals = [max(des[k]["cases"][c]["f"][f]["sll"] for f in ("33", "34", "35")) for k in keys]
    xs = np.arange(len(keys)) + (i - 1.5) * w
    a.bar(xs, np.array(vals) + 25, bottom=-25, width=w, color="white" if i else "#bdbdbd", edgecolor="k", lw=0.4, hatch=hat[i], label=nm)
a.axhline(-13, color="k", lw=0.5, ls="--")
a.set_xticks(range(len(keys)))
a.set_xticklabels(["A0"] + order)
a.set_ylim(-25, -5)
a.set_ylabel("Худший УБЛ 33–35 ГГц, дБ")
fmt(a)
a.xaxis.set_major_formatter(plt.NullFormatter()) if False else None
a.set_xticklabels(["A0"] + order)
a.legend(loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.13), handlelength=1.4, columnspacing=0.8)
fig.tight_layout()
save(fig, "fig6_sll_bars.png")

# ---------- рис. 7: активный КСВН по нормали
fig, a = plt.subplots(figsize=(W1, 1.95))
a.axvspan(33, 35, color="#ececec", lw=0)
for k, col, ls, lab in (("ref", K[0], "-", "A0"), ("A3", K[3], "--", "A3"), ("B3", K[2], "-.", "B3")):
    c = des[k]["cases"]["bs"]["vswr_curves"]
    for j, row in enumerate(c["v"]):
        a.plot(c["f"], row, color=col, ls=ls, lw=0.7, label=lab if j == 0 else None)
a.set_xlim(32, 35)
a.set_ylim(1, 1.8)
a.set_xlabel("Частота, ГГц")
a.set_ylabel("Активный КСВН")
fmt(a)
a.legend(loc="lower center", ncol=3, bbox_to_anchor=(0.5, 1.0), handlelength=2.2)
fig.tight_layout()
save(fig, "fig7_vswr_array.png")
print("ok")
