# -*- coding: utf-8 -*-
"""График FIG3_maxwell.png: Hz вдоль оси стержня для случаев Maxwell (обмотка / остаточное состояние, со скобами / без)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
OUT = r"C:\Users\koste\HFSS\results_faraday_ka\maxwell"
P = json.load(open(r"C:\Users\koste\HFSS\results_faraday_ka\params.json"))
S = json.load(open(os.path.join(OUT, "summary.json")))
NAMES = {"coil_yoke": "обмотка, со скобами", "coil_bare": "обмотка, без скоб",
         "rem_yoke": "остаточное состояние, со скобами", "rem_bare": "остаточное состояние, без скоб",
         "rem_loop": "остаточное состояние, скобы намагничены (замкнутый контур)"}
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
for k, a in (("coil", ax[0]), ("rem", ax[1])):
    for c in ((k + "_yoke", k + "_bare") if k == "coil" else ("rem_bare", "rem_yoke", "rem_loop")):
        if not os.path.exists(os.path.join(OUT, c + "_Hz.txt")):
            continue
        z, h = np.loadtxt(os.path.join(OUT, c + "_Hz.txt")).T
        a.plot(z, h, label=NAMES[c] + " (ср. %s Э)" % ("%.2f" % S[c]["Hz_mean_Oe"]).replace(".", ","))
    a.axvspan(P["Lb"], P["Lb"] + P["Lf"], color="orange", alpha=.12, label="намагничиваемый участок")
    a.set_xlabel("z, мм"); a.set_ylabel("Hz на оси, Э"); a.grid(True, alpha=.4); a.legend(fontsize=8)
    a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
ax[0].set_title("Поле обмотки, NI = %s А·вит" % ("%g" % S["coil_yoke"]["NI"]).replace(".", ","))
ax[1].set_title("Размагничивающее поле при 4πMr = %s Гс" % ("%g" % P["M4pi"]))
fig.suptitle("Магнитная цепь фазовращателя (Maxwell 3D, магнитостатика)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "..", "FIG3_maxwell.png"), dpi=150)
print("FIG3 готов")
