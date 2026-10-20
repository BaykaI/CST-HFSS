# -*- coding: utf-8 -*-
"""Быстрый график КСВН вариантов: python vsplot.py out.png name1 name2 ..."""
import sys, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
from metrics import metrics
ru = lambda s: s.replace(".", ",")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
fig, a = plt.subplots(figsize=(11, 5))
a.axvspan(33, 35, color="#e8e8e8", lw=0, zorder=0)
cols = plt.cm.tab10(np.arange(10))
for n, c in zip(sys.argv[2:], cols):
    o = metrics(n)
    for k, (p, d) in enumerate(sorted(o["vswr"].items())):
        a.plot(d["f"], d["v"], color=c, lw=1.2, alpha=0.9, label=n if k == 0 else None)
a.axhline(1.25, color="#c0392b", ls="--", lw=1)
a.set_xlim(32, 35); a.set_ylim(1, 3); a.grid(alpha=0.3); a.xaxis.set_major_formatter(C); a.yaxis.set_major_formatter(C)
a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН (активный)"); a.legend(fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=110)
