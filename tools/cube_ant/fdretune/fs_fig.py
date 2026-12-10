# -*- coding: utf-8 -*-
"""Рисунок FS_K_стU.png: K_стU(f) по частотному решателю (FD) для перенастройки меди под покупные стойки.

Три кривые: прежний финалист без стоек (нестандартные зазоры 13,732 и 5,069 мм), прежняя медь на стойках М3 при
стандартных зазорах 14,0 и 5,0 мм и итог после перенастройки меди на тех же стойках (полиамид ПА66 eps 3,4, tgd 0,03).
K_стU = (1 + |S11|) / (1 - |S11|) по комплексному S11 из fdcheck\\<папка>\\res.npz; метрики полос как fdcheck.metrics
(наибольший K_стU в полосе вместе с краями, местные минимумы в окне полосы +-120 МГц, непрерывная полоса K_стU <= 1,5
вокруг 920 и 1795 МГц) и сверяются с metrics.json расчёта.
  python -B fs_fig.py [файл.png]"""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
OUT = ROOT / "fdretune"
BANDS = {"B8": (0.880, 0.960), "B3": (1.710, 1.880)}
FC = {"B8": 0.920, "B3": 1.795}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.formatter.use_locale": False})

INK, INK2, GRID = "#0b0b0b", "#52514e", "#e1e0d9"
BAND_C = "#dce9f7"
CURVES = [
    ("FZ_c18_fd", "прежний финалист без стоек", "нестандартные зазоры 13,732 и 5,069 мм",
     dict(color="#6e6d68", lw=1.6, ls=(0, (5, 2.2)))),
    ("FS_n0_fd", "прежняя медь на стойках М3", "стандартные зазоры 14,0 и 5,0 мм",
     dict(color="#eb6834", lw=1.9, ls=(0, (1.2, 1.6)))),
    ("FS_c3_fd", "итог после перенастройки меди", "на тех же стойках и зазорах",
     dict(color="#2a78d6", lw=2.3, ls="-")),
]


def mhz(x, pos=None):
    return ("%g" % round(x)).replace("-", "\u2212")


def comma(x, pos=None):
    return ("%g" % round(x, 3)).replace(".", ",").replace("-", "\u2212")


def fmt(v, nd=2):
    return ("%.*f" % (nd, float(v))).replace(".", ",")


def load(name):
    d = np.load(FD / name / "res.npz")
    f, s = np.asarray(d["f"]), np.asarray(d["s11"])
    g = np.abs(s)
    return f, (1 + g) / (1 - np.minimum(g, 0.99999))


def band_thr(f, k, fc, thr=1.5):
    i0 = int(np.argmin(np.abs(f - fc)))
    if k[i0] > thr:
        return None
    lo = hi = i0
    while lo > 0 and k[lo - 1] <= thr:
        lo -= 1
    while hi < len(f) - 1 and k[hi + 1] <= thr:
        hi += 1

    def cr(i, j):
        return float(f[i] + (thr - k[i]) / (k[j] - k[i]) * (f[j] - f[i]))
    return [round(cr(lo - 1, lo) if lo > 0 else float(f[lo]), 4), round(cr(hi, hi + 1) if hi < len(f) - 1 else
                                                                         float(f[hi]), 4)]


def metrics(f, k):
    out = {}
    for b, (a, c) in BANDS.items():
        sel = (f >= a - 1e-9) & (f <= c + 1e-9)
        ke = np.interp([a, c], f, k)
        kmax = max(float(k[sel].max()), float(ke.max()))
        w = np.where((f > a - 0.12) & (f < c + 0.12))[0]
        mins = [[round(float(f[i]), 4), round(float(k[i]), 3)] for i in w[1:-1]
                if k[i] < k[i - 1] and k[i] <= k[i + 1] and k[i] < 2.0]
        out[b] = dict(kmax=round(kmax, 4), kedge=[round(float(x), 4) for x in ke], mins=mins,
                      band15=band_thr(f, k, FC[b]))
    return out


def check(name, mm):
    """Сверка метрик по s11 с metrics.json расчёта (тот же алгоритм fdcheck.metrics)."""
    j = json.load(open(FD / name / "metrics.json", encoding="utf-8"))["metrics"]
    bad = []
    for b in BANDS:
        x, y = mm[b], j[b]
        if abs(x["kmax"] - y["kmax"]) > 1e-4 or max(abs(p - q) for p, q in zip(x["kedge"], y["kedge"])) > 1e-4:
            bad.append("%s %s: K_стU %s / %s" % (name, b, x["kmax"], y["kmax"]))
        if [m[0] for m in x["mins"]] != [m[0] for m in y["mins"]]:
            bad.append("%s %s: минимумы %s / %s" % (name, b, x["mins"], y["mins"]))
        if (x["band15"] is None) != (y["band15"] is None) or (
                x["band15"] and max(abs(p - q) for p, q in zip(x["band15"], y["band15"])) > 1e-4):
            bad.append("%s %s: полоса %s / %s" % (name, b, x["band15"], y["band15"]))
    return bad


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "FS_K_стU.png"
    data = []
    bad = []
    for name, lab, lab2, st in CURVES:
        f, k = load(name)
        mm = metrics(f, k)
        bad += check(name, mm)
        data.append(dict(name=name, lab=lab, lab2=lab2, st=st, f=f * 1000.0, k=k, m=mm))
    if bad:
        raise SystemExit("метрики по s11 не совпали с metrics.json: " + "; ".join(bad))

    fig = plt.figure(figsize=(14.0, 13.0))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.12, 0.50], hspace=0.34, wspace=0.12, left=0.06, right=0.985,
                          top=0.915, bottom=0.02)
    ax0 = fig.add_subplot(gs[0, :])
    ax8 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])
    axt = fig.add_subplot(gs[2, :])
    fig.suptitle("K_стU антенны на кубе по частотному решателю: перенастройка меди под покупные стойки М3\n"
                 "из полиамида ПА66 (ε 3,4, tgδ 0,03), зазоры между платами 14,0 и 5,0 мм", fontsize=13.5,
                 y=0.985, linespacing=1.35)

    def deco(ax, lo, hi, ylo, yhi, title, xstep, ystep):
        for b, (a, c) in BANDS.items():
            ax.axvspan(a * 1000, c * 1000, color=BAND_C, lw=0, zorder=0)
        ax.axhline(1.5, color=INK, lw=1.0, ls=(0, (7, 2.5, 1.5, 2.5)), zorder=1)
        ax.set_xlim(lo, hi)
        ax.set_ylim(ylo, yhi)
        ax.grid(True, color=GRID, lw=0.6, zorder=0)
        ax.set_axisbelow(True)
        ax.set_xlabel("частота, МГц")
        ax.set_ylabel("K_стU")
        ax.xaxis.set_major_locator(MultipleLocator(xstep))
        ax.yaxis.set_major_locator(MultipleLocator(ystep))
        ax.xaxis.set_major_formatter(FuncFormatter(mhz))
        ax.yaxis.set_major_formatter(FuncFormatter(comma))
        for sp in ax.spines.values():
            sp.set_color("#8a8984")
        ax.set_title(title, fontsize=11.5, color=INK)

    # --- обзор 800...2000 МГц
    for d in data:
        ax0.plot(d["f"], d["k"], zorder=3, solid_capstyle="round", **d["st"])
    deco(ax0, 800, 2000, 1.0, 3.5, "Обзор 800...2000 МГц, закрашены рабочие полосы", 100, 0.5)
    ax0.text(920, 3.42, "B8\n880...960 МГц", ha="center", va="top", fontsize=9.5, color=INK2, zorder=4)
    ax0.text(1795, 3.42, "B3\n1710...1880 МГц", ha="center", va="top", fontsize=9.5, color=INK2, zorder=4)
    ax0.text(1450, 1.53, "K_стU = 1,5", ha="center", va="bottom", fontsize=9.5, color=INK, zorder=4)

    # --- увеличенные полосы
    for ax, b, lo, hi, title, x15 in ((ax8, "B8", 840, 1000, "B8: 880...960 МГц, увеличено", 920),
                                      (ax3, "B3", 1670, 1910, "B3: 1710...1880 МГц, увеличено", 1760)):
        for d in data:
            s = (d["f"] >= lo - 5) & (d["f"] <= hi + 5)
            ax.plot(d["f"][s], d["k"][s], zorder=3, solid_capstyle="round", **d["st"])
        fin = data[-1]
        for fm, km in fin["m"][b]["mins"]:
            if lo <= fm * 1000 <= hi:
                ax.plot([fm * 1000], [km], ls="", marker="o", ms=6.5, mfc=fin["st"]["color"], mec="white", mew=1.2,
                        zorder=5)
        deco(ax, lo, hi, 1.0, 1.8, title, 20, 0.1)
        ax.text(x15, 1.508, "K_стU = 1,5", ha="center", va="bottom", fontsize=9.5, color=INK, zorder=4)

    # подписи минимумов итога (частота, МГц): место подобрано по рисунку, без наездов на кривые
    m8 = data[-1]["m"]["B8"]["mins"]
    m3 = data[-1]["m"]["B3"]["mins"]
    lab_kw = dict(fontsize=9, color=INK, zorder=6,
                  arrowprops=dict(arrowstyle="-", lw=0.7, color=INK2, shrinkA=1.5, shrinkB=3.5))
    if m8:
        f0, k0 = m8[0][0] * 1000, m8[0][1]
        ax8.annotate("минимум итога %d МГц" % round(f0), (f0, k0), (f0 + 26, 1.035), ha="left", va="center",
                     **lab_kw)
    if m3:
        xt, yt = 1802.0, 1.05
        ax3.text(xt, yt, "минимумы итога\n%s МГц" % " и ".join("%d" % round(fm * 1000) for fm, km in m3),
                 ha="center", va="center", fontsize=9, color=INK, zorder=6, linespacing=1.2)
        for fm, km in m3:
            ax3.annotate("", (fm * 1000, km), (xt + (-31 if fm * 1000 < xt else 31), yt - 0.012),
                         arrowprops=lab_kw["arrowprops"], zorder=6)

    # --- таблица-легенда: образец линии, название, числа по s11 (те же, что в metrics.json)
    axt.set_xlim(0, 1)
    axt.set_ylim(0, 1)
    axt.axis("off")
    cols = [0.0, 0.27, 0.41, 0.515, 0.655, 0.83]
    heads = ["кривая", "B8: наибольший\nK_стU (880 / 960)", "минимум B8,\nМГц (K_стU)",
             "B3: наибольший\nK_стU (1710 / 1880)", "минимумы B3,\nМГц (K_стU)", "K_стU ≤ 1,5,\nМГц"]
    for x, h in zip(cols, heads):
        axt.text(x + (0.045 if x == 0 else 0), 0.865, h, ha="left", va="bottom", fontsize=9.5, color=INK2,
                 linespacing=1.15)
    axt.add_patch(Rectangle((0, 0.82), 1.0, 0.005, color="#c3c2b7", lw=0, transform=axt.transAxes))
    ys = [0.655, 0.395, 0.135]
    for d, y in zip(data, ys):
        axt.add_line(Line2D([0.0, 0.035], [y, y], transform=axt.transAxes, **d["st"]))
        bold = "bold" if d is data[-1] else "normal"
        axt.text(0.045, y + 0.05, d["lab"], ha="left", va="center", fontsize=10, color=INK, fontweight=bold)
        axt.text(0.045, y - 0.06, d["lab2"], ha="left", va="center", fontsize=8.8, color=INK2)
        mm = d["m"]
        cells = []
        for b in ("B8", "B3"):
            x = mm[b]
            cells.append("%s (%s / %s)" % (fmt(x["kmax"]), fmt(x["kedge"][0]), fmt(x["kedge"][1])))
            cells.append(" и ".join("%d (%s)" % (round(fm * 1000), fmt(km)) for fm, km in x["mins"]) or "нет")
        bands = " и ".join("%d...%d" % (round(mm[b]["band15"][0] * 1000), round(mm[b]["band15"][1] * 1000))
                           if mm[b]["band15"] else "нет" for b in ("B8", "B3"))
        for x, t in zip(cols[1:], cells + [bands]):
            axt.text(x, y, t, ha="left", va="center", fontsize=10, color=INK, fontweight=bold)
    fig.savefig(path, dpi=130, facecolor="white")
    plt.close(fig)
    print("рисунок:", path)
    for d in data:
        mm = d["m"]
        print("  %-34s B8 %s (края %s / %s, минимумы %s, K <= 1,5 %s)  B3 %s (края %s / %s, минимумы %s, K <= 1,5 %s)" % (
            d["lab"], fmt(mm["B8"]["kmax"], 3), fmt(mm["B8"]["kedge"][0], 3), fmt(mm["B8"]["kedge"][1], 3),
            mm["B8"]["mins"], mm["B8"]["band15"], fmt(mm["B3"]["kmax"], 3), fmt(mm["B3"]["kedge"][0], 3),
            fmt(mm["B3"]["kedge"][1], 3), mm["B3"]["mins"], mm["B3"]["band15"]))


if __name__ == "__main__":
    main()
