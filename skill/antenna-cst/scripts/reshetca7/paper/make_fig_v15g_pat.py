# -*- coding: utf-8 -*-
"""Рисунки статьи v8 (ширина колонки 8,6 см) -> paper/fig/*.png. Только чтение результатов из ..\\итог и ..\\specs."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
IT = os.path.join(BASE, "итог")
FIG = os.path.join(HERE, "fig")
sys.path.insert(0, BASE)
sys.argv = [sys.argv[0], "cone"]
import opt_rad as OR  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.linewidth": 0.6, "lines.linewidth": 1.0,
                     "xtick.major.width": 0.5, "ytick.major.width": 0.5})
W = 6.0
RADS = [("short", "укороченный"), ("cone", "конусный"), ("stepcone", "ступенчато-конусный"), ("prof3", "профилированный"),
        ("dome", "с головкой")]
COL = {"short": "#2a6fb0", "cone": "#d4572a", "stepcone": "#7a4fb0", "prof3": "#2e9e5b", "dome": "#6e6e6e"}
# для ЧБ печати: у каждой кривой свой тип линии и маркер, у столбцов — штриховка
LS = {"short": "-", "cone": "--", "stepcone": "-.", "prof3": ":", "dome": (0, (6, 1.5, 1, 1.5, 1, 1.5))}
MK = {"short": "o", "cone": "s", "stepcone": "^", "prof3": "D", "dome": "v"}
HT = {"short": "", "cone": "////", "stepcone": "xxx", "prof3": "....", "dome": "\\\\"}
RAD = json.load(open(os.path.join(IT, "radiators.json"), encoding="utf-8"))
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",")


from matplotlib.ticker import FuncFormatter

_cf = FuncFormatter(lambda v, _p: ("%g" % v).replace(".", ",").replace("-", "−"))


def save(fig, name):
    for a in fig.axes:                                # десятичная запятая на всех осях
        if a.axison:
            for axis in (a.xaxis, a.yaxis):
                if axis.get_major_formatter().__class__.__name__ == "ScalarFormatter":
                    axis.set_major_formatter(_cf)
    fig.savefig(os.path.join(FIG, name), dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------- 3. ДН излучателей на 34 ГГц — малые панели на ширину страницы
x = np.arange(-90, 91)
fig, axs = plt.subplots(1, 5, figsize=(6.0, 2.4), sharey=True)
for ax, (fam, title) in zip(axs, RADS):
    p_ = RAD[fam]["pat"]["34"]
    for key, ls_, lab in (("cutE", "-", "E-плоскость"), ("cutH", "--", "H-плоскость")):
        c = np.array(p_[key])
        ax.plot(x, c - c.max(), color="k", ls=ls_, lw=1.0, label=lab)
    for v_ in (-45, 45):
        ax.axvline(v_, color="0.45", lw=0.5)
    ax.set_xlim(-90, 90)
    ax.set_ylim(-30, 0)
    ax.set_xticks([-60, 0, 60])
    ax.set_xticks([-90, -30, 30, 90], minor=True)
    ax.grid(lw=0.3, color="0.85")
    ax.set_title(title.replace("-", "-\n", 1) if len(title) > 11 else title + "\n", fontsize=7, pad=3)
    ax.text(0, -29, "%s/%s°\n%s дБи" % (ru(p_["wE"], 0), ru(p_["wH"], 0), ru(p_["D"], 1)), ha="center", va="bottom",
            fontsize=6.5, bbox=dict(fc="w", ec="none", pad=0.5))
    ax.set_xlabel("θ, град")
axs[0].set_ylabel("уровень, дБ")
fig.legend(*axs[0].get_legend_handles_labels(), fontsize=8, frameon=False, ncol=2, loc="lower center")
fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.3)
save(fig, "f3_pat_v15g.png")

