# -*- coding: utf-8 -*-
"""ДН по углу места при вертикальной установке (SMA внизу), усреднённая по азимуту, для нескольких вариантов.
  tilt_fig.py out.png tag1[:подпись] tag2[:подпись] ..."""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

out = sys.argv[1]
runs = [a.split(":", 1) if ":" in a else (a, a) for a in sys.argv[2:]]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
cols = ["#2a6fdb", "#e0662b", "#2f9e44", "#9c36b5", "#555555"]
for (tag, lab), c in zip(runs, cols):
    m = json.load(open(gl.ROOT / "runs" / tag / "metrics.json", encoding="utf-8"))
    el = m.get("el", gl.EL_FF)
    for ax, ks, band in ((axs[0], ("0.880", "0.920", "0.960"), "B8"), (axs[1], ("1.710", "1.795", "1.880"), "B3")):
        for k, ls in zip(ks, (":", "-", "--")):
            ax.plot(el, m["pat"][k], ls, color=c, lw=1.8 if ls == "-" else 1.1,
                    label="%s, %s МГц (накл. %+.1f дБ)" % (lab, int(round(float(k) * 1000)), m["tilt"][k]))
for ax, band in zip(axs, ("B8 (880–960 МГц)", "B3 (1710–1880 МГц)")):
    ax.axvline(0, color="#999", lw=0.8)
    ax.set_xlabel("угол места, ° (+ вверх, от разъёма; − вниз, к разъёму)")
    ax.set_title(band)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7.5, loc="lower center")
axs[0].set_ylabel("реализованное усиление, среднее по азимуту, дБи")
axs[0].set_ylim(-14, 5)
fig.suptitle("ДН в вертикальной плоскости при вертикальной установке платы (SMA внизу)")
fig.tight_layout()
fig.savefig(out, dpi=130)
print("ok", out)
