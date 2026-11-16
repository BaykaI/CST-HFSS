# -*- coding: utf-8 -*-
"""ДН (декартовы, нормированные, уровень -3 дБ, кросс в той же нормировке) и КУ/КПД по частоте."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = r"C:\WORK\viv20\runs\f20_fdx"
O = r"C:\WORK\viv20\out"
d = np.load(R + r"\ffcut.npz")
a = d["a"]
FS = [("ff1312", "1312,5 МГц", "#1f4e8c", "-"), ("ff1500", "1500 МГц", "#2a9d5c", "--"),
      ("ff1688", "1687,5 МГц", "#e07b00", "-.")]


def c(x, n=1):
    return ("%.*f" % (n, x)).replace(".", ",")


for pl, name in (("E", "плоскость E (плоскость платы xy)"), ("H", "плоскость H (yz, поперёк платы)")):
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    for k, lab, col, ls in FS:
        co, x = d[k + "_%s_co" % pl], d[k + "_%s_x" % pl]
        m = co.max()
        cdb = 10 * np.log10(np.maximum(co / m, 1e-6))
        xdb = 10 * np.log10(np.maximum(x / m, 1e-6))
        i0 = len(a) // 2
        lo = i0
        while lo > 0 and cdb[lo] > -3:
            lo -= 1
        hi = i0
        while hi < len(a) - 1 and cdb[hi] > -3:
            hi += 1
        w = a[hi] - a[lo]
        ax.plot(a, cdb, color=col, ls=ls, lw=1.8, label="%s: 2θ₀,₅р = %s°" % (lab, c(w, 0)))
        ax.plot(a, xdb, color=col, ls=":", lw=1.0, label="%s: кросс" % lab)
    ax.axhline(-3, color="#b03030", lw=1.0, ls="--", label="уровень -3 дБ")
    ax.set_xlim(-180, 180)
    ax.set_xticks(range(-180, 181, 30))
    ax.set_ylim(-40, 2)
    ax.set_xlabel("θ, град (0 - ось раскрыва +y)")
    ax.set_ylabel("F(θ), дБ")
    ax.grid(True, color="0.85")
    ax.legend(fontsize=8, loc="lower center", ncol=2)
    ax.set_title("ДН антенны Вивальди (вариант 20), %s" % name)
    fig.tight_layout()
    fig.savefig(O + r"\viv20_dn_%s.png" % pl)
    plt.close(fig)

M = json.load(open(R + r"\metrics.json", encoding="utf-8"))
fr = sorted(M["gmax_dbi"], key=float)
f = np.array([float(q) * 1000 for q in fr])
g = np.array([M["gmax_dbi"][q] for q in fr])
rad = np.array([M["eff"][q][0] for q in fr]) * 100
tot = np.array([M["eff"][q][1] for q in fr]) * 100
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), dpi=150)
for ax in (a1, a2):
    ax.axvspan(1312.5, 1687.5, color="#dfe9f5", zorder=0)
    ax.grid(True, color="0.85")
    ax.set_xlabel("f, МГц")
a1.plot(f, g, "o-", color="#1f4e8c", lw=2)
for x, y in zip(f, g):
    a1.annotate(c(y), (x, y), (0, 7), textcoords="offset points", ha="center", fontsize=8)
a1.set_ylabel("КУ (реализованный), дБи")
a1.set_ylim(2, 7)
a1.set_title("КУ вдоль оси раскрыва")
a2.plot(f, rad, "o-", color="#2a9d5c", lw=2, label="КПД излучения")
a2.plot(f, tot, "s--", color="#e07b00", lw=1.6, label="полный КПД (с рассогласованием)")
a2.set_ylabel("КПД, %")
a2.set_ylim(60, 100)
a2.legend(fontsize=8, loc="lower left")
a2.set_title("КПД (потери в FR4, tg δ 0,022)")
fig.suptitle("Антенна Вивальди L-диапазона (вариант 20), полоса ТЗ выделена")
fig.tight_layout()
fig.savefig(O + r"\viv20_ku_kpd.png")
print("ok", c(g.min()), c(g.max()), c(rad.min(), 0), c(rad.max(), 0))
