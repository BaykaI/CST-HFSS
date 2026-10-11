# -*- coding: utf-8 -*-
"""Активный КСВН ячейки Вивальди при сканировании."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\viv\active_vswr.png"
TITLE = sys.argv[2] if len(sys.argv) > 2 else "исходная геометрия"
CASES = [("b0", "нормаль (θ = 0°)", "#212529", "-"),
         ("e15", "E-плоскость θ = 15°", "#1c7ed6", "--"), ("e30", "E-плоскость θ = 30°", "#1c7ed6", "-"),
         ("h15", "H-плоскость θ = 15°", "#d9480f", "--"), ("h30", "H-плоскость θ = 30°", "#d9480f", "-"),
         ("d30", "диагональ θ = 30°, φ = 45°", "#2b8a3e", "-")]
PREF = sys.argv[3] if len(sys.argv) > 3 else ""


def vswr(db):
    r = 10 ** (db / 20)
    return (1 + r) / (1 - r)


fig, ax = plt.subplots(figsize=(9.5, 5.4), dpi=140)
ax.axvspan(13.5, 15.0, color="#e7f5ff", zorder=0)
for tag, name, col, ls in CASES:
    f, v = [], []
    for line in open(r"C:\WORK\viv\out\%s%s_S11_11.txt" % (PREF, tag)):
        a, b = line.split()
        f.append(float(a)); v.append(vswr(float(b)))
    worst = max(x for x, fr in zip(v, f) if 13.5 <= fr <= 15.0)
    ax.plot(f, v, color=col, ls=ls, lw=2, label="%s — макс. %.2f" % (name, worst))
ax.set_xlim(12.5, 16); ax.set_ylim(1.0, 1.6)
ax.set_xlabel("частота, ГГц"); ax.set_ylabel("активный КСВН")
ax.set_title("Ячейка решётки Вивальди, волноводное питание (%s)\n"
             "бесконечная решётка, полоса 13,5–15 ГГц выделена" % TITLE, fontsize=11)
ax.grid(alpha=0.35); ax.legend(fontsize=9, loc="upper right")
fig.tight_layout(); fig.savefig(OUT)
print("ok", OUT)
