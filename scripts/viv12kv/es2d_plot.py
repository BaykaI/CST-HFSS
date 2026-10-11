# -*- coding: utf-8 -*-
"""Карты поля в сечении горла: статья (PLA, 12,4 кВ — пробой у авторов) и наш блок (12 кВ)."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
sys.path.insert(0, r"C:\WORK\viv12kv")
import es2d as E


def solve_case(g, t, U, ins, rr=0.0):
    x = E.graded(30.0, 0.025, 400.0)
    z = E.graded(14.0, 0.025, 400.0)

    def cond(X, Z):
        V = np.full(X.shape, np.nan)
        V[E.rounded_rect(X, Z, g / 2, g / 2 + 15, -t / 2, t / 2, rr)] = U / 2
        return V

    def epsf(X, Z):
        e = np.ones_like(X)
        for (x0, x1, z1, ep) in ins:
            e[(X >= x0) & (X <= x1) & (Z <= z1)] = ep
        return e
    return E.line(x, z, cond, epsf, U), g, t, rr


cases = [("Статья: зазор 2 мм, PLA 2×6 мм, 12,4 кВ (у авторов — пробой)", solve_case(2.0, 3.0, 12400.0, [(0.0, 1.0, 3.0, 2.75)])),
         ("Предложение: зазор 2 мм в блоке ε 2,6 40×13 мм, 12 кВ", solve_case(2.0, 3.0, 12000.0, [(0.0, 20.0, 6.5, 2.6)], rr=0.5))]
fig, axs = plt.subplots(2, 1, figsize=(11, 7.6))
for ax, (title, (r, g, t, rr)) in zip(axs, cases):
    xc, zc, Em = r["xc"], r["zc"], r["E"] / 1e3
    mx, mz = xc < 26, zc < 10
    X = np.concatenate([-xc[mx][::-1], xc[mx]])
    Z = np.concatenate([-zc[mz][::-1], zc[mz]])
    A = Em[np.ix_(mx, mz)]
    A = np.concatenate([A[::-1, :], A], axis=0)
    A = np.concatenate([A[:, ::-1], A], axis=1)
    pc = ax.pcolormesh(X, Z, A.T, norm=LogNorm(vmin=0.05, vmax=10), cmap="inferno", shading="auto")
    for s in (-1, 1):
        ax.add_patch(plt.Rectangle((s * g / 2 if s > 0 else -g / 2 - 15, -t / 2), 15, t, fc="#9aa4ad", ec="k", lw=0.8))
    eps = r["eps"][np.ix_(mx, mz)]
    eps = np.concatenate([eps[::-1, :], eps], axis=0)
    eps = np.concatenate([eps[:, ::-1], eps], axis=1)
    ax.contour(X, Z, eps.T, levels=[1.05], colors="c", linewidths=1.2)
    ax.set_aspect("equal")
    ax.set_xlim(-25, 25)
    ax.set_ylim(-9, 9)
    ax.set_title("%s;  Z = %.0f Ом" % (title, r["Z0"]), fontsize=10)
    ax.set_xlabel("x, мм")
    ax.set_ylabel("z, мм")
    cb = fig.colorbar(pc, ax=ax, fraction=0.025, pad=0.01)
    cb.set_label("|E|, кВ/мм")
fig.suptitle("Поле в сечении горла (голубой контур — изолятор, серые — лапы)", fontsize=11)
fig.tight_layout()
fig.savefig(r"C:\WORK\viv12kv\pics_throat_field.png", dpi=110)
print("сохранено")
