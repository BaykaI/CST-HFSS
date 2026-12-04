# -*- coding: utf-8 -*-
"""Рисунки по ГОСТ для билета 26: КСВН (полоса серым, красная линия 1,2), нормированные ДН E/H.
  b26_figs.py tag   (python 3.12) -> fig/*.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(r"C:\Users\koste\HFSS\bilet26")
TAG = sys.argv[1]
OUT = ROOT / "fig"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 13, "mathtext.fontset": "stix", "savefig.dpi": 300})
GREEN, RED, BLUE = "#00a651", "#e41a1c", "#1f5fbf"
F1, F0, F2 = 1480.5, 1575.0, 1669.5
c = lambda v, n=2: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
fmt = lambda n: FuncFormatter(lambda v, _: c(v, n))


def gost(ax, yl, xl):
    ax.grid(True, color="black", lw=0.6)
    ax.text(0.0, 1.03, yl, transform=ax.transAxes, ha="left", va="bottom", fontsize=14, fontweight="bold")
    ax.text(1.0, -0.11, xl, transform=ax.transAxes, ha="right", va="top", fontsize=14, fontweight="bold", style="italic")


j = json.load(open(ROOT / "res" / TAG / "s11.json"))
f = np.array(j["f"]) * 1000; s = np.array(j["re"]) + 1j * np.array(j["im"])
g = abs(s); v = (1 + g) / (1 - g)
sel = (f >= F1) & (f <= F2)
fig, ax = plt.subplots(figsize=(8.5, 5.6)); fig.subplots_adjust(left=0.09, right=0.97, top=0.9, bottom=0.2)
ax.axvspan(F1, F2, color="#d9d9d9", lw=0, zorder=0)
ax.plot(f, v, color=GREEN, lw=3, zorder=3)
ax.axhline(1.2, color=RED, lw=3, zorder=4)
ax.text(0.015, 0.93, "красная линия: КстU доп = 1,2", transform=ax.transAxes, color=RED, fontsize=12, va="top",
        bbox=dict(fc="white", ec="none", pad=1), zorder=8)
for k, fm in enumerate((F1, F0, F2)):
    vm = float(np.interp(fm, f, v))
    ax.plot([fm], [vm], "o", ms=8, mfc="white", mec="black", mew=1.8, zorder=6)
    ax.annotate("%s МГц\nКстU = %s" % (c(fm, 1 if k != 1 else 0), c(vm)), (fm, vm),
                xytext=((F1 - 60, 1.62), (F0, 1.75), (F2 + 60, 1.62))[k], ha="center", fontsize=11, zorder=7,
                bbox=dict(boxstyle="round,pad=0.25", fc="#fff8c4", ec="black", lw=0.8), arrowprops=dict(arrowstyle="-", lw=0.9))
mins = [i for i in range(1, len(f) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1] and F1 - 20 < f[i] < F2 + 20]
for i in mins:
    ax.plot([f[i]], [v[i]], "v", ms=9, color="black", zorder=6)
    ax.annotate("%s МГц\n%s" % (c(f[i], 0), c(v[i])), (f[i], v[i]), xytext=(0, 26), textcoords="offset points",
                ha="center", fontsize=10, zorder=7, bbox=dict(fc="white", ec="none", pad=0.5))
ax.set_xlim(1350, 1800); ax.set_ylim(1, 2)
ax.xaxis.set_major_locator(MultipleLocator(50)); ax.yaxis.set_major_locator(MultipleLocator(0.1))
ax.xaxis.set_major_formatter(fmt(0)); ax.yaxis.set_major_formatter(fmt(1))
gost(ax, r"К$_\mathregular{стU}$", "f, МГц")
fig.text(0.5, 0.012, "Рисунок 1. Частотная зависимость КСВН на входе антенны\n(серым показана полоса 1480,5-1669,5 МГц)",
         ha="center", va="bottom")
fig.savefig(OUT / "Рис1_КСВН.png"); plt.close(fig)
print("КСВН в полосе max %.3f, минимумы %s" % (v[sel].max(), [(round(f[i]), round(v[i], 3)) for i in mins]))

ff = json.load(open(ROOT / "res" / TAG / "ff.json"))
info = {}
for n, (key, pl, pdesc) in enumerate((("phi0", "E", "φ = 0°"), ("phi90", "H", "φ = 90°")), start=2):
    fig, ax = plt.subplots(figsize=(8.5, 6.0)); fig.subplots_adjust(left=0.09, right=0.97, top=0.9, bottom=0.22)
    for (fq, col, num) in (("1.4805", BLUE, "1"), ("1.575", GREEN, "2"), ("1.6695", RED, "3")):
        r = ff[fq]; th = np.array(r["th"]); y0 = np.array(r[key]); gm = max(max(r["phi0"]), max(r["phi90"]))
        y = y0 - gm
        ax.plot(th, y, color=col, lw=3 if num == "2" else 2.2, label="%s - %s МГц, КУ %s дБи" % (num, c(float(fq) * 1000, 1 if num != "2" else 0), c(y0.max(), 1)))
        im = int(np.argmax(y))
        cr = [th[i] - (y[i] + 3) * (th[i + 1] - th[i]) / (y[i + 1] - y[i]) for i in range(len(th) - 1) if (y[i] + 3) * (y[i + 1] + 3) < 0]
        lft = max([t for t in cr if t < th[im]], default=np.nan); rgt = min([t for t in cr if t > th[im]], default=np.nan)
        info.setdefault(fq, {})[pl] = (float(y0.max()), float(rgt - lft))
        if num == "2":
            for t in (lft, rgt):
                ax.plot([t], [-3], "o", ms=8, mfc="white", mec="black", mew=1.8, zorder=6)
                ax.annotate("%s°" % c(t, 0), (t, -3), xytext=(t + (-24 if t < 0 else 24), -0.8), ha="center", fontsize=11,
                            arrowprops=dict(arrowstyle="-", lw=0.8))
            ax.text(0.5, 0.03, "1575 МГц: 2θ$_\\mathregular{0,5}$ = %s°" % c(rgt - lft, 0), transform=ax.transAxes, ha="center",
                    fontsize=12, bbox=dict(fc="white", ec="black", lw=0.8, pad=3))
    ax.axhline(-3, color="black", ls="--", lw=1.4); ax.text(176, -2.6, "−3 дБ", ha="right", va="bottom", fontsize=12)
    ax.legend(loc="upper left", bbox_to_anchor=(0.005, 0.86), fontsize=10.5, framealpha=1, edgecolor="black")
    ax.set_xlim(-180, 180); ax.set_ylim(-40, 5)
    ax.xaxis.set_major_locator(MultipleLocator(30)); ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.xaxis.set_major_formatter(fmt(0)); ax.yaxis.set_major_formatter(fmt(0))
    gost(ax, "F, дБ", "θ, град.")
    fig.text(0.5, 0.012, "Рисунок %d. Нормированная ДН в плоскости %s (%s)\n1 - 1480,5 МГц, 2 - 1575 МГц, 3 - 1669,5 МГц" % (n, pl, pdesc),
             ha="center", va="bottom")
    fig.savefig(OUT / ("Рис%d_ДН_%s.png" % (n, pl))); plt.close(fig)
json.dump(info, open(OUT / "ff_info.json", "w"))
print("ДН", info)
