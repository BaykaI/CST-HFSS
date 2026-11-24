# -*- coding: utf-8 -*-
"""Рисунок-сводка: сдвиги мод u/v от b0 и (центр КП, Q*d/f) для всех вариантов."""
import glob, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from modes import analyse
RUNS = r"C:\WORK\patch24\meta\runs"
tags = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RUNS, "*", "data.npz")))
tags = [t for t in tags if t not in ("b0", "m1_g0")]
b = analyse("b0", verbose=False)["rho"]
rows = []
for t in tags:
    r = analyse(t, verbose=False)["rho"]
    rows.append((t, 1000 * (r["fu"] - b["fu"]), 1000 * (r["fv"] - b["fv"]), np.sqrt(r["fu"] * r["fv"]), r["qs"], r["Q"]))
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
y = np.arange(len(rows))
ax[0].barh(y - 0.2, [r[1] for r in rows], 0.4, label="мода u (длинная диагональ)", color="#4c78a8")
ax[0].barh(y + 0.2, [r[2] for r in rows], 0.4, label="мода v (срезанная диагональ)", color="#e45756")
ax[0].set_yticks(y)
ax[0].set_yticklabels([r[0] for r in rows], fontsize=8)
ax[0].set_xlabel("сдвиг от патча без МП, МГц")
ax[0].legend(fontsize=8)
ax[0].grid(alpha=0.3)
ax[0].set_title("Симметричная МП тянет v вдвое сильнее u; ccut выравнивает", fontsize=9)
ax[1].axhspan(0.85, 1.1, color="0.9")
ax[1].axvspan(2.44, 2.46, color="#d8f0d8")
ax[1].plot([np.sqrt(b["fu"] * b["fv"])], [b["qs"]], "k*", ms=12, label="b0")
for t, du, dv, c, qs, q in rows:
    ax[1].plot(c, qs, "o", color="#e45756" if qs < 0.8 else "#2e7d32")
    ax[1].annotate("%s (Q %.1f)" % (t, q), (c, qs), fontsize=7, xytext=(3, 3), textcoords="offset points")
ax[1].set_xlabel("центр круговой поляризации sqrt(f_u f_v), ГГц")
ax[1].set_ylabel("Q*d/f (круговая при 0,85-1,1)")
ax[1].grid(alpha=0.3)
ax[1].legend(fontsize=8)
ax[1].set_title("Цель: зелёная полоса по центру и серая по Q*d/f", fontsize=9)
fig.tight_layout()
fig.savefig(r"C:\WORK\patch24\meta\panel\L_coupled\sum_shifts.png", dpi=100)
print("ok")
