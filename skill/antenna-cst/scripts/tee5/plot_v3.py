# -*- coding: utf-8 -*-
"""Итоговый график тройника на 14,3 ГГц (v3): КСВН всех портов + деление и развязки."""
import sys
sys.path.insert(0, r"C:\WORK\tee5")
import t5
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = r"C:\WORK\tee5\final143c\m40_L10_magnitudedb_S%d%d.txt"
OUT = r"C:\WORK\tee5\final143c\КСВН_14.3ГГц_v3.png"
BAND = (13.9, 14.7)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})

fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 8.2), dpi=150, sharex=True,
                             gridspec_kw=dict(height_ratios=[2.2, 1], hspace=0.08))
ports = [(1, "Н-плечо (порт 1)", "#1f5fa8", "-", 2.4),
         (2, "Е-плечо (порт 2)", "#d9480f", "-", 2.4),
         (3, "боковое (порт 3)", "#2b8a3e", "-", 2.0),
         (4, "боковое (порт 4)", "#2b8a3e", (0, (4, 3)), 1.4)]
for k, name, col, ls, lw in ports:
    d = t5.load(D % (k, k))
    f = [x for x, _ in d]
    v = [t5.vswr(s) for _, s in d]
    worst = max(t5.vswr(s) for x, s in d if BAND[0] <= x <= BAND[1])
    ax.plot(f, v, color=col, ls=ls, lw=lw, label="%s — макс. %.3f" % (name, worst))
for a in (ax, bx):
    a.axvspan(*BAND, color="#e7f5ff", zorder=0)
    a.grid(alpha=0.35)
ax.axhline(1.15, color="#c92a2a", lw=1.2, ls="--")
ax.text(15.08, 1.153, "1,15", color="#c92a2a", ha="right", va="bottom", fontsize=10)
ax.axhline(1.10, color="#868e96", lw=1, ls=":")
ax.text(13.52, 1.103, "1,10", color="#868e96", ha="left", va="bottom", fontsize=10)
ax.set_ylim(1.0, 1.3)
ax.set_ylabel("КСВН")
ax.legend(loc="upper left", fontsize=10, framealpha=0.95)
ax.set_title("Двойной волноводный тройник 16×8, куб 35 мм, центр 14,3 ГГц\n"
             "рабочая полоса 13,9–14,7 ГГц (выделена); CST, сетка 40, порты на 10 мм за гранями куба",
             fontsize=12)

tr = [((3, 1), "S31  Н → боковое 3", "#1f5fa8", "-"), ((4, 1), "S41  Н → боковое 4", "#1f5fa8", (0, (4, 3))),
      ((3, 2), "S32  Е → боковое 3", "#d9480f", "-"), ((4, 2), "S42  Е → боковое 4", "#d9480f", (0, (4, 3)))]
for (i, j), name, col, ls in tr:
    d = t5.load(r"C:\WORK\tee5\final143c\m40_L10_magnitudedb_S%d%d.txt" % (i, j))
    bx.plot([x for x, _ in d], [s for _, s in d], color=col, ls=ls, lw=1.8, label=name)
bx.axhline(-3.0103, color="#495057", lw=0.8, ls=":")
bx.set_ylim(-3.2, -2.9)
bx.set_ylabel("деление, дБ")
bx.set_xlabel("частота, ГГц")
bx.set_xlim(13.5, 15.1)
bx.legend(loc="lower center", ncol=2, fontsize=9, framealpha=0.95)
fig.savefig(OUT, bbox_inches="tight")
print("ok", OUT)
