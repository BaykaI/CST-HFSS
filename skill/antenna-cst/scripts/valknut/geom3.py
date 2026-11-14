# -*- coding: utf-8 -*-
"""Ячейки метаповерхности 16 мм - варианты валькнута (координаты в мм, центр ячейки в 0):
  slot  - сплошной квадрат S с вырезанным щелями плетёным валькнутом (перемычки там, где ветвь уходит «под»);
  solid - три рамки, слитые в одну медную сетку (без разрезов);
  uni   - однолинейный валькнут: одна замкнутая лента из 6 отрезков (трилистник), плетение над/под с зазором.
Результат: cell_<имя>.json = список многоугольников {ext: [...], holes: [[...], ...]}."""
import itertools
import json

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

import geom2

P_CELL = 16.0
FILL = 14.5        # габарит рисунка (как у первого варианта: зазор между соседями 1,5)
GAP = 0.3          # зазор плетения, мм


def parts(g):
    return list(g.geoms) if isinstance(g, MultiPolygon) else ([g] if not g.is_empty else [])


def fit(g, size):
    """Отмасштабировать и отцентрировать по рамке: больший габарит = size."""
    x0, y0, x1, y1 = g.bounds
    k = size / max(x1 - x0, y1 - y0)
    g = affinity.scale(g, k, k, origin=((x0 + x1) / 2, (y0 + y1) / 2))
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2), k


def woven_borromean(gap_mm, size):
    top = geom2.alt_rule()
    k = size / 52.0                           # габарит рисунка при масштабе 1 - 52 мм по x
    fr, cut, cr = geom2.woven(gap=gap_mm / k, rule=lambda i, j, n, p: top[n])
    return unary_union(cut), k


def cell_slot():
    S = FILL
    vk, k = woven_borromean(GAP, S - 2.0)     # рисунок отступает от края квадрата на 1 мм
    vk, _ = fit(vk, S - 2.0)
    return box(-S / 2, -S / 2, S / 2, S / 2).difference(vk)


def cell_solid():
    g = unary_union(geom2.frames())
    g, _ = fit(g, FILL)
    # микроотверстие в центре от слияния трёх рамок - заделать
    return Polygon(g.exterior, [h for h in g.interiors if Polygon(h).area > 0.2])


def unicursal(w, gap, ratio=0.65, size=FILL):
    """Трилистник из 6 отрезков: длинный a, короткий b = ratio*a, поворот 120° в каждой вершине."""
    d = [np.array([np.cos(np.radians(t)), np.sin(np.radians(t))]) for t in (0, 120, 240)]
    pts = [np.zeros(2)]
    for n in range(6):
        pts.append(pts[-1] + (1.0 if n % 2 == 0 else ratio) * d[n % 3])
    pts = np.array(pts[:-1])
    pts -= pts.mean(0)
    # масштаб: габарит средней линии + ширина ленты = size
    span = np.ptp(pts, 0).max()
    s = (size - 2.2 * w) / span
    pts = pts * s
    segs = [LineString([pts[i], pts[(i + 1) % 6]]) for i in range(6)]
    band = Polygon(pts).exterior.buffer(w / 2, join_style=2, mitre_limit=10)   # контур с самопересечениями
    band = unary_union([sg.buffer(w / 2, cap_style=2, join_style=2) for sg in segs] +
                       [Point(p).buffer(0) for p in pts])
    # углы: дополнить пересечением полос соседних отрезков (продлённых)
    corners = []
    for i in range(6):
        a, b = segs[i - 1], segs[i]
        ea = affinity.scale(a, 3, 3, origin=a.centroid) if False else a
        la = LineString([a.coords[0], np.array(a.coords[1]) + (np.array(a.coords[1]) - np.array(a.coords[0])) / a.length * w * 3])
        lb = LineString([np.array(b.coords[0]) - (np.array(b.coords[1]) - np.array(b.coords[0])) / b.length * w * 3, b.coords[1]])
        corners.append(la.buffer(w / 2, cap_style=2).intersection(lb.buffer(w / 2, cap_style=2)))
    band = unary_union([band] + corners)
    # пересечения отрезков и чередование над/под вдоль ленты
    ev = []
    for i, j in itertools.combinations(range(6), 2):
        if segs[i].crosses(segs[j]):
            c = segs[i].intersection(segs[j])
            ev.append((i, j, c))
    order = []
    for n, (i, j, c) in enumerate(ev):
        order.append((i + segs[i].project(c, normalized=True), n, i))
        order.append((j + segs[j].project(c, normalized=True), n, j))
    order.sort()
    over = {}
    for m, (_, n, seg) in enumerate(order):
        if m % 2 == 0:
            over.setdefault(n, seg)
    cut = band
    for n, (i, j, c) in enumerate(ev):
        o = over.get(n, i)
        u = j if o == i else i
        so, su = segs[o], segs[u]
        lo = LineString([np.array(so.coords[0]) - (np.array(so.coords[1]) - np.array(so.coords[0])), np.array(so.coords[1]) +
                         (np.array(so.coords[1]) - np.array(so.coords[0]))])
        gapz = lo.buffer(w / 2 + gap, cap_style=2).difference(lo.buffer(w / 2, cap_style=2))
        gapz = gapz.intersection(su.buffer(w / 2 + 0.01, cap_style=2)).intersection(c.buffer(1.5 * w))
        cut = cut.difference(gapz)
    return cut


def cell_uni():
    g = unicursal(w=1.3, gap=GAP)
    g, _ = fit(g, FILL)
    return g


def to_json(g):
    out = []
    for p in parts(g):
        p = p.simplify(1e-4)
        out.append(dict(ext=[[round(x, 4), round(y, 4)] for x, y in list(p.exterior.coords)[:-1]],
                        holes=[[[round(x, 4), round(y, 4)] for x, y in list(h.coords)[:-1]] for h in p.interiors]))
    return out


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cells = dict(slot=cell_slot(), solid=cell_solid(), uni=cell_uni())
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.4))
    for x, (nm, g) in zip(ax, cells.items()):
        json.dump(to_json(g), open(r"C:\WORK\valknut\cell_%s.json" % nm, "w"))
        x.add_patch(plt.Rectangle((-P_CELL / 2, -P_CELL / 2), P_CELL, P_CELL, fc="#cfe3c4", ec="0.5", ls="--"))
        for p in parts(g):
            xs, ys = p.exterior.xy
            x.fill(xs, ys, color="#c87533", ec="k", lw=.4)
            for h in p.interiors:
                xs, ys = h.xy
                x.fill(xs, ys, color="#cfe3c4", ec="k", lw=.4)
        x.set_xlim(-8.5, 8.5); x.set_ylim(-8.5, 8.5); x.set_aspect("equal")
        nh = sum(len(p.interiors) for p in parts(g))
        x.set_title("%s: %d кусков, %d отверстий, медь %.0f мм²" % (nm, len(parts(g)), nh, g.area))
    plt.tight_layout()
    plt.savefig(r"C:\WORK\valknut\cells3.png", dpi=90)
