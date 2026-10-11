# -*- coding: utf-8 -*-
"""Сравнение КСВН (50 Ом) и усиления по оси нескольких прогонов + кривые статьи.
python plot_cmp.py tag1,tag2,... out.png ["подпись1|подпись2|..."]"""
import sys
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

tags = sys.argv[1].split(",")
out = sys.argv[2]
labels = sys.argv[3].split("|") if len(sys.argv) > 3 else tags
fig, ax = plt.subplots(2, 1, figsize=(11, 8.5), sharex=True)
for nm, lab, st in (("art_meas", "статья: измерение", "k-"), ("art_sim11", "статья: расчёт HFSS (рис. 11)", "k--")):
    a = np.loadtxt(r"C:\WORK\viv12kv\%s.csv" % nm, delimiter=",")
    g = 10 ** (a[:, 1] / 20)
    ax[0].plot(a[:, 0], (1 + g) / (1 - g), st, lw=0.9, alpha=0.55, label=lab)
for tag, lab in zip(tags, labels):
    r = np.load(r"C:\WORK\viv12kv\runs\%s\res.npz" % tag)
    g = np.abs(r["s50"])
    v = (1 + g) / (1 - np.minimum(g, 0.999))
    ax[0].plot(r["f"], v, lw=1.4, label=lab)
    m = json.load(open(r"C:\WORK\viv12kv\runs\%s\metrics.json" % tag, encoding="utf-8"))
    if "G0" in m:
        fs = sorted(float(k) for k in m["G0"])
        ax[1].plot(fs, [m["G0"]["%g" % x] for x in fs], "o-", ms=4, lw=1.4, label=lab)
ax[0].axhline(2, color="r", ls=":", lw=1)
ax[0].axvspan(0.34, 4.2, color="g", alpha=0.06)
ax[0].set_ylim(1, 4)
ax[0].set_ylabel("КСВН (50 Ом)")
ax[0].grid(alpha=0.3)
ax[0].legend(fontsize=8, ncol=2)
ax[0].set_title("КСВН и реализованное усиление по оси: статья и наши варианты")
ax[1].set_ylabel("реализ. усиление по оси, дБи")
ax[1].set_xlabel("частота, ГГц")
ax[1].grid(alpha=0.3)
ax[1].legend(fontsize=8)
ax[1].set_xlim(0.15, 5)
fig.tight_layout()
fig.savefig(out, dpi=100)
print("сохранено", out)
