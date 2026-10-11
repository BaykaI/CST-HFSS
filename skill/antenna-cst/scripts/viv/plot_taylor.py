# -*- coding: utf-8 -*-
"""Сравнение равномерного распределения и Тейлора 25/30 дБ (решётка 8x8, 14,25 ГГц)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, r"C:\WORK\viv")
from beam_stats import cut, stats

fig, axs = plt.subplots(1, 3, figsize=(16, 5.6), dpi=130, sharey=True)
panels = [("луч 0° (E-плоскость)", 0, ["b00_1425", "t25_b00", "t30_b00"]),
          ("луч 30° в E-плоскости", 0, ["be30_1425", "t25_be30", "t30_be30"]),
          ("луч 30° в H-плоскости", 90, ["bh30_1425", "t25_bh30", "t30_bh30"])]
style = [("равномерное", "#adb5bd", 1.6), ("Тейлор 25 дБ", "#1c7ed6", 1.8), ("Тейлор 30 дБ", "#d9480f", 2.0)]
for ax, (title, pl, tags) in zip(axs, panels):
    for tag, (name, col, lw) in zip(tags, style):
        c = cut(tag, pl)
        s = stats(*c)
        ax.plot(c[0], c[1], color=col, lw=lw,
                label="%s: %.1f дБи, Δθ %.1f°, УБЛ %.1f дБ" % (name, s["peak"], s["bw3"], s["sll"]))
    ax.set_xlim(-90, 90); ax.set_ylim(-15, 27); ax.set_xticks(range(-90, 91, 30))
    ax.set_xlabel("θ, град"); ax.set_title(title, fontsize=11); ax.grid(alpha=.35)
    ax.legend(fontsize=8.3, loc="lower center")
axs[0].set_ylabel("реализованное усиление, дБи")
fig.suptitle("Решётка 8×8, 14,25 ГГц: амплитудное распределение Тейлора на портах (n̄ = 4, разделимое по X и Y)",
             fontsize=12.5)
fig.tight_layout()
fig.savefig(r"C:\WORK\viv\taylor_8x8.png")
print("ok")
