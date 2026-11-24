# -*- coding: utf-8 -*-
"""Рисунки: импеданс у земли (кабель снят), диаграмма Вольперта-Смита, отношение E_v/E_u на оси.
  plotz.py out.png tag1 tag2 ..."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from deemb import load, deembed, axis_uv, ZC  # noqa: E402

out = sys.argv[1]
tags = sys.argv[2:]
fig, ax = plt.subplots(2, 3, figsize=(15, 8.5))
cols = plt.cm.tab10(np.arange(10))
zb0 = deembed(load("b0")["f"], load("b0")["s11"])
for i, t in enumerate(tags):
    d = load(t)
    f, s = d["f"], d["s11"]
    z = deembed(f, s)
    g = np.abs(s)
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    c = cols[i % 10]
    ax[0, 0].plot(f, z.real, color=c, label=t)
    ax[0, 0].plot(f, z.imag, color=c, ls="--")
    ax[0, 1].plot(f, (z - zb0).real, color=c, label=t)
    ax[0, 1].plot(f, (z - zb0).imag, color=c, ls="--")
    gm = (z - ZC) / (z + ZC)
    ax[0, 2].plot(gm.real, gm.imag, color=c, label=t)
    for q in (2.40, 2.45, 2.50):
        j = int(np.argmin(np.abs(f - q)))
        ax[0, 2].plot(gm.real[j], gm.imag[j], "o", color=c, ms=3)
    ax[1, 0].plot(f, k, color=c, label=t)
    ff, eu, ev = axis_uv(d)
    rho = ev / eu
    ax[1, 1].plot(ff, np.degrees(np.angle(rho)), "o-", color=c, label=t)
    ax[1, 2].plot(ff, np.abs(rho), "o-", color=c, label=t)
th = np.linspace(0, 2 * np.pi, 200)
ax[0, 2].plot(np.cos(th), np.sin(th), "k-", lw=0.5)
r14 = 0.4 / 2.4
ax[0, 2].plot(r14 * np.cos(th), r14 * np.sin(th), "k:", lw=0.8)
ax[0, 2].set_aspect("equal")
ax[0, 2].set_title("Г у земли (кабель снят), точки 2,40/2,45/2,50; пунктир K=1,4", fontsize=9)
ax[0, 0].set_title("Z у земли: Re сплошные, Im пунктир, Ом", fontsize=9)
ax[0, 1].set_title("Z - Z(b0): Re сплошные, Im пунктир, Ом", fontsize=9)
ax[1, 0].set_title("K_стU", fontsize=9)
ax[1, 0].set_ylim(1, 4)
ax[1, 0].axhline(1.4, color="k", lw=0.6)
ax[1, 1].set_title("arg(E_v/E_u) на оси, град (90 = правая круговая)", fontsize=9)
ax[1, 1].axhline(90, color="k", lw=0.6)
ax[1, 2].set_title("|E_v/E_u| на оси (1 = круговая)", fontsize=9)
ax[1, 2].axhline(1, color="k", lw=0.6)
for a in ax.flat:
    a.grid(alpha=0.3)
    a.legend(fontsize=7)
for a in (ax[0, 0], ax[0, 1], ax[1, 0]):
    a.axvspan(2.40, 2.50, color="0.9")
    a.set_xlabel("f, ГГц")
fig.tight_layout()
fig.savefig(out, dpi=100)
print("ok", out)
