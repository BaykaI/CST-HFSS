# -*- coding: utf-8 -*-
"""Широкий луч семёрки сетки 37 (ступенчато-конусный): линейный набег фазы и своя таблица фаз на направление
(итог/perang2_pp_hex37_d7p2_G_c7_20.json, поле ph — поправки к линейному набегу шести соседей центра).
Рисунок: сечения ДН на 34 ГГц при θ0 = 10 и 20° в E-, H- и диагональной плоскостях -> paper/fig/fig_perang_cuts.png.
Кроме того, для всех 12 направлений (θ0 = 5…20°, E/H/D) — положение максимума ДН и спад на θ0 на 33/34/35 ГГц
для таблицы без условия наведения (perang_…) и с ним (perang2_…) -> paper/fig_perang_cuts.json"""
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
from synth import Array, steer, TH, PH, FR  # noqa: E402
from wide_lib import pattern, cut, X  # noqa: E402
from scan_study import wide_metrics, PLANES  # noqa: E402

PP = "pp_hex37_d7p2_G"
A = Array(PP)
r = np.hypot(*A.pos.T)
on7 = np.where(r < 7.5)[0]
ref = on7[np.argmin(r[on7])]
oth = [i for i in on7 if i != ref]
R2 = json.load(open(os.path.join("итог", "perang2_%s_c7_20.json" % PP), encoding="utf-8"))["res"]
R1 = json.load(open(os.path.join("итог", "perang_%s_c7_20.json" % PP), encoding="utf-8"))["res"]


def a7(ph=None):
    a = np.zeros(A.N, complex)
    a[on7] = 1
    if ph is not None:
        a[oth] = np.exp(1j * np.radians(ph))
    return a


def peak(D, t, ph0):
    """θ максимума в сечении плоскости отклонения (со знаком) и спад на θ0 от максимума полусферы, дБ"""
    j0 = int(round(ph0 / 3)) % len(PH)
    y = np.r_[D[::-1, (j0 + 60) % 120][:-1], D[:, j0]]
    m = abs(X) <= 90
    return float(X[m][np.argmax(y[m])]), float(D[TH <= 90].max() - D[int(round(t)), j0])


# положение максимума: линейная фаза, таблица без условия наведения, таблица с условием
pk = {}
for key in R2:
    pl, t = key[0], float(key[1:])
    ph0, ip = PLANES[pl]
    row = {}
    for nm, ph in (("lin", None), ("tab1", R1.get(key, {}).get("ph")), ("tab2", R2[key]["ph"])):
        if nm == "tab1" and ph is None:
            continue
        row[nm] = {f: peak(pattern(A, steer(A.pos, a7(ph), t, ph0), f), t, ph0) for f in FR}
    pk[key] = row
    print(key, {k: [round(v[f][0]) for f in FR] for k, v in row.items()})

# рисунок: θ0 = 10° (верхний ряд) и 20° (нижний), 34 ГГц
comma = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ",").replace("-", "−"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, axs = plt.subplots(2, 3, figsize=(6.3, 5.6), sharey=True)
PLN = [("E", "E-плоскость"), ("H", "H-плоскость"), ("D", "диагональ")]
out = {}
for rr, t0 in enumerate((10, 20)):
    for ax, (pl, nm) in zip(axs[rr], PLN):
        key = "%s%d" % (pl, t0)
        ph0, ip = PLANES[pl]
        for lab, ph, sll, st in (("линейная фаза", None, R2[key]["sll0"], dict(color="k", ls="--", lw=0.9)),
                                 ("таблица фаз", R2[key]["ph"], R2[key]["sll"], dict(color="k", ls="-", lw=1.8))):
            D = pattern(A, steer(A.pos, a7(ph), float(t0), ph0), "34")
            y = cut(D, ip)[90:271] - D[TH <= 90].max()
            w = wide_metrics(D, float(t0), ph0, ip)[0]
            out.setdefault(key, {})[lab] = {"W34": w, "sll_strict_33_35": sll}
            ax.plot(X[90:271], y, label="%s: %s°, %s дБ" % (lab, ("%.0f" % w), ("%.1f" % sll).replace(".", ",").replace("-", "−")), **st)
        ax.axhline(-3, color="0.6", lw=0.5)
        ax.axhline(-10, color="0.45", lw=0.6, ls="-.")
        ax.axvline(t0, color="0.55", lw=0.7, ls=":")
        ax.set_xlim(-90, 90)
        ax.set_ylim(-30, 0.5)
        ax.set_xticks([-90, -45, 0, 45, 90])
        ax.grid(lw=0.3, color="0.88")
        ax.xaxis.set_major_formatter(comma)
        ax.yaxis.set_major_formatter(comma)
        ax.set_title("%s, θ₀ = %d°" % (nm, t0), fontsize=8.5, pad=2)
        if rr == 1:
            ax.set_xlabel("угол θ, град")
        ax.legend(fontsize=6.2, frameon=True, framealpha=0.92, edgecolor="none", loc="upper center",
                  bbox_to_anchor=(0.5, -0.11 if rr == 0 else -0.24), handlelength=2.6)
    axs[rr, 0].set_ylabel("уровень, дБ")
fig.tight_layout(h_pad=1.8, w_pad=0.4)
fig.savefig(os.path.join("paper", "fig", "fig_perang_cuts.png"), dpi=300)
json.dump({"pp": PP, "cuts20": out, "peak": pk}, open(os.path.join("paper", "fig_perang_cuts.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(out)
