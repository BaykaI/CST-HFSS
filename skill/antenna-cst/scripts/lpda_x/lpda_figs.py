# -*- coding: utf-8 -*-
"""Рисунки по ГОСТ (стиль прошлых отчётов): КСВН, Zвх, ДН E/H нормированные, КУ(f).
  lpda_figs.py tag [N0]   (python 3.12) -> fig/<tag>/*.png + summary.json"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, MultipleLocator

sys.path.insert(0, str(Path(__file__).parent))
from lpda_post import load, span, bw

TAG = sys.argv[1] if len(sys.argv) > 1 else "final"
N0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1
ROOT = Path(r"C:\Users\koste\HFSS\LPDA_X")
import os
NOCAP = bool(os.environ.get("NOCAP"))                     # для Word: подпись в документе, не на рисунке
OUT = ROOT / "fig" / TAG / ("word" if NOCAP else ""); OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 13, "mathtext.fontset": "stix", "savefig.dpi": 300})
GREEN, RED, BLUE, BLACK = "#00a651", "#e41a1c", "#1f5fbf", "black"
F1, F2, F0 = 8.75, 11.25, 10.0
SUM = {}


def c(v, n=2):
    return ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")


def fmt(n):
    return FuncFormatter(lambda v, _: c(v, n))


def gost(ax, yl, xl):
    ax.grid(True, color="black", lw=0.6)
    ax.text(0.0, 1.03, yl, transform=ax.transAxes, ha="left", va="bottom", fontsize=14, fontweight="bold")
    ax.text(1.0, -0.11, xl, transform=ax.transAxes, ha="right", va="top", fontsize=14, fontweight="bold", style="italic")


def caption(fig, text):
    if NOCAP:
        fig.subplots_adjust(bottom=0.12)
        return
    fig.text(0.5, 0.012, text, ha="center", va="bottom", fontsize=13)


def crossings(x, y, lvl):
    out = []
    for i in range(len(x) - 1):
        a, b = y[i] - lvl, y[i + 1] - lvl
        if a * b < 0:
            out.append(x[i] - a * (x[i + 1] - x[i]) / (b - a))
    return out


n = N0
# ------------------------------------------------------------------ КСВН
j, f, s, v = load(TAG)
sel = (f >= F1) & (f <= F2)
fig, ax = plt.subplots(figsize=(8.5, 5.6))
fig.subplots_adjust(left=0.09, right=0.97, top=0.9, bottom=0.2)
ax.axvspan(F1, F2, color="#d9d9d9", lw=0, zorder=0)
ax.plot(f, v, color=GREEN, lw=3, zorder=3)
ax.axhline(1.4, color=RED, lw=3, zorder=4)
ax.text(0.015, 0.93, "красная линия: КстU доп = 1,4", transform=ax.transAxes, color=RED, fontsize=12, ha="left",
        va="top", bbox=dict(fc="white", ec="none", pad=1), zorder=8)
YMAX = 2.0
for k, fm in enumerate((F1, F0, F2)):
    vm = float(np.interp(fm, f, v))
    ax.plot([fm], [vm], "o", ms=8, mfc="white", mec="black", mew=1.8, zorder=6)
    pos = ((F1 - 0.45, 1.72), (F0, 1.85), (F2 + 0.45, 1.72))[k]
    ax.annotate("%s ГГц\nКстU = %s" % (c(fm, 2 if k != 1 else 0), c(vm)), (fm, vm), xytext=pos, ha="center", fontsize=11,
                zorder=7, bbox=dict(boxstyle="round,pad=0.25", fc="#fff8c4", ec="black", lw=0.8),
                arrowprops=dict(arrowstyle="-", color="black", lw=0.9))
mins = [i for i in range(1, len(f) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1] and F1 - 0.05 < f[i] < F2 + 0.05]
for i in mins:
    ax.plot([f[i]], [v[i]], "v", ms=9, color="black", zorder=6)
im = int(np.argmax(np.where(sel, v, 0)))
ax.annotate("max в полосе\nКстU = %s" % c(v[im]), (f[im], v[im]), xytext=(f[im], 1.55 if v[im] < 1.45 else YMAX - 0.12),
            ha="center", fontsize=11, zorder=7, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.8),
            arrowprops=dict(arrowstyle="-", color="black", lw=0.9))
b = span(f, v, 1.4)
for x0 in (b or ()):
    if 7.5 < x0 < 12.5:
        ax.plot([x0], [1.4], "D", ms=7, color="black", zorder=6)
ax.set_xlim(7.5, 12.5); ax.set_ylim(1, YMAX)
ax.xaxis.set_major_locator(MultipleLocator(0.5)); ax.yaxis.set_major_locator(MultipleLocator(0.1))
ax.xaxis.set_major_formatter(fmt(1)); ax.yaxis.set_major_formatter(fmt(1))
gost(ax, r"К$_\mathregular{стU}$", "f, ГГц")
caption(fig, "Рисунок %d. Частотная зависимость КСВН на входе антенны\n(серым показана рабочая полоса 8,75-11,25 ГГц)" % n)
fig.savefig(OUT / ("Рис%d_КСВН.png" % n)); plt.close(fig)
SUM.update(vswr_max=float(v[sel].max()), vswr_max_f=float(f[im]), vswr_min=float(v[sel].min()),
           band14=None if not b else [float(b[0]), float(b[1])], mins=[[float(f[i]), float(v[i])] for i in mins],
           vswr_at={("%g" % fm): float(np.interp(fm, f, v)) for fm in (F1, F0, F2)})
n += 1

# ------------------------------------------------------------------ Zвх
z = 50 * (1 + s) / (1 - s)
fig, ax = plt.subplots(figsize=(8.5, 5.6))
fig.subplots_adjust(left=0.09, right=0.97, top=0.9, bottom=0.2)
ax.axvspan(F1, F2, color="#d9d9d9", lw=0, zorder=0)
ax.plot(f, z.real, color=BLUE, lw=3, label="1 - активная часть R$_\\mathregular{вх}$")
ax.plot(f, z.imag, color=RED, lw=2.4, ls="--", label="2 - реактивная часть X$_\\mathregular{вх}$")
ax.axhline(50, color="black", lw=1.4, ls=":")
ax.text(12.45, 51.5, "50 Ом", ha="right", va="bottom", fontsize=12)
ax.set_xlim(7.5, 12.5); ax.set_ylim(-40, 100)
ax.xaxis.set_major_locator(MultipleLocator(0.5)); ax.yaxis.set_major_locator(MultipleLocator(10))
ax.xaxis.set_major_formatter(fmt(1)); ax.yaxis.set_major_formatter(fmt(0))
ax.legend(loc="upper left", fontsize=11, frameon=True, framealpha=1, edgecolor="black")
gost(ax, r"Z$_\mathregular{вх}$, Ом", "f, ГГц")
caption(fig, "Рисунок %d. Входное сопротивление антенны (порт 50 Ом)\n1 - R$_\\mathregular{вх}$, 2 - X$_\\mathregular{вх}$" % n)
fig.savefig(OUT / ("Рис%d_Zвх.png" % n)); plt.close(fig)
n += 1

# ------------------------------------------------------------------ ДН
ff = json.load(open(ROOT / "res" / TAG / "ff.json"))
planes = [("phi0", "E", "φ = 0°, плоскость диполей"), ("phi90", "H", "φ = 90°, перпендикулярно плате")]
freqs = [("8.75", BLUE, "1"), ("10", GREEN, "2"), ("11.25", RED, "3")]
SUM["ff"] = {}
for key, pl, pdesc in planes:
    fig, ax = plt.subplots(figsize=(8.5, 6.0))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.9, bottom=0.22)
    for fq, col, num in freqs:
        r = ff[fq]
        th = np.array(r["th"]); y0 = np.array(r[key])
        gm = max(max(r["phi0"]), max(r["phi90"]))
        y = y0 - gm
        ax.plot(th, y, color=col, lw=3 if num == "2" else 2.2, zorder=3, label="%s - %s ГГц" % (num, c(float(fq), 2 if num != "2" else 0)))
        imx = int(np.argmax(y)); tm = th[imx]
        cr = crossings(th, y, -3.0)
        lft = max([t for t in cr if t < tm], default=None); rgt = min([t for t in cr if t > tm], default=None)
        i180 = int(np.argmin(abs(abs(th) - 180)))
        SUM["ff"].setdefault(fq, {})[pl] = dict(G=float(y0.max()), th_max=float(tm), bw=None if lft is None or rgt is None else float(rgt - lft),
                                               fb=float(y0[int(np.argmin(abs(th)))] - y0[i180]))
        if num == "2":
            ax.plot([tm], [y[imx]], "v", ms=10, color="black", zorder=6)
            ax.annotate("max: θ = %s°, КУ = %s дБи" % (c(tm, 0), c(y0.max(), 1)), (tm, y[imx]), xytext=(tm + 80, 3.6),
                        ha="center", va="center", fontsize=11, bbox=dict(boxstyle="round,pad=0.25", fc="#fff8c4", ec="black", lw=0.8),
                        arrowprops=dict(arrowstyle="-", color="black", lw=0.9), zorder=7)
            for t in (lft, rgt):
                if t is None:
                    continue
                ax.plot([t], [-3], "o", ms=8, mfc="white", mec="black", mew=1.8, zorder=6)
                ax.annotate("%s°" % c(t, 0), (t, -3), xytext=(t + (-26 if t < tm else 26), -0.8), ha="center", fontsize=11,
                            arrowprops=dict(arrowstyle="-", color="black", lw=0.8), zorder=7)
            if lft is not None and rgt is not None:
                ax.text(0.5, 0.03, "10 ГГц: 2θ$_\\mathregular{0,5}$ = %s°" % c(rgt - lft, 0), transform=ax.transAxes,
                        ha="center", va="bottom", fontsize=12, bbox=dict(fc="white", ec="black", lw=0.8, pad=3))
    ax.legend(loc="upper left", bbox_to_anchor=(0.005, 0.86), fontsize=11, frameon=True, framealpha=1, edgecolor="black",
              handlelength=1.8)
    ax.axhline(-3, color="black", ls="--", lw=1.4, zorder=2)
    ax.text(176, -2.6, "−3 дБ", fontsize=12, va="bottom", ha="right")
    ax.set_xlim(-180, 180); ax.set_ylim(-40, 6)
    ax.xaxis.set_major_locator(MultipleLocator(30)); ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.xaxis.set_major_formatter(fmt(0)); ax.yaxis.set_major_formatter(fmt(0))
    gost(ax, "F, дБ", "θ, град.")
    caption(fig, "Рисунок %d. Нормированная ДН в плоскости %s (%s)\n1 - 8,75 ГГц, 2 - 10 ГГц, 3 - 11,25 ГГц" % (n, pl, pdesc))
    fig.savefig(OUT / ("Рис%d_ДН_плоскость_%s.png" % (n, pl))); plt.close(fig)
    n += 1

# ------------------------------------------------------------------ КУ(f)
fq = sorted(ff, key=float)
F = np.array([float(x) for x in fq])
G = np.array([max(max(ff[x]["phi0"]), max(ff[x]["phi90"])) for x in fq])
FB = np.array([SUM["ff"].get(x, {}).get("E", {}).get("fb", np.nan) if x in SUM["ff"] else
               (lambda r: np.array(r["phi0"])[int(np.argmin(abs(np.array(r["th"]))))] -
                np.array(r["phi0"])[int(np.argmin(abs(abs(np.array(r["th"])) - 180)))])(ff[x]) for x in fq])
fig, ax = plt.subplots(figsize=(8.5, 5.0))
fig.subplots_adjust(left=0.09, right=0.97, top=0.9, bottom=0.21)
ax.axvspan(F1, F2, color="#d9d9d9", lw=0, zorder=0)
ax.plot(F, G, "-o", color=BLUE, lw=3, ms=7, mfc="white", mew=1.8, zorder=3)
for x, y in zip(F, G):
    if abs(x - F1) < 1e-6 or abs(x - F0) < 1e-6 or abs(x - F2) < 1e-6:
        ax.annotate(c(y, 1), (x, y), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=11)
ax.set_xlim(7.5, 12.5); ax.set_ylim(np.floor(G.min()) - 2, np.ceil(G.max()) + 1)
ax.xaxis.set_major_locator(MultipleLocator(0.5)); ax.yaxis.set_major_locator(MultipleLocator(1))
ax.xaxis.set_major_formatter(fmt(1)); ax.yaxis.set_major_formatter(fmt(0))
gost(ax, "G, дБи", "f, ГГц")
caption(fig, "Рисунок %d. Коэффициент усиления в направлении максимума\n(серым показана рабочая полоса)" % n)
fig.savefig(OUT / ("Рис%d_КУ.png" % n)); plt.close(fig)
SUM["gain"] = {"f": F.tolist(), "G": G.tolist(), "fb": FB.tolist()}
SUM["vars"] = j["vars"]; SUM["N"] = j["N"]
json.dump(SUM, open(OUT / "summary.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("ok", sorted(p.name for p in OUT.iterdir()))
