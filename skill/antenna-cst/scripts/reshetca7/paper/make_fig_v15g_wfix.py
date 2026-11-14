# -*- coding: utf-8 -*-
"""Сечения ДН малого креста для луча заданной ширины (итог/wfix_<pp>_20_<W0>.json, поле ph) на 34 ГГц: две строки
(H-плоскость, диагональ) × три панели θ0 = 0, 10, 20°; узкий луч — тонкий штрих, широкий — толстая сплошная; ширина по
−3 дБ в легенде; горизонтали −3 дБ и достигнутого УБЛ.   python make_fig_wfix.py [pp] [W0]  -> paper/fig/fig_wfix_cuts_v15g.png"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, ".."))
from synth import Array, steer, TH  # noqa: E402
from wide_lib import pattern, cut, X  # noqa: E402
from make_fig_scan_lib import width3  # noqa: E402

PP = sys.argv[1] if len(sys.argv) > 1 else "pp_p20_d7p2_U"
W0 = sys.argv[2] if len(sys.argv) > 2 else "20"
A = Array(PP)
sol = json.load(open(os.path.join("итог", "wfixs_%s_20_%s.json" % (PP, W0)), encoding="utf-8"))["20_%s" % W0]
BEAMS = [("узкий", np.ones(A.N), dict(color="k", ls="--", lw=0.8)),
         ("широкий", np.exp(1j * np.radians(sol["ph"])), dict(color="k", ls="-", lw=1.8))]
PLANES = [("H-плоскость", 0.0, 0), ("диагональ", 45.0, 15)]
ANG = (0, 10, 20)
SLL = float(sol["sll_strict"])
comma = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ",").replace("-", "−"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, axs = plt.subplots(2, 3, figsize=(6.0, 6.4), sharex=False, sharey=True)
out = {}
for r, (pln, ph0, ip) in enumerate(PLANES):
    for c, t in enumerate(ANG):
        ax = axs[r, c]
        for nm, base, st in BEAMS:
            D = pattern(A, steer(A.pos, base, float(t), ph0), "34")
            y = cut(D, ip)[90:271] - D[TH <= 90].max()
            ww = width3(y, t)
            out.setdefault(pln, {}).setdefault(nm, {})[t] = ww
            ax.plot(X[90:271], y, label="%s, %s" % (nm, ("%.0f°" % ww) if ww > 0 else "провал в θ₀"), **st)
        ax.axhline(-3, color="0.6", lw=0.5)
        ax.axhline(SLL, color="0.45", lw=0.6, ls="-.")
        ax.axvline(t, color="0.55", lw=0.7, ls=":")
        ax.set_xlim(-90, 90)
        ax.set_ylim(-25, 0.5)
        ax.set_xticks([-60, 0, 60])
        ax.set_xticks([-90, -30, 30, 90], minor=True)
        ax.grid(lw=0.3, color="0.88")
        ax.xaxis.set_major_formatter(comma)
        ax.yaxis.set_major_formatter(comma)
        ax.set_title("%s, θ₀ = %d°" % (pln, t), fontsize=8.5, pad=2)
        ax.legend(fontsize=6.5, frameon=True, framealpha=0.92, edgecolor="none", loc="upper center", bbox_to_anchor=(0.5, -0.04 if r == 0 else -0.16), handlelength=2.6)
    axs[r, 0].set_ylabel("уровень, дБ")
for ax in axs[-1]:
    ax.set_xlabel("угол θ, град")
fig.tight_layout(h_pad=0.8, w_pad=0.5)
fig.savefig(os.path.join("paper", "fig", "fig_wfix_cuts_v15g.png"), dpi=300)
json.dump({"pp": PP, "W0": W0, "sll": SLL, "widths": out}, open(os.path.join("paper", "fig_wfix_cuts_v15g.json"), "w", encoding="utf-8"),
          ensure_ascii=False)
print(PP, out)
