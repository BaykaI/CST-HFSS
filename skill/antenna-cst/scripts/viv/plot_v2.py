# -*- coding: utf-8 -*-
"""Решётка 8x8 v2 (доведённая ячейка) с Тейлором 30 дБ: сравнение со старой и уход луча."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, r"C:\WORK\viv")
from beam_stats import cut, stats

D = Path(r"C:\WORK\viv\out")
have = lambda t: (D / (t + "_cut.txt")).exists()

fig, axs = plt.subplots(2, 3, figsize=(16, 10), dpi=130, sharey=True)
top = [("луч 0°, E-плоскость", 0, "t30_b00", "v2t_b00"),
       ("луч 30° в E-плоскости", 0, "t30_be30", "v2t_be30"),
       ("луч 30° в H-плоскости", 90, "t30_bh30", "v2t_bh30")]
for ax, (title, pl, old, new) in zip(axs[0], top):
    for tag, name, col, lw in ((old, "исходная ячейка (шаг 12)", "#adb5bd", 1.6),
                               (new, "доведённая ячейка (шаг 11,5)", "#d9480f", 2.0)):
        if not have(tag):
            continue
        c = cut(tag, pl)
        s = stats(*c)
        ax.plot(c[0], c[1], color=col, lw=lw,
                label="%s: %.1f дБи, Δθ %.1f°, УБЛ %.1f дБ" % (name, s["peak"], s["bw3"], s["sll"]))
    ax.set_title(title + ", 14,25 ГГц", fontsize=11)
bot = [("луч 15°: E и H, 14,25 ГГц", [("v2t_be15", 0, "E-плоскость", "#1c7ed6"), ("v2t_bh15", 90, "H-плоскость", "#d9480f")]),
       ("луч 30° E на краях полосы", [("v2t_be30_135", 0, "13,5 ГГц", "#1c7ed6"), ("v2t_be30", 0, "14,25 ГГц", "#212529"),
                                      ("v2t_be30_15", 0, "15 ГГц", "#d9480f")]),
       ("луч 30° H на краях полосы", [("v2t_bh30_135", 90, "13,5 ГГц", "#1c7ed6"), ("v2t_bh30", 90, "14,25 ГГц", "#212529"),
                                      ("v2t_bh30_15", 90, "15 ГГц", "#d9480f")])]
for ax, (title, curves) in zip(axs[1], bot):
    for tag, pl, name, col in curves:
        if not have(tag):
            continue
        c = cut(tag, pl)
        s = stats(*c)
        ax.plot(c[0], c[1], color=col, lw=1.8,
                label="%s: %.1f дБи при %g°, Δθ %.1f°, УБЛ %.1f дБ" % (name, s["peak"], s["th"], s["bw3"], s["sll"]))
    ax.set_title(title + " (доведённая ячейка)", fontsize=11)
for ax in axs.flat:
    ax.set_xlim(-90, 90); ax.set_ylim(-20, 27); ax.set_xticks(range(-90, 91, 30))
    ax.grid(alpha=.35); ax.legend(fontsize=7.8, loc="lower center"); ax.set_xlabel("θ, град")
for ax in axs[:, 0]:
    ax.set_ylabel("реализованное усиление, дБи")
fig.suptitle("Решётка 8×8, Тейлор 30 дБ (n̄ = 4) на портах, фазы рассчитаны на 14,25 ГГц", fontsize=12.5)
fig.tight_layout()
fig.savefig(r"C:\WORK\viv\beams_8x8_v2.png")
print("ok")
