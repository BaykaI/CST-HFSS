# -*- coding: utf-8 -*-
"""График связи пары антенн (S2,1) и КСВН возбуждаемой антенны по расчётам arr2.py (runs/AR_*).
python arrplot.py [выход.png]"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
out = Path(sys.argv[1]) if len(sys.argv) > 1 else D / "report" / "arr2_coupling.png"
out.parent.mkdir(parents=True, exist_ok=True)
runs = []
for d in sorted((D / "runs").glob("AR_*")):
    if (d / "arr2.json").exists():
        j = json.load(open(d / "arr2.json", encoding="utf-8"))
        runs.append((j["axis"], j["d"], d, j))
runs.sort(key=lambda r: (r[0], r[1]))
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
z0 = np.load(D / "runs" / "KE220_0587b7b7" / "res.npz")
s0 = np.abs(z0["s50"])
ax[1].plot(z0["f"], (1 + s0) / (1 - np.minimum(s0, .999)), "k--", lw=1.2, label="одна антенна")
for a, dist, d, j in runs:
    z = np.load(d / "res.npz")
    f, s11, s21 = z["f"], np.abs(z["s50"]), np.abs(z["s21"])
    lab = ("бок о бок (плоскость лап), " if a == "x" else "друг над другом, ") + "%g мм" % dist
    ax[0].plot(f, 20 * np.log10(np.maximum(s21, 1e-9)), lw=1.3, label=lab)
    ax[1].plot(f, (1 + s11) / (1 - np.minimum(s11, .999)), lw=1.1, label=lab)
    print("%s %5g мм: связь макс %.1f дБ, КСВН макс %.2f" % (a, dist, j["s21_max_db"], j["vswr_max"]))
ax[0].set(xlim=(0.5, 5), ylim=(-60, 0), xlabel="Частота, ГГц", ylabel="|S2,1|, дБ", title="Связь двух антенн (между центрами)")
ax[1].set(xlim=(0.5, 5), ylim=(1, 2.5), xlabel="Частота, ГГц", ylabel="КСВН", title="КСВН возбуждаемой антенны рядом с соседней")
for a_ in ax:
    a_.grid(alpha=.3)
    a_.legend(fontsize=8)
fig.tight_layout()
fig.savefig(out, dpi=130)
print(out)
