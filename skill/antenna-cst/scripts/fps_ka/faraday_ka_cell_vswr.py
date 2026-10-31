# -*- coding: utf-8 -*-
"""КСВН элемента в решётке (по круговой волне со стороны облучателя) из cell_summary.json: полоса закрашена,
минимумы подписаны; плюс потери. → results_faraday_ka/FIG9_KSVN_cell.png"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
from scipy.signal import argrelmin, savgol_filter

FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
ROOT = r"C:\Users\koste\HFSS\results_faraday_ka"
P = json.load(open(os.path.join(ROOT, "params.json")))
S = json.load(open(os.path.join(ROOT, "cell", "cell_summary.json")))
f = np.array(S["f"]); F1, F2 = P["f1"], P["f2"]
ru = lambda x, nd=2: ("%.*f" % (nd, x)).replace(".", ",")
ms = sorted(float(k) for k in S if k not in ("f", "sense"))
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
for m in ms:
    r = S[str(m)]
    g = 10 ** (np.array(r["rl"]) / 20); v = (1 + g) / (1 - g)
    ax[0].plot(f, v, label="m = %s" % ru(m, 2))
    ax[1].plot(f, r["il"], label="m = %s" % ru(m, 2))
    if m == max(ms):
        vs = savgol_filter(v, 7, 2) if len(v) > 7 else v
        idx = argrelmin(vs)[0]
        keep = []
        for i in idx:                                # слить минимумы ближе 0,12 ГГц
            if not keep or f[i] - f[keep[-1]] > 0.12:
                keep.append(i)
        for i in keep:
            ax[0].annotate("%s\n%s ГГц" % (ru(v[i]), ru(f[i])), (f[i], v[i]), (0, 18), textcoords="offset points",
                           ha="center", fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6))
ax[0].axvspan(F1, F2, color="g", alpha=.08); ax[1].axvspan(F1, F2, color="g", alpha=.08)
ax[0].axhline(2.0, color="r", ls="--", lw=0.8); ax[0].text(F1 + 0.05, 2.05, "КСВН 2", color="r", fontsize=8)
ax[0].set_ylim(1, 4); ax[0].set_title("КСВН по круговой волне со стороны облучателя (ячейка решётки)")
ax[1].set_title("Потери: круговая на входе → линейная на выходе"); ax[1].set_ylabel("дБ"); ax[1].set_ylim(0, 5)
for a in ax:
    a.set_xlabel("f, ГГц"); a.grid(True, alpha=.4); a.legend(fontsize=8); a.xaxis.set_major_formatter(FMT)
    a.yaxis.set_major_formatter(FMT)
ax[0].set_ylabel("КСВН")
fig.suptitle("Элемент проходной ФАР Ka в решётке 4,85 мм, полоса %s–%s ГГц" % (ru(F1, 0), ru(F2, 0)))
fig.tight_layout(); fig.savefig(os.path.join(ROOT, "FIG9_KSVN_cell.png"), dpi=150)
print("FIG9 готов")
