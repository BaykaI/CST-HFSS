# -*- coding: utf-8 -*-
"""Поиск узких мест меди (как проверка KiCad connection_width): две точки границы одной цепи на слое ближе 0,15 мм,
не соседние по контуру, отрезок между ними — внутри меди. Медь = заливки + дорожки + площадки цепи.
Используется из fix_slivers.py (scan(board) -> [(слой, цепь, x, y, ширина, рамка)]); запуск сам по себе — отчёт."""
import math
import os
import sys

import pcbnew

MINW = 0.15                 # норма соединения, мм
STEP = 0.03                 # шаг точек по границе, мм
ARC_MIN = 0.6               # «не соседние»: по контуру дальше этого, мм


def copper(b, L, net):
    U = pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(L) and z.GetNetname() == net:
            f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L))
            f.Unfracture()
            U.BooleanAdd(f)
    if U.OutlineCount() == 0:
        return U
    for t in b.GetTracks():
        if t.GetNetname() == net and t.IsOnLayer(L):
            t.TransformShapeToPolygon(U, L, 0, 2000, pcbnew.ERROR_INSIDE)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == net and p.IsOnLayer(L):
                p.TransformShapeToPolygon(U, L, 0, 2000, pcbnew.ERROR_INSIDE)
    U.Simplify()
    return U


def ring_points(c, rid):
    pts = []
    n = c.PointCount()
    acc = 0.0
    for k in range(n):
        a, b = c.CPoint(k), c.CPoint((k + 1) % n)
        ax, ay, bx, by = a.x / 1e6, a.y / 1e6, b.x / 1e6, b.y / 1e6
        L_ = math.hypot(bx - ax, by - ay)
        m = max(1, int(L_ / STEP))
        for j in range(m):
            t = j / m
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, rid, acc + L_ * t))
        acc += L_
    return pts, acc


def scan_poly(U):
    found = []
    for i in range(U.OutlineCount()):
        rings = [U.Outline(i)] + [U.Hole(i, h) for h in range(U.HoleCount(i))]
        pts, per = [], []
        for rid, c in enumerate(rings):
            p_, acc = ring_points(c, rid)
            pts += p_
            per.append(acc)
        cell = MINW
        grid = {}
        for idx, (x, y, rid, s) in enumerate(pts):
            grid.setdefault((int(x // cell), int(y // cell)), []).append(idx)
        for idx, (x, y, rid, s) in enumerate(pts):
            gx, gy = int(x // cell), int(y // cell)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for jdx in grid.get((gx + dx, gy + dy), ()):
                        if jdx <= idx:
                            continue
                        x2, y2, r2, s2 = pts[jdx]
                        d = math.hypot(x2 - x, y2 - y)
                        if d >= MINW - 1e-3 or d < 1e-4:
                            continue
                        if r2 == rid:
                            ds = abs(s2 - s)
                            ds = min(ds, per[rid] - ds)
                            if ds < ARC_MIN:
                                continue
                        mx, my = (x + x2) / 2, (y + y2) / 2
                        if U.Contains(pcbnew.VECTOR2I(int(mx * 1e6), int(my * 1e6))):
                            found.append((mx, my, d))
    # сгруппировать соседние находки
    groups = []
    for mx, my, d in sorted(found, key=lambda t: t[2]):
        for g in groups:
            if math.hypot(g['x'] - mx, g['y'] - my) < 0.6:
                g['pts'].append((mx, my))
                g['w'] = min(g['w'], d)
                break
        else:
            groups.append({'x': mx, 'y': my, 'w': d, 'pts': [(mx, my)]})
    return groups


def scan(b, layers=(pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu), nets=('GND', 'AVDD', 'DVDD')):
    out = []
    for L in layers:
        for net in nets:
            U = copper(b, L, net)
            if U.OutlineCount() == 0:
                continue
            for g in scan_poly(U):
                xs = [p[0] for p in g['pts']]
                ys = [p[1] for p in g['pts']]
                out.append((pcbnew.LayerName(L), net, g['x'], g['y'], g['w'], (min(xs), min(ys), max(xs), max(ys))))
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    here = os.path.dirname(os.path.abspath(__file__))
    b = pcbnew.LoadBoard(os.path.normpath(os.path.join(here, '..', 'eeg_ads1299.kicad_pcb')))
    for r in scan(b):
        print('%s %s у (%.2f, %.2f): ширина %.3f мм, рамка %s' % (r[0], r[1], r[2], r[3], r[4], tuple(round(v, 2) for v in r[5])))
