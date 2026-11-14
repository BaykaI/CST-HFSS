# -*- coding: utf-8 -*-
"""Рисунки статьи, версия 2 (полная матрица): формат IEEE, колонка 8,6 см, Times 8 пт. -> paper\\fig2\\*.png"""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle, Circle  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

BASE = r"C:\WORK\reshetca2"
OUT = os.path.join(BASE, "paper", "fig2")
os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(BASE, "article", "data2.json"), encoding="utf-8"))
des = {d["key"]: d for d in D["designs"]}
el = {e["key"]: e for e in D["elements"]}
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "lines.linewidth": 1.1, "legend.fontsize": 7, "legend.frameon": False,
                     "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "mathtext.fontset": "stix"})
ru = lambda s: s.replace(".", ",").replace("-", "−")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
W1 = 3.38
K = ["#000000", "#1f4e8c", "#a33a1a", "#5a5a5a"]
LS = ["-", "--", "-.", ":"]
FR = ("33", "34", "35")
GR = ["A", "C", "B", "C′", "B′"]
GRS = {"A": "8 мм, ГП", "C": "8 мм, Т", "B": "6,5 мм, Т", "C′": "8 мм, ТУ", "B′": "6,5 мм, ТУ"}
LAYN = {"1": "крест", "2": "5×5 без углов", "3": "5×5", "4": "6×6 без углов", "5": "6×6", "6": "крест, cos²"}


def fmt(a):
    a.xaxis.set_major_formatter(C)
    a.yaxis.set_major_formatter(C)
    a.grid(alpha=0.25, lw=0.4)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300)
    plt.close(fig)


def worst(k, cases=("bs", "E20", "H20", "D20")):
    d = des.get(k)
    if not d or not all(c in d["cases"] for c in cases):
        return np.nan
    return max(d["cases"][c]["f"][f]["sll"] for c in cases for f in FR)


# ---------- рис. 1: осевые сечения излучателей
S_DI = [["cone", 0.05, 2.9, -29.0, -5.0], ["cyl", 2.9, 0, -5.0, 1.07]]
ELS = [("а", "Г", [[2.9, -34.1, -16.5], [3.6, -16.5, 0]], [["cyl", 1.41, 0, -16.5, -14.08], ["cyl", 3.6, 0, -14.08, 0.4], ["cone", 3.6, 0.5, 0.4, 28.4]], 4.0),
       ("б", "ГП", [[2.9, -34.1, -17.28], [3.6, -17.28, 0]], [["cyl", 1.115, 0, -17.28, -14.68], ["cyl", 3.6, 0, -14.68, 1.38], ["cone", 3.6, 0.5, 1.38, 29.38]], 4.0),
       ("в", "Т", [[2.9, -34.1, 0]], S_DI + [["cone", 2.9, 0.5, 1.07, 29.07]], 3.25),
       ("г", "ТУ", [[2.9, -34.1, 0]], S_DI + [["cone", 2.9, 1.0, 1.07, 17.07]], 3.25)]
fig, axs = plt.subplots(1, 4, figsize=(W1, 2.15), sharey=True)
for a, (lt, nm, G, DI, ph) in zip(axs, ELS):
    for sgn in (1, -1):
        for R, z1, z2 in G:
            a.add_patch(Rectangle((R if sgn > 0 else -ph, z1), ph - R, z2 - z1, fc="#d9d9d9", ec="k", lw=0.5, hatch="////"))
    for kind, r1, r2, z1, z2 in DI:
        r2_ = r2 if kind == "cone" else r1
        a.add_patch(Polygon([(-r1, z1), (r1, z1), (r2_, z2), (-r2_, z2)], closed=True, fc="#9fb8d6", ec="k", lw=0.5))
    a.plot([-ph, ph], [0, 0], "k", lw=0.6)
    a.set_xlim(-ph - 0.3, ph + 0.3)
    a.set_ylim(-35, 31)
    a.set_aspect("equal")
    a.set_title("%s) %s" % (lt, nm), fontsize=7.5)
    a.set_xticks([])
    a.yaxis.set_major_formatter(C)
    for s in ("top", "right", "bottom"):
        a.spines[s].set_visible(False)
axs[0].set_ylabel("z, мм")
fig.tight_layout(w_pad=0.1)
save(fig, "fig1_elements.png")

# ---------- рис. 2: одиночные излучатели - КСВН и ДН в плоскостях H и E на 35 ГГц
fig, (a, b, c) = plt.subplots(3, 1, figsize=(W1, 5.1), gridspec_kw={"height_ratios": [1, 1.1, 1.1]})
a.axvspan(33, 35, color="#ececec", lw=0)
for (k, lab), col, ls in zip((("orig", "Г"), ("E1", "ГП"), ("S", "Т"), ("S16", "ТУ")), K, LS):
    if k in el:
        a.plot(el[k]["f"], el[k]["v"], color=col, ls=ls, label=lab)
a.set_xlim(32, 35)
a.set_ylim(1, 1.6)
a.set_xlabel("Частота, ГГц")
a.set_ylabel("КСВН")
fmt(a)
a.legend(loc="upper left", ncol=4, handlelength=2.0, columnspacing=0.8)
a.text(0.99, 0.92, "а", transform=a.transAxes, ha="right", fontsize=8)
x = np.array(D["x"])
for ax, pl, lt in ((b, "H", "б"), (c, "E", "в")):
    for (k, lab), col, ls in zip((("E1", "ГП"), ("S", "Т"), ("S16", "ТУ")), K[:1] + K[1:3], LS):
        if k in el:
            y = np.array(el[k]["cuts"]["35"][pl])
            ax.plot(x, y - y.max(), color=col, ls=ls, label=lab)
    ax.axhline(-3, color="#999", lw=0.5, ls=":")
    ax.set_xlim(-90, 90)
    ax.set_ylim(-35, 1)
    ax.set_xticks(range(-90, 91, 30))
    ax.set_xlabel("θ, град (плоскость %s, φ = %s°), 35 ГГц" % (pl, "0" if pl == "H" else "90"))
    ax.set_ylabel("ДН элемента, дБ")
    fmt(ax)
    ax.legend(loc="upper right", handlelength=2.0)
    ax.text(0.01, 0.92, lt, transform=ax.transAxes, ha="left", fontsize=8)
fig.tight_layout(h_pad=0.6)
save(fig, "fig2_elements_vswr_pattern.png")

# ---------- рис. 3: расстановки (шаг 8 и 6,5 мм)
fig, axs = plt.subplots(2, 5, figsize=(W1, 1.85))
for row, g in enumerate(("A", "B")):
    for a, lk in zip(axs[row], "12345"):
        d = des.get(g + lk)
        a.axis("off")
        if not d:
            continue
        rr = 3.85 if d["pitch"] == 8 else 3.15
        fw, fh = d["footprint"]
        a.add_patch(Rectangle((-fw / 2, -fh / 2), fw, fh, fc="none", ec="#777", lw=0.4, ls="--"))
        for xx, yy, am in d["layout"]:
            a.add_patch(Circle((xx, yy), rr, fc=plt.cm.Greys(0.25 + 0.65 * am), ec="k", lw=0.25))
        a.set_xlim(-26, 26)
        a.set_ylim(-26, 26)
        a.set_aspect("equal")
        ttl = "%s: N = %d" % (lk, d["N"]) if row == 0 else "%s мм" % ru("%.1f" % fw)
        a.set_title(ttl, fontsize=6, pad=1)
fig.tight_layout(pad=0.25, h_pad=0.3, w_pad=0.1, rect=(0.05, 0, 1, 1))
fig.text(0.012, 0.72, "8 мм", fontsize=6.5, rotation=90, va="center", ha="center")
fig.text(0.012, 0.27, "6,5 мм", fontsize=6.5, rotation=90, va="center", ha="center")
save(fig, "fig3_layouts.png")

# ---------- рис. 4: площадь раскрыва - КНД
fig, a = plt.subplots(figsize=(W1, 2.25))
lam = 299.792458 / 34
A_ = np.linspace(8, 25, 60)
a.plot(A_, 10 * np.log10(4 * np.pi * A_ * 100 / lam ** 2), "k:", lw=0.8, label="4πS/λ²")
MK = {"A0": ("*", "k", "k"), "A": ("o", "k", "white"), "C": ("D", "#a33a1a", "white"), "B": ("s", "#1f4e8c", "#1f4e8c"),
      "C′": ("D", "#a33a1a", "#a33a1a"), "B′": ("s", "#1f4e8c", "white")}
for g in ["A0"] + GR:
    pts = [(d["footprint"][0] * d["footprint"][1] / 100, np.mean([d["cases"]["bs"]["f"][f]["D"] for f in FR]))
           for d in D["designs"] if d["group"] == g and d["lay"] != "6"]
    if pts:
        m, c, fc = MK[g]
        a.plot(*zip(*pts), m, color=c, mfc=fc, ms=7 if m == "*" else 4, lw=0, label=GRS[g] if g != "A0" else "крест (8 мм, Г)")
a.set_xlim(8, 25)
a.set_ylim(19.5, 26)
a.set_xlabel("Площадь раскрыва, см²")
a.set_ylabel("КНД по нормали, дБи")
fmt(a)
a.legend(loc="upper left", ncol=2, columnspacing=0.6, handletextpad=0.3, fontsize=6.3)
fig.tight_layout()
save(fig, "fig4_area_D.png")

# ---------- рис. 5: сечения ДН при 20° в плоскости H, 34 ГГц - одна расстановка 5×5, три сочетания
fig, a = plt.subplots(figsize=(W1, 2.15))
x = np.array(D["x"])
for (k, lab), col, ls in zip((("A3", "8 мм, ГП"), ("C3", "8 мм, Т"), ("B3", "6,5 мм, Т")), K, ("-", "--", "-.")):
    y = np.array(des[k]["cases"]["H20"]["f"]["34"]["cut"])
    a.plot(x, y - y.max(), color=col, ls=ls, label=lab)
a.axvline(20, color="#999", lw=0.5, ls=":")
a.set_xlim(-90, 90)
a.set_ylim(-30, 1)
a.set_xticks(range(-90, 91, 30))
a.set_xlabel("θ, град (плоскость φ = 0°)")
a.set_ylabel("Нормированная ДН, дБ")
fmt(a)
a.legend(loc="lower center", ncol=3, bbox_to_anchor=(0.5, 1.0), handlelength=2.0, columnspacing=0.8)
fig.tight_layout()
save(fig, "fig5_cut_H20.png")

# ---------- рис. 6: матрица - КНД по нормали и худший УБЛ по всем направлениям луча
fig, axs = plt.subplots(1, 2, figsize=(W1, 2.1), sharey=True)
for ai, (a, ttl) in enumerate(zip(axs, ("КНД по нормали, дБи", "Худший УБЛ, дБ"))):
    M = np.full((5, len(GR)), np.nan)
    for i, lk in enumerate("12345"):
        for j, g in enumerate(GR):
            d = des.get(g + lk)
            if d and ai == 0 and "bs" in d["cases"]:
                M[i, j] = np.mean([d["cases"]["bs"]["f"][f]["D"] for f in FR])
            elif d and ai == 1:
                M[i, j] = worst(g + lk)
    a.imshow(M, cmap="Greys" if ai == 0 else "Greys_r", vmin=(19 if ai == 0 else -16), vmax=(27 if ai == 0 else -4), aspect="auto")
    for i in range(5):
        for j in range(len(GR)):
            v = M[i, j]
            dark = (ai == 0 and v > 24) or (ai == 1 and v < -12.5)
            a.text(j, i, "—" if np.isnan(v) else ru("%.1f" % v), ha="center", va="center", fontsize=6.3, color="w" if dark and not np.isnan(v) else "k")
    a.set_xticks(range(len(GR)))
    a.set_xticklabels([GRS[g].replace(", ", chr(10)) for g in GR], fontsize=6)
    a.set_yticks(range(5))
    a.set_yticklabels([LAYN[k] for k in "12345"], fontsize=6.5)
    a.set_title(ttl, fontsize=7.5)
    a.tick_params(length=0)
fig.tight_layout(w_pad=0.4)
save(fig, "fig6_matrix.png")

# ---------- рис. 7: активный КСВН по нормали
fig, a = plt.subplots(figsize=(W1, 1.95))
a.axvspan(33, 35, color="#ececec", lw=0)
for (k, lab), col, ls in zip((("A0", "крест (8 мм, Г)"), ("A3", "5×5 (8 мм, ГП)"), ("C3", "5×5 (8 мм, Т)"), ("B4", "6×6 без углов (6,5 мм, Т)")), K, LS):
    c = des[k]["cases"]["bs"]["vswr_curves"]
    for j, row in enumerate(c["v"]):
        a.plot(c["f"], row, color=col, ls=ls, lw=0.7, label=lab if j == 0 else None)
a.set_xlim(32, 35)
a.set_ylim(1, 1.8)
a.set_xlabel("Частота, ГГц")
a.set_ylabel("Активный КСВН")
fmt(a)
a.legend(loc="lower center", ncol=2, bbox_to_anchor=(0.5, 1.0), handlelength=2.2, fontsize=6.5, columnspacing=1.0)
fig.tight_layout()
save(fig, "fig7_vswr_array.png")

# ---------- рис. 8: закон (1) с пьедесталом p = 0…1 - полноволновой расчёт (итог/verify_results.json)
IT = os.path.join(BASE, "итог")
VR = json.load(open(os.path.join(IT, "verify_results.json"), encoding="utf-8"))
VL, VW = VR["laws"], VR["wide"]
PT = ["p%02d" % i for i in range(10)] + ["uni"]
fig, axs = plt.subplots(1, 2, figsize=(W1, 2.2))
STY = (("C3", "5×5 (8 мм, Т)", K[2], "-", "D"), ("C5", "6×6 (8 мм, Т)", K[2], "--", "D"), ("B3", "5×5 (6,5 мм, Т)", K[1], "-", "s"),
       ("B4", "6×6 без углов (6,5 мм, Т)", K[1], "--", "s"), ("A3", "5×5 (8 мм, ГП)", "k", "-", "o"), ("C1", "крест (8 мм, Т)", "#2a7f62", "-", "v"),
       ("A1", "крест (8 мм, ГП)", "#2a7f62", "--", "v"))
for ai, (a, ttl) in enumerate(zip(axs, ("а) КНД по нормали, дБи", "б) худший УБЛ, дБ"))):
    for k, lab, col, ls, mk in STY:
        a.plot([i / 10 for i in range(11)], [VL[k][tg]["Dbs" if ai == 0 else "worst"] for tg in PT], ls, color=col, marker=mk, ms=2.5,
               mfc="white" if ls == "--" else col, mew=0.6, lw=0.9, label=lab)
    for pv in (0.4, 0.5):
        a.axvline(pv, color="#999", lw=0.5, ls=":")
    a.set_xlim(-0.02, 1.02)
    a.set_xlabel("Пьедестал p")
    a.set_title(ttl, fontsize=7.5)
    fmt(a)
axs[1].set_ylim(-13, -5)
h, l_ = axs[0].get_legend_handles_labels()
fig.legend(h, l_, loc="lower center", ncol=2, fontsize=6.0, handlelength=2.0, columnspacing=1.2, bbox_to_anchor=(0.5, 0.0))
fig.tight_layout(rect=(0, 0.27, 1, 1), w_pad=0.6)
save(fig, "fig8_pedestal.png")
print("рис. 8 ok")

# ---------- рис. 9: расширение луча - полноволновой расчёт
W3 = json.load(open(os.path.join(IT, "wide3_summary.json"), encoding="utf-8"))
WS = json.load(open(os.path.join(IT, "wide_summary.json"), encoding="utf-8"))


def wbest(k, tags, rip=2.55, sll=-9.45):
    c = [VW[k][x] for x in tags if x in VW[k] and VW[k][x]["dip"] < 0.01 and VW[k][x]["ripple"] <= rip and VW[k][x]["sll2"] <= sll]
    return max(c, key=lambda r: r["W"])


WB = {k: {"amp": wbest(k, ["w1_amp"]), "phase": wbest(k, ["w1_phase", "w2_phase", "w3_phase", "w4_phase"]),
          "both": wbest(k, ["w1_both", "w2_both", "w3_both", "w4_both", "w5_both"])} for k in ("C3", "B4", "C1")}
mid = VW["C3"]["w4_both"] if VW["C3"]["w4_both"]["W"] >= VW["C3"]["w1_both"]["W"] else VW["C3"]["w1_both"]
fig = plt.figure(figsize=(W1, 4.7))
gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 0.8], hspace=0.55, wspace=0.42)
a = fig.add_subplot(gs[0, 0])
Dg = np.linspace(7, 25, 80)
a.plot(Dg, np.sqrt(41253 / 10 ** (Dg / 10)), ":", color="k", lw=0.8, label="(11)")
fr = sorted([(VW["C3"]["wd%d_both" % d]["D0"], VW["C3"]["wd%d_both" % d]["W"]) for d in (16, 18, 20, 22)] + [(mid["D0"], mid["W"]), (WB["C3"]["both"]["D0"], WB["C3"]["both"]["W"])])
a.plot([f[0] for f in fr], [f[1] for f in fr], "D-", color=K[2], ms=3.5, lw=1.0, label="амплитуды и фазы")
for m, mk, col, lab in (("amp", "o", K[1], "только амплитуды"), ("phase", "s", "#2a7f62", "только фазы")):
    b = WB["C3"][m]
    a.plot(b["D0"], b["W"], mk, color=col, ms=4, label=lab)
for k, mk, lab in (("B4", "^", "6×6 без углов (6,5 мм, Т)"), ("C1", "v", "крест (8 мм, Т)")):
    a.plot(WB[k]["both"]["D0"], WB[k]["both"]["W"], mk, color=K[2], ms=5, label=lab + ", амплитуды и фазы")
a.plot(VL["C3"]["uni"]["D0"], VL["C3"]["uni"]["W"], "*", color="k", ms=6, label="равномерное")
for k, mk, lab in (("C3", "P", "один излучатель (8 мм)"), ("B4", "X", "один излучатель (6,5 мм)")):
    a.plot(W3[k]["elem"]["D0"], W3[k]["elem"]["W"], mk, color="#8a8a8a", ms=5, label=lab)
a.set_xlabel("КНД по нормали, дБи")
a.set_ylabel("W, град")
a.set_xlim(6.5, 25.5)
a.set_ylim(0, 85)
fmt(a)
b_ = fig.add_subplot(gs[0, 1])
x = np.array(VL["C3"]["uni"]["cuts34"]["x"])
ce = WS["C3"]["cuts"]
for c, lab, col, ls in ((VL["C3"]["uni"]["cuts34"], "5×5, равномерное", "k", "-"), (mid["cuts34"], "5×5, %.0f°" % mid["W"], K[2], "--"),
                        (WB["C3"]["both"]["cuts34"], "5×5, самый широкий", K[2], "-"), (WB["B4"]["both"]["cuts34"], "6×6 без углов, самый широкий", K[1], "-."),
                        ({"H": ce["elem"]["H"], "E": ce["elem"]["E"]}, "один излучатель (8 мм)", "#8a8a8a", ":")):
    b_.plot(x, c["H"], ls, color=col, lw=1.0, label=lab)
    b_.plot(x, c["E"], ls, color=col, lw=0.5, alpha=0.6)
b_.axhline(-3, color="#888", lw=0.4)
b_.set_xlim(-90, 90)
b_.set_ylim(-30, 1)
b_.set_xticks([-90, -45, 0, 45, 90])
b_.set_xlabel("θ, град")
b_.set_ylabel("ДН, дБ")
fmt(b_)
sol = json.load(open(os.path.join(IT, "wide3_C3_both_0_s7_h_p_m.json"), encoding="utf-8"))
pos = np.array(sol["pos"])
xs = np.unique(np.round(pos[:, 0], 3))
for gi, key in enumerate(("amp", "ph")):
    ax = fig.add_subplot(gs[1, gi])
    Z = np.full((len(xs), len(xs)), np.nan)
    for (px, py), v in zip(pos, sol[key]):
        Z[len(xs) - 1 - np.searchsorted(xs, round(py, 3)), np.searchsorted(xs, round(px, 3))] = v
    ax.imshow(Z if key == "amp" else np.zeros_like(Z), cmap="Greys", vmin=0, vmax=1.25)
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            ax.text(j, i, ru(("%.2f" if key == "amp" else "%.0f") % Z[i, j]), ha="center", va="center", fontsize=5.6,
                    color="w" if key == "amp" and Z[i, j] > 0.7 else "k")
    ax.set_xticks(range(len(xs)))
    ax.set_xticklabels([ru("%g" % v) for v in xs], fontsize=6)
    ax.set_yticks(range(len(xs)))
    ax.set_yticklabels([ru("%g" % v) for v in xs[::-1]], fontsize=6)
    ax.set_xlabel("x, мм", fontsize=7, labelpad=1)
    if gi == 0:
        ax.set_ylabel("y, мм", fontsize=7, labelpad=1)
    ax.set_title("в) амплитуда" if key == "amp" else "г) фаза, град", fontsize=7, pad=2)
a.set_title("а) 5×5 (8 мм, Т), если не указано иное", fontsize=6.5, pad=2)
b_.set_title("б) 34 ГГц; H — толстые, E — тонкие", fontsize=6.5, pad=2)
h, l_ = a.get_legend_handles_labels()
h2, l2 = b_.get_legend_handles_labels()
fig.legend(h + h2, l_ + l2, loc="upper center", ncol=2, fontsize=5.6, handlelength=1.4, columnspacing=1.0, handletextpad=0.4, bbox_to_anchor=(0.5, 1.0))
fig.subplots_adjust(left=0.12, right=0.98, top=0.76, bottom=0.065)
save(fig, "fig9_wide.png")
print("рис. 9 ok")
print("ok")
