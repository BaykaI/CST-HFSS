# -*- coding: utf-8 -*-
"""Размеры посадочных мест из библиотеки KiCad: дворик и площадки. Запуск: KiCad-python -I fp_probe.py"""
import os
import sys

import pcbnew

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design  # noqa: E402

LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
seen = set()
for p in design.parts:
    if not p['fp'] or p['fp'] in seen or p['fp'].startswith('watch:'):
        continue
    seen.add(p['fp'])
    lib, name = p['fp'].split(':')
    fp = pcbnew.FootprintLoad(os.path.join(LIB, lib + '.pretty'), name)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    pads = []
    for pd in fp.Pads():
        q, s = pd.GetPosition(), pd.GetSize(pcbnew.F_Cu)
        pads.append('%s(%.2f,%.2f %.2fx%.2f)' % (pd.GetNumber(), q.x / 1e6, q.y / 1e6, s.x / 1e6, s.y / 1e6))
    print('%s\n   дворик x %.2f..%.2f y %.2f..%.2f | %s' % (
        name, cy.GetLeft() / 1e6, cy.GetRight() / 1e6, cy.GetTop() / 1e6, cy.GetBottom() / 1e6,
        ' '.join(pads[:14]) + (' ...' if len(pads) > 14 else '')))
