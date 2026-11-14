# -*- coding: utf-8 -*-
"""Сверка нетлиста, выгруженного kicad-cli из схемы, с описанием design.py: каждая цепь — тот же набор выводов.
Запуск: python -I check_netlist.py <netlist.xml>"""
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design  # noqa: E402

want = {}
for p in design.parts:
    if p['ref'].startswith('#'):
        continue
    for pin, net in p['nets'].items():
        if net is not None:
            want.setdefault(net, set()).add((p['ref'], pin))

root = ET.parse(sys.argv[1]).getroot()
got = {}
for n in root.iter('net'):
    name = n.get('name').split('/')[-1]
    nodes = {(x.get('ref'), x.get('pin')) for x in n.iter('node') if not x.get('ref').startswith('#')}
    if nodes:
        got.setdefault(name, set()).update(nodes)

bad = 0
for net, nodes in want.items():
    g = got.get(net)
    if g != nodes:
        bad += 1
        print('НЕ СОВПАДАЕТ', net, 'нет:', sorted(nodes - (g or set()))[:6], 'лишние:', sorted((g or set()) - nodes)[:6])
extra = set(got) - set(want)
single = [n for n in extra if len(got[n]) > 1]
print('цепей в описании', len(want), ', в нетлисте', len(got), ', расхождений', bad, ', лишних цепей с >1 выводом', len(single))
# цепи из одного вывода (кроме тестовых точек)
lonely = [n for n, s in want.items() if len(s) == 1]
print('цепи с одним выводом:', lonely)
sys.exit(1 if bad or single else 0)
