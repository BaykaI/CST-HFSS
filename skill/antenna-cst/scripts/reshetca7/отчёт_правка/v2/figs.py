# -*- coding: utf-8 -*-
"""Рисунки отчёта (ЧБ, Times New Roman, ширина текста 165 мм).
Запуск из C:/WORK/reshetca7: python отчёт_правка/v2/figs.py [номера]"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib.ticker import FuncFormatter

BASE = r"C:\WORK\reshetca7"
os.chdir(BASE)
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "paper"))
OUT = os.path.join(BASE, "отчёт_правка", "v2", "fig")
os.makedirs(OUT, exist_ok=True)
IT = os.path.join(BASE, "итог")
WHICH = set(sys.argv[1:])
_a = sys.argv
sys.argv = [_a[0], "cone"]
import opt_rad as OR  # noqa: E402
sys.argv = _a
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "mathtext.fontset": "stix", "axes.linewidth": 0.7,
                     "lines.linewidth": 1.2, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "hatch.linewidth": 0.5,
                     "legend.fontsize": 10.5, "axes.titlesize": 11})
W = 6.45                                     # дюймы, чуть меньше 165 мм
K_, G1, G2, G3 = "k", "0.35", "0.6", "0.85"  # единая гамма: чёрный и три серых
comma = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ",").replace("-", "−"))
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")  # noqa: E731
RAD = json.load(open(os.path.join(IT, "radiators.json"), encoding="utf-8"))
RADS = [("short", "укороченный"), ("cone", "конусный"), ("prof3", "профилированный"), ("dome", "с головкой")]
F0 = "34"


def want(n):
    return not WHICH or str(n) in WHICH


def save(fig, name):
    for a in fig.axes:
        if a.axison:
            for axis in (a.xaxis, a.yaxis):
                if axis.get_major_formatter().__class__.__name__ == "ScalarFormatter":
                    axis.set_major_formatter(comma)
    fig.savefig(os.path.join(OUT, name), dpi=300)
    plt.close(fig)
    print("ok", name, flush=True)


def cutax(ax, ylo=-30):
    ax.set_xlim(-90, 90)
    ax.set_ylim(ylo, 0.5)
    ax.set_xticks([-90, -60, -30, 0, 30, 60, 90])
    ax.grid(lw=0.4, color=G3)
    ax.xaxis.set_major_formatter(comma)
    ax.yaxis.set_major_formatter(comma)


# ------------------------------------------------------------ 1. осевые сечения элементов
if want(1):
    fig, axs = plt.subplots(1, 4, figsize=(4.6, 4.6), sharey=True)
    for i, (ax, (fam, title)) in enumerate(zip(axs, RADS)):
        el = OR.elem(RAD[fam]["x"], fam)
        ax.add_patch(Rectangle((-3.5, -34), 0.4, 32, fc=G1, ec="none"))
        ax.add_patch(Rectangle((3.1, -34), 0.4, 32, fc=G1, ec="none"))
        ax.add_patch(Rectangle((-7, -2), 3.9, 2, fc=K_, ec="none"))
        ax.add_patch(Rectangle((3.1, -2), 3.9, 2, fc=K_, ec="none"))
        for kind, r1, r2, z1, z2 in el["diel"]:
            ra, rb = (r1, r1) if kind == "cyl" else (r1, r2)
            ax.add_patch(Polygon([(-ra, z1), (ra, z1), (rb, z2), (-rb, z2)], closed=True, fc=G2, ec=G2, lw=0.3))
        ax.set_xlim(-7.5, 7.5)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_xlabel("абвг"[i], fontsize=12, labelpad=6)
        for s in ("top", "right", "bottom") if i == 0 else ("top", "right", "bottom", "left"):
            ax.spines[s].set_visible(False)
        if i:
            ax.tick_params(left=False)
    axs[0].set_ylim(-36, 54)
    axs[0].set_ylabel("Высота над пластиной, мм")
    fig.tight_layout(w_pad=0.3)
    save(fig, "r01_elements.png")

# ------------------------------------------------------------ 2. ДН элементов на центральной частоте
if want(2):
    x = np.arange(-90, 91)
    fig, axs = plt.subplots(2, 2, figsize=(W, 5.6), sharey=True, sharex=True)
    for ax, (fam, title) in zip(axs.flat, RADS):
        p_ = RAD[fam]["pat"][F0]
        for key, ls_ in (("cutE", "-"), ("cutH", "--")):
            c = np.array(p_[key])
            ax.plot(x, c - c.max(), color=K_, ls=ls_)
        for v_ in (-45, 45):
            ax.axvline(v_, color=G2, lw=0.8)
        cutax(ax)
        ax.set_title(title)
    for ax in axs[1]:
        ax.set_xlabel("Угол θ, град")
    for ax in axs[:, 0]:
        ax.set_ylabel("Уровень, дБ")
    h = [Line2D([], [], color=K_, ls="-", label="плоскость E"), Line2D([], [], color=K_, ls="--", label="плоскость H"),
         Line2D([], [], color=G2, lw=0.8, label="направления ±45°")]
    fig.legend(handles=h, frameon=False, ncol=3, loc="lower center")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "r02_elem_patterns.png")

# ------------------------------------------------------------ 3. КСВН элементов от отстройки
if want(3):
    LS = {"short": "-", "cone": "--", "prof3": ":", "dome": "-."}
    MK = {"short": "o", "cone": "s", "prof3": "D", "dome": "v"}
    fig, ax = plt.subplots(figsize=(5.4, 3.6))
    ax.axvspan(-1, 1, color=G3, lw=0)
    for fam, title in RADS:
        ax.plot(np.array(RAD[fam]["f"]) - 34.0, RAD[fam]["vswr"], color=K_, ls=LS[fam], marker=MK[fam], ms=4.5, mfc="white",
                markevery=(40, 160), label=title)
    ax.set_xlim(-2, 1)
    ax.set_ylim(1.0, 1.3)
    ax.set_xlabel("Отстройка от центральной частоты, ГГц")
    ax.set_ylabel("КСВН")
    ax.grid(lw=0.4, color=G2)
    ax.legend(frameon=True, framealpha=1, edgecolor=G2, loc="upper right")
    fig.tight_layout()
    save(fig, "r03_vswr.png")

# ------------------------------------------------------------ 4, 5. расположения
STEPS = [("7p2", "7,2"), ("8", "8"), ("9", "9")]


def lay(ax, lk, tg):
    s = json.load(open(os.path.join(BASE, "specs", "pp_%s_d%s_K.json" % (lk, tg)), encoding="utf-8"))
    L = s["layout"]
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    m, rT = s["plate_margin"], 3.5
    x0, x1, y0, y1 = min(xs) - rT - m, max(xs) + rT + m, min(ys) - rT - m, max(ys) + rT + m
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=G3, ec=K_, lw=0.7))
    for px, py, *_ in L:
        ax.add_patch(Circle((px, py), 3.1, fc="white", ec=K_, lw=0.6))
    ax.set_xlim(-40, 40)
    ax.set_ylim(-40, 40)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("N = %d, %.0f×%.0f мм" % (len(L), x1 - x0, y1 - y0), fontsize=10, pad=2)


if want(4):
    LAYS = [("p20", "крест\nиз 20 элементов"), ("p28", "крест\nиз 28 элементов")]
    fig, axs = plt.subplots(2, 3, figsize=(W, 4.7))
    for r, (lk, ln) in enumerate(LAYS):
        for c, (tg, ds) in enumerate(STEPS):
            lay(axs[r, c], lk, tg)
        axs[r, 0].text(-47, 0, ln, rotation=90, va="center", ha="center", fontsize=11, linespacing=1.0)
    for c, (tg, ds) in enumerate(STEPS):
        axs[0, c].text(0, 56, "шаг %s мм" % ds, ha="center", fontsize=11)
    fig.subplots_adjust(left=0.08, right=0.995, top=0.86, bottom=0.01, hspace=0.22, wspace=0.03)
    save(fig, "r04_crosses.png")
if want(5):
    LAYS = [("g21", "5×5 без углов"), ("g25", "5×5"), ("g32", "6×6 без углов"), ("g36", "6×6")]
    fig, axs = plt.subplots(3, 4, figsize=(W, 5.6))
    for r, (tg, ds) in enumerate(STEPS):
        for c, (lk, ln) in enumerate(LAYS):
            lay(axs[r, c], lk, tg)
        axs[r, 0].text(-47, 0, "шаг %s мм" % ds, rotation=90, va="center", ha="center", fontsize=11)
    for c, (lk, ln) in enumerate(LAYS):
        axs[0, c].text(0, 58, ln, ha="center", fontsize=11)
    fig.subplots_adjust(left=0.05, right=0.995, top=0.91, bottom=0.01, hspace=0.2, wspace=0.03)
    save(fig, "r05_squares.png")

# ------------------------------------------------------------ 6. сечения ДН 5×5 без углов при отклонении
if want(6) or want(7) or want(10):
    from synth import Array, steer, TH, PH
    from wide_lib import pattern, cut, X
    from make_fig_scan_lib import width3
if want(6):
    PP, TT = "pp_g21_d7p2_K", "10"
    A = Array(PP)
    w = json.load(open(os.path.join(IT, "wscan_%s.json" % PP), encoding="utf-8"))
    sol = max((v for v in w[TT].values() if v and v["ok"]), key=lambda v: v["W"])
    cand0 = [(v["W"], v["ph"]) for v in w["0"].values() if v and v["ok"]]
    for fn in sorted(os.listdir(IT)):
        if fn.startswith("wphase_%s_" % PP):
            d = json.load(open(os.path.join(IT, fn), encoding="utf-8"))
            cand0 += [(v["W"], v["ph"]) for v in (d["fam"].values() if "fam" in d else [d["best"]]) if v["ok"]]
    W0, ph0 = max(cand0, key=lambda t: t[0])
    BEAMS = [("узкий луч", np.ones(A.N), dict(color=K_, ls="--", lw=1.0)),
             ("широкий луч, подобранный для нормали", np.exp(1j * np.radians(ph0)), dict(color=G1, ls="-.", lw=1.2)),
             ("широкий луч, подобранный для сектора 10°", np.exp(1j * np.radians(sol["ph"])), dict(color=K_, ls="-", lw=2.0))]
    fig, axs = plt.subplots(1, 3, figsize=(W, 3.7), sharey=True)
    out = {}
    for ax, t in zip(axs, (0, 10, 30)):
        for nm, base, st in BEAMS:
            D = pattern(A, steer(A.pos, base, float(t), 0.0), F0)
            y = cut(D, 0)[90:271] - D[TH <= 90].max()
            out.setdefault(nm, {})[t] = round(width3(y, t), 1)
            ax.plot(X[90:271], y, **st)
        for lv in (-3, -10):
            ax.axhline(lv, color=G2, lw=0.7)
        ax.axvline(t, color=G2, lw=0.8, ls=":")
        cutax(ax, -25)
        ax.set_xticks([-90, -45, 0, 45, 90])
        ax.set_title(r"$\theta_0$ = %d°" % t)
        ax.set_xlabel("Угол θ, град")
    axs[0].set_ylabel("Уровень, дБ")
    fig.legend(handles=[Line2D([], [], label=nm, **st) for nm, _, st in BEAMS], frameon=False, ncol=1, loc="lower center")
    fig.tight_layout(rect=(0, 0.17, 1, 1), w_pad=0.5)
    save(fig, "r06_scan_cuts.png")
    print(out)

# ------------------------------------------------------------ 7. малый крест, заданная ширина 20°
if want(7):
    PP = "pp_p20_d7p2_U"
    A = Array(PP)
    sol = json.load(open(os.path.join(IT, "wfixs_%s_20_20.json" % PP), encoding="utf-8"))["20_20"]
    BEAMS = [("узкий луч", np.ones(A.N), dict(color=K_, ls="--", lw=1.0)),
             ("широкий луч", np.exp(1j * np.radians(sol["ph"])), dict(color=K_, ls="-", lw=2.0))]
    SLL = float(sol["sll_strict"])
    fig, axs = plt.subplots(2, 3, figsize=(W, 5.9), sharey=True, sharex=True)
    for r, (pln, ph0, ip) in enumerate([("плоскость H", 0.0, 0), ("диагональная плоскость", 45.0, 15)]):
        for c, t in enumerate((0, 10, 20)):
            ax = axs[r, c]
            for nm, base, st in BEAMS:
                D = pattern(A, steer(A.pos, base, float(t), ph0), F0)
                ax.plot(X[90:271], cut(D, ip)[90:271] - D[TH <= 90].max(), **st)
            ax.axhline(-3, color=G2, lw=0.7)
            ax.axhline(SLL, color=G1, lw=0.9, ls="-.")
            ax.axvline(t, color=G2, lw=0.8, ls=":")
            cutax(ax, -25)
            ax.set_xticks([-90, -45, 0, 45, 90])
            ax.set_title("%s,\n" % pln + r"$\theta_0$ = %d°" % t, linespacing=1.0)
        axs[r, 0].set_ylabel("Уровень, дБ")
    for ax in axs[-1]:
        ax.set_xlabel("Угол θ, град")
    h = [Line2D([], [], label=nm, **st) for nm, _, st in BEAMS]
    h.append(Line2D([], [], color=G1, lw=0.9, ls="-.", label="достигнутый УБЛ (%s дБ)" % ru(SLL)))
    fig.legend(handles=h, frameon=False, ncol=3, loc="lower center")
    fig.tight_layout(rect=(0, 0.05, 1, 1), w_pad=0.5)
    save(fig, "r07_cross_w20.png")

# ------------------------------------------------------------ 8. треугольные сетки
if want(8):
    pos = np.array([p[:2] for p in json.load(open(r"specs\pp_hex37_d7p2_U.json", encoding="utf-8"))["layout"]])
    pos19 = np.array([p[:2] for p in json.load(open(r"specs\pp_hex19_d7p2_K.json", encoding="utf-8"))["layout"]])
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.75))
    for ax, P in ((axs[0], pos19), (axs[1], pos)):
        m = 3 + 3.5
        x0, x1, y0, y1 = P[:, 0].min() - m, P[:, 0].max() + m, P[:, 1].min() - m, P[:, 1].max() + m
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=G3, ec=K_, lw=0.7))
        for x, y in P:
            c = np.hypot(x, y) < 7.5
            ax.add_patch(Circle((x, y), 3.1, fc=G2 if c else "white", ec=K_, lw=0.8, hatch="////" if c else None))
        yb = P[:, 1].min()
        xb = np.sort(P[np.abs(P[:, 1] - yb) < 0.1, 0])[:2]
        ax.annotate("", xy=(xb[1], yb - 5.2), xytext=(xb[0], yb - 5.2), arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax.text(xb.mean(), yb - 9.3, "7,2 мм", ha="center", fontsize=10)
        ax.set_xlim(-29, 29)
        ax.set_ylim(-33, 27)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title("N = %d, %.0f×%.0f мм" % (len(P), x1 - x0, y1 - y0))
    h = [Line2D([], [], marker="o", ls="", mfc="white", mec=K_, ms=10, label="элементы, формирующие только узкий луч"),
         Line2D([], [], marker="o", ls="", mfc=G2, mec=K_, ms=10, label="центральная группа (узкий и широкий лучи)")]
    fig.legend(handles=h, loc="lower center", ncol=1, frameon=False)
    fig.tight_layout(rect=(0, 0.11, 1, 0.97))
    save(fig, "r08_hex.png")

# ------------------------------------------------------------ 9. сектор и КНД решётки из 37 элементов
if want(9):
    RS = [("K", "конусный"), ("U", "укороченный,\nконус 16 мм"), ("U10", "укороченный,\nконус 10 мм"),
          ("U5", "укороченный,\nконус 5 мм"), ("D", "с головкой")]

    def sector(n, vswr=True):
        o = {}
        for p in "EHD":
            s = 0
            for r in sorted(n[p]["rows"], key=lambda r: r["th0"]):
                if r["worst"] > -10 or (vswr and r["vswr"] > 1.5):
                    break
                s = r["th0"]
            o[p] = s
        return o
    res = {}
    for k, nm in RS:
        d = json.load(open(os.path.join(IT, "scan_pp_hex37_d7p2_%s.json" % k), encoding="utf-8"))["narrow"]
        res[k] = (sector(d, vswr=(k != "D")), float(np.mean([d["E"]["rows"][0]["D"][f] for f in ("33", "34", "35")])))
    print(res)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(W, 3.9), sharey=True, gridspec_kw={"width_ratios": [3.0, 1]})
    y = np.arange(len(RS))[::-1]
    h = 0.26
    STY = {"E": dict(fc="white", ec=K_), "H": dict(fc=G2, ec=K_), "D": dict(fc="white", ec=K_, hatch="/////")}
    LAB = {"E": "плоскость E", "H": "плоскость H", "D": "диагональная плоскость"}
    for j, p in enumerate("EHD"):
        v = [res[k][0][p] for k, _ in RS]
        ax.barh(y + (1 - j) * h, v, height=h * 0.92, lw=0.7, label=LAB[p], **STY[p])
        for yy, vv in zip(y + (1 - j) * h, v):
            ax.text(vv + 0.7, yy, "%d" % vv, va="center", fontsize=9.5, bbox=dict(fc="white", ec="none", pad=0.4))
    ax.axvline(20, color=G1, lw=1.0, ls="--")
    ax.set_yticks(y)
    ax.set_yticklabels([nm for _, nm in RS], linespacing=0.95)
    ax.set_xlim(0, 50)
    ax.set_ylim(-0.6, len(RS) - 0.4)
    ax.set_xlabel("Сектор сканирования, град")
    ax.grid(axis="x", lw=0.4, color=G3)
    ax.set_axisbelow(True)
    dv = [res[k][1] for k, _ in RS]
    bx.plot(dv, y, "o", color=K_, ms=6, mfc="white", mew=1.0)
    for yy, vv in zip(y, dv):
        bx.text(vv, yy + 0.2, ru(vv), ha="center", fontsize=9.5)
    bx.set_xlim(23.9, 24.9)
    bx.set_xticks([24.0, 24.5])
    bx.set_xticklabels(["24", "24,5"])
    bx.set_xlabel("КНД, дБи")
    bx.grid(axis="x", lw=0.4, color=G3)
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, ncol=3, loc="lower center")
    fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=0.6)
    save(fig, "r09_sector37.png")

# ------------------------------------------------------------ 10. широкий луч центральной группы, 3×3
if want(10):
    from scan_study import PLANES

    def cst(name, f):
        S = json.load(open(os.path.join(BASE, "work", "%s_out" % name, "summary.json"), encoding="utf-8"))
        a = np.loadtxt(S["ff"][f]["file"])
        Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
        Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
        th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
        Eco = Et * np.sin(ph) + Ep * np.cos(ph)
        U = abs(Et) ** 2 + abs(Ep) ** 2
        return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)
    RUN = {"E10": "fw17_10_E10", "H10": "fw17_10_H10", "D10": "fw17_10_D10", "E15": "fw17_15_E15", "H15": "fw17_15_H15",
           "D15": "fw17_15_D15", "E20": "fw18a_E20", "H20": "fw16_H20", "D20": "fw19_D20"}
    PA = json.load(open(os.path.join(IT, "perang4_pp_hex37_d7p2_U_c7_24.json"), encoding="utf-8"))["res"]
    A = Array("pp_hex37_d7p2_U")
    r = np.hypot(*A.pos.T)
    on7 = np.where(r < 7.5)[0]
    ref = on7[np.argmin(r[on7])]
    oth = [i for i in on7 if i != ref]

    def a7(ph=None):
        a = np.zeros(A.N, complex)
        a[on7] = 1
        if ph is not None:
            a[oth] = np.exp(1j * np.radians(ph))
        return a
    S1 = dict(color=K_, lw=1.6, ls="-")
    S2 = dict(color=K_, lw=0.9, ls=(0, (3, 2)), marker="o", ms=3.6, mfc="white", mew=0.7, markevery=12)
    S3 = dict(color=G1, lw=1.2, ls="-.")
    fig, axs = plt.subplots(3, 3, figsize=(W, 8.3), sharey=True, sharex=True)
    for rr, t0 in enumerate((10, 15, 20)):
        for ax, (pl, pn) in zip(axs[rr], [("E", "плоскость E"), ("H", "плоскость H"), ("D", "диагональная плоскость")]):
            key = "%s%d" % (pl, t0)
            ph0, ip = PLANES[pl]
            Dc = cst(RUN[key], F0)
            ax.plot(X[90:271], cut(Dc, ip)[90:271] - Dc[TH <= 90].max(), **S1)
            Dm = pattern(A, steer(A.pos, a7(PA[key]["ph"]), float(t0), ph0), F0)
            ax.plot(X[90:271], cut(Dm, ip)[90:271] - Dm[TH <= 90].max(), **S2)
            Dl = pattern(A, steer(A.pos, a7(None), float(t0), ph0), F0)
            ax.plot(X[90:271], cut(Dl, ip)[90:271] - Dl[TH <= 90].max(), **S3)
            ax.axhline(-3, color=G2, lw=0.7)
            ax.axhline(-10, color=G2, lw=0.7)
            ax.plot([t0], [0.3], marker="v", color=K_, ms=5, clip_on=False)
            cutax(ax)
            ax.set_xticks([-90, -45, 0, 45, 90])
            ax.set_title("%s,\n" % pn + r"$\theta_0$ = %d°" % t0, linespacing=1.0)
            if rr == 2:
                ax.set_xlabel("Угол θ, град")
        axs[rr, 0].set_ylabel("Уровень, дБ")
    h = [Line2D([], [], label="прямой расчёт, таблица фаз", **S1),
         Line2D([], [], label="расчёт по формуле (2), таблица фаз", **S2),
         Line2D([], [], label="расчёт по формуле (2), линейный набег фазы", **S3)]
    fig.legend(handles=h, loc="lower center", ncol=1, frameon=False)
    fig.tight_layout(rect=(0, 0.075, 1, 1), h_pad=0.8, w_pad=0.5)
    save(fig, "r10_wide7.png")
