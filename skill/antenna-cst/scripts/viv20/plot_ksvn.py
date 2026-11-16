# -*- coding: utf-8 -*-
"""График КСВН Вивальди варианта 20: без цепи, с цепью (fd и fdx), полоса ТЗ, предел 1,7.
  plot_ksvn.py out.png tag:подпись [tag:подпись ...]"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = r"C:\WORK\viv20\runs\%s\data.npz"
out = sys.argv[1]
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
ax.axvspan(1312.5, 1687.5, color="#dfe9f5", zorder=0, label="полоса ТЗ 1312,5-1687,5 МГц (25 %)")
ax.axhline(1.7, color="#b03030", lw=1.2, ls="--", label="предел ТЗ K_стU = 1,7")
sty = [dict(color="0.55", lw=1.4, ls=":"), dict(color="#1f4e8c", lw=2.0), dict(color="#e07b00", lw=1.6, ls="--")]
for i, a in enumerate(sys.argv[2:]):
    tag, lab = a.split(":", 1)
    d = np.load(R % tag)
    f, g = d["f"] * 1000, np.abs(d["s11"])
    v = (1 + g) / (1 - np.minimum(g, 0.999))
    sel = (f >= 1312.5) & (f <= 1687.5)
    ax.plot(f, v, label="%s, в полосе ≤ %s" % (lab, ("%.2f" % v[sel].max()).replace(".", ",")), **sty[i % 3])
ax.set_xlim(1100, 1900)
ax.set_ylim(1, 3)
ax.set_xlabel("f, МГц")
ax.set_ylabel("K_стU")
ax.grid(True, color="0.85")
ax.legend(loc="upper right", fontsize=9)
ax.set_title("Антенна Вивальди L-диапазона (вариант 20): K_стU на входе")
fig.tight_layout()
fig.savefig(out)
print("ok")
