# -*- coding: utf-8 -*-
"""Активный КСВН решётки 8x8 по S-матрице: частотные кривые и карты по элементам."""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import sys
NPZ = sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\viv\work\arr8q_S.npz"
N, d, f0 = 8, float(sys.argv[2]) if len(sys.argv) > 2 else 12.0, 14.25
OUTPNG = sys.argv[3] if len(sys.argv) > 3 else r"C:\WORK\viv\active_8x8.png"
CELLPREF = sys.argv[4] if len(sys.argv) > 4 else ""
TAPER = sys.argv[5] if len(sys.argv) > 5 else ""        # "30,4" - Тейлор
z = np.load(NPZ)
f, S = z["f"], z["S"]
idx = np.arange(N * N)
xi = (idx % N - (N - 1) / 2) * d
yj = (idx // N - (N - 1) / 2) * d
k0 = 2 * math.pi * f0 * 1e9 / 299792458.0 * 1e-3
band = (f >= 13.5) & (f <= 15.0)


if TAPER:
    sys.path.insert(0, r"C:\WORK\viv")
    from taylor import taylor
    _w = taylor(N, float(TAPER.split(",")[0]), int(TAPER.split(",")[1]))
    AMP = np.array([_w[k % N] * _w[k // N] for k in idx])
else:
    AMP = np.ones(N * N)


def active(th, ph):
    u = math.sin(math.radians(th)) * math.cos(math.radians(ph))
    v = math.sin(math.radians(th)) * math.sin(math.radians(ph))
    a = AMP * np.exp(-1j * k0 * (xi * u + yj * v))
    G = np.einsum("fmn,n->fm", S, a) / a[None, :]
    return (1 + abs(G)) / (1 - np.clip(abs(G), 0, .999)), G


def cell(tag):
    ff, vv = [], []
    for line in open(r"C:\WORK\viv\out\%s%s_S11_11.txt" % (CELLPREF, tag)):
        a, b = line.split()
        r = 10 ** (float(b) / 20)
        ff.append(float(a)); vv.append((1 + r) / (1 - r))
    return ff, vv


fig = plt.figure(figsize=(14, 9.5), dpi=130)
gs = fig.add_gridspec(2, 4)
ax = fig.add_subplot(gs[0, :2])
c = 4 * N + 4                       # внутренний элемент (5,5), порт 37
for (th, ph, tag, name, col) in [(0, 0, "b0", "0°", "#212529"), (30, 0, "e30", "30° E", "#1c7ed6"),
                                 (30, 90, "h30", "30° H", "#d9480f")]:
    vs, _ = active(th, ph)
    ax.plot(f, vs[:, c], color=col, lw=2, label="решётка 8×8, элемент 37: %s" % name)
    cf, cv = cell(tag)
    ax.plot(cf, cv, color=col, lw=1.2, ls="--", label="бесконечная решётка: %s" % name)
ax.axvspan(13.5, 15.0, color="#e7f5ff", zorder=0)
ax.set_xlim(12.5, 16); ax.set_ylim(1, 2.2); ax.grid(alpha=.35)
ax.set_xlabel("частота, ГГц"); ax.set_ylabel("активный КСВН")
ax.set_title("центральный элемент и ячейка бесконечной решётки", fontsize=10.5)
ax.legend(fontsize=8)

ax2 = fig.add_subplot(gs[0, 2:])
for (th, ph, name, col) in [(0, 0, "0°", "#212529"), (30, 0, "30° E", "#1c7ed6"), (30, 90, "30° H", "#d9480f")]:
    vs, G = active(th, ph)
    # излучённая мощность элемента = подведённая * (1 - |Г акт|^2), нормировано на максимум
    pw = AMP ** 2 * (1 - abs(G[np.argmin(abs(f - f0))]) ** 2)
    pw = (pw / pw.max()).reshape(N, N)
    ax2.plot(range(N), 10 * np.log10(pw[N // 2, :]), "o-", color=col, label="%s, ряд вдоль X (E)" % name)
    ax2.plot(range(N), 10 * np.log10(pw[:, N // 2]), "s--", color=col, alpha=.6, label="%s, столбец вдоль Y (H)" % name)
if TAPER:
    ax2.plot(range(N), 20 * np.log10(np.array(_w) / max(_w)) + 20 * np.log10(_w[N // 2] / max(_w)),
             "k:", lw=1, label="заданное Тейлора %s дБ" % TAPER.split(",")[0])
ax2.set_xlabel("номер элемента в ряду"); ax2.set_ylabel("излучённая мощность, дБ (норм.)")
ax2.set_title("распределение в раскрыве на 14,25 ГГц\n(%s питание, с учётом активного отражения)"
              % ("Тейлор " + TAPER.split(",")[0] + " дБ" if TAPER else "равномерное"), fontsize=10.5)
ax2.grid(alpha=.35); ax2.legend(fontsize=7.5)
if not TAPER:
    ax2.set_ylim(-1.2, 0.05)

for k, (th, ph, name) in enumerate([(0, 0, "0°"), (30, 0, "30° E"),
                                    (30, 90, "30° H"), (30, 45, "30°, φ=45°")]):
    vs, _ = active(th, ph)
    m = vs[band].max(axis=0).reshape(N, N)
    a = fig.add_subplot(gs[1, k])
    im = a.imshow(m, origin="lower", cmap="RdYlGn_r", vmin=1.0, vmax=2.0)
    for j in range(N):
        for i in range(N):
            a.text(i, j, "%.2f" % m[j, i], ha="center", va="center", fontsize=6.5)
    a.set_title("%s: макс. %.2f" % (name, m.max()), fontsize=10)
    a.set_xlabel("X (E-плоскость)"); a.set_ylabel("Y (H-плоскость)")
    a.set_xticks(range(N)); a.set_yticks(range(N))
fig.colorbar(im, ax=fig.axes[-4:], shrink=0.8, label="худший активный КСВН в 13,5–15 ГГц")
fig.suptitle("Решётка 8×8 (шаг %.2f мм): активный КСВН по S-матрице, %s, фазы на портах рассчитаны на 14,25 ГГц"
             % (d, "Тейлор " + TAPER.split(",")[0] + " дБ" if TAPER else "равномерное питание"), fontsize=12.5)
fig.savefig(OUTPNG, bbox_inches="tight")
print("ok")
