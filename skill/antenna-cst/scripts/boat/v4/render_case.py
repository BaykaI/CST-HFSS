# -*- coding: utf-8 -*-
"""Шейдинговый рендер корпуса с платой (STL → ортографическая проекция, алгоритм художника, matplotlib)."""
import struct, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out_v4")

def load_stl(path):
    d = open(path, "rb").read()
    if d[:5] == b"solid" and b"facet" in d[:300]:
        v = []
        for ln in d.decode("ascii", "ignore").splitlines():
            ln = ln.strip()
            if ln.startswith("vertex"):
                v.append([float(x) for x in ln.split()[1:4]])
        return np.array(v, dtype=float).reshape(-1, 3, 3)
    n = struct.unpack("<I", d[80:84])[0]
    arr = np.frombuffer(d[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return arr["v"].astype(float).reshape(-1, 3, 3)

FLOOR, STAND_H, T_PCB = 2.0, 21.0, 1.6
def board_to_case(tri):
    """координаты STL KiCad (x как на плате, y вверх = −y платы, z от низа платы) → корпус"""
    t = tri.copy()
    x, y, z = t[..., 0], t[..., 1], t[..., 2]
    xp, yp = x, -y                      # KiCad STL: y направлена вверх, т.е. yp = -y
    t[..., 0] = xp - 36.0
    t[..., 1] = 23.0 - yp
    t[..., 2] = z + FLOOR + STAND_H
    return t

def render(parts, view, out, title):
    """parts: список (треугольники, цвет RGB, альфа). view: (azimuth°, elevation°)"""
    az, el = np.radians(view[0]), np.radians(view[1])
    # базис камеры: направление взгляда d, правый r, верх u
    d = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])  # от сцены к камере
    r = np.cross([0, 0, 1], d); r /= np.linalg.norm(r)
    u = np.cross(d, r)
    light = np.array([0.4, -0.6, 0.8]); light /= np.linalg.norm(light)
    polys, cols, depth = [], [], []
    for tri, rgb, alpha in parts:
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ln = np.linalg.norm(n, axis=1); keep = ln > 1e-9
        tri, n = tri[keep], n[keep] / ln[keep, None]
        facing = n @ d
        # двусторонний шейдинг: отворачивающиеся грани тоже рисуем (тонкие стенки), но темнее
        shade = 0.35 + 0.65 * np.clip(np.abs(n @ light), 0, 1)
        c = np.clip(np.array(rgb)[None, :] * shade[:, None], 0, 1)
        P2 = np.stack([tri @ r, tri @ u], axis=-1)
        polys.append(P2); cols.append(np.concatenate([c, np.full((len(c), 1), alpha)], axis=1))
        depth.append((tri @ d).mean(axis=1))
    polys = np.concatenate(polys); cols = np.concatenate(cols); depth = np.concatenate(depth)
    order = np.argsort(depth)
    fig = plt.figure(figsize=(12, 8), dpi=130); ax = fig.add_subplot(111)
    pc = PolyCollection(polys[order], facecolors=cols[order], edgecolors="none", antialiased=False)
    ax.add_collection(pc)
    ax.set_xlim(polys[..., 0].min() - 3, polys[..., 0].max() + 3); ax.set_ylim(polys[..., 1].min() - 3, polys[..., 1].max() + 3)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=13)
    fig.tight_layout(); fig.savefig(out); plt.close(fig)
    print("saved", out, len(polys), "triangles")

base = load_stl(os.path.join(OUT, "case_base.stl"))
lid = load_stl(os.path.join(OUT, "case_lid.stl"))
board = board_to_case(load_stl(os.path.join(OUT, "boat_v4_board.stl")))
full = board_to_case(load_stl(os.path.join(OUT, "boat_v4_full.stl")))
# компоненты = всё, что выше платы (грубо: треугольники с центром выше верха платы + 0,05)
ztop = FLOOR + STAND_H + T_PCB
comp = full[full[:, :, 2].mean(axis=1) > ztop + 0.05]
print("треугольников: корпус", len(base), "крышка", len(lid), "плата", len(board), "компоненты", len(comp))
# 18650 как цилиндр вдоль X под платой
ang = np.linspace(0, 2 * np.pi, 33); R, L, zc = 9.25, 65.0, FLOOR + 9.5
cyl = []
for a0, a1 in zip(ang[:-1], ang[1:]):
    p00 = [-L / 2, R * np.cos(a0), zc + R * np.sin(a0)]; p01 = [L / 2, R * np.cos(a0), zc + R * np.sin(a0)]
    p10 = [-L / 2, R * np.cos(a1), zc + R * np.sin(a1)]; p11 = [L / 2, R * np.cos(a1), zc + R * np.sin(a1)]
    cyl += [[p00, p01, p11], [p00, p11, p10]]
    cyl += [[[-L / 2, 0, zc], p10, p00], [[L / 2, 0, zc], p01, p11]]
cyl = np.array(cyl)

lid_up = lid.copy(); lid_up[..., 2] += 37.6 + 22.0
parts_open = [(base, (0.78, 0.78, 0.80), 1.0), (cyl, (0.2, 0.45, 0.85), 1.0), (board, (0.10, 0.45, 0.20), 1.0), (comp, (0.30, 0.30, 0.32), 1.0), (lid_up, (0.72, 0.72, 0.75), 1.0)]
render(parts_open, (-50, 32), os.path.join(OUT, "case_render_open.png"), "Boat Guard v4: корпус, плата на стойках, 18650 под платой, крышка поднята")
# вид сбоку со срезом передней стенки: показываем только заднюю половину корпуса
half = base[base[:, :, 1].mean(axis=1) > -24.0]
parts_cut = [(half, (0.78, 0.78, 0.80), 1.0), (cyl, (0.2, 0.45, 0.85), 1.0), (board, (0.10, 0.45, 0.20), 1.0), (comp, (0.30, 0.30, 0.32), 1.0)]
render(parts_cut, (-90, 8), os.path.join(OUT, "case_render_cut.png"), "Разрез: батарея, стойки 21 мм, плата, зазор над платой 13 мм")
render([(base, (0.78, 0.78, 0.80), 1.0), (cyl, (0.2, 0.45, 0.85), 1.0), (board, (0.10, 0.45, 0.20), 1.0), (comp, (0.30, 0.30, 0.32), 1.0)],
       (-60, 70), os.path.join(OUT, "case_render_top.png"), "Вид сверху без крышки: SMA слева, клеммник внизу, SWD у верхней стенки")
