# -*- coding: utf-8 -*-
"""Прямые углы дорожек: стыки двух дорожек одной цепи и слоя под 90° (без площадки/переходного)."""
import math, sys, pcbnew
sys.stdout.reconfigure(encoding='utf-8')
b = pcbnew.LoadBoard(sys.argv[1])
def key(v): return (round(v.x / 1e4), round(v.y / 1e4))
ends = {}
for t in b.GetTracks():
    if t.GetClass() == 'PCB_TRACK':
        for e in (0, 1):
            ends.setdefault((key(t.GetStart() if e == 0 else t.GetEnd()), t.GetLayer()), []).append((t, e))
pads = [p for f in b.GetFootprints() for p in f.Pads()]
vias = {key(t.GetPosition()) for t in b.GetTracks() if t.GetClass() == 'PCB_VIA'}
n = 0
for (k, L), lst in ends.items():
    if len(lst) != 2 or k in vias: continue
    (t1, e1), (t2, e2) = lst
    c = t1.GetStart() if e1 == 0 else t1.GetEnd()
    a = t1.GetEnd() if e1 == 0 else t1.GetStart()
    bb = t2.GetEnd() if e2 == 0 else t2.GetStart()
    d1 = (a.x - c.x, a.y - c.y); d2 = (bb.x - c.x, bb.y - c.y)
    l1, l2 = math.hypot(*d1), math.hypot(*d2)
    if l1 == 0 or l2 == 0: continue
    if abs((d1[0]*d2[0] + d1[1]*d2[1]) / (l1*l2)) < 0.05:
        if any(p.HitTest(c) and p.IsOnLayer(L) for p in pads): continue
        n += 1
        print('  90°: %s %s (%.2f, %.2f)' % (t1.GetNetname(), b.GetLayerName(L), c.x/1e6, c.y/1e6))
print('прямых углов:', n)
