# -*- coding: utf-8 -*-
"""Разнесённый по слоям вид элемента из STL (выгрузка export_3d.py): render_3d.py <папка stl_element> <params.json> <out.png>
Свой простой отрисовщик: проекция, сортировка всех треугольников по глубине (сзади вперёд), заливка с освещением.
Плёнки ПЭТ 0,05 мм не показаны (они на всю ячейку и закрыли бы рисунок патчей)."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

sd, pj, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
js = json.load(open(pj, encoding="utf-8"))
P = js.get("params") or js.get("P") or js


def read_stl(fn):
    raw = open(fn, "rb").read()
    if raw[:5] == b"solid":
        v = [[float(x) for x in l.split()[1:4]] for l in raw.decode("latin-1").splitlines() if l.strip().startswith("vertex")]
        T = np.array(v).reshape(-1, 3, 3)
    else:
        n = int(np.frombuffer(raw[80:84], "<u4")[0])
        rec = np.frombuffer(raw[84:84 + 50 * n], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        T = rec["v"].astype(np.float64)
    return T * 1000.0 if np.abs(T).max() < 1.0 else T


r = lambda v: ("%.2f" % v).replace(".", ",")
GOLD, COPPER = "#d8a940", "#c27a3a"
# (тела, смещение по z, цвет, непрозрачность, подпись)
G = [
    (["metal__L5"], -15.0, COPPER, 1.0, "Нижняя земля резонатора (L5)"),
    (["pcb__Board"], -10.6, "#5c9a68", 0.30, "Плата ε 3,66 между L1 и L5"),
    (["metal__via%d" % i for i in range(60)], -10.6, COPPER, 1.0, None),
    (["metal__line%d" % i for i in range(4)], -6.2, GOLD, 1.0, "Линии питания на L2: две противофазные пары"),
    (["metal__L1"], -1.8, GOLD, 1.0, "Земля L1 со скрещёнными щелями %s мм" % r(P["Ls"])),
    (["stack__Spacer"], 2.8, "#3b3b3b", 1.0, "Шайба ε %s толщиной %s мм" % (r(P["eps_d"]), r(P["t_d"]))),
    (["metal__Patch1", "metal__Grid"], 7.4, GOLD, 1.0, "Нижний патч ⌀%s и кольцевая сетка" % r(P["D1"])),
    (["stack__HC1"], 11.2, "wire", 1.0, "Соты ε 1,35, %s мм" % r(P["t_a"])),
    (["metal__Patch2"], 15.2, GOLD, 1.0, "Верхний патч ⌀%s с прорезями" % r(P["D2"])),
    (["stack__HC2"], 19.6, "wire", 1.0, "Соты ε 1,35, %s мм" % r(P["t_rs"])),
    (["stack__Radome"], 24.4, "#dfe7ee", 0.45, "Обтекатель ε 3, %s мм" % r(P["t_r"])),
]
az, el = np.radians(-52), np.radians(24)
# ортогональная камера: x вправо, y вглубь, z вверх
R = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az) * np.sin(el), np.cos(az) * np.sin(el), np.cos(el)],
              [np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), -np.sin(el)]])
light = np.array([0.30, -0.55, 0.78])
light /= np.linalg.norm(light)
polys, cols, depth = [], [], []
labels = []
wires = []
for names, dz, col, al, lab in G:
    tris = [read_stl(sd / (n + ".stl")) for n in names if (sd / (n + ".stl")).exists()]
    if not tris:
        continue
    T = np.concatenate(tris).copy()
    zc = T[..., 2].mean()
    T[..., 2] += dz - zc
    if col == "wire":
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        cx = [(a, b, c) for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for c in (lo[2], hi[2])]
        E = [(i, j) for i in range(8) for j in range(i + 1, 8) if sum(np.array(cx[i]) != np.array(cx[j])) == 1]
        for i, j in E:
            a, b = np.array(cx[i]) @ R.T, np.array(cx[j]) @ R.T
            wires.append(((a[0], b[0]), (a[1], b[1]), (a[2] + b[2]) / 2))
        V = np.array(cx) @ R.T
        if lab:
            k = int(np.argmax(V[:, 0]))
            labels.append((V[k, :2], lab, V[k, 1]))
        continue
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    sh = 0.50 + 0.50 * np.abs(nrm @ light)
    base = np.array(matplotlib.colors.to_rgb(col))
    V = T @ R.T                                   # [n, 3, 3]: (экран x, экран y, глубина)
    polys += list(V[..., :2])
    cols += [tuple(np.clip(base * s, 0, 1)) + (al,) for s in sh]
    depth += list(V[..., 2].mean(1))
    if lab:
        # точка подписи: самая правая точка детали на рисунке
        flat = V.reshape(-1, 3)
        k = int(np.argmax(flat[:, 0]))
        labels.append((flat[k, :2], lab, flat[k, 1]))
order = np.argsort(depth)[::-1]                   # сначала дальние
fig, ax = plt.subplots(figsize=(12, 16), dpi=150)
ax.add_collection(PolyCollection([polys[i] for i in order], facecolors=[cols[i] for i in order], edgecolors="none",
                                 linewidths=0, antialiased=True))
for xs, ys, _ in wires:
    ax.plot(xs, ys, color="#b8a873", lw=0.9, alpha=0.9)
allp = np.concatenate(polys + [np.array([[w[0][0], w[1][0]], [w[0][1], w[1][1]]]) for w in wires])
x0, x1 = allp[:, 0].min(), allp[:, 0].max()
y0, y1 = allp[:, 1].min(), allp[:, 1].max()
for (pt, lab, _) in labels:
    ax.plot([pt[0] + 0.3, x1 + 1.0], [pt[1], pt[1]], color="#9a9892", lw=0.7)
    ax.plot([pt[0]], [pt[1]], marker="o", ms=2.5, color="#6d6b66")
    ax.text(x1 + 1.3, pt[1], lab, fontsize=11, va="center", ha="left", color="#1d1d1b")
ax.set_xlim(x0 - 1, x1 + 15)
ax.set_ylim(y0 - 1, y1 + 1)
ax.set_aspect("equal")
ax.axis("off")
fig.suptitle("Элемент решётки: слои разнесены по высоте (зазоры между слоями не в масштабе)", fontsize=13, y=0.965)
fig.text(0.5, 0.03, "Ячейка 12,3 × 10,65 мм, треугольная сетка с шагом 12,3 мм. Каждая щель питается противофазной парой линий, "
         "круговая поляризация через мост 90°. Плёнки ПЭТ 0,05 мм под патчами не показаны.", ha="center", fontsize=9.5,
         color="#52514e", wrap=True)
fig.subplots_adjust(left=0.02, right=0.98, top=0.94, bottom=0.06)
fig.savefig(out, facecolor="white")
print("сохранено", out, "треугольников", len(polys))
