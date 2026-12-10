# -*- coding: utf-8 -*-
"""K_стU двух вариантов (двусторонние и односторонние платы) при допусках изготовления: строка на вариант,
столбцы B8 и B3. Нет расчёта - кривая пропускается.
  python tol_compare.py [--out файл.png]"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(r"C:\WORK\cube_ant")
args = sys.argv[1:]
out = Path(args[args.index("--out") + 1]) if "--out" in args else ROOT / "устойчивость" / "допуски_одно_двусторонние.png"
fmt = FuncFormatter(lambda v, p: ("%g" % v).replace(".", ","))
c = lambda v: ("%.2f" % v).replace(".", ",")  # noqa: E731

ROWS = [
    ("Двусторонние платы (2 из 3)", [
        ("R3_n5", "номинал", "#1f6fd1", "-", 2.2),
        ("R3_z_fc", "мелкая сетка и кабель", "#555555", ":", 1.4),
        ("R3_z_e47", "ε 4,7", "#2a9d3c", "--", 1.4),
        ("R3_z_chi", "ε 4,7 и платы 0,69", "#8a5cc7", "-.", 1.4),
        ("R3_z_etf", "подтрав меди 0,05", "#d1531f", "-", 1.6)]),
    ("Все платы односторонние", [
        ("S1_e2", "номинал", "#1f6fd1", "-", 2.2),
        ("S1_f2", "мелкая сетка и кабель", "#555555", ":", 1.4),
        ("S1_t_e47", "ε 4,7", "#2a9d3c", "--", 1.4),
        ("S1_t_g2p", "зазор под диском +0,2", "#8a5cc7", "-.", 1.4),
        ("S1_t_et", "подтрав меди 0,05", "#d1531f", "-", 1.6)]),
]
BANDS = ((0.84, 1.0, "B8", 0.88, 0.96), (1.66, 1.93, "B3", 1.71, 1.88))
YMAX = 3.0

fig, axs = plt.subplots(2, 2, figsize=(14, 9.6), squeeze=False)
for ri, (rname, cases) in enumerate(ROWS):
    for ci, (a, b, bn, lo, hi) in enumerate(BANDS):
        ax = axs[ri][ci]
        ax.axvspan(lo, hi, color="#e6eef8")
        for tag, lab, col, ls, lw in cases:
            p = ROOT / "runs" / tag / "s11.npz"
            if not p.exists():
                ax.plot([], [], ls, color=col, lw=lw, label="%s: нет расчёта" % lab)
                continue
            z = np.load(p)
            f, K = z["f"], z["K"]
            s = (f >= a) & (f <= b)
            sb = (f >= lo) & (f <= hi)
            km = float(K[sb].max())
            ax.plot(f[s], np.minimum(K[s], YMAX + 0.5), ls, color=col, lw=lw,
                    label="%s: наибольший %s%s" % (lab, c(km), " (выше шкалы)" if km > YMAX else ""))
        ax.axhline(1.5, color="#c00", lw=1, ls=":")
        ax.text(b, 1.52, "1,5", color="#c00", ha="right", fontsize=9)
        ax.set_xlim(a, b)
        ax.set_ylim(1, YMAX)
        ax.xaxis.set_major_formatter(fmt)
        ax.yaxis.set_major_formatter(fmt)
        ax.set_xlabel("частота, ГГц")
        ax.set_ylabel("K_стU")
        ax.set_title("%s, полоса %s" % (rname, bn), fontsize=11)
        ax.grid(True, color="#ddd", lw=0.5)
        ax.legend(fontsize=8, loc="upper center")
fig.suptitle("K_стU при допусках изготовления: высота 21 мм, куб 300 мм (заливка: рабочая полоса)", fontsize=11)
fig.tight_layout()
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, dpi=130)
print(out)
