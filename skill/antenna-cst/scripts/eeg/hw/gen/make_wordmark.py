# -*- coding: utf-8 -*-
"""Надпись «solkon» декоративным шрифтом -> растр art/<name>_src.png для make_logo.py (контуры под шелкографию).
Глифы берутся из TTF через fontTools; для Gabriola подставляются альтернативные (ажурные) формы
стилистического набора ssNN — простые замены из таблицы GSUB.
Запуск: python -I make_wordmark.py [вариант]   без аргумента — лист сравнения вариантов art/wordmark_variants.png"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = 'solkon'
VARIANTS = {
    'gabriola_ss06': ('C:/Windows/Fonts/Gabriola.ttf', 'ss06'),
    'gabriola_ss05': ('C:/Windows/Fonts/Gabriola.ttf', 'ss05'),
    'gabriola_ss04': ('C:/Windows/Fonts/Gabriola.ttf', 'ss04'),
    'gabriola': ('C:/Windows/Fonts/Gabriola.ttf', None),
    'corsiva': ('C:/Windows/Fonts/MTCORSVA.TTF', None),
    'segoe_script': ('C:/Windows/Fonts/segoesc.ttf', None),
}


class PathPen(BasePen):
    def __init__(self, gs, dx):
        super().__init__(gs)
        self.v, self.c, self.dx = [], [], dx

    def _moveTo(self, p):
        self.v.append((p[0] + self.dx, p[1]))
        self.c.append(Path.MOVETO)

    def _lineTo(self, p):
        self.v.append((p[0] + self.dx, p[1]))
        self.c.append(Path.LINETO)

    def _curveToOne(self, p1, p2, p3):
        for p in (p1, p2, p3):
            self.v.append((p[0] + self.dx, p[1]))
            self.c.append(Path.CURVE4)

    def _qCurveToOne(self, p1, p2):
        for p in (p1, p2):
            self.v.append((p[0] + self.dx, p[1]))
            self.c.append(Path.CURVE3)

    def _closePath(self):
        self.v.append((0, 0))
        self.c.append(Path.CLOSEPOLY)


def subst_map(font, tag):
    """простые замены глифов набора tag (в т. ч. первая из альтернатив)"""
    if not tag:
        return {}
    gsub = font['GSUB'].table
    lks = set()
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == tag:
            lks |= set(fr.Feature.LookupListIndex)
    m = {}
    for li in sorted(lks):
        lk = gsub.LookupList.Lookup[li]
        for st in lk.SubTable:
            if lk.LookupType == 7:
                st = st.ExtSubTable
            if hasattr(st, 'mapping'):
                for a, b in st.mapping.items():
                    m.setdefault(a, b)
            elif hasattr(st, 'alternates'):
                for a, b in st.alternates.items():
                    m.setdefault(a, b[0])
    return m


def text_path(name):
    fn, tag = VARIANTS[name]
    font = TTFont(fn)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    sub = subst_map(font, tag)
    hmtx = font['hmtx']
    x = 0
    verts, codes = [], []
    for ch in TEXT:
        g = cmap[ord(ch)]
        g = sub.get(g, g)
        pen = PathPen(gs, x)
        gs[g].draw(pen)
        verts += pen.v
        codes += pen.c
        x += hmtx[g][0]
    return Path(verts, codes), font['head'].unitsPerEm


def render(name, ax):
    p, upm = text_path(name)
    ax.add_patch(PathPatch(p, facecolor='black', edgecolor='none'))
    bb = p.get_extents()
    m = 0.04 * upm
    ax.set_xlim(bb.x0 - m, bb.x1 + m)
    ax.set_ylim(bb.y0 - m, bb.y1 + m)
    ax.set_aspect('equal')
    ax.axis('off')
    return bb


if len(sys.argv) > 1:
    name = sys.argv[1]
    p, upm = text_path(name)
    bb = p.get_extents()
    h_in = 3.0
    fig = plt.figure(figsize=(h_in * bb.width / bb.height * 1.08, h_in * 1.08))
    ax = fig.add_axes([0, 0, 1, 1])
    render(name, ax)
    out = os.path.join(HERE, 'art', 'solkon_src.png')
    fig.savefig(out, dpi=600, facecolor='white')
    print(out, 'пропорция %.2f' % (bb.width / bb.height))
else:
    fig, axs = plt.subplots(len(VARIANTS), 1, figsize=(8, 2.0 * len(VARIANTS)))
    for ax, name in zip(axs, VARIANTS):
        render(name, ax)
        ax.set_title(name, fontsize=9, loc='left')
    out = os.path.join(HERE, 'art', 'wordmark_variants.png')
    fig.savefig(out, dpi=110, facecolor='white')
    print(out)
