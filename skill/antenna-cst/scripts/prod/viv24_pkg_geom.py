# -*- coding: utf-8 -*-
"""Геометрия платы Вивальди 2,4 ГГц для пакета: медь Top/Bot (полигоны в мм, координаты модели CST), отверстия,
контур, контрольные сечения, минимальные зазоры. Источник - исправленные DXF (DXF_corr) через dxfgeom.
Координаты модели: x поперёк платы (-45,5...45,5), y вдоль (0 - торец разъёма ... 170,88). Gerber: X = x + 45,5, Y = y."""
import math

import numpy as np

import dxfgeom as dg

VIA_D = 1.0


def _layer(name):
    L = dg.load_layer(name)
    dark, clear, vias, segs_dark = [], [], [], []
    for i, (poly, d) in enumerate(zip(L["polys"], L["depth"])):
        if d % 2 == 0:
            dark.append(poly); segs_dark.append(L["segs"][i])
        else:
            cx, cy, dd, dev = dg.circle_fit(poly)
            if abs(dd - VIA_D) < 0.02 and dev < 0.01:
                vias.append((round(cx, 3), round(cy, 3), round(dd, 3)))
            else:
                clear.append(poly)
    return dict(dark=dark, clear=clear, vias=vias, segs=segs_dark, raw=L)


def build():
    K = dg.load_layer("KeepOut")
    ol = np.array(K["polys"][0])
    x0, x1, y0, y1 = ol[:, 0].min(), ol[:, 0].max(), ol[:, 1].min(), ol[:, 1].max()
    top, bot = _layer("Top"), _layer("Bottom")
    vv = {}
    for x, y, d in top["vias"] + bot["vias"]:
        vv[(round(x, 2), round(y, 2))] = (x, y, d)
    vias = sorted(vv.values(), key=lambda v: (v[0], v[1]))
    G = dict(x0=float(x0), x1=float(x1), y0=float(y0), y1=float(y1), W=float(x1 - x0), L=float(y1 - y0),
             outline=[(float(a), float(b)) for a, b in K["polys"][0]], top=top, bot=bot, vias=vias)
    # совпадение отверстий в слоях
    G["vias_top_n"], G["vias_bot_n"] = len(top["vias"]), len(bot["vias"])
    return G


def seg_dist(P, A, B):
    """Минимальные расстояния от точек P (n,2) до отрезков A->B (m,2) -> (n,) минимум по отрезкам."""
    AB = B - A
    L2 = np.maximum((AB ** 2).sum(1), 1e-18)
    out = np.full(len(P), np.inf)
    for k in range(0, len(P), 400):
        p = P[k:k + 400, None, :]
        t = np.clip(((p - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)
        q = A[None] + t[..., None] * AB[None]
        out[k:k + 400] = np.sqrt(((p - q) ** 2).sum(2)).min(1)
    return out


def poly_gap(pa, pb):
    """Минимальное расстояние между границами двух непересекающихся полигонов."""
    A = np.array(pa); B = np.array(pb)
    a1, a2 = A, np.roll(A, -1, 0); b1, b2 = B, np.roll(B, -1, 0)
    return float(min(seg_dist(A, b1, b2).min(), seg_dist(B, a1, a2).min()))


def min_gap(polys):
    best = (np.inf, None)
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            g = poly_gap(polys[i], polys[j])
            if g < best[0]:
                best = (g, (i, j))
    return best


def spans(polys, y):
    """Интервалы меди по x на линии y (чёт-нечёт по всем контурам слоя)."""
    xs = []
    for poly in polys:
        a = np.array(poly)
        for i in range(len(a)):
            p, q = a[i], a[(i + 1) % len(a)]
            if (p[1] > y) != (q[1] > y):
                xs.append(p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
    xs.sort()
    return [(xs[k], xs[k + 1]) for k in range(0, len(xs) - 1, 2)]


def edge_clearance(G, polys):
    """Отступ меди от боковых кромок и верхнего торца (минимум по вершинам)."""
    a = np.vstack([np.array(p) for p in polys])
    return dict(left=float(a[:, 0].min() - G["x0"]), right=float(G["x1"] - a[:, 0].max()),
                top=float(G["y1"] - a[:, 1].max()), bottom=float(a[:, 1].min() - G["y0"]))


def min_width_scan(polys, y_from, y_to, step=0.05):
    best = (np.inf, None)
    for y in np.arange(y_from, y_to, step):
        for a, b in spans(polys, y):
            if b - a < best[0]:
                best = (b - a, (float(y), a, b))
    return best


if __name__ == "__main__":
    G = build()
    print("плата %.3f x %.3f, x %.3f..%.3f y %.3f..%.3f" % (G["W"], G["L"], G["x0"], G["x1"], G["y0"], G["y1"]))
    print("отверстий: всего %d (Top %d, Bot %d)" % (len(G["vias"]), G["vias_top_n"], G["vias_bot_n"]))
    for v in G["vias"]:
        print("  ", v)
    for nm in ("top", "bot"):
        L = G[nm]
        print(nm, "медь", len(L["dark"]), "вырезов", len(L["clear"]), "площадь меди %.1f мм2" % sum(abs(dg.area(p)) for p in L["dark"]))
        print("  отступ от кромок:", {k: round(v, 3) for k, v in edge_clearance(G, L["dark"]).items()})
        g = min_gap(L["dark"]); print("  мин. зазор между контурами меди %.3f (контуры %s)" % g)
        w = min_width_scan(L["dark"], 0.01, 170.37); print("  мин. ширина по горизонт. сечениям %.3f при %s" % (w[0], w[1]))
    for y in (2.6, 10, 30, 45.38, 50, 60, 80, 100, 120, 140, 160, 165):
        print("y=%6.2f  Top %s  Bot %s" % (y, [(round(a, 2), round(b, 2)) for a, b in spans(G["top"]["dark"], y)],
                                        [(round(a, 2), round(b, 2)) for a, b in spans(G["bot"]["dark"], y)]))
