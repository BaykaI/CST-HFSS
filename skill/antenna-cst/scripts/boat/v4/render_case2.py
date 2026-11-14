# -*- coding: utf-8 -*-
"""Рендер корпуса с платой: программный z-буфер (numpy), ортографическая проекция, ламбертово освещение.
Без артефактов сортировки: каждый пиксель берёт ближайший треугольник."""
import struct, os, sys, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out_v4")
FLOOR, STAND_H, T_PCB, OUT_Z = 2.0, 21.0, 1.6, 39.6

def load_stl(path):
    d = open(path, "rb").read()
    if d[:5] == b"solid" and b"facet" in d[:400]:
        v = []
        for ln in d.decode("ascii", "ignore").splitlines():
            ln = ln.strip()
            if ln.startswith("vertex"):
                v.append([float(x) for x in ln.split()[1:4]])
        return np.array(v, dtype=np.float64).reshape(-1, 3, 3)
    n = struct.unpack("<I", d[80:84])[0]
    arr = np.frombuffer(d[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return arr["v"].astype(np.float64).reshape(-1, 3, 3)

def board_to_case(tri):
    t = tri.copy()
    x, y, z = t[..., 0].copy(), t[..., 1].copy(), t[..., 2].copy()
    t[..., 0] = x - 36.0            # x платы → корпус
    t[..., 1] = 23.0 + y            # y STL KiCad направлена вверх (= -y платы)
    t[..., 2] = z + FLOOR + STAND_H
    return t

def cylinder(R, L, zc, n=48):
    ang = np.linspace(0, 2 * np.pi, n + 1); tri = []
    for a0, a1 in zip(ang[:-1], ang[1:]):
        p00 = [-L / 2, R * np.cos(a0), zc + R * np.sin(a0)]; p01 = [L / 2, R * np.cos(a0), zc + R * np.sin(a0)]
        p10 = [-L / 2, R * np.cos(a1), zc + R * np.sin(a1)]; p11 = [L / 2, R * np.cos(a1), zc + R * np.sin(a1)]
        tri += [[p00, p01, p11], [p00, p11, p10], [[-L / 2, 0, zc], p10, p00], [[L / 2, 0, zc], p01, p11]]
    return np.array(tri)

def render(parts, az, el, out, W=1600, H=1100, title=""):
    az, el = np.radians(az), np.radians(el)
    d = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])   # к камере
    r = np.cross([0, 0, 1], d); r /= np.linalg.norm(r); u = np.cross(d, r)
    light = np.array([0.3, -0.5, 0.8]); light /= np.linalg.norm(light)
    allv = np.concatenate([p[0].reshape(-1, 3) for p in parts])
    px, py = allv @ r, allv @ u
    span = max(px.max() - px.min(), py.max() - py.min()) * 1.06
    scale = min(W, H) / span
    cx, cy = (px.max() + px.min()) / 2, (py.max() + py.min()) / 2
    zbuf = np.full((H, W), -1e9); img = np.full((H, W, 3), 235, dtype=np.uint8)
    t0 = time.time()
    for tri, rgb, _ in parts:
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ln = np.linalg.norm(n, axis=1)
        keep = ln > 1e-9; tri = tri[keep]; n = n[keep] / ln[keep, None]
        shade = 0.30 + 0.70 * np.clip(np.abs(n @ light), 0, 1)
        col = (np.clip(np.array(rgb)[None, :] * shade[:, None], 0, 1) * 255).astype(np.uint8)
        X = (tri @ r - cx) * scale + W / 2; Y = H / 2 - (tri @ u - cy) * scale; Z = tri @ d
        for k in range(len(tri)):
            x0, x1 = int(max(np.floor(X[k].min()), 0)), int(min(np.ceil(X[k].max()), W - 1))
            y0, y1 = int(max(np.floor(Y[k].min()), 0)), int(min(np.ceil(Y[k].max()), H - 1))
            if x1 < x0 or y1 < y0:
                continue
            xs = np.arange(x0, x1 + 1) + 0.5; ys = np.arange(y0, y1 + 1) + 0.5
            gx, gy = np.meshgrid(xs, ys)
            (ax, ay), (bx, by), (qx, qy) = (X[k][0], Y[k][0]), (X[k][1], Y[k][1]), (X[k][2], Y[k][2])
            det = (bx - ax) * (qy - ay) - (qx - ax) * (by - ay)
            if abs(det) < 1e-9:
                continue
            l1 = ((bx - gx) * (qy - gy) - (qx - gx) * (by - gy)) / det
            l2 = ((qx - gx) * (ay - gy) - (ax - gx) * (qy - gy)) / det
            l3 = 1 - l1 - l2
            inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
            if not inside.any():
                continue
            z = l1 * Z[k][0] + l2 * Z[k][1] + l3 * Z[k][2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            upd = inside & (z > sub)
            sub[upd] = z[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = col[k]
    im = Image.fromarray(img)
    im.save(out); print("saved", out, "%.0f s" % (time.time() - t0))

base = load_stl(os.path.join(OUT, "case_base.stl"))
lid = load_stl(os.path.join(OUT, "case_lid.stl"))
board = board_to_case(load_stl(os.path.join(OUT, "boat_v4_board.stl")))
full = board_to_case(load_stl(os.path.join(OUT, "boat_v4_full.stl")))
ztop = FLOOR + STAND_H + T_PCB
comp = full[full[:, :, 2].mean(axis=1) > ztop + 0.05]
bat = cylinder(9.25, 65.0, FLOOR + 9.5)
GREY, GREY2, GREEN, DARK, BLUE = (0.80, 0.80, 0.82), (0.72, 0.72, 0.75), (0.12, 0.45, 0.20), (0.28, 0.28, 0.30), (0.25, 0.45, 0.85)
lid_up = lid.copy(); lid_up[..., 2] += OUT_Z + 18.0
which = sys.argv[1] if len(sys.argv) > 1 else "all"
if which in ("all", "open"):
    render([(base, GREY, 1), (bat, BLUE, 1), (board, GREEN, 1), (comp, DARK, 1), (lid_up, GREY2, 1)], -55, 30, os.path.join(OUT, "case_render_open.png"))
if which in ("all", "top"):
    render([(base, GREY, 1), (bat, BLUE, 1), (board, GREEN, 1), (comp, DARK, 1)], -60, 68, os.path.join(OUT, "case_render_top.png"))
if which in ("all", "cut"):
    half = base[base[:, :, 1].mean(axis=1) > -23.5]
    render([(half, GREY, 1), (bat, BLUE, 1), (board, GREEN, 1), (comp, DARK, 1)], -90, 12, os.path.join(OUT, "case_render_cut.png"))
if which in ("all", "closed"):
    lid_on = lid.copy(); lid_on[..., 2] += OUT_Z
    render([(base, GREY, 1), (lid_on, GREY2, 1), (comp[comp[:, :, 2].mean(axis=1) > 40], DARK, 1)], -55, 30, os.path.join(OUT, "case_render_closed.png"))
