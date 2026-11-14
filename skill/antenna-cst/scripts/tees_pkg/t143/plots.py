# -*- coding: utf-8 -*-
"""Графики 04_Характеристики для тройника 14,3 ГГц v3 из экспорта итогового проекта (сетка 40, Lg = 10).
Пишет PNG в C:\\WORK\\tees_pkg\\t143\\fig и сводку metrics.json."""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

SRC = Path(r"C:\WORK\tee5\final143c")
OUT = Path(r"C:\WORK\tees_pkg\t143\fig")
OUT.mkdir(exist_ok=True)
BAND = (13.9, 14.7)
REQ, GOAL = 1.2, 1.15
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
COMMA = FuncFormatter(lambda v, p: ("%g" % round(v, 6)).replace(".", ","))
ru = lambda s: s.replace(".", ",")


def load(tag, view, i, j):
    d = []
    for ln in (SRC / ("%s_%s_S%d%d.txt" % (tag, view, i, j))).read_text(errors="replace").splitlines():
        t = ln.split()
        if len(t) >= 2:
            try:
                d.append((float(t[0]), float(t[1])))
            except ValueError:
                pass
    a = np.array(d)
    return a[:, 0], a[:, 1]


def vswr(db):
    g = 10 ** (np.asarray(db) / 20)
    return (1 + g) / (1 - g)


def style(ax, xl=True):
    ax.axvspan(*BAND, color="#e7f5ff", zorder=0)
    ax.grid(alpha=0.35)
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_xlim(13.3, 15.3)
    if xl:
        ax.set_xlabel("частота, ГГц")


M = {}
tag = "m40_L10"
f, _ = load(tag, "magnitudedb", 1, 1)
inb = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
S = {(i, j): load(tag, "magnitudedb", i, j)[1] for i in range(1, 5) for j in range(1, 5)}
PH = {(i, j): load(tag, "phase", i, j)[1] for i in range(1, 5) for j in range(1, 5)}

# ---------------------------------------------------------------- КСВН
names = {1: "порт 1, Н-плечо", 2: "порт 2, Е-плечо", 3: "порт 3, боковое (грань Z = 0)", 4: "порт 4, боковое (грань Z = 35)"}
cols = {1: "#1f5fa8", 2: "#d9480f", 3: "#2b8a3e", 4: "#2b8a3e"}
fig, ax = plt.subplots(figsize=(10, 6.2), dpi=140)
for k in (1, 2, 3, 4):
    v = vswr(S[(k, k)])
    w = v[inb].max()
    M["vswr%d" % k] = round(float(w), 3)
    M["vswr%d_min" % k] = round(float(v[inb].min()), 3)
    ax.plot(f, v, color=cols[k], lw=2.3 if k < 4 else 1.4, ls="-" if k < 4 else (0, (4, 3)),
            label="%s — макс. в полосе %s" % (names[k], ru("%.3f" % w)))
style(ax)
ax.axhline(REQ, color="#c92a2a", lw=1.6)
ax.text(14.02, REQ + 0.004, "требование ≤ 1,2", color="#c92a2a", ha="left", va="bottom", fontsize=10)
ax.axhline(GOAL, color="#c92a2a", lw=1.1, ls="--")
ax.text(14.02, GOAL + 0.004, "цель доводки 1,15", color="#c92a2a", ha="left", va="bottom", fontsize=10)
ax.set_ylim(1.0, 1.35)
ax.set_ylabel("КСВН")
ax.legend(loc="upper center", fontsize=9.5, framealpha=0.95)
ax.set_title("Тройник 14,3 ГГц, куб 35: КСВН всех портов\nполоса 13,9–14,7 ГГц выделена; CST TD, сетка 40 шагов на волну",
             fontsize=12)
fig.tight_layout()
fig.savefig(OUT / "КСВН.png")
plt.close(fig)

# ---------------------------------------------------------------- деление и баланс
fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 7.4), dpi=140, sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
tr = [((3, 1), "S31  Н → порт 3", "#1f5fa8", "-"), ((4, 1), "S41  Н → порт 4", "#1f5fa8", (0, (4, 3))),
      ((3, 2), "S32  Е → порт 3", "#d9480f", "-"), ((4, 2), "S42  Е → порт 4", "#d9480f", (0, (4, 3)))]
for (i, j), nm, c, ls in tr:
    ax.plot(f, S[(i, j)], color=c, ls=ls, lw=2, label=nm)
    M["S%d%d" % (i, j)] = [round(float(S[(i, j)][inb].min()), 3), round(float(S[(i, j)][inb].max()), 3)]
ax.axhline(-3.0103, color="#495057", lw=0.9, ls=":")
ax.text(13.35, -3.006, "идеал −3,01 дБ", fontsize=9, color="#495057", va="bottom")
style(ax, False)
ax.set_ylim(-3.2, -2.95)
ax.set_ylabel("|S|, дБ")
ax.legend(loc="lower center", ncol=2, fontsize=9.5, framealpha=0.95)
ax.set_title("Деление мощности на боковые плечи из Н- и Е-плеча (CST, сетка 40)", fontsize=12)
bH = S[(3, 1)] - S[(4, 1)]
bE = S[(3, 2)] - S[(4, 2)]
M["bal_H"] = round(float(np.abs(bH[inb]).max()), 4)
M["bal_E"] = round(float(np.abs(bE[inb]).max()), 4)
bx.plot(f, bH, color="#1f5fa8", lw=1.8, label="из Н: S31 − S41")
bx.plot(f, bE, color="#d9480f", lw=1.8, label="из Е: S32 − S42")
style(bx)
bx.set_ylim(-0.02, 0.02)
bx.set_ylabel("разбаланс, дБ")
bx.legend(loc="upper center", ncol=2, fontsize=9.5, framealpha=0.95)
fig.tight_layout()
fig.savefig(OUT / "Деление.png")
plt.close(fig)

# ---------------------------------------------------------------- фазы
wrap = lambda d: (d + 180) % 360 - 180
dH = wrap(PH[(3, 1)] - PH[(4, 1)])
dE = np.abs(wrap(PH[(3, 2)] - PH[(4, 2)]))
M["ph_H"] = [round(float(dH[inb].min()), 2), round(float(dH[inb].max()), 2)]
M["ph_E"] = [round(float(dE[inb].min()), 2), round(float(dE[inb].max()), 2)]
fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 6.6), dpi=140, sharex=True)
ax.plot(f, dH, color="#1f5fa8", lw=2, label="из Н-плеча: arg S31 − arg S41")
ax.set_ylim(-2, 2)
ax.set_ylabel("град")
ax.legend(loc="upper center", fontsize=9.5, framealpha=0.95)
ax.set_title("Разность фаз на боковых плечах: из Н — синфазно (0°), из Е — противофазно (180°)", fontsize=12)
bx.plot(f, dE, color="#d9480f", lw=2, label="из Е-плеча: |arg S32 − arg S42|")
bx.set_ylim(178, 182)
bx.set_ylabel("град")
bx.legend(loc="upper center", fontsize=9.5, framealpha=0.95)
style(ax, False)
style(bx)
fig.tight_layout()
fig.savefig(OUT / "Фазы.png")
plt.close(fig)

# ---------------------------------------------------------------- развязки
fig, ax = plt.subplots(figsize=(10, 5.6), dpi=140)
ax.plot(f, S[(2, 1)], color="#7048e8", lw=2, label="S21  Е ↔ Н (худшее в полосе %s дБ)" % ru("%.1f" % S[(2, 1)][inb].max()))
ax.plot(f, S[(4, 3)], color="#2b8a3e", lw=2, label="S43  между боковыми (худшее в полосе %s дБ)" % ru("%.1f" % S[(4, 3)][inb].max()))
M["S21"] = round(float(S[(2, 1)][inb].max()), 1)
M["S43"] = round(float(S[(4, 3)][inb].max()), 1)
M["S43_best"] = round(float(S[(4, 3)][inb].min()), 1)
style(ax)
ax.set_ylim(-110, 0)
ax.set_ylabel("|S|, дБ")
ax.legend(loc="upper right", fontsize=9.5, framealpha=0.95)
ax.set_title("Развязки (CST, сетка 40). Е/Н: в идеале −∞ (симметрия), ниже −70 дБ — погрешность расчёта",
             fontsize=10.5)
fig.tight_layout()
fig.savefig(OUT / "Развязки.png")
plt.close(fig)

# ---------------------------------------------------------------- модель (полость в кубе, координаты от угла куба)
X0, Y0, Z0 = 9.5, 13.5, 17.5          # перенос координат модели CST в угол куба
p = dict(a=16, b=8, xV=14.3184, yV=6.279, zV=34.4, xV2=4.2679, zV2=18.2417, yV3=7.3801, zV3=9.0792,
         r1=1.8508, h1=3.0601, x1=13.3453, x2=2.5564, z2=6.4109, h2=14.276, hs=1.1379, ls=3.5751,
         xc=8.195, rc1=0.8, dh1=1.1, rc2=0.5, dh2=0.8)
y0 = (p["b"] - p["yV"]) / 2
y1 = (p["b"] + p["yV"]) / 2
xh = p["xV"] + p["xV2"]
air = [("боковое плечо", (0, p["a"]), (0, p["b"]), (-17.5, -p["zV"] / 2)),
       ("боковое плечо", (0, p["a"]), (0, p["b"]), (p["zV"] / 2, 17.5)),
       ("секция", (0, p["xV"]), (y0, y1), (-p["zV"] / 2, p["zV"] / 2)),
       ("окно", (p["xV"], xh), (y0, y1), (-p["zV2"] / 2, p["zV2"] / 2)),
       ("Н-плечо", (xh, 25.5), (0, p["b"]), (-8, 8)),
       ("ступенька Е", (8 - p["xV"] / 2, 8 + p["xV"] / 2), (y1, y1 + p["yV3"]), (-p["zV3"] / 2, p["zV3"] / 2)),
       ("Е-плечо", (0, 16), (y1 + p["yV3"], 21.5), (-4, 4))]
metal = [("брусок", (0, p["x2"]), (y0, p["h2"]), (-p["z2"] / 2, p["z2"] / 2)),
         ("ступенька пола Н", (xh, xh + p["ls"]), (0, p["hs"]), (-8, 8))]
cyl = [(p["x1"], p["r1"], y0, p["h1"]), (p["xc"], p["rc1"], y0, y0 + p["dh1"]),
       (p["xc"], p["rc2"], y0 + p["dh1"], y0 + p["dh1"] + p["dh2"])]


def box_faces(xr, yr, zr):
    (a, b), (c, d), (e, g) = xr, yr, zr
    v = np.array([[a, c, e], [b, c, e], [b, d, e], [a, d, e], [a, c, g], [b, c, g], [b, d, g], [a, d, g]])
    v = v + [X0, Y0, Z0]
    idx = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
    return [v[i] for i in idx]


def cyl_faces(xc, r, ya, yb, n=24):
    t = np.linspace(0, 2 * np.pi, n + 1)
    xs, zs = xc + r * np.cos(t) + X0, r * np.sin(t) + Z0
    F = [[(xs[i], ya + Y0, zs[i]), (xs[i + 1], ya + Y0, zs[i + 1]), (xs[i + 1], yb + Y0, zs[i + 1]), (xs[i], yb + Y0, zs[i])]
         for i in range(n)]
    F.append([(xs[i], yb + Y0, zs[i]) for i in range(n)])
    return F


fig = plt.figure(figsize=(10, 8.4), dpi=140)
ax = fig.add_subplot(111, projection="3d")
# куб — рёбра
for e in [((0, 0, 0), (35, 0, 0)), ((0, 35, 0), (35, 35, 0)), ((0, 0, 35), (35, 0, 35)), ((0, 35, 35), (35, 35, 35)),
          ((0, 0, 0), (0, 35, 0)), ((35, 0, 0), (35, 35, 0)), ((0, 0, 35), (0, 35, 35)), ((35, 0, 35), (35, 35, 35)),
          ((0, 0, 0), (0, 0, 35)), ((35, 0, 0), (35, 0, 35)), ((0, 35, 0), (0, 35, 35)), ((35, 35, 0), (35, 35, 35))]:
    (a, b, c), (d, e_, g) = e
    ax.plot([a, d], [c, g], [b, e_], color="#868e96", lw=0.8)        # оси графика: X, Z, Y (Y вверх)
sw = lambda F: [[(q[0], q[2], q[1]) for q in face] for face in F]
for nm, xr, yr, zr in air:
    ax.add_collection3d(Poly3DCollection(sw(box_faces(xr, yr, zr)), fc="#74c0fc", ec="#1c7ed6", lw=0.4, alpha=0.18))
for nm, xr, yr, zr in metal:
    ax.add_collection3d(Poly3DCollection(sw(box_faces(xr, yr, zr)), fc="#495057", ec="#212529", lw=0.4, alpha=0.85))
for c in cyl:
    ax.add_collection3d(Poly3DCollection(sw(cyl_faces(*c)), fc="#495057", ec="none", alpha=0.9))
lab = [((35 + 3, 17.5, 17.5), "порт 1\nН-плечо"), ((17.5, 17.5, 35 + 3), "порт 2\nЕ-плечо"),
       ((17.5, -4, 17.5), "порт 3"), ((17.5, 35 + 4, 17.5), "порт 4")]
ax.set_xlim(0, 35)
ax.set_ylim(0, 35)
ax.set_zlim(0, 35)
ax.set_box_aspect((1, 1, 1))
ax.set_xlabel("X, мм")
ax.set_ylabel("Z, мм")
ax.set_zlabel("Y, мм")
ax.view_init(elev=24, azim=-58)
ax.set_title("Модель: металлический куб 35 мм, полость тройника (голубое),\nметалл в полости — брусок, штыри, ступенька пола Н-плеча (серое)\nпорт 1 (Н) — грань X = 35, порт 2 (Е) — грань Y = 35, порты 3 и 4 (боковые) — грани Z = 0 и Z = 35",
             fontsize=11.5)
fig.tight_layout()
fig.savefig(OUT / "Модель.png")
plt.close(fig)

(OUT / "metrics.json").write_text(json.dumps(M, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(M, ensure_ascii=False))
