# -*- coding: utf-8 -*-
"""Участки заливки GND без переходного/сквозной площадки (не связаны с нижним слоем): islands.py плата слой"""
import sys, pcbnew
sys.stdout.reconfigure(encoding='utf-8')
b = pcbnew.LoadBoard(sys.argv[1]); L = pcbnew.F_Cu if sys.argv[2] == 'F' else pcbnew.B_Cu
anchors = [t.GetPosition() for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']
anchors += [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == 'GND' and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
for z in b.Zones():
    if z.GetNetname() != 'GND' or not z.IsOnLayer(L):
        continue
    ps = z.GetFilledPolysList(L)
    for k in range(ps.OutlineCount()):
        if not any(ps.Contains(a, k) for a in anchors):
            bb = ps.Outline(k).BBox()
            print('остров', z.GetZoneName(), '(%.1f,%.1f)-(%.1f,%.1f)' % (bb.GetLeft()/1e6, bb.GetTop()/1e6, bb.GetRight()/1e6, bb.GetBottom()/1e6))
