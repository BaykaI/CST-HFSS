# -*- coding: utf-8 -*-
"""Сравнительные рисунки трёх вариантов: рендер модели, КСВН, эллиптичность, ДН."""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

OUT = pl.ROOT / "cmp"
OUT.mkdir(exist_ok=True)
V = [("fin45_fine", "Узкий (без юбки)", "#2a6fdb"),
     ("sk20_c8.8", "Средний (юбка 20 мм)", "#e8871e"),
     ("sk25f_L24.42", "Широкий (юбка 25 мм)", "#1a9e77")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def box(x0, x1, y0, y1, z0, z1):
    X = [x0, x1]; Y = [y0, y1]; Z = [z0, z1]
    p = lambda i, j, k: (X[i], Y[j], Z[k])
    return [[p(0, 0, 0), p(1, 0, 0), p(1, 1, 0), p(0, 1, 0)], [p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1)],
            [p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)], [p(0, 1, 0), p(1, 1, 0), p(1, 1, 1), p(0, 1, 1)],
            [p(0, 0, 0), p(0, 1, 0), p(0, 1, 1), p(0, 0, 1)], [p(1, 0, 0), p(1, 1, 0), p(1, 1, 1), p(1, 0, 1)]]


def cyl(xc, yc, r, z0, z1, n=24):
    a = np.linspace(0, 2 * np.pi, n + 1)
    return [[(xc + r * np.cos(a[i]), yc + r * np.sin(a[i]), z0), (xc + r * np.cos(a[i + 1]), yc + r * np.sin(a[i + 1]), z0),
             (xc + r * np.cos(a[i + 1]), yc + r * np.sin(a[i + 1]), z1), (xc + r * np.cos(a[i]), yc + r * np.sin(a[i]), z1)]
            for i in range(n)]


def render(ax, P, title):
    G, S, h, L, c, xf, rd, td = (P[k] for k in ("G", "S", "h", "Lx", "c", "xf", "rd", "td"))
    hw = P.get("hw", 0.0)
    cu, fr = "#c8792e", "#3f9c55"
    add = lambda polys, fc, a, ec="k", lw=0.3: ax.add_collection3d(
        Poly3DCollection(polys, facecolor=fc, alpha=a, edgecolor=ec, linewidths=lw))
    add(box(-G / 2, G / 2, -G / 2, G / 2, -0.4, 0), cu, 0.95)
    add(box(-S / 2, S / 2, -S / 2, S / 2, 0, h), fr, 0.28, ec="#2d6b3b")
    pts = [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2), (-L / 2, L / 2 - c)]
    add([[(x, y, h + 0.05) for x, y in pts]], cu, 1.0, lw=0.6)
    add(cyl(xf, 0, rd, h - td, h - td + 0.2), cu, 1.0)
    add(cyl(xf, 0, 0.65, -12 if not hw else -hw - 5, h - td), "#888888", 1.0, ec="none")
    if hw:
        t = 0.8
        for poly in (box(-G / 2 - t, G / 2, -G / 2 - t, -G / 2, -hw, 0), box(-G / 2 - t, -G / 2, -G / 2, G / 2 + t, -hw, 0)):
            add(poly, cu, 0.95)
        for poly in (box(-G / 2, G / 2 + t, G / 2, G / 2 + t, -hw, 0), box(G / 2, G / 2 + t, -G / 2 - t, G / 2, -hw, 0)):
            add(poly, cu, 0.18, ec="#8a5a2b")
    lim = 30
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-32, 28)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=24, azim=-58)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11, pad=0)
    txt = ("земля %g×%g, пакет FR4 %g мм (6×1,6)\nпатч %.2f, срез %.2f, штырь %.2f от центра\n"
           "диск ⌀%.1f на 1,6 мм под патчем" % (G, G, h, L, c, xf, 2 * rd))
    txt += ("\nюбка вниз %g мм (жесть/латунь)" % hw) if hw else "\nбез юбки"
    txt += "\nвысота всего %.1f мм" % (h + hw)
    ax.text2D(0.02, -0.02, txt, transform=ax.transAxes, fontsize=8, va="top")


D = []
for tag, name, col in V:
    d = np.load(pl.ROOT / "runs" / tag / "data.npz")
    m = json.loads((pl.ROOT / "runs" / tag / "metrics.json").read_text(encoding="utf-8"))
    D.append((tag, name, col, d, m))

# --- рендеры
fig = plt.figure(figsize=(15, 5.6))
for i, (tag, name, col, d, m) in enumerate(D):
    ax = fig.add_subplot(1, 3, i + 1, projection="3d")
    render(ax, m["params"], name)
fig.subplots_adjust(left=0, right=1, top=0.94, bottom=0.2, wspace=0)
fig.savefig(OUT / "models.png", dpi=130)

# --- графики
fig, axs = plt.subplots(2, 2, figsize=(14, 9.5))
a = axs[0, 0]
for tag, name, col, d, m in D:
    g = np.abs(d["s11"]); vs = (1 + g) / (1 - g)
    a.plot(d["f"], vs, color=col, lw=2, label="%s: макс. %.2f" % (name, m["vswr_max"]))
a.axvspan(2.40, 2.50, color="#dddddd", alpha=0.5, lw=0)
a.axhline(1.4, color="#c0392b", ls="--", lw=1); a.text(2.305, 1.42, "требование 1,4", color="#c0392b", fontsize=9)
a.set_xlim(2.30, 2.60); a.set_ylim(1, 2.5); a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН")
a.set_title("КСВН (полоса 2400–2500 МГц серым)"); a.grid(alpha=0.3); a.legend(fontsize=9)

a = axs[0, 1]
for tag, name, col, d, m in D:
    f = d["probe_45_0_f"]
    rs = np.array([d["probe_45_%d_r" % p] for p in range(0, 360, 45)])
    a.plot(f, rs.min(0), color=col, lw=2, label=name + ": худшее на θ=45°")
    a.plot(d["probe_0_0_f"], d["probe_0_0_r"], color=col, lw=1.2, ls="--")
    fc = sorted(m["ell_min_cone"])
    a.plot([float(k) for k in fc], [m["ell_min_cone"][k] for k in fc], "o", color=col, ms=5)
a.plot([], [], "k--", lw=1.2, label="штрих: по нормали (θ=0)")
a.plot([], [], "ko", ms=5, label="точки: минимум по всему конусу θ≤45°")
a.axvspan(2.40, 2.50, color="#dddddd", alpha=0.5, lw=0)
for y in (0.6, 0.7):
    a.axhline(y, color="#c0392b", ls=":", lw=1)
a.text(2.305, 0.71, "0,7", color="#c0392b"); a.text(2.305, 0.61, "0,6", color="#c0392b")
a.set_xlim(2.30, 2.60); a.set_ylim(0.3, 1.0); a.set_xlabel("Частота, ГГц"); a.set_ylabel("Эллиптичность (мал./бол. ось)")
a.set_title("Эллиптичность правой КП"); a.grid(alpha=0.3); a.legend(fontsize=8, loc="lower center")

for j, p0 in enumerate((0, 90)):
    a = axs[1, j]
    for tag, name, col, d, m in D:
        th, ph, ng = d["theta"], d["phi"], int(d["ng"])
        k = int(np.argmin(np.abs(d["ff_freqs"].astype(float) - 2.45)))
        ER, _ = pl.circ(d["Et"][k], d["Ep"][k])
        cal = d["grz"][k] / (np.abs(d["Et"][k][0]) ** 2 + np.abs(d["Ep"][k][0]) ** 2)
        GR = 10 * np.log10(np.maximum(cal * np.abs(ER) ** 2, 1e-6))
        i1 = [i for i in range(ng, len(th)) if ph[i] == p0]
        i2 = [i for i in range(ng, len(th)) if ph[i] == p0 + 180]
        t = np.concatenate([-th[i2][::-1], th[i1][1:]]); g = np.concatenate([GR[i2][::-1], GR[i1][1:]])
        bw = m["hpbw"]["2.450"][str(p0)]
        a.plot(t, g, color=col, lw=2, label="%s: %.0f° по −3 дБ" % (name, bw))
    a.set_xlim(-90, 90); a.set_ylim(-12, 7); a.set_xticks(range(-90, 91, 15))
    a.set_xlabel("θ, град"); a.set_ylabel("Усиление RHCP, дБи")
    a.set_title("ДН правой КП, 2450 МГц, сечение φ = %d°" % p0); a.grid(alpha=0.3); a.legend(fontsize=9, loc="lower center")
fig.tight_layout()
fig.savefig(OUT / "compare.png", dpi=130)
print(OUT / "models.png", OUT / "compare.png")
