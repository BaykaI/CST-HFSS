# -*- coding: utf-8 -*-
"""Диаграммы решётки 8x8 при фазовом сдвиге на портах (реализованное усиление)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

D = Path(r"C:\WORK\viv\out")


def cut(tag, plane):
    th, g = [], []
    p = D / (tag + "_cut.txt")
    if not p.exists():
        return None
    for line in open(p, encoding="cp1251", errors="replace"):
        if line.startswith("#"):
            continue
        a = line.replace(",", ".").split()
        if abs(float(a[0]) - plane) < 1e-6:
            th.append(float(a[1])); g.append(float(a[2]))
    return th, g


def peak(c):
    i = max(range(len(c[1])), key=lambda k: c[1][k])
    return c[0][i], c[1][i]


fig, axs = plt.subplots(2, 2, figsize=(13, 9), dpi=130)
sets = [
    (axs[0, 0], "E-плоскость (φ = 0°), 14,25 ГГц", 0,
     [("b00_1425", "0°", "#212529"), ("be15_1425", "15°", "#1c7ed6"), ("be30_1425", "30°", "#d9480f")]),
    (axs[0, 1], "H-плоскость (φ = 90°), 14,25 ГГц", 90,
     [("b00_1425", "0°", "#212529"), ("bh15_1425", "15°", "#1c7ed6"), ("bh30_1425", "30°", "#d9480f")]),
    (axs[1, 0], "луч 30° в E-плоскости на краях полосы (фазы рассчитаны на 14,25)", 0,
     [("be30_135", "13,5 ГГц", "#1c7ed6"), ("be30_1425", "14,25 ГГц", "#212529"), ("be30_15", "15 ГГц", "#d9480f")]),
    (axs[1, 1], "луч 30° в H-плоскости на краях полосы (фазы рассчитаны на 14,25)", 90,
     [("bh30_135", "13,5 ГГц", "#1c7ed6"), ("bh30_1425", "14,25 ГГц", "#212529"), ("bh30_15", "15 ГГц", "#d9480f")]),
]
for ax, title, plane, curves in sets:
    for tag, name, col in curves:
        c = cut(tag, plane)
        if c is None:
            continue
        t, g = peak(c)
        ax.plot(c[0], c[1], color=col, lw=1.8, label="%s: макс. %.1f дБи при θ = %g°" % (name, g, t))
    ax.set_xlim(-90, 90); ax.set_ylim(-20, 28)
    ax.set_xticks(range(-90, 91, 15))
    ax.set_xlabel("θ, град"); ax.set_ylabel("реализованное усиление, дБи")
    ax.set_title(title, fontsize=10.5); ax.grid(alpha=0.35); ax.legend(fontsize=8.5, loc="lower center")
fig.suptitle("Решётка 8×8 Вивальди (шаг 12 мм), фазовый сдвиг на волноводных портах", fontsize=12.5)
fig.tight_layout()
out = r"C:\WORK\viv\beams_8x8.png"
fig.savefig(out)
print("ok", out)
