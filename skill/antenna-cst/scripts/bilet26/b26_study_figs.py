# -*- coding: utf-8 -*-
"""Графики зависимостей от размеров слоя 1 (L1, W1): K_стU max в полосе, |Г| на f0, КУ, 2θ0,5 E/H.  python 3.12"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

ROOT = Path(r"C:\Users\koste\HFSS\bilet26")
R = [json.loads(l) for l in open(ROOT / "study" / "study.jsonl", encoding="utf-8")]
X0 = json.load(open(ROOT / "final_x.json"))
base = [r for r in R if r["var"] is None][-1]
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12, "savefig.dpi": 300})
c = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
fmt = lambda n: FuncFormatter(lambda v, _: c(v, n))
n0 = 4
for var in ("L1", "W1"):
    pts = sorted([r for r in R if r["var"] == var] + [dict(base, val=float(X0[var]))], key=lambda r: r["val"])
    x = np.array([p["val"] for p in pts])
    fig, ax = plt.subplots(2, 2, figsize=(10, 7.2))
    fig.subplots_adjust(left=0.08, right=0.98, top=0.95, bottom=0.17, hspace=0.38, wspace=0.25)
    spec = [(ax[0, 0], [("Kmax", "black", "o-", "")], r"К$_\mathregular{стU}$ max в полосе", 2, 1.2),
            (ax[0, 1], [("G_f0", "black", "o-", "")], "|Г| на 1575 МГц", 3, None),
            (ax[1, 0], [("G_E", "#1f5fbf", "o-", "")], "КУ на 1575 МГц, дБи", 1, None),
            (ax[1, 1], [("bw_E", "#1f5fbf", "o-", "плоскость E"), ("bw_H", "#e41a1c", "s--", "плоскость H")],
             "2θ$_\\mathregular{0,5}$ на 1575 МГц, град.", 1, None)]
    for a, lines, yl, nd, lim in spec:
        for key, col, st, lab in lines:
            a.plot(x, [p[key] for p in pts], st, color=col, lw=2, ms=6, mfc="white", label=lab or None)
        if lim:
            a.axhline(lim, color="#e41a1c", lw=2)
        if lines[0][0] == "G_E":
            m_ = np.mean([p["G_E"] for p in pts]); a.set_ylim(m_ - 0.5, m_ + 0.5)
        if lines[0][0] == "bw_E":
            a.set_ylim(55, 70)
        a.axvline(float(X0[var]), color="gray", ls=":", lw=1.2)
        a.grid(True, color="black", lw=0.4)
        a.set_title(yl, fontsize=12, loc="left")
        a.yaxis.set_major_formatter(fmt(nd)); a.xaxis.set_major_formatter(fmt(1))
        a.set_xlabel("%s, мм" % var, fontsize=12, style="italic")
        if len(lines) > 1:
            a.legend(fontsize=10)
    fig.text(0.5, 0.01, "Рисунок %d. Зависимость характеристик от размера %s нижнего патча\n(пунктир - итоговое значение %s мм,"
             " красная линия - К$_\\mathregular{стU}$ доп = 1,2)" % (n0, var, c(float(X0[var]))), ha="center", va="bottom")
    fig.savefig(ROOT / "fig" / ("Рис%d_зависимости_%s.png" % (n0, var))); plt.close(fig)
    n0 += 1
print("ok")
