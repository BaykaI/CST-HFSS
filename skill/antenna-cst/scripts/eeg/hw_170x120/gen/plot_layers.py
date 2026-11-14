# -*- coding: utf-8 -*-
"""Картинки медных слоёв из out/layers.json. Без аргументов — все 4 слоя целиком;
с аргументами  LAYER x0 y0 x1 y1  — увеличенный фрагмент одного слоя (для разбора мест)."""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.normpath(os.path.join(HERE, '..', 'out'))
D = json.load(open(os.path.join(OUTD, 'layers.json'), encoding='utf-8'))
NET_COL = {'GND': '#6f8fb5', 'AVDD': '#d9894a', 'DVDD': '#b9a24a'}
TITLE = {'F': 'F.Cu — верх: детали, входы', 'In1': 'In1.Cu — сплошная земля',
         'In2': 'In2.Cu — питание AVDD / DVDD, земля', 'B': 'B.Cu — низ: цифровые цепи, земля'}
TRK_COL = {'F': '#c0392b', 'In1': '#2e7d32', 'In2': '#8e44ad', 'B': '#1f5fbf'}


def poly_patch(item, color, alpha):
    verts, codes = [], []
    for ring in [item['o']] + item['h']:
        if len(ring) < 3:
            continue
        verts += ring + [ring[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 1) + [Path.CLOSEPOLY]
    if not verts:
        return None
    return PathPatch(Path(verts, codes), facecolor=color, edgecolor='none', alpha=alpha)


def draw(ax, name, box=None):
    d = D[name]
    for z in d['zones']:
        for it in z['p']:
            pp = poly_patch(it, NET_COL.get(z['net'], '#999999'), 0.45)
            if pp:
                ax.add_patch(pp)
    for p in d['pads']:
        for it in p['p']:
            pp = poly_patch(it, '#c9a227' if p['net'] != 'GND' else '#9a7d1e', 0.95)
            if pp:
                ax.add_patch(pp)
    segs = [((t[0], t[1]), (t[2], t[3])) for t in d['tracks']]
    if segs:
        # ширина в точках: мм -> pt по масштабу фигуры
        fig = ax.figure
        x0, y0, x1, y1 = box or D['edge']
        mm_to_pt = fig.get_size_inches()[0] * 72 * ax.get_position().width / (x1 - x0)
        ax.add_collection(LineCollection(segs, linewidths=[t[4] * mm_to_pt for t in d['tracks']],
                                         colors=TRK_COL[name], capstyle='round', alpha=0.9))
    ax.add_collection(PatchCollection([Circle((v[0], v[1]), v[2] / 2) for v in d['vias']], facecolor='#444444',
                                      edgecolor='none'))
    ax.add_collection(PatchCollection([Circle((v[0], v[1]), v[3] / 2) for v in d['vias']], facecolor='white',
                                      edgecolor='none'))
    x0, y0, x1, y1 = box or D['edge']
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect('equal')
    ax.set_title(TITLE[name], fontsize=11)
    ax.tick_params(labelsize=7)


if len(sys.argv) == 6:
    name = sys.argv[1]
    box = [float(v) for v in sys.argv[2:]]
    w = 10.0
    fig = plt.figure(figsize=(w, w * (box[3] - box[1]) / (box[2] - box[0]) + 0.6))
    ax = fig.add_axes([0.06, 0.04, 0.9, 0.9])
    draw(ax, name, box)
    out = os.path.join(OUTD, 'zoom_%s_%d_%d.png' % (name, box[0], box[1]))
    ax.grid(True, lw=0.3, alpha=0.5)
    fig.savefig(out, dpi=150)
    print(out)
else:
    for name in ('F', 'In1', 'In2', 'B'):
        fig = plt.figure(figsize=(17, 12.4))
        ax = fig.add_axes([0.04, 0.04, 0.93, 0.9])
        draw(ax, name)
        out = os.path.join(OUTD, 'layer_%s.png' % name)
        fig.savefig(out, dpi=130)
        plt.close(fig)
        print(out)
