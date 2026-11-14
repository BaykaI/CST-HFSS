# -*- coding: utf-8 -*-
"""Геометрия валькнута: три одинаково ориентированные треугольные рамки (сторона a, ширина w),
сдвинутые на d к своим вершинам (90/210/330°). Медь = объединение рамок."""
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union


def tri(R, cx=0.0, cy=0.0):
    ang = np.radians([90, 210, 330])
    return Polygon([(cx + R * np.cos(t), cy + R * np.sin(t)) for t in ang])


def frames(a, w, d):
    R = a / np.sqrt(3)
    Ri = R - 2 * w                      # вписанная окружность уменьшается на w -> описанная на 2w
    out = []
    for t in np.radians([90, 210, 330]):
        cx, cy = d * np.cos(t), d * np.sin(t)
        out.append(tri(R, cx, cy).difference(tri(Ri, cx, cy)))
    return out


def valknut(a, w, d):
    return unary_union(frames(a, w, d))


if __name__ == "__main__":
    import sys, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    a = 40.0
    combos = [(w, d) for w in (a / 10, a / 8) for d in (a * 0.12, a * 0.16, a * 0.20)]
    fig, ax = plt.subplots(2, 3, figsize=(12, 8))
    for x, (w, d) in zip(ax.flat, combos):
        u = valknut(a, w, d)
        geoms = getattr(u, "geoms", [u])
        for g in geoms:
            xs, ys = g.exterior.xy; x.fill(xs, ys, color="#c87533")
            for h in g.interiors:
                xs, ys = h.xy; x.fill(xs, ys, color="w")
        x.set_aspect("equal"); x.set_title("w=%.1f d=%.1f  S=%.0f мм²" % (w, d, u.area))
    plt.tight_layout(); plt.savefig(sys.argv[1] if len(sys.argv) > 1 else "geom.png", dpi=80)
