# -*- coding: utf-8 -*-
"""Островки заливки GND на верхнем слое без переходного: ставит в каждый переходное (если помещается).
Запуск после заливки: stitch_islands.py плата.kicad_pcb  (плата перезаписывается, затем — повторная заливка)"""
import math, sys, pcbnew
sys.stdout.reconfigure(encoding='utf-8')
path = sys.argv[1]
b = pcbnew.LoadBoard(path)
F = pcbnew.F_Cu
gnd = b.FindNet('GND')
anchors = [t.GetPosition() for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']
anchors += [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == 'GND' and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
obst = []                        # (x, y, радиус) — чужая медь и отверстия
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        p = t.GetPosition(); obst.append(('c', p.x / 1e6, p.y / 1e6, 0.3, t.GetNetname()))
    else:
        s, e = t.GetStart(), t.GetEnd()
        obst.append(('s', s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6, t.GetWidth() / 2e6, t.GetNetname(), t.GetLayer()))
pads = []
for f in b.GetFootprints():
    for p in f.Pads():
        bb = p.GetBoundingBox()
        pads.append((bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6, p.GetNetname(),
                     p.GetDrillSize().x > 0))


def sd(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def free(x, y):
    for o in obst:
        if o[0] == 'c':
            if math.hypot(o[1] - x, o[2] - y) < 0.3 + o[3] + (0.25 if o[4] != 'GND' else 0.2):
                return False
        elif o[6] != 'GND' and sd(x, y, o[1], o[2], o[3], o[4]) < 0.3 + o[5] + 0.22:
            return False
    for (l, t, r, bt, n, th) in pads:
        d = math.hypot(max(l - x, 0, x - r), max(t - y, 0, y - bt))
        if (n != 'GND' and d < 0.3 + 0.22) or (th and d < 0.3 + 0.3):
            return False
    return True


added = 0
for z in b.Zones():
    if z.GetNetname() != 'GND' or not z.IsOnLayer(F) or z.GetAssignedPriority() > 0:
        continue
    ps = z.GetFilledPolysList(F)
    for k in range(ps.OutlineCount()):
        if any(ps.Contains(a, k) for a in anchors):
            continue
        bb = ps.Outline(k).BBox()
        best = None
        x = bb.GetLeft() / 1e6
        while x <= bb.GetRight() / 1e6 and best is None:
            y = bb.GetTop() / 1e6
            while y <= bb.GetBottom() / 1e6:
                ring = [pcbnew.VECTOR2I(pcbnew.FromMM(x + 0.36 * math.cos(a)), pcbnew.FromMM(y + 0.36 * math.sin(a)))
                        for a in [i * math.pi / 4 for i in range(8)]]
                if ps.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)), k) and all(ps.Contains(q, k) for q in ring) \
                        and free(x, y):
                    best = (x, y)
                    break
                y += 0.1
            x += 0.1
        if best:
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(best[0]), pcbnew.FromMM(best[1])))
            v.SetWidth(F, pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F, pcbnew.B_Cu)
            v.SetNet(gnd); b.Add(v)
            obst.append(('c', best[0], best[1], 0.3, 'GND'))
            added += 1
pcbnew.SaveBoard(path, b)
print('переходных в островки GND:', added)
