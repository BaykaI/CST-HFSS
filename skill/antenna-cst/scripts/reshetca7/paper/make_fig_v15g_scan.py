# -*- coding: utf-8 -*-
"""Сечения ДН в H-плоскости на 34 ГГц на всю ширину страницы, три панели θ0 = 0, 10, 30°:
узкий луч (тонкий штрих), самый широкий луч по нормали (штрих-пунктир), широкий, подобранный на сектор Θ (толстая
сплошная). Ширина каждого луча по уровню −3 дБ — в легенде панели.
  python make_fig_scan.py [pp] [Θ]   -> paper/fig/fig_scan_cuts_v15g.png, paper/fig_scan_cuts_v15g.json"""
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
os.chdir(os.path.join(HERE, ".."))
from synth import Array, steer, TH  # noqa: E402
from wide_lib import pattern, cut, X  # noqa: E402

PP = sys.argv[1] if len(sys.argv) > 1 else "pp_g21_d7p2_K"
TT = sys.argv[2] if len(sys.argv) > 2 else "10"
A = Array(PP)
w = json.load(open(os.path.join("итог", "wscan_%s.json" % PP), encoding="utf-8"))
sol = max((v for v in w[TT].values() if v and v["ok"]), key=lambda v: v["W"])
cand0 = [(v["W"], v["ph"]) for v in w["0"].values() if v and v["ok"]]
for fn in sorted(os.listdir("итог")):
    if fn.startswith("wphase_%s_" % PP):
        d = json.load(open(os.path.join("итог", fn), encoding="utf-8"))
        cand0 += [(v["W"], v["ph"]) for v in (d["fam"].values() if "fam" in d else [d["best"]]) if v["ok"]]
W0, ph0 = max(cand0, key=lambda t: t[0])
BEAMS = [("узкий", np.ones(A.N), dict(color="k", ls="--", lw=0.8)),
         ("широкий по нормали", np.exp(1j * np.radians(ph0)), dict(color="0.35", ls="-.", lw=1.0)),
         ("широкий на сектор %s°" % TT, np.exp(1j * np.radians(sol["ph"])), dict(color="k", ls="-", lw=1.8))]
ANG = (0, 10, 30)
comma = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ",").replace("-", "−"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})


def width3(y, th0):
    """ширина по −3 дБ связной области вокруг направления θ0 (интерполяция краёв); 0 — если в θ0 провал"""
    c = 90 + int(round(th0))
    lev = y.max() - 3
    if y[c] < lev:
        return 0.0
    j = c
    while j > 0 and y[j - 1] >= lev:
        j -= 1
    k = c
    while k < len(y) - 1 and y[k + 1] >= lev:
        k += 1
    xl = X[j] - (y[j] - lev) / max(y[j] - y[j - 1], 1e-9) if j > 0 else X[j]
    xr = X[k] + (y[k] - lev) / max(y[k] - y[k + 1], 1e-9) if k < len(y) - 1 else X[k]
    return float(xr - xl)


fig, axs = plt.subplots(1, 3, figsize=(6.0, 3.0), sharey=True)
out = {}
for ax, t in zip(axs, ANG):
    for nm, base, st in BEAMS:
        D = pattern(A, steer(A.pos, base, float(t), 0.0), "34")
        y = cut(D, 0)[90:271] - D[TH <= 90].max()               # θ от −90 до 90°
        ww = width3(y, t)
        out.setdefault(nm, {})[t] = ww
        ax.plot(X[90:271], y, label="%s, %s" % (nm, ("%.0f°" % ww) if ww > 0 else "провал в θ₀"), **st)
    for lv in (-3, -10):
        ax.axhline(lv, color="0.6", lw=0.5)
    ax.axvline(t, color="0.55", lw=0.7, ls=":")
    ax.set_xlim(-90, 90)
    ax.set_ylim(-25, 0.5)
    ax.set_xticks([-60, 0, 60])
    ax.set_xticks([-90, -30, 30, 90], minor=True)
    ax.grid(lw=0.3, color="0.88")
    ax.xaxis.set_major_formatter(comma)
    ax.yaxis.set_major_formatter(comma)
    ax.set_title("θ₀ = %d°" % t, fontsize=9, pad=2)
    ax.set_xlabel("угол θ, град")
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.24), handlelength=3.0)
axs[0].set_ylabel("уровень, дБ")
fig.tight_layout(w_pad=0.6)
fig.savefig(os.path.join("paper", "fig", "fig_scan_cuts_v15g.png"), dpi=300)
json.dump({"pp": PP, "Theta": TT, "W0": W0, "widths": out}, open(os.path.join("paper", "fig_scan_cuts_v15g.json"), "w", encoding="utf-8"),
          ensure_ascii=False)
print(PP, out)
