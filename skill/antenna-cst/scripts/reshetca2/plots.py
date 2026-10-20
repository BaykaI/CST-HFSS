# -*- coding: utf-8 -*-
"""Графики оценки reshetca2: ДН ко/кросс (Людвиг-3, опорная y) в φ = 0/45/90°, активный КСВН портов. Вход: run/analysis.json"""
import json

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ru = lambda s: s.replace(".", ",")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
BASE = r"C:\Users\koste\HFSS\reshetca2_review"
A = json.load(open(BASE + r"\run\analysis.json"))
NM = {"A": "как в проекте (поляризация портов не задана)", "B": "порты исправлены: E ∥ y во всех 20"}
for var, R in A.items():
    fig, axs = plt.subplots(1, 3, figsize=(17, 5))
    for a, phc in zip(axs, ("0", "45", "90")):
        for f, col in (("32", "#1f5fbf"), ("33.5", "#2e9e5b"), ("35", "#c0392b")):
            if f not in R["ff"]:
                continue
            c = R["ff"][f]["cuts"][phc]
            a.plot(c["x"], c["co"], color=col, lw=1.6, label="%s ГГц, ко-пол.: макс. %s дБи" % (ru(f), ru("%.1f" % max(c["co"]))))
            a.plot(c["x"], c["cr"], color=col, lw=1.0, ls="--", label="%s ГГц, кросс-пол." % ru(f))
        a.set_xlim(-90, 90)
        a.set_ylim(-20, 25)
        a.grid(alpha=0.3)
        a.xaxis.set_major_formatter(C)
        a.yaxis.set_major_formatter(C)
        a.set_xlabel("θ, град (сечение φ = %s°)" % phc)
        a.set_ylabel("КНД, дБи")
        a.legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.suptitle("Решётка reshetca2, 20 стержней: %s (CST TD, КНД по Людвигу-3, опорная поляризация y)" % NM[var], fontsize=11)
    fig.tight_layout()
    fig.savefig(BASE + r"\ДН_%s.png" % var, dpi=115)
    plt.close(fig)
fig, axs = plt.subplots(1, len(A), figsize=(7.5 * len(A), 4.8), squeeze=False)
for a, (var, R) in zip(axs[0], A.items()):
    a.axvspan(33, 35, color="#e8e8e8", lw=0, zorder=0)
    for p, d in sorted(R["vswr"].items(), key=lambda kv: int(kv[0])):
        a.plot(d["f"], d["v"], lw=0.9, label="порт %s" % p)
    a.axhline(1.25, color="#c0392b", ls="--", lw=1)
    a.set_ylim(1, 4)
    a.set_xlim(32, 35)
    a.grid(alpha=0.3)
    a.xaxis.set_major_formatter(C)
    a.yaxis.set_major_formatter(C)
    a.set_xlabel("Частота, ГГц")
    a.set_ylabel("Активный КСВН")
    a.set_title(NM[var], fontsize=10)
    a.legend(fontsize=6, ncol=4, frameon=False)
fig.suptitle("Активный КСВН портов при одновременном возбуждении со спадом (серое — 33–35 ГГц, как в статье)", fontsize=11)
fig.tight_layout()
fig.savefig(BASE + r"\КСВН_портов.png", dpi=115)
print("ok")
