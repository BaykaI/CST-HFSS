# -*- coding: utf-8 -*-
"""Сечения ДН креста в H-плоскости на 34 ГГц на всю ширину страницы, три панели θ0 = 0, 10, 20°: узкий луч (тонкий
штрих) и широкий (фазы всех излучателей на сектор ±20°, итог/xphase_<pp>.json "20"."phase"; толстая сплошная); ширина
каждого луча по −3 дБ — в легенде. Для текста — ширина и худший УБЛ широкого луча в диагональной плоскости.
  python make_fig_cross.py [pp]   -> paper/fig/fig_cross_cuts.png, paper/fig_cross_cuts.json"""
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
from scan_study import wide_metrics  # noqa: E402
from make_fig_scan_lib import width3  # noqa: E402

PP = sys.argv[1] if len(sys.argv) > 1 else "pp_p20_d7p2_U"
A = Array(PP)
sol = json.load(open(os.path.join("итог", "xphase_%s.json" % PP), encoding="utf-8"))["20"]["phase"]
BEAMS = [("узкий", np.ones(A.N), dict(color="k", ls="--", lw=0.8)),
         ("широкий", np.exp(1j * np.radians(sol["ph"])), dict(color="k", ls="-", lw=1.8))]
ANG = (0, 10, 20)
comma = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ",").replace("-", "−"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, axs = plt.subplots(1, 3, figsize=(6.0, 3.0), sharey=True)
out = {"H": {}, "D": {}}
for ax, t in zip(axs, ANG):
    for nm, base, st in BEAMS:
        D = pattern(A, steer(A.pos, base, float(t), 0.0), "34")
        y = cut(D, 0)[90:271] - D[TH <= 90].max()
        ww = width3(y, t)
        out["H"].setdefault(nm, {})[t] = ww
        ax.plot(X[90:271], y, label="%s, %s" % (nm, ("%.0f°" % ww) if ww > 0 else "провал в θ₀"), **st)
    for lv in (-3, -10):
        ax.axhline(lv, color="0.6", lw=0.5)
    ax.axvline(t, color="0.55", lw=0.7, ls=":")
    ax.set_xlim(-90, 90)
    ax.set_ylim(-25, 0.5)
    ax.set_xticks([-90, -60, -30, 0, 30, 60, 90])
    ax.grid(lw=0.3, color="0.88")
    ax.xaxis.set_major_formatter(comma)
    ax.yaxis.set_major_formatter(comma)
    ax.set_title("θ₀ = %d°" % t, fontsize=9, pad=2)
    ax.set_xlabel("угол θ, град")
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.24), handlelength=3.0)
axs[0].set_ylabel("уровень, дБ")
fig.tight_layout(w_pad=0.6)
fig.savefig(os.path.join("paper", "fig", "fig_cross_cuts.png"), dpi=300)
# диагональная плоскость (φ0 = 45°): ширина и худший УБЛ широкого луча на 33/34/35 ГГц
for t in ANG:
    ms = [wide_metrics(pattern(A, steer(A.pos, BEAMS[1][1], float(t), 45.0), f), float(t), 45.0, 15) for f in ("33", "34", "35")]
    out["D"][t] = {"W": min(m[0] for m in ms), "sll": max(m[1] for m in ms)}
json.dump({"pp": PP, "W": sol["W"], **out}, open(os.path.join("paper", "fig_cross_cuts.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(PP, out)
