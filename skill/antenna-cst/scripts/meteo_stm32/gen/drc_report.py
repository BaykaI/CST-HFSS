# -*- coding: utf-8 -*-
"""Сводка отчёта DRC (json): число нарушений по типам и первые примеры."""
import json, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(sys.argv[1], encoding='utf-8'))
for key in ('violations', 'unconnected_items', 'schematic_parity'):
    v = d.get(key, [])
    c = collections.Counter((x['severity'], x['type']) for x in v)
    print(key, len(v), dict(c))
    for x in v[: int(sys.argv[2]) if len(sys.argv) > 2 else 6]:
        if x['severity'] == 'error' or key == 'unconnected_items':
            print('   ', x['type'], '|', ' || '.join('%s @(%.2f,%.2f)' % (i['description'][:60], i['pos']['x'], i['pos']['y']) for i in x['items']))
