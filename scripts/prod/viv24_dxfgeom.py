# -*- coding: utf-8 -*-
"""Геометрия меди из исправленных DXF (DXF_corr): LINE/ARC/LWPOLYLINE/POLYLINE/CIRCLE -> замкнутые контуры.
Контур хранится точно - вершины с выпуклостью (bulge) для дуг; для Gerber/картинок дуги разворачиваются в хорды
с отклонением <= CHORD_TOL (0,02 мм). Вложенность контуров: чётная глубина - медь, нечётная - вырез.
Координаты исходных DXF: x поперёк платы (-45,5...45,5), y вдоль (0 - торец разъёма ... 170,88), мм.
  dxfgeom.py  -> печать сводки по слоям"""
import math
from pathlib import Path

import ezdxf
import numpy as np

DXF_DIR = Path(r"C:\WORK\prod\viv24\in\DXF_corr")
CHORD_TOL = 0.02          # мм, максимальное отклонение хорды от дуги
JOIN_TOL = 1e-3           # мм, допуск стыковки концов отрезков


def arc_bulge(a0, a1):
    """Выпуклость дуги против часовой от a0 до a1 (град)."""
    sweep = (a1 - a0) % 360.0
    if sweep == 0:
        sweep = 360.0
    return math.tan(math.radians(sweep) / 4)


def bulge_points(p0, p1, b):
    """Точки дуги p0->p1 с выпуклостью b (без начальной), хорда <= CHORD_TOL."""
    if abs(b) < 1e-12:
        return [p1]
    (x0, y0), (x1, y1) = p0, p1
    th = 4 * math.atan(b)                                   # центральный угол со знаком (+ против часовой)
    c = math.hypot(x1 - x0, y1 - y0)
    r = c / (2 * abs(math.sin(th / 2)))
    # центр: от середины хорды по нормали
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    ux, uy = (x1 - x0) / c, (y1 - y0) / c
    h = r * math.cos(th / 2)                                # знак учитывает углы > 180
    cx, cy = mx - uy * h * (1 if b > 0 else -1), my + ux * h * (1 if b > 0 else -1)
    a0 = math.atan2(y0 - cy, x0 - cx)
    dth = 2 * math.acos(max(-1.0, 1 - CHORD_TOL / r)) if r > CHORD_TOL else abs(th)
    n = max(1, int(math.ceil(abs(th) / dth)))
    pts = [(cx + r * math.cos(a0 + th * k / n), cy + r * math.sin(a0 + th * k / n)) for k in range(1, n + 1)]
    pts[-1] = (x1, y1)
    return pts


class Seg:
    """Ломаная/дуга: вершины [(x, y)] и выпуклости [b_i] для участков i -> i+1."""

    def __init__(self, pts, bul):
        self.pts, self.bul = list(pts), list(bul)

    def reversed(self):
        return Seg(self.pts[::-1], [-b for b in self.bul[::-1]])


def read_segments(path):
    doc = ezdxf.readfile(str(path))
    opens, closed, stat = [], [], {}
    for e in doc.modelspace():
        t = e.dxftype(); stat[t] = stat.get(t, 0) + 1
        if t == "LINE":
            opens.append(Seg([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)], [0.0]))
        elif t == "ARC":
            c, r = e.dxf.center, e.dxf.radius
            a0, a1 = e.dxf.start_angle, e.dxf.end_angle
            p0 = (c.x + r * math.cos(math.radians(a0)), c.y + r * math.sin(math.radians(a0)))
            p1 = (c.x + r * math.cos(math.radians(a1)), c.y + r * math.sin(math.radians(a1)))
            opens.append(Seg([p0, p1], [arc_bulge(a0, a1)]))
        elif t == "CIRCLE":
            c, r = e.dxf.center, e.dxf.radius
            closed.append(Seg([(c.x + r, c.y), (c.x - r, c.y)], [1.0, 1.0]))
        elif t in ("LWPOLYLINE", "POLYLINE"):
            if t == "LWPOLYLINE":
                vv = [(p[0], p[1], p[4]) for p in e.get_points("xyseb")]; isc = e.closed
            else:
                vv = [(v.dxf.location.x, v.dxf.location.y, v.dxf.bulge) for v in e.vertices]; isc = e.is_closed
            pts = [(x, y) for x, y, _ in vv]; bul = [b for _, _, b in vv]
            if isc:
                if math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < JOIN_TOL:
                    pts, bul = pts[:-1], bul[:-1]
                closed.append(Seg(pts, bul))
            else:
                opens.append(Seg(pts, bul[:-1]))
    return opens, closed, stat


def chain(opens):
    """Сшить участки в замкнутые контуры (Seg с замыканием последней вершины на первую)."""
    def key(p):
        return (round(p[0] / JOIN_TOL), round(p[1] / JOIN_TOL))
    ends = {}
    for i, s in enumerate(opens):
        for p in (s.pts[0], s.pts[-1]):
            ends.setdefault(key(p), []).append(i)

    def near(p):
        k = key(p); res = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                res += ends.get((k[0] + dx, k[1] + dy), [])
        return res

    used = [False] * len(opens); loops, bad = [], []
    for i in range(len(opens)):
        if used[i]:
            continue
        used[i] = True
        pts, bul = list(opens[i].pts), list(opens[i].bul)
        while True:
            if len(pts) > 2 and math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < JOIN_TOL:
                loops.append(Seg(pts[:-1], bul)); break
            if len(pts) == 2 and len(bul) == 1 and math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) < JOIN_TOL:
                loops.append(Seg(pts[:-1], bul)); break
            found = False
            for j in near(pts[-1]):
                if used[j]:
                    continue
                s = opens[j]
                if math.hypot(s.pts[0][0] - pts[-1][0], s.pts[0][1] - pts[-1][1]) < JOIN_TOL:
                    pass
                elif math.hypot(s.pts[-1][0] - pts[-1][0], s.pts[-1][1] - pts[-1][1]) < JOIN_TOL:
                    s = s.reversed()
                else:
                    continue
                pts += s.pts[1:]; bul += s.bul; used[j] = True; found = True; break
            if not found:
                bad.append(Seg(pts, bul)); break
    return loops, bad


def expand(seg):
    """Контур -> список точек (дуги хордами <= CHORD_TOL), без повтора первой точки."""
    out = [seg.pts[0]]
    n = len(seg.pts)
    for i in range(n):
        p0, p1 = seg.pts[i], seg.pts[(i + 1) % n]
        out += bulge_points(p0, p1, seg.bul[i])
    out = out[:-1]
    clean = [out[0]]
    for p in out[1:]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    return clean


def area(loop):
    a = np.array(loop); x, y = a[:, 0], a[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def point_in(pt, loop):
    x, y = pt; a = np.array(loop); xs, ys = a[:, 0], a[:, 1]
    j = len(a) - 1; inside = False
    for i in range(len(a)):
        if ((ys[i] > y) != (ys[j] > y)) and (x < (xs[j] - xs[i]) * (y - ys[i]) / (ys[j] - ys[i] + 1e-300) + xs[i]):
            inside = not inside
        j = i
    return inside


def interior_point(loop):
    a = np.array(loop)
    for frac in (0.5, 0.37, 0.61, 0.23, 0.77, 0.13, 0.87):
        yy = a[:, 1].min() + frac * (a[:, 1].max() - a[:, 1].min())
        xs = []
        for i in range(len(a)):
            p, q = a[i], a[(i + 1) % len(a)]
            if (p[1] > yy) != (q[1] > yy):
                xs.append(p[0] + (yy - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
        xs.sort(); best = None
        for k in range(0, len(xs) - 1, 2):
            w = xs[k + 1] - xs[k]
            if best is None or w > best[0]:
                best = (w, 0.5 * (xs[k] + xs[k + 1]))
        if best and best[0] > 1e-6:
            return (best[1], yy)
    return (a[:, 0].mean(), a[:, 1].mean())


def nest(polys):
    ar = [abs(area(l)) for l in polys]
    order = sorted(range(len(polys)), key=lambda i: -ar[i])
    depth = [0] * len(polys); parent = [-1] * len(polys)
    for k, i in enumerate(order):
        p = interior_point(polys[i])
        for j in order[:k][::-1]:
            if ar[j] > ar[i] and point_in(p, polys[j]):
                parent[i] = j; depth[i] = depth[j] + 1; break
    return depth, parent


def circle_fit(loop):
    """(cx, cy, D, макс. отклонение радиуса) - для распознавания круглых отверстий."""
    a = np.array(loop)
    A = np.c_[2 * a[:, 0], 2 * a[:, 1], np.ones(len(a))]
    b = (a ** 2).sum(1)
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
    r = math.sqrt(c + cx * cx + cy * cy)
    dev = float(np.abs(np.hypot(a[:, 0] - cx, a[:, 1] - cy) - r).max())
    return cx, cy, 2 * r, dev


def load_layer(name):
    opens, closed, stat = read_segments(DXF_DIR / (name + ".dxf"))
    segs, bad = chain(opens)
    segs += closed
    polys = [expand(s) for s in segs]
    depth, parent = nest(polys)
    return dict(segs=segs, polys=polys, bad=bad, depth=depth, parent=parent, stat=stat)


if __name__ == "__main__":
    for nm in ("KeepOut", "Top", "Bottom"):
        L = load_layer(nm)
        print("==", nm, L["stat"], "контуров:", len(L["polys"]), "незамкнутых:", len(L["bad"]))
        for i, lp in enumerate(L["polys"]):
            a = np.array(lp)
            extra = ""
            if abs(area(lp)) < 2:
                cx, cy, dd, dev = circle_fit(lp)
                extra = "  круг (%.3f, %.3f) D=%.3f откл.%.3f" % (cx, cy, dd, dev)
            print("  %2d глуб %d род %3d  S=%9.3f  x %8.3f..%8.3f  y %8.3f..%8.3f  n=%d%s" % (
                i, L["depth"][i], L["parent"][i], area(lp), a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(),
                len(lp), extra))
