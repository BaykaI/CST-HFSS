# -*- coding: utf-8 -*-
"""Вид всей решётки: элемент из STL (export_3d.py) размножается по точкам lattice.csv.
  render_array.py <папка stl_element> <params.json> <out.png>
Показаны земля L1 со щелями на плате, шайбы, нижние патчи с кольцевой сеткой, верхние патчи. Соты и обтекатель
прозрачные, не показаны. Слева общий вид, справа увеличенный угол."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import arr  # noqa: E402

sd, pj, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
js = json.load(open(pj, encoding="utf-8"))
P = js.get("params") or js.get("P") or js
pts = np.array(arr.lattice("all"))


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


GOLD, DARK = "#d8a940", "#2f2f2f"
parts = [("stack__Spacer", DARK, 1.0), ("metal__Patch1", GOLD, 1.0), ("metal__Grid", GOLD, 1.0), ("metal__Patch2", "#e3b552", 1.0)]
light = np.array([0.30, -0.55, 0.78])
light /= np.linalg.norm(light)


def scene(sel_pts, az_deg, el_deg):
    az, el = np.radians(az_deg), np.radians(el_deg)
    R = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az) * np.sin(el), np.cos(az) * np.sin(el), np.cos(el)],
                  [np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), -np.sin(el)]])
    polys, cols, dep, lay = [], [], [], []

    def add(T, col, al, layer):
        nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        sh = 0.55 + 0.45 * np.abs(nrm @ light)
        base = np.array(matplotlib.colors.to_rgb(col))
        V = T @ R.T
        polys.extend(V[..., :2])
        cols.extend(np.c_[np.clip(base[None] * sh[:, None], 0, 1), np.full(len(sh), al)])
        dep.extend(V[..., 2].mean(1))
        lay.extend([layer] * len(T))

    # плата с землёй L1: прямоугольник вокруг выбранных элементов, как в модели решётки (поле 3 мм за ячейкой)
    xs, ys = sel_pts[:, 0], sel_pts[:, 1]
    m = 6.15 + 3.0
    X0, X1, Y0, Y1 = xs.min() - m, xs.max() + m, ys.min() - m, ys.max() + m
    z0, z1 = P["zL5"], 0.0
    top = np.array([[[X0, Y0, z1], [X1, Y0, z1], [X1, Y1, z1], [X0, Y1, z1]]])          # одна грань без шва
    add(top, "#c99a3d", 1.0, 0)
    for a, b in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
        q = np.array([[a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1]])
        add(np.array([q[[0, 1, 2]], q[[0, 2, 3]]]), "#4f8a5b", 1.0, 0)
    # щели: два скрещённых тёмных прямоугольника на каждом элементе, чуть выше L1
    Ls, Ws = P["Ls"], P["Ws"]
    for x, y in sel_pts:
        for (dx, dy) in ((Ls / 2, Ws / 2), (Ws / 2, Ls / 2)):
            q = np.array([[x - dx, y - dy, 0.01], [x + dx, y - dy, 0.01], [x + dx, y + dy, 0.01], [x - dx, y + dy, 0.01]])
            add(np.array([q[[0, 1, 2]], q[[0, 2, 3]]]), "#1e1a14", 1.0, 1)
    base_tris = [(read_stl(sd / (n + ".stl")), c, al) for n, c, al in parts if (sd / (n + ".stl")).exists()]
    for li, (T0, col, al) in enumerate(base_tris):
        T = (T0[None] + np.c_[sel_pts, np.zeros(len(sel_pts))][:, None, None, :]).reshape(-1, 3, 3)
        add(T, col, al, 2 + li)
    # порядок: слои снизу вверх (вид сверху: верхний слой закрывает нижний), внутри слоя от дальних к ближним
    order = np.lexsort((-np.array(dep), np.array(lay)))
    return [polys[i] for i in order], [cols[i] for i in order]


fig = plt.figure(figsize=(20, 10.5), dpi=150)
ax1 = fig.add_axes([0.0, 0.04, 0.60, 0.88])
pl, cl = scene(pts, -38, 38)
ax1.add_collection(PolyCollection(pl, facecolors=cl, edgecolors="none", linewidths=0, antialiased=False))
allp = np.concatenate(pl)
ax1.set_xlim(allp[:, 0].min() - 3, allp[:, 0].max() + 3)
ax1.set_ylim(allp[:, 1].min() - 3, allp[:, 1].max() + 3)
ax1.set_aspect("equal")
ax1.axis("off")
ax1.set_title("Вся решётка: 473 элемента, треугольная сетка с шагом 12,3 мм", fontsize=14)
# увеличенный угол: элементы у одного края
c = pts[np.argmin(pts[:, 0] + pts[:, 1])]
near = pts[np.hypot(pts[:, 0] - c[0], pts[:, 1] - c[1]) < 32]
ax2 = fig.add_axes([0.60, 0.04, 0.40, 0.88])
pl2, cl2 = scene(near, -38, 38)
ax2.add_collection(PolyCollection(pl2, facecolors=cl2, edgecolors="none", linewidths=0, antialiased=True))
allp = np.concatenate(pl2)
ax2.set_xlim(allp[:, 0].min() - 1, allp[:, 0].max() + 1)
ax2.set_ylim(allp[:, 1].min() - 1, allp[:, 1].max() + 1)
ax2.set_aspect("equal")
ax2.axis("off")
ax2.set_title("Угол решётки крупно: шайбы, патчи, кольцевая сетка", fontsize=14)
fig.text(0.5, 0.015, "Соты, плёнки и обтекатель прозрачные и не показаны; скрещённые щели в земле закрыты шайбами. Высоты по z в масштабе. Вариант элемента o9_036.",
         ha="center", fontsize=11, color="#52514e")
fig.savefig(out, facecolor="white")
print("сохранено", out, "полигонов", len(pl), len(pl2))
