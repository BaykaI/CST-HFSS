# -*- coding: utf-8 -*-
"""Посадочное место-логотип из art/brain_polys.json: залитые многоугольники на F.SilkS.
Отверстия «разрезаются» функцией KiCad SHAPE_POLY_SET.Fracture (fp_poly не хранит отверстий), файл .kicad_mod
пишется текстом (FootprintSave без графического окружения не работает).
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I logo_fp.py"""
import json
import os
import sys
import uuid

import pcbnew
from pcbnew import FromMM

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.normpath(os.path.join(HERE, '..', 'meteo.pretty'))
STEM = sys.argv[1] if len(sys.argv) > 1 else 'brain'          # art/<STEM>_polys.json от make_logo.py
NAME = sys.argv[2] if len(sys.argv) > 2 else 'Logo_Brain_35mm'
REF = sys.argv[3] if len(sys.argv) > 3 else 'LOGO1'
WHAT = {'brain': 'мозг', 'solkon': 'надпись solkon, Gabriola ажурный набор ss06'}.get(STEM, STEM)

d = json.load(open(os.path.join(HERE, 'art', STEM + '_polys.json')))
os.makedirs(LIB, exist_ok=True)


def uid(*k):
    pre = 'eeg-logo/' if STEM == 'brain' else 'eeg-logo-%s/' % STEM
    return str(uuid.uuid5(uuid.NAMESPACE_URL, pre + '/'.join(map(str, k))))


def fmt(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


outlines = []
for pg in d['polys']:
    ps = pcbnew.SHAPE_POLY_SET()
    o = ps.NewOutline()
    for x, y in pg['outer']:
        ps.Append(FromMM(x), FromMM(y), o)
    for h in pg['holes']:
        hi = ps.NewHole(o)
        for x, y in h:
            ps.Append(FromMM(x), FromMM(y), o, hi)
    ps.Simplify()
    ps.Fracture()
    for i in range(ps.OutlineCount()):
        ch = ps.Outline(i)
        outlines.append([(ch.CPoint(j).x / 1e6, ch.CPoint(j).y / 1e6) for j in range(ch.PointCount())])

hw, hh = d['width_mm'] / 2, d['height_mm'] / 2
L = ['(footprint "%s"' % NAME,
     '\t(version 20260206)', '\t(generator "eeg_logo")', '\t(generator_version "10.0")', '\t(layer "F.Cu")',
     '\t(descr "Логотип: %s, шелкография %.1f x %.1f мм (штрихи утолщены на %.2f мм под норму 0,15 мм)")'
     % (WHAT, d['width_mm'], d['height_mm'], d['offset_mm']),
     '\t(tags "logo %s")' % ('brain EEG' if STEM == 'brain' else STEM)]
for i, (pn, val, y) in enumerate((('Reference', REF, -hh - 1.5), ('Value', NAME, hh + 1.5))):
    L += ['\t(property "%s" "%s"' % (pn, val), '\t\t(at 0 %s 0)' % fmt(y), '\t\t(layer "F.Fab")', '\t\t(hide yes)',
          '\t\t(uuid "%s")' % uid('prop', pn), '\t\t(effects (font (size 1 1) (thickness 0.15)))', '\t)']
L += ['\t(attr board_only exclude_from_pos_files exclude_from_bom)']
for i, pts in enumerate(outlines):
    L.append('\t(fp_poly')
    L.append('\t\t(pts')
    for k in range(0, len(pts), 6):
        L.append('\t\t\t' + ' '.join('(xy %s %s)' % (fmt(x), fmt(y)) for x, y in pts[k:k + 6]))
    L += ['\t\t)', '\t\t(stroke (width 0) (type solid))', '\t\t(fill yes)', '\t\t(layer "F.SilkS")',
          '\t\t(uuid "%s")' % uid('poly', i), '\t)']
for layer, w in (('F.CrtYd', 0.05), ('F.Fab', 0.1)):
    L += ['\t(fp_rect', '\t\t(start %s %s)' % (fmt(-hw - 0.5), fmt(-hh - 0.5)), '\t\t(end %s %s)' % (fmt(hw + 0.5), fmt(hh + 0.5)),
          '\t\t(stroke (width %s) (type solid))' % fmt(w), '\t\t(fill no)', '\t\t(layer "%s")' % layer,
          '\t\t(uuid "%s")' % uid('rect', layer), '\t)']
L += ['\t(embedded_fonts no)', ')']
path = os.path.join(LIB, NAME + '.kicad_mod')
open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('многоугольников с отверстиями: %d -> залитых контуров: %d, точек %d; %s'
      % (len(d['polys']), len(outlines), sum(len(o) for o in outlines), path))
