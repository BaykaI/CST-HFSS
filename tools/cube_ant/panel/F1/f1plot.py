# -*- coding: utf-8 -*-
"""Рисунки ветки F1 (подписи без кодов вариантов, десятичная запятая).
  python -B f1plot.py итог имя_итога [имя_полной]     K_стU: прежние размеры (TD и FD) и новые размеры (FD)
  python -B f1plot.py мода                              частота моды центра шляпы от ёмкости перемычки
  python -B f1plot.py допуски имя_итога префикс         K_стU номинала и отклонений, окно ёмкости перемычки"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import captab as CT  # noqa: E402
import fdlib as F  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\panel\F1")
INK, INK2, MUTED, GRID, AXIS, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
PAL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#8c564b", "#17becf", "#7f7f7f",
       "#bcbd22"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.facecolor": SURF, "figure.facecolor": "white"})
WIN = {"B8": (800, 1060), "B3": (1600, 1960)}


def comma(v, nd=2):
    return ("%.*f" % (nd, v)).replace(".", ",")


def kcurve(name):
    f, s, _ = F.load_s(name)
    sel = (f >= 0.78) & (f <= 2.02)
    return f[sel] * 1000, F.kv(50 * (1 + s[sel]) / (1 - s[sel]))


def band_axes(ax, b, y0, y1, log=True, label15=True):
    a_, b_ = (F.B8 if b == "B8" else F.B3)
    ax.axvspan(a_ * 1000, b_ * 1000, color=GRID, alpha=0.6, lw=0, zorder=0)
    ax.text((a_ + b_) * 500, y1 * (0.93 if log else 0.97), "%s: %d...%d МГц" % (b, a_ * 1000, b_ * 1000), ha="center",
            va="top", color=INK2, fontsize=9)
    ax.axhline(1.5, color=INK2, lw=1.0, zorder=1)
    if label15:
        ax.text(WIN[b][1] - 3, 1.52, "1,5", color=INK2, fontsize=9, va="bottom", ha="right")
    if log:
        ax.set_yscale("log")
        yt = [v for v in (1, 1.25, 1.5, 2, 3, 5, 10, 20) if y0 <= v <= y1]
        ax.set_yticks(yt)
        ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, p: ""))
        ax.tick_params(axis="y", which="minor", length=0)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: comma(v, 2).rstrip("0").rstrip(",")))
    ax.set_xlim(*WIN[b])
    ax.set_ylim(y0, y1)
    ax.xaxis.set_major_locator(MultipleLocator(40 if b == "B8" else 50))
    ax.grid(True, which="major", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("Частота, МГц")


def fig_final(fin, full=None):
    curves = [("S1_e2", "Прежние размеры, временная область на гекса-сетке", PAL[1], 1.6, "-"),
              ("S1_e2_fd", "Прежние размеры, частотный решатель на тетраэдрах", PAL[9], 1.6, "-"),
              (fin, "Новые размеры, частотный решатель (четверть модели)", PAL[0], 2.8, "-")]
    if full:
        curves.append((full, "Новые размеры, частотный решатель (полная модель)", PAL[6], 1.3, "--"))
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.0), gridspec_kw=dict(width_ratios=[1, 1.3]))
    for c, b in enumerate(("B8", "B3")):
        ax = axs[c]
        band_axes(ax, b, 1.0, 20.0)
        for nm, lab, col, lw, ls in curves:
            f, k = kcurve(nm)
            sel = (f >= WIN[b][0] - 5) & (f <= WIN[b][1] + 5)
            ax.plot(f[sel], np.clip(k[sel], 1.0, 20.0), color=col, lw=lw, ls=ls, label=lab, solid_capstyle="round")
        if c == 0:
            ax.set_ylabel(r"$K_{\mathrm{стU}}$")
        ax.set_title(b, loc="left", color=INK, fontsize=11)
    hh, ll = axs[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="lower left", bbox_to_anchor=(0.01, 0.0), ncol=2, frameon=False, fontsize=9.5)
    fig.suptitle("Антенна B8 + B3 на кубе 300 мм, все платы односторонние: перенастройка по частотному решателю",
                 x=0.01, ha="left", color=INK, fontsize=12)
    fig.tight_layout(rect=(0, 0.11, 1, 0.96))
    out = OUT / "K_новые_размеры_FD.png"
    fig.savefig(out, dpi=150)
    print("рисунок:", out)


def fig_mode():
    pts = [("S1_e2_fd", 0.881, None), ("F1_a1_fd", 1.7, None), ("F1_a2_fd", 2.6, None)]
    fh = []
    for nm, rj, _ in pts:
        Z = F.zg(nm)
        res, pk = F.res_list(Z)
        par = [r[0] for r in res if r[2] == "пар" and 1.2 < r[0] < 1.7]
        if par:
            fh.append((CT.cj(rj), par[0]))
        else:                            # слабая узкая мода над модой диска: пик R у 1,88 ГГц
            pk3 = [x for x in pk if 1.86 < x[0] < 1.92]
            if pk3:
                fh.append((CT.cj(rj), pk3[0][0]))
    c1, f1 = fh[1]
    c2, f2 = fh[2]
    c0 = (f2 ** 2 * c2 - f1 ** 2 * c1) / (f1 ** 2 - f2 ** 2)
    kk = f1 * np.sqrt(c1 + c0)
    cc = np.linspace(0.3, 0.9, 200)
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    ax.plot(cc, kk / np.sqrt(cc + c0), color=PAL[0], lw=2.0,
            label="частотный решатель: f = %s / √($C_j$ + %s пФ) ГГц" % (comma(kk, 3), comma(c0, 3)))
    ax.plot([x[0] for x in fh], [x[1] for x in fh], "o", color=PAL[0], ms=7, label="расчёты частотным решателем")
    ftd = 1.479
    ctd = (kk / ftd) ** 2 - c0
    ax.plot([CT.cj(0.881)], [ftd], "s", color=PAL[1], ms=8, label="временная область, прежние размеры")
    ax.annotate("", xy=(ctd, ftd), xytext=(CT.cj(0.881) + 0.01, ftd),
                arrowprops=dict(arrowstyle="->", color=PAL[1], lw=1.4))
    ax.text(0.5 * (CT.cj(0.881) + ctd), ftd - 0.02, "та же мода при ёмкости в %s раза больше" % comma(ctd / CT.cj(0.881), 2),
            ha="center", va="top", color=PAL[1], fontsize=9)
    ax.axhspan(F.B3[0], F.B3[1], color=GRID, alpha=0.6, lw=0, zorder=0)
    ax.text(0.89, 1.795, "B3", ha="right", va="center", color=INK2, fontsize=9)
    ax.set_xlabel("Ёмкость перемычки $C_j$ по электростатике, пФ")
    ax.set_ylabel("Мода центра шляпы, ГГц")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: comma(v, 2)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: comma(v, 2)))
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    ax.set_title("Мода центра шляпы и ёмкость слабых перемычек", loc="left", color=INK, fontsize=11)
    fig.tight_layout()
    out = OUT / "мода_центра_шляпы.png"
    fig.savefig(out, dpi=150)
    print("рисунок:", out, "c0 %.4f k %.4f, C_j TD %.3f" % (c0, kk, ctd))


def fig_tol(fin, pre):
    import f1tol as T
    import f1opt as O
    rows = [(fin, "номинал", INK, 2.6)]
    k = 0
    for suf, kind, val, desc in T.VARS:
        nm = "%s_%s_fd" % (pre, suf)
        if (F.FD / nm / "res.npz").exists():
            rows.append((nm, desc, PAL[k % len(PAL)], 1.3))
            k += 1
    fig = plt.figure(figsize=(13.5, 8.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], width_ratios=[1, 1.3])
    axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])]
    for c, b in enumerate(("B8", "B3")):
        ax = axs[c]
        band_axes(ax, b, 1.0, 3.0, log=False)
        for nm, lab, col, lw in rows:
            f, kk = kcurve(nm)
            sel = (f >= WIN[b][0] - 5) & (f <= WIN[b][1] + 5)
            ax.plot(f[sel], np.clip(kk[sel], 1.0, 3.0), color=col, lw=lw, label=lab, zorder=5 if lw > 2 else 3)
        if c == 0:
            ax.set_ylabel(r"$K_{\mathrm{стU}}$")
        ax.set_title("Отклонения по одному, %s" % b, loc="left", color=INK, fontsize=11)
    hh, ll = axs[1].get_legend_handles_labels()
    axl = fig.add_subplot(gs[1, 1])
    axl.axis("off")
    axl.legend(hh, ll, loc="upper left", frameon=False, fontsize=9.5, ncol=2)
    # окно ёмкости перемычки по дробно-линейной модели с опорой на номинал
    ax = fig.add_subplot(gs[1, 0])
    M = O.Model()
    M.fit_q()
    pb = np.array(M.pts[fin], float)
    cj0 = CT.cj(pb[3])
    xs = np.linspace(0.90, 1.10, 81)
    k8s, k3s = [], []
    for x in xs:
        Z = M.Z[fin] + F.mobius_eval(M.coef, 1j * O.W * cj0 * x * 1e-12) - F.mobius_eval(M.coef, 1j * O.W * cj0 * 1e-12)
        a, b_ = O.kparts(Z)
        k8s.append(a)
        k3s.append(b_)
    ax.plot(100 * (xs - 1), k8s, color=PAL[0], lw=2.0, label="наибольший в B8")
    ax.plot(100 * (xs - 1), k3s, color=PAL[1], lw=2.0, label="наибольший в B3")
    for suf, col in (("jm", PAL[0]), ("jp", PAL[1])):
        nm = "%s_%s_fd" % (pre, suf)
        if (F.FD / nm / "res.npz").exists():
            import json
            m = json.load(open(F.RUNS / ("%s_%s" % (pre, suf)) / "metrics.json", encoding="utf-8"))
            rj = m["params"]["x_p"][3]
            b8 = F.bands(F.zg(nm))
            x = 100 * (CT.cj(rj) / cj0 - 1)
            ax.plot([x], [b8["B8"]["kmax"]], "o", color=PAL[0], ms=6)
            ax.plot([x], [b8["B3"]["kmax"]], "o", color=PAL[1], ms=6)
    ax.axhline(1.5, color=INK2, lw=1.0)
    ax.axhline(1.4, color=INK2, lw=0.8, ls="--")
    ax.set_ylim(1.0, 2.4)
    ax.set_xlim(-10, 10)
    ax.set_xlabel("Отклонение ёмкости перемычки, %")
    ax.set_ylabel(r"$K_{\mathrm{стU}}$")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: comma(v, 0)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: comma(v, 1)))
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper center")
    ax.set_title("Окно ёмкости перемычки (модель, точки = расчёты)", loc="left", color=INK, fontsize=11)
    fig.suptitle("Допуски новых размеров по частотному решателю", x=0.01, ha="left", color=INK, fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = OUT / "допуски_FD.png"
    fig.savefig(out, dpi=150)
    print("рисунок:", out)


if __name__ == "__main__":
    if sys.argv[1] == "итог":
        fig_final(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "мода":
        fig_mode()
    elif sys.argv[1] == "допуски":
        fig_tol(sys.argv[2], sys.argv[3])

