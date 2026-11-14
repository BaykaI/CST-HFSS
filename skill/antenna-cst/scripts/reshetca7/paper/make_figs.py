# -*- coding: utf-8 -*-
"""Рисунки статьи v8 (ширина колонки 8,6 см) -> paper/fig/*.png. Только чтение результатов из ..\\итог и ..\\specs."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
IT = os.path.join(BASE, "итог")
FIG = os.path.join(HERE, "fig")
sys.path.insert(0, BASE)
sys.argv = [sys.argv[0], "cone"]
import opt_rad as OR  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.linewidth": 0.6, "lines.linewidth": 1.0,
                     "xtick.major.width": 0.5, "ytick.major.width": 0.5})
W = 6.0
RADS = [("short", "укороченный"), ("cone", "конусный"), ("stepcone", "ступенчато-конусный"), ("prof3", "профилированный"),
        ("dome", "с головкой")]
COL = {"short": "#2a6fb0", "cone": "#d4572a", "stepcone": "#7a4fb0", "prof3": "#2e9e5b", "dome": "#6e6e6e"}
# для ЧБ печати: у каждой кривой свой тип линии и маркер, у столбцов — штриховка
LS = {"short": "-", "cone": "--", "stepcone": "-.", "prof3": ":", "dome": (0, (6, 1.5, 1, 1.5, 1, 1.5))}
MK = {"short": "o", "cone": "s", "stepcone": "^", "prof3": "D", "dome": "v"}
HT = {"short": "", "cone": "////", "stepcone": "xxx", "prof3": "....", "dome": "\\\\"}
RAD = json.load(open(os.path.join(IT, "radiators.json"), encoding="utf-8"))
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",")


from matplotlib.ticker import FuncFormatter

_cf = FuncFormatter(lambda v, _p: ("%g" % v).replace(".", ",").replace("-", "−"))


def save(fig, name):
    for a in fig.axes:                                # десятичная запятая на всех осях
        if a.axison:
            for axis in (a.xaxis, a.yaxis):
                if axis.get_major_formatter().__class__.__name__ == "ScalarFormatter":
                    axis.set_major_formatter(_cf)
    fig.savefig(os.path.join(FIG, name), dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------- 1. разрезы излучателей
fig, axs = plt.subplots(1, 5, figsize=(4.4, 3.4), sharey=True)
for ax, (fam, title) in zip(axs, RADS):
    el = OR.elem(RAD[fam]["x"], fam)
    ax.add_patch(Rectangle((-3.5, -34), 0.4, 32, color="0.55", lw=0, zorder=3))
    ax.add_patch(Rectangle((3.1, -34), 0.4, 32, color="0.55", lw=0, zorder=3))
    ax.add_patch(Rectangle((-7, -2), 3.9, 2, color="0.3", lw=0))
    ax.add_patch(Rectangle((3.1, -2), 3.9, 2, color="0.3", lw=0))
    for kind, r1, r2, z1, z2 in el["diel"]:
        ra, rb = (r1, r1) if kind == "cyl" else (r1, r2)
        ax.add_patch(Polygon([(-ra, z1), (ra, z1), (rb, z2), (-rb, z2)], closed=True, fc="#f2b968", ec="#f2b968", lw=0.3))
    ax.set_xlim(-7, 7)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_title("абвгд"[[f for f, _ in RADS].index(fam)], fontsize=10)
    for s in ("top", "right", "bottom") if ax is axs[0] else ("top", "right", "bottom", "left"):
        ax.spines[s].set_visible(False)
    if ax is not axs[0]:
        ax.tick_params(left=False)
axs[0].set_ylim(-36, 54)
axs[0].set_ylabel("z, мм (0 — верх пластины)")
fig.tight_layout(w_pad=0.2)
save(fig, "f1_rads.png")

# ---------------------------------------------------------------- 2. КСВН излучателей
fig, ax = plt.subplots(figsize=(5.4, 3.3))
ax.axvspan(33, 35, color="0.88", lw=0)
for fam, title in RADS:
    ax.plot(RAD[fam]["f"], RAD[fam]["vswr"], color=COL[fam], ls=LS[fam], marker=MK[fam], ms=3.5, markevery=(30, 150), lw=1.2, label=title)
ax.set_xlim(32, 35)
ax.set_ylim(1.0, 1.3)
ax.set_xlabel("частота, ГГц")
ax.set_ylabel("КСВН")
ax.grid(lw=0.3)
ax.legend(fontsize=8, frameon=False, ncol=1, loc="center left", bbox_to_anchor=(1.02, 0.5), handlelength=3.4)
fig.tight_layout()
save(fig, "f2_vswr.png")

# ---------------------------------------------------------------- 3. ДН излучателей на 34 ГГц — малые панели на ширину страницы
x = np.arange(-90, 91)
fig, axs = plt.subplots(1, 5, figsize=(6.0, 2.4), sharey=True)
for ax, (fam, title) in zip(axs, RADS):
    p_ = RAD[fam]["pat"]["34"]
    for key, ls_, lab in (("cutE", "-", "E-плоскость"), ("cutH", "--", "H-плоскость")):
        c = np.array(p_[key])
        ax.plot(x, c - c.max(), color="k", ls=ls_, lw=1.0, label=lab)
    for v_ in (-45, 45):
        ax.axvline(v_, color="0.45", lw=0.5)
    ax.set_xlim(-90, 90)
    ax.set_ylim(-30, 0)
    ax.set_xticks([-90, -45, 0, 45, 90])
    ax.grid(lw=0.3, color="0.85")
    ax.set_title(title.replace("-", "-\n", 1) if len(title) > 11 else title + "\n", fontsize=7, pad=3)
    ax.text(0, -29, "%s/%s°\n%s дБи" % (ru(p_["wE"], 0), ru(p_["wH"], 0), ru(p_["D"], 1)), ha="center", va="bottom",
            fontsize=6.5, bbox=dict(fc="w", ec="none", pad=0.5))
    ax.set_xlabel("θ, град")
axs[0].set_ylabel("уровень, дБ")
fig.legend(*axs[0].get_legend_handles_labels(), fontsize=8, frameon=False, ncol=2, loc="lower center")
fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.3)
save(fig, "f3_pat.png")

# ---------------------------------------------------------------- 4. расстановки
LAYS = [("p20", "крест 20"), ("p28", "крест 28"), ("g21", "5×5 без углов"), ("g25", "5×5"), ("g32", "6×6 без углов"), ("g36", "6×6")]
STEPS = [("7p2", "7,2"), ("8", "8"), ("9", "9")]
fig, axs = plt.subplots(3, 6, figsize=(6.0, 3.5))
for r, (tg, ds) in enumerate(STEPS):
    for c, (lk, ln) in enumerate(LAYS):
        ax = axs[r, c]
        s_ = json.load(open(os.path.join(BASE, "specs", "pp_%s_d%s_K.json" % (lk, tg)), encoding="utf-8"))
        L = s_["layout"]
        xs, ys = [p[0] for p in L], [p[1] for p in L]
        m, rT = s_["plate_margin"], 3.5
        x0, x1, y0, y1 = min(xs) - rT - m, max(xs) + rT + m, min(ys) - rT - m, max(ys) + rT + m
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#dfe3e8", ec="#4a5563", lw=0.4))
        for px, py, *_ in L:
            ax.add_patch(Circle((px, py), 3.1, fc="#f2b968", ec="k", lw=0.35))
        ax.set_xlim(-40, 40)
        ax.set_ylim(-40, 40)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title("N = %d, %.0f×%.0f мм" % (len(L), x1 - x0, y1 - y0), fontsize=6.5, pad=1)
    axs[r, 0].text(-48, 0, "шаг %s мм" % ds, rotation=90, va="center", ha="right", fontsize=8, weight="bold")
for c, (lk, ln) in enumerate(LAYS):
    axs[0, c].text(0, 62, ln, ha="center", fontsize=8, weight="bold")
fig.subplots_adjust(left=0.04, right=0.995, top=0.9, bottom=0.01, hspace=0.25, wspace=0.08)
save(fig, "f4_layouts.png")

# ---------------------------------------------------------------- 5. сектор узкого луча
S = json.load(open(os.path.join(IT, "сводка.json"), encoding="utf-8"))
LN = [l for _, l in LAYS]
RN = {"укороченный": "short", "конусный": "cone", "ступенчато-конусный": "stepcone", "профилированный": "prof3", "с головкой": "dome"}
fig, axs = plt.subplots(3, 1, figsize=(W, 4.3), sharex=True, sharey=True)
for ax, step in zip(axs, (7.2, 8.0, 9.0)):
    for k, (fam, title) in enumerate(RADS):
        sub = {r_["расстановка"]: r_ for r_ in S if r_["шаг"] == step and RN[r_["излучатель"]] == fam}
        if not sub:
            continue
        xx = np.arange(len(LN)) + (k - 2) * 0.16
        ax.bar(xx, [min(sub[l]["сектор_E"], sub[l]["сектор_H"]) if l in sub else 0 for l in LN], 0.15, color=COL[fam], hatch=HT[fam], edgecolor="k", lw=0.3, label=title)
    ax.set_ylabel("θ₀ max, град")
    ax.set_title("шаг %s мм" % ru(step, 1 if step % 1 else 0), fontsize=7, pad=2)
    ax.grid(axis="y", lw=0.3)
    ax.set_ylim(0, 31)
axs[-1].set_xticks(range(len(LN)))
axs[-1].set_xticklabels(LN, rotation=30, fontsize=6, ha="right")
fig.legend(*axs[0].get_legend_handles_labels(), fontsize=5.5, frameon=False, ncol=3, loc="upper center")
fig.tight_layout(h_pad=0.3, rect=(0, 0, 1, 0.94))
save(fig, "f5_sector.png")

# ---------------------------------------------------------------- 6. широкий луч: УБЛ при отклонении (подобран для нормали)
fig, ax = plt.subplots(figsize=(W, 2.4))
sc = json.load(open(os.path.join(IT, "scan_pp_g21_d7p2_K.json"), encoding="utf-8"))
for nm, ls in (("полином r²+r⁴", "-"), ("подбор с запасом", "--")):
    if nm in sc["wide"]:
        for pl, col in (("E", "#d4572a"), ("H", "#2a6fb0")):
            rows = sc["wide"][nm][pl]["rows"]
            ax.plot([r["th0"] for r in rows], [r["sll"] if r["W"] > 0 else np.nan for r in rows], ls, color=col,
                    label="%s, %s-плоскость" % ("полином" if nm.startswith("полином") else "подбор фаз", pl))
ax.axhline(-10, color="k", lw=0.6, ls=":")
ax.set_xlim(0, 20)
ax.set_ylim(-11, 0)
ax.set_xlabel("угол отклонения θ₀, град")
ax.set_ylabel("УБЛ, дБ")
ax.grid(lw=0.3)
ax.legend(fontsize=5.5, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout()
save(fig, "f6_break.png")

# ---------------------------------------------------------------- 7. ширина широкого луча от сектора
BEST = [("g21", "7p2", "K", "5×5 без углов, 7,2 мм, конусный"), ("g36", "7p2", "K", "6×6, 7,2 мм, конусный"),
        ("p20", "7p2", "U", "крест 20, 7,2 мм, укороченный"), ("g32", "7p2", "K", "6×6 без углов, 7,2 мм, конусный"),
        ("g21", "8", "K", "5×5 без углов, 8 мм, конусный")]
fig, ax = plt.subplots(figsize=(W, 2.7))
for (lk, tg, rk, lab), col in zip(BEST, ("#d4572a", "#7a4fb0", "#2a6fb0", "#2e9e5b", "#6e6e6e")):
    pp = "pp_%s_d%s_%s" % (lk, tg, rk)
    row = next(r for r in S if r["pp"] == pp)
    w = json.load(open(os.path.join(IT, "wscan_%s.json" % pp), encoding="utf-8"))
    w0 = [v["W"] for v in w.get("0", {}).values() if v and v["ok"]]
    ys = [max([row["широкий_0"]] + w0)] + [max([v["W"] for v in w[T].values() if v and v["ok"]] or [np.nan]) for T in ("10", "20", "30")]
    ax.plot([0, 10, 20, 30], ys, "o-", color=col, ms=3, label=lab)
ax.set_xticks([0, 10, 20, 30])
ax.set_xlabel("сектор отклонения широкого луча Θ, град")
ax.set_ylabel("ширина луча, град")
ax.set_ylim(0, 40)
ax.grid(lw=0.3)
ax.legend(fontsize=5.5, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout()
save(fig, "f7_widescan.png")
print("рисунки готовы")
