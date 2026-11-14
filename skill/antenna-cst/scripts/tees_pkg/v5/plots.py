# -*- coding: utf-8 -*-
"""Графики характеристик тройника v5 (из sp.npz - S-матрица итогового проекта) -> <out>\\*.png
  plots.py <папка>"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

W = Path(r"C:\WORK\tees_pkg\v5")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else W / "work" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
BAND = (13.6, 14.4)
d = np.load(W / "sp.npz")
f = d["f"]
S = {k: d[k] for k in d.files if k.startswith("S")}
sel = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
vs = lambda s: (1 + np.abs(s)) / (1 - np.abs(s))
db = lambda s: 20 * np.log10(np.abs(s))
comma = FuncFormatter(lambda v, p: ("%g" % round(v, 6)).replace(".", ","))
ru = lambda s: s.replace(".", ",")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
COL = {1: "#1f5fbf", 2: "#c0392b", 3: "#2e9e5b", 4: "#8e44ad"}
NAME = {1: "порт 1 (Н-плечо)", 2: "порт 2 (Е-плечо)", 3: "порт 3 (боковое, Z = 0)", 4: "порт 4 (боковое, Z = 35)"}
SUB = "Тройник v5, куб 35 мм, волновод 16×8; расчёт CST 2026 (TD, сетка 30 шагов/λ, металл PEC)"


def axes(a, ylab):
    a.axvspan(*BAND, color="#e8eef7", lw=0, zorder=0)
    a.set_xlim(f.min(), f.max())
    a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц")
    a.set_ylabel(ylab)
    a.xaxis.set_major_formatter(comma)
    a.yaxis.set_major_formatter(comma)


def band_label(a, y):
    a.text(sum(BAND) / 2, y, ru("рабочая полоса %g–%g ГГц" % BAND), ha="center", va="top", fontsize=9, color="#555")


# ------------------------------------------------------------------ КСВН
fig, a = plt.subplots(figsize=(10, 5.2))
axes(a, "КСВН")
for k in (1, 2, 3, 4):
    v = vs(S["S%d%d" % (k, k)])
    a.plot(f, v, lw=2.0 if k < 3 else 1.6, ls="-" if k != 4 else "--", color=COL[k],
           label=ru("%s: макс. в полосе %.3f" % (NAME[k], v[sel].max())))
a.axhline(1.2, color="#555", ls="--", lw=1.2, label="требование: КСВН ≤ 1,2")
a.set_ylim(1.0, 1.3)
band_label(a, 1.297)
a.set_title("КСВН всех портов\n" + SUB, fontsize=10)
a.legend(loc="upper left", bbox_to_anchor=(0.0, 0.93), fontsize=9, frameon=True, framealpha=0.9)
fig.tight_layout()
fig.savefig(OUT / "КСВН.png", dpi=130)
plt.close(fig)

# ------------------------------------------------------------------ деление мощности
fig, axs = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
for a, src, nm in ((axs[0], 1, "из Н-плеча (порт 1)"), (axs[1], 2, "из Е-плеча (порт 2)")):
    axes(a, "Коэффициент передачи, дБ")
    for dst, ls in ((3, "-"), (4, "--")):
        s = db(S["S%d%d" % (dst, src)])
        a.plot(f, s, lw=2, ls=ls, color=COL[dst], label=ru("S%d%d → порт %d: %.3f…%.3f дБ в полосе" % (dst, src, dst, s[sel].min(), s[sel].max())))
    a.axhline(-10 * np.log10(2), color="#555", ls=":", lw=1.2, label="идеал −3,010 дБ")
    a.set_ylim(-3.20, -2.95)
    band_label(a, -2.952)
    a.set_title("Деление мощности " + nm, fontsize=10)
    a.legend(loc="lower center", fontsize=9, frameon=True, framealpha=0.9)
fig.suptitle(SUB, fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "Деление_мощности.png", dpi=130)
plt.close(fig)

# ------------------------------------------------------------------ фазы
fig, a = plt.subplots(figsize=(10, 4.8))
axes(a, "Разность фаз выходов (порт 3 − порт 4), град")
for src, col, nm in ((1, COL[1], "из Н-плеча: φ(S31) − φ(S41)"), (2, COL[2], "из Е-плеча: φ(S32) − φ(S42)")):
    ph = np.angle(S["S3%d" % src] / S["S4%d" % src], deg=True)
    if src == 2:
        ph = np.mod(ph, 360)
    a.plot(f, ph, lw=2.2, color=col, label=ru("%s: %.2f…%.2f° в полосе" % (nm, ph[sel].min(), ph[sel].max())))
a.set_ylim(-20, 200)
a.set_yticks([0, 45, 90, 135, 180])
band_label(a, 198)
a.set_title("Фазы выходов: синфазно из Н-плеча, противофазно из Е-плеча\n" + SUB, fontsize=10)
a.legend(loc="center right", fontsize=9, frameon=True, framealpha=0.9)
fig.tight_layout()
fig.savefig(OUT / "Фазы.png", dpi=130)
plt.close(fig)

# ------------------------------------------------------------------ развязки и баланс
fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
a = axs[0]
axes(a, "дБ")
s21, s43 = db(S["S21"]), db(S["S43"])
a.plot(f, s21, lw=2, color=COL[2], label=ru("S21 (Е ↔ Н): не хуже %.1f дБ в полосе" % s21[sel].max()))
a.plot(f, s43, lw=2, color=COL[3], label=ru("S43 (боковые 3 ↔ 4): не хуже %.1f дБ в полосе" % s43[sel].max()))
a.set_ylim(-110, 0)
band_label(a, -1)
a.set_title("Развязки", fontsize=10)
a.legend(loc="center right", fontsize=9, frameon=True, framealpha=0.9)
a = axs[1]
axes(a, "дБ")
for src, col, nm in ((1, COL[1], "из Н: |S31| − |S41|"), (2, COL[2], "из Е: |S32| − |S42|")):
    dd = db(S["S3%d" % src]) - db(S["S4%d" % src])
    a.plot(f, dd, lw=2, color=col, label=ru("%s, в полосе ≤ %.4f дБ" % (nm, np.abs(dd[sel]).max())))
a.set_ylim(-0.01, 0.01)
band_label(a, 0.0099)
a.set_title("Амплитудный разбаланс выходов", fontsize=10)
a.legend(loc="lower center", fontsize=9, frameon=True, framealpha=0.9)
fig.suptitle(SUB, fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "Развязки_и_баланс.png", dpi=130)
plt.close(fig)
print("графики:", sorted(p.name for p in OUT.glob("*.png")))
