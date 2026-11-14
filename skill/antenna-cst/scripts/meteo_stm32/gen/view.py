# -*- coding: utf-8 -*-
"""Просмотр меди по цепям: view.py плата.kicad_pcb выход.png слой(F|B) [x1 y1 x2 y2]"""
import sys, hashlib
import pcbnew
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
sys.stdout.reconfigure(encoding='utf-8')
b = pcbnew.LoadBoard(sys.argv[1]); out = sys.argv[2]
L = pcbnew.F_Cu if sys.argv[3] == 'F' else pcbnew.B_Cu
box = list(map(float, sys.argv[4:8])) if len(sys.argv) > 7 else None
def col(n):
    if n == 'GND': return (0.80, 0.80, 0.80)
    if not n: return (0.3, 0.3, 0.3)
    h = hashlib.md5(n.encode()).digest()
    return (0.25 + 0.6 * h[0] / 255, 0.15 + 0.6 * h[1] / 255, 0.25 + 0.6 * h[2] / 255)
fig, ax = plt.subplots(figsize=(14, 14 * ((box[3]-box[1])/(box[2]-box[0]) if box else 92/120)))
def poly(ps, c, a=1.0, z=1):
    for k in range(ps.OutlineCount()):
        o = ps.Outline(k)
        pts = [(o.CPoint(i).x / 1e6, o.CPoint(i).y / 1e6) for i in range(o.PointCount())]
        if len(pts) > 2: ax.add_patch(Polygon(pts, closed=True, fc=c, ec='none', alpha=a, zorder=z))
for z in b.Zones():
    if z.IsOnLayer(L) and not z.GetIsRuleArea():
        fp = z.GetFilledPolysList(L)
        fp.Fracture() if hasattr(fp, 'Fracture') else None
        poly(fp, col(z.GetNetname()), 1.0, 1)
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        p = t.GetPosition(); ax.add_patch(Circle((p.x/1e6, p.y/1e6), 0.3, fc=col(t.GetNetname()), ec='k', lw=0.3, zorder=5))
        ax.add_patch(Circle((p.x/1e6, p.y/1e6), 0.15, fc='w', zorder=6))
    elif t.GetLayer() == L:
        s, e = t.GetStart(), t.GetEnd()
        ax.plot([s.x/1e6, e.x/1e6], [s.y/1e6, e.y/1e6], color=col(t.GetNetname()), lw=t.GetWidth()/1e6*72*14/((box[2]-box[0]) if box else 120)*1.0, solid_capstyle='round', zorder=3)
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.IsOnLayer(L):
            sh = pd.GetEffectivePolygon(L)
            poly(sh, col(pd.GetNetname()), 1.0, 4)
    if box:
        p = fp.GetPosition(); x, y = p.x/1e6, p.y/1e6
        if box[0] < x < box[2] and box[1] < y < box[3]:
            ax.text(x, y, fp.GetReference(), fontsize=6, ha='center', va='center', zorder=8, color='k')
ax.set_aspect('equal'); ax.invert_yaxis()
if box: ax.set_xlim(box[0], box[2]); ax.set_ylim(box[3], box[1])
else: ax.set_xlim(0, 120); ax.set_ylim(92, 0)
plt.savefig(out, dpi=110, bbox_inches='tight'); print('ok', out)
