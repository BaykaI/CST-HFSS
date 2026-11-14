# -*- coding: utf-8 -*-
"""Данные платы метеостанции для чертежей пакета -> out/pkg_data.json: контур, отверстия, корпуса (слой F.Fab, площадки, DNP).
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I pkg_data.py"""
import json
import os
import sys

import pcbnew

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.normpath(os.path.join(HERE, '..', 'Meteostation_STM32.kicad_pcb'))
OUT = os.path.normpath(os.path.join(HERE, '..', 'out', 'pkg_data.json'))
b = pcbnew.LoadBoard(PCB)


def mm(v):
    return round(v / 1e6, 4)


def pt(v):
    return [mm(v.x), mm(v.y)]


def shape_items(sh):
    """графика: отрезки, окружности, многоугольники (дуги и скругления — ломаной)"""
    t = sh.GetShape()
    if t == pcbnew.SHAPE_T_SEGMENT:
        return [('line', [pt(sh.GetStart()), pt(sh.GetEnd())])]
    if t == pcbnew.SHAPE_T_RECTANGLE:
        x0, y0 = pt(sh.GetStart())
        x1, y1 = pt(sh.GetEnd())
        if sh.GetParentFootprint() and sh.GetParentFootprint().GetOrientationDegrees() % 180:
            pass
        return [('poly', [[p.x / 1e6, p.y / 1e6] for p in sh.GetRectCorners()])]
    if t == pcbnew.SHAPE_T_CIRCLE:
        return [('circle', [pt(sh.GetCenter()), mm(sh.GetRadius())])]
    if t in (pcbnew.SHAPE_T_ARC, pcbnew.SHAPE_T_POLY, pcbnew.SHAPE_T_BEZIER):
        ps = pcbnew.SHAPE_POLY_SET()
        if t == pcbnew.SHAPE_T_POLY:
            ps = sh.GetPolyShape()
            out = []
            for i in range(ps.OutlineCount()):
                c = ps.Outline(i)
                out.append(('poly', [pt(c.CPoint(j)) for j in range(c.PointCount())]))
            return out
        sh.TransformShapeToPolygon(ps, sh.GetLayer(), 0, 5000, pcbnew.ERROR_INSIDE)
        if t == pcbnew.SHAPE_T_ARC:
            # дуга: точки по окружности между началом и концом
            import math
            c = sh.GetCenter()
            r = sh.GetRadius()
            a0 = math.atan2(sh.GetStart().y - c.y, sh.GetStart().x - c.x)
            a1 = math.atan2(sh.GetEnd().y - c.y, sh.GetEnd().x - c.x)
            da = sh.GetArcAngle().AsRadians() if hasattr(sh.GetArcAngle(), 'AsRadians') else (a1 - a0)
            n = 16
            return [('pline', [[mm(c.x + r * math.cos(a0 + da * k / n)), mm(c.y + r * math.sin(a0 + da * k / n))]
                               for k in range(n + 1)])]
    return []


data = {'edge': [], 'holes': [], 'fps': []}
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        data['edge'] += shape_items(d)
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        data['holes'].append({'x': mm(t.GetPosition().x), 'y': mm(t.GetPosition().y), 'd': mm(t.GetDrill()),
                              'pad': mm(t.GetWidth(pcbnew.F_Cu)), 'pth': True, 'kind': 'via'})
for fp in b.GetFootprints():
    ref = fp.GetReference()
    attrs = fp.GetAttributes()
    board_only = bool(attrs & pcbnew.FP_BOARD_ONLY)
    item = {'ref': ref, 'value': fp.GetValue(), 'x': mm(fp.GetPosition().x), 'y': mm(fp.GetPosition().y),
            'rot': fp.GetOrientationDegrees(), 'side': 'B' if fp.IsFlipped() else 'F', 'dnp': fp.IsDNP(),
            'board_only': board_only, 'fpid': fp.GetFPIDAsString(), 'fab': [], 'pads': []}
    for fld in fp.GetFields():
        if fld.GetName() in ('MPN', 'Примечание'):
            item[fld.GetName()] = fld.GetText()
    for g in fp.GraphicalItems():
        if g.GetClass() == 'PCB_SHAPE' and g.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab):
            item['fab'] += shape_items(g)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    item['crtyd'] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
    for p in fp.Pads():
        pb = p.GetBoundingBox()
        item['pads'].append([mm(pb.GetLeft()), mm(pb.GetTop()), mm(pb.GetRight()), mm(pb.GetBottom()), p.GetNumber()])
        if p.GetDrillSizeX() > 0:
            data['holes'].append({'x': mm(p.GetPosition().x), 'y': mm(p.GetPosition().y), 'd': mm(p.GetDrillSizeX()), 'dy': mm(p.GetDrillSizeY()),
                                  'pad': mm(p.GetSizeX()) if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 0,
                                  'pth': p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH, 'kind': ref})
    data['fps'].append(item)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('корпусов %d, отверстий %d -> %s' % (len(data['fps']), len(data['holes']), OUT))
