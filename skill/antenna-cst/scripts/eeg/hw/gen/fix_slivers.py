# -*- coding: utf-8 -*-
"""Обрывки заливки GND на узких перемычках (< 0,15 мм): находит их на уже залитой плате и ставит на каждый
маленькую зону запрета заливки, после чего build_pcb.sh перезаливает. Метод: медь GND слоя (заливка + дорожки +
площадки) размыкается на 0,15 мм; часть, отделившаяся внутри одной области меди, — обрывок на узкой перемычке.
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I fix_slivers.py   (выводит число добавленных запретов)"""
import os
import sys
from collections import defaultdict

import pcbnew

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PCB = os.path.normpath(os.path.join(HERE, '..', 'eeg_ads1299.kicad_pcb'))
b = pcbnew.LoadBoard(PCB)
HALF = 76000                       # половина минимальной ширины соединения 0,15 мм, нм
added = 0
for L in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu):
    for net in ('GND', 'AVDD', 'DVDD'):
        U = pcbnew.SHAPE_POLY_SET()
        for z in b.Zones():
            if not z.GetIsRuleArea() and z.IsOnLayer(L) and z.GetNetname() == net:
                f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L))
                f.Unfracture()
                U.BooleanAdd(f)
        if U.OutlineCount() == 0:
            continue
        for t in b.GetTracks():
            if t.GetNetname() == net and t.IsOnLayer(L):
                t.TransformShapeToPolygon(U, L, 0, 2000, pcbnew.ERROR_INSIDE)
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname() == net and p.IsOnLayer(L):
                    p.TransformShapeToPolygon(U, L, 0, 2000, pcbnew.ERROR_INSIDE)
        U.Simplify()
        O = pcbnew.SHAPE_POLY_SET(U)
        O.Deflate(HALF, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 1000)
        O.Inflate(HALF, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 1000)
        O.Simplify()
        groups = defaultdict(list)
        for j in range(O.OutlineCount()):
            c = O.Outline(j)
            q = c.CPoint(0)
            for i in range(U.OutlineCount()):
                if U.Outline(i).PointInside(q, 2000):
                    groups[i].append((abs(c.Area()), c.BBox()))
                    break
        for lst in groups.values():
            lst.sort(key=lambda x: -x[0])
            for a, bb in lst[1:]:
                if a > 4e12:               # крупная часть — не обрывок, разбирать вручную
                    print('  крупная часть за узким местом: %s %.2f мм2 у (%.2f, %.2f)'
                          % (pcbnew.LayerName(L), a / 1e12, bb.GetX() / 1e6, bb.GetY() / 1e6))
                    continue
                m = 0.05
                x0, y0 = bb.GetX() / 1e6 - m, bb.GetY() / 1e6 - m
                x1, y1 = bb.GetRight() / 1e6 + m, bb.GetBottom() / 1e6 + m
                z = pcbnew.ZONE(b)
                z.SetIsRuleArea(True)
                z.SetDoNotAllowZoneFills(True)
                z.SetDoNotAllowTracks(False)
                z.SetDoNotAllowVias(False)
                z.SetDoNotAllowPads(False)
                z.SetDoNotAllowFootprints(False)
                z.SetLayer(L)
                z.SetZoneName('sliver')
                z.Outline().NewOutline()
                for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                    z.Outline().Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
                b.Add(z)
                added += 1
                print('  обрывок %s %s %.3f мм2 (%.2f,%.2f)-(%.2f,%.2f)' % (net, pcbnew.LayerName(L), a / 1e12, x0, y0, x1, y1))
# сужения в кольцах: тонкая часть меди (уходит при размыкании), касающаяся толстой в двух местах и более
for L in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu):
    for net in ('GND', 'AVDD', 'DVDD'):
        U = pcbnew.SHAPE_POLY_SET()
        for z in b.Zones():
            if not z.GetIsRuleArea() and z.IsOnLayer(L) and z.GetNetname() == net:
                f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L))
                f.Unfracture()
                U.BooleanAdd(f)
        if U.OutlineCount() == 0:
            continue
        for t in b.GetTracks():
            if t.GetNetname() == net and t.IsOnLayer(L):
                t.TransformShapeToPolygon(U, L, 0, 2000, pcbnew.ERROR_INSIDE)
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname() == net and p.IsOnLayer(L):
                    p.TransformShapeToPolygon(U, L, 0, 2000, pcbnew.ERROR_INSIDE)
        U.Simplify()
        O = pcbnew.SHAPE_POLY_SET(U)
        O.Deflate(HALF, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 1000)
        O.Inflate(HALF, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 1000)
        O.Simplify()
        T = pcbnew.SHAPE_POLY_SET(U)
        T.BooleanSubtract(O)
        T.Simplify()
        for j in range(T.OutlineCount()):
            c = T.Outline(j)
            a = abs(c.Area())
            if a > 1.5e12 or a < 1e8:
                continue
            piece = pcbnew.SHAPE_POLY_SET()
            piece.AddOutline(c)
            piece.Inflate(15000, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 1000)
            piece.BooleanIntersection(O)
            if piece.OutlineCount() < 2:
                continue                       # тонкий выступ, а не перемычка
            bb = c.BBox()
            m = 0.05
            x0, y0 = bb.GetX() / 1e6 - m, bb.GetY() / 1e6 - m
            x1, y1 = bb.GetRight() / 1e6 + m, bb.GetBottom() / 1e6 + m
            z = pcbnew.ZONE(b)
            z.SetIsRuleArea(True)
            z.SetDoNotAllowZoneFills(True)
            z.SetDoNotAllowTracks(False)
            z.SetDoNotAllowVias(False)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            z.SetLayer(L)
            z.SetZoneName('neck')
            z.Outline().NewOutline()
            for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                z.Outline().Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
            b.Add(z)
            added += 1
            print('  сужение %s %s %.3f мм2 (%.2f,%.2f)-(%.2f,%.2f)' % (net, pcbnew.LayerName(L), a / 1e12, x0, y0, x1, y1))
# узкие места по границе меди (как проверка KiCad connection_width) — запрет заливки на месте сужения
import neck_scan                                          # noqa: E402
for (lname, net, x, y, wd, (x0, y0, x1, y1)) in neck_scan.scan(b):
    m = 0.15
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowTracks(False)
    z.SetDoNotAllowVias(False)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetLayer(b.GetLayerID(lname))
    z.SetZoneName('neck')
    z.Outline().NewOutline()
    for (px, py) in ((x0 - m, y0 - m), (x1 + m, y0 - m), (x1 + m, y1 + m), (x0 - m, y1 + m)):
        z.Outline().Append(pcbnew.FromMM(px), pcbnew.FromMM(py))
    b.Add(z)
    added += 1
    print('  сужение %s %s у (%.2f, %.2f), ширина %.3f мм' % (net, lname, x, y, wd))
if added:
    b.Save(PCB)
print('запретов на обрывки и сужения:', added)
