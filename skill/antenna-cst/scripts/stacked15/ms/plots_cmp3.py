# -*- coding: utf-8 -*-
"""Итог: КСВН и коэф. эллиптичности (исходник, пластины, кольца), ДН варианта с кольцами, эскиз."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
D = r"C:\WORK\stacked15"
r = json.load(open(D + r"\res2.json"))
f0 = np.array(r["f"]); s0 = abs(np.array([complex(*z) for z in r["s"]])); v0 = (1 + s0) / (1 - s0)
pr = {("Theta" if "(Theta)" in k else "Phi"): v for k, v in r.items() if k.startswith("1D") and "(Abs)" not in k}
fp0 = np.array(pr["Theta"][0]); Et = np.array([complex(*z) for z in pr["Theta"][1]]); Ep = np.array([complex(*z) for z in pr["Phi"][1]])
k0 = abs(abs(Et + 1j * Ep) - abs(Et - 1j * Ep)) / (abs(Et + 1j * Ep) + abs(Et - 1j * Ep))   # (|ER|-|EL|)/(|ER|+|EL|)
A = np.load(D + r"\ms\final_fine.npz"); B = np.load(D + r"\ms\final3_fine.npz")
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
for x in ax:
    x.axvspan(4.9, 5.3, color="0.92"); x.grid(alpha=.3); x.set_xlim(4.6, 5.6); x.set_xlabel("Частота, ГГц")
for (f, v), st, lab in (((f0, v0), "k--", "исходная конструкция"), ((B["f"], B["vswr"]), "k-", "новая конструкция")):
    ax[0].plot(f, v, st, lw=1.8 if st == "k-" else 1.2, label=lab)
ax[0].axhline(1.5, c="gray", ls=":"); ax[0].set_ylim(1, 3); ax[0].set(ylabel="КСВН", title="КСВН (серая полоса — 4,9–5,3 ГГц)"); ax[0].legend()
kB = 10 ** (-B["ar"] / 20)
for (f, k), st, lab in (((fp0, k0), "k--", "исходная конструкция"), ((B["fp"], kB), "k-", "новая конструкция")):
    ax[1].plot(f, k, st, lw=1.8 if st == "k-" else 1.2, label=lab)
ax[1].axhline(0.7, c="gray", ls=":")
for x in (4.9, 5.0, 5.1, 5.2, 5.3):
    y = np.interp(x, B["fp"], kB); ax[1].plot(x, y, "ko", mfc="w")
    ax[1].annotate("%.2f" % y, (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=9)
ax[1].set_ylim(0, 1.05); ax[1].set(ylabel="Коэффициент эллиптичности", title="Коэффициент эллиптичности на оси (θ = 0)"); ax[1].legend(loc="lower right")
plt.tight_layout(); plt.savefig(D + r"\ms\КСВН_эллиптичность_исходная_vs_новая_5,0.png", dpi=130); plt.close()

