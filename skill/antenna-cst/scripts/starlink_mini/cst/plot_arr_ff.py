# -*- coding: utf-8 -*-
"""ДН решётки по сечениям из post.json: основная КП и кросс (та же нормировка), уровень -3 дБ, КУ отдельно.
  plot_arr_ff.py out.png tag[:подпись] [tag2[:подпись] ...]"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = Path(r"C:\WORK\starlink_mini\cst\arr")
out = sys.argv[1]
items = [(a.split(":", 1) + [a])[:2] for a in sys.argv[2:]]
fig, axs = plt.subplots(1, 2, figsize=(14, 5), dpi=130, sharey=True)
cols = ["#1f4e8c", "#e07b00", "#2a9d5c", "#8e44ad", "#c0392b", "0.3", "#16a085", "#d35400"]
c = lambda x, n=1: ("%.*f" % (n, x)).replace(".", ",")
for j, (tag, lab) in enumerate(items):
    P = json.load(open(R / tag / "post.json", encoding="utf-8"))
    A = P["A"]
    for nm, cu in P.get("cuts", {}).items():
        th = np.array(cu["th"])
        n = cu["n"]
        co = np.array(cu["GR"] if A["pol"] == "R" else cu["GL"])
        xp = np.array(cu["GL"] if A["pol"] == "R" else cu["GR"])
        m = co.max()
        for k, ax in enumerate(axs):
            if k == 1 and A["th0"] != 0:
                continue      # поперечное сечение через нормаль не содержит отклонённый луч
            sl = slice(k * n, (k + 1) * n)
            ax.plot(th, 10 * np.log10(np.maximum(co[sl] / m, 1e-6)), color=cols[j % 8], lw=1.6,
                    label="%s: КУ %s дБи" % (lab, c(10 * np.log10(m))) if k == 0 else lab)
            ax.plot(th, 10 * np.log10(np.maximum(xp[sl] / m, 1e-6)), color=cols[j % 8], lw=0.9, ls=":",
                    label="%s, кросс" % lab)
for k, ax in enumerate(axs):
    ax.axhline(-3, color="#b03030", ls="--", lw=1, label="уровень -3 дБ" if k == 0 else None)
    ax.set_xlim(-90, 90)
    ax.set_ylim(-40, 1)
    ax.set_xticks(range(-90, 91, 15))
    ax.grid(True, color="0.85")
    ax.set_xlabel("θ, град")
    ax.set_title("сечение в плоскости отклонения φ = φ₀" if k == 0 else "поперечное сечение (только лучи по нормали)")
axs[0].set_ylabel("F(θ), дБ (нормировка к максимуму основной КП)")
axs[0].legend(fontsize=7, loc="lower left")
fig.suptitle("ДН решётки Starlink Mini (473 элемента, полноволновой расчёт): основная круговая поляризация и кросс")
fig.tight_layout()
fig.savefig(out)
print("ok")
