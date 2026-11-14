# -*- coding: utf-8 -*-
"""Валькнут «как на кулоне»: три отдельные треугольные рамки (сторона a, ширина w),
центры сдвинуты на d по углам ph, ph+120, ph+240; в каждом пересечении нижняя полоса
разрезана с зазором g (переплетение). Выбор пользователя 06.11: a=40, w=4,5, d=8, ph=60."""
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

A, W, D, PH, GAP = 40.0, 4.5, 8.0, 60.0, 0.5


def tri(R, cx=0.0, cy=0.0):
    ang = np.radians([90, 210, 330])
    return Polygon([(cx + R * np.cos(t), cy + R * np.sin(t)) for t in ang])


def frames(a=A, w=W, d=D, ph=PH):
    R = a / np.sqrt(3)
    out = []
    for k in range(3):
        t = np.radians(ph + 120 * k)
        cx, cy = d * np.cos(t), d * np.sin(t)
        out.append(tri(R, cx, cy).difference(tri(R - 2 * w, cx, cy)))
    return out


def parts(g):
    return list(g.geoms) if isinstance(g, MultiPolygon) else ([g] if not g.is_empty else [])


def crossings(fr):
    """Все области пересечения пар рамок: (i, j, polygon)."""
    res = []
    for i in range(3):
        for j in range(i + 1, 3):
            for p in parts(fr[i].intersection(fr[j])):
                if p.area > 1e-6:
                    res.append((i, j, p))
    return res


def woven(a=A, w=W, d=D, ph=PH, gap=GAP, rule=None):
    """rule(i, j, n, poly) -> индекс верхней рамки. По умолчанию циклическое Борромеево
    правило: 0 над 1, 1 над 2, 2 над 0."""
    fr = frames(a, w, d, ph)
    cut = [fr[k] for k in range(3)]
    cr = crossings(fr)
    if rule is None:
        rule = lambda i, j, n, p: i if (j - i) % 3 == 1 else j
    for n, (i, j, p) in enumerate(cr):
        top = rule(i, j, n, p)
        bot = j if top == i else i
        # снять с нижней рамки полосу верхней (с зазором) в окрестности этого пересечения
        cut[bot] = cut[bot].difference(fr[top].buffer(gap, join_style=2).intersection(p.buffer(gap * 1.5, join_style=2)))
    return fr, cut, cr


if __name__ == "__main__":
    import sys, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fr, cut, cr = woven()
    print("пересечений:", len(cr), [(i, j, round(p.area, 1)) for i, j, p in cr])
    cols = ["#c87533", "#b5651d", "#d98c4a"]
    fig, ax = plt.subplots(1, 2, figsize=(11, 5.5))
    for x, gs in zip(ax, (fr, cut)):
        for c, g in zip(cols, gs):
            for p in parts(g):
                xs, ys = p.exterior.xy
                x.fill(xs, ys, color=c, ec="k", lw=.4)
                for h in p.interiors:
                    xs, ys = h.xy; x.fill(xs, ys, color="w", ec="k", lw=.4)
        x.set_aspect("equal")
    for n, (i, j, p) in enumerate(cr):
        ax[0].text(p.centroid.x, p.centroid.y, str(n), fontsize=8, ha="center", va="center")
    print("кусков:", [len(parts(g)) for g in cut])
    plt.tight_layout(); plt.savefig(sys.argv[1] if len(sys.argv) > 1 else "woven.png", dpi=90)


def perim_pos(k, pt, a=A, w=W, d=D, ph=PH):
    """Положение точки вдоль средней линии рамки k (0..1)."""
    from shapely.geometry import Point
    R = a / np.sqrt(3)
    t = np.radians(ph + 120 * k)
    mid = tri(R - w, d * np.cos(t), d * np.sin(t)).exterior
    return mid.project(Point(pt), normalized=True)


def alt_rule(a=A, w=W, d=D, ph=PH):
    """Перебор 2^n назначений «кто сверху» -> чередование над/под вдоль каждой рамки."""
    import itertools
    fr = frames(a, w, d, ph)
    cr = crossings(fr)
    seq = {k: sorted([(perim_pos(k, (p.centroid.x, p.centroid.y), a, w, d, ph), n)
                      for n, (i, j, p) in enumerate(cr) if k in (i, j)]) for k in range(3)}
    for bits in itertools.product((0, 1), repeat=len(cr)):
        top = [cr[n][0] if b == 0 else cr[n][1] for n, b in enumerate(bits)]
        ok = True
        for k in range(3):
            s = [top[n] == k for _, n in seq[k]]
            if any(s[m] == s[(m + 1) % len(s)] for m in range(len(s))):
                ok = False
                break
        if ok:
            return top
    return None
