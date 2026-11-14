# -*- coding: utf-8 -*-
"""Сводка DRC платы: ошибки по типам, первые места, неподключённые, расхождения со схемой."""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, '..', 'drc.json'), encoding='utf-8'))
v = d['violations']
u = d.get('unconnected_items', [])
par = d.get('schematic_parity', [])
err = [x for x in v if x.get('severity') == 'error']
print('DRC: ошибок %d, предупреждений %d, неподключённых %d, расхождений со схемой %d'
      % (len(err), len(v) - len(err), len(u), len(par)))
print('   ошибки:', collections.Counter(x['type'] for x in err).most_common())
print('   предупр.:', collections.Counter(x['type'] for x in v if x.get('severity') != 'error').most_common())
for x in err[:30]:
    it = x['items']
    p = it[0]['pos'] if it else {}
    print('  %-22s (%6.2f,%6.2f) %s | %s' % (x['type'], p.get('x', 0), p.get('y', 0),
                                           it[0]['description'][:48] if it else '', it[1]['description'][:48] if len(it) > 1 else ''))
for x in u[:20]:
    it = x['items']
    p = it[0]['pos'] if it else {}
    print('  НЕ ПОДКЛ. (%6.2f,%6.2f) %s | %s' % (p.get('x', 0), p.get('y', 0), it[0]['description'][:48],
                                               it[1]['description'][:48] if len(it) > 1 else ''))
for x in par[:15]:
    print('  СХЕМА:', x.get('description', '')[:90], [i['description'][:40] for i in x.get('items', [])][:2])
