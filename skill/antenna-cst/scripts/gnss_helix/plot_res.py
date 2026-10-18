# -*- coding: utf-8 -*-
"""Графики варианта: КСВН, осевое отношение, усиление по оси. python plot_res.py <tag> [<tag2> ...] -> res_<tag>.png"""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "Arial", "font.size": 11})
D = Path(r"C:\WORK\gnss_helix")
COL = ["#1B7F86", "#C9783A", "#4A5A63", "#8FC9CC"]
tags = sys.argv[1:]
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2), dpi=150)
for k, t in enumerate(tags):
    o = json.load(open(D / "runs" / t / "res.json", encoding="utf-8"))
    f = np.array(o["f"])
    lab = o.get("label", t)
    ax[0].plot(f, o["vswr"], color=COL[k], lw=2, label=lab)
    if "AR0" in o:
        ax[1].plot(f, o["AR0"], color=COL[k], lw=2, label=lab + ", ось")
        ax[1].plot(f, o["AR30max"], color=COL[k], lw=1.2, ls="--", label=lab + ", конус ±30° (макс.)")
        ax[2].plot(f, o["GR0"], color=COL[k], lw=2, label=lab + " (%s)" % o.get("copol", "RHCP"))
for a in ax:
    a.axvspan(1.5, 1.8, color="#EAF3F4", zorder=0)
    a.set_xlim(1.3, 2.0)
    a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц")
ax[0].axhline(1.5, color="#C9783A", lw=1, ls=":")
ax[0].set_ylim(1, 6)
ax[0].set_ylabel("КСВН")
ax[0].set_title("КСВН (цель — как у изделия: ≤ 1,5)")
ax[1].axhline(3, color="#C9783A", lw=1, ls=":")
ax[1].set_ylim(0, 15)
ax[1].set_ylabel("дБ")
ax[1].set_title("Осевое отношение")
ax[2].set_ylim(-5, 10)
ax[2].set_ylabel("дБи")
ax[2].set_title("Усиление по оси (основная поляризация)")
for a in ax:
    a.legend(fontsize=8.5, loc="best")
fig.tight_layout()
out = D / ("res_%s.png" % "_".join(tags))
fig.savefig(out)
print(out)
