# -*- coding: utf-8 -*-
"""Выгрузка меди платы по слоям в JSON (заливки, дорожки, переходные, площадки) — для картинок слоёв (plot_layers.py).
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I dump_layers.py"""
import json
import os
import sys

import pcbnew

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.normpath(os.path.join(HERE, '..', 'eeg_ads1299.kicad_pcb'))
OUT = os.path.normpath(os.path.join(HERE, '..', 'out', 'layers.json'))
b = pcbnew.LoadBoard(PCB)
LAYERS = {'F': pcbnew.F_Cu, 'In1': pcbnew.In1_Cu, 'In2': pcbnew.In2_Cu, 'B': pcbnew.B_Cu}


def chain(c):
    return [(c.CPoint(i).x / 1e6, c.CPoint(i).y / 1e6) for i in range(c.PointCount())]


def polyset(ps):
    out = []
    for i in range(ps.OutlineCount()):
        out.append({'o': chain(ps.Outline(i)), 'h': [chain(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]})
    return out


data = {}
for name, L in LAYERS.items():
    d = {'zones': [], 'tracks': [], 'vias': [], 'pads': []}
    for z in b.Zones():
        if z.GetIsRuleArea() or not z.IsOnLayer(L):
            continue
        d['zones'].append({'net': z.GetNetname(), 'p': polyset(z.GetFilledPolysList(L))})
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetLayer() == L:
            s, e = t.GetStart(), t.GetEnd()
            d['tracks'].append([s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6, t.GetWidth() / 1e6, t.GetNetname()])
        elif t.GetClass() == 'PCB_VIA':
            q = t.GetPosition()
            d['vias'].append([q.x / 1e6, q.y / 1e6, t.GetWidth(L) / 1e6, t.GetDrill() / 1e6, t.GetNetname()])
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(L):
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, L, 0, 5000, pcbnew.ERROR_INSIDE)
                d['pads'].append({'net': p.GetNetname(), 'ref': fp.GetReference(), 'p': polyset(ps)})
    data[name] = d
data['edge'] = [W for W in (b.GetBoardEdgesBoundingBox(),)] and [
    b.GetBoardEdgesBoundingBox().GetX() / 1e6, b.GetBoardEdgesBoundingBox().GetY() / 1e6,
    b.GetBoardEdgesBoundingBox().GetRight() / 1e6, b.GetBoardEdgesBoundingBox().GetBottom() / 1e6]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(data, open(OUT, 'w', encoding='utf-8'))
print('выгружено', OUT, {k: (len(v['tracks']), len(v['pads'])) for k, v in data.items() if k != 'edge'})
