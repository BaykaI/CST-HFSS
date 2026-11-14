# -*- coding: utf-8 -*-
"""BOM из design.py: группировка по номиналу, посадке и MPN; отдельные количества для этапа 1 и для допайки этапа 2.
Запуск: python -I make_bom.py <папка вывода>"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design  # noqa: E402
from lcsc import LCSC  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def refkey(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def kind(p):
    sym = p['sym']
    if sym == 'R_Small':
        return 'Резистор'
    if sym == 'C_Small':
        return 'Конденсатор'
    if sym.startswith('L_'):
        return 'Дроссель'
    if sym.startswith('Ferrite'):
        return 'Ферритовый фильтр'
    if sym.startswith('LED'):
        return 'Светодиод'
    if sym.startswith('D_'):
        return 'Диод'
    if sym.startswith('R_Pack'):
        return 'Резисторная сборка'
    if sym.startswith('Conn'):
        return 'Соединитель'
    return 'Микросхема'


groups = {}
for p in design.parts:
    if not p['bom'] or p['ref'].startswith('#'):
        continue
    stage2 = p['sheet'] in ('adc3', 'adc4')
    val = p['mpn'] if kind(p) == 'Соединитель' and p['fp'].startswith('Connector_PinSocket') else p['value']
    k = (kind(p), val, p['fp'].split(':')[-1], p['mpn'])
    g = groups.setdefault(k, dict(refs=[], n1=0, n2=0, dnp=0, notes=set()))
    g['refs'].append(p['ref'])
    if p.get('opt'):
        g['dnp'] += 1
    elif stage2:
        g['n2'] += 1
    elif p['dnp']:
        g['dnp'] += 1
    else:
        g['n1'] += 1
    if p['note'] and kind(p) == 'Микросхема':
        g['notes'].add(p['note'])

order = ['Микросхема', 'Соединитель', 'Дроссель', 'Ферритовый фильтр', 'Диод', 'Светодиод', 'Резисторная сборка',
         'Резистор', 'Конденсатор']
rows = []
for k in sorted(groups, key=lambda k: (order.index(k[0]), k[1], k[2])):
    g = groups[k]
    refs = sorted(g['refs'], key=refkey)
    rows.append(dict(kind=k[0], value=k[1], fp=k[2], mpn=k[3], refs=', '.join(refs), n1=g['n1'], n2=g['n2'],
                     dnp=g['dnp'], note='; '.join(sorted(g['notes']))))

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'eeg_ads1299_bom.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['Тип', 'Номинал', 'Посадочное место', 'MPN / аналог', 'Этап 1, шт', 'Этап 2 (допайка), шт',
                'Не устанавливается, шт', 'Позиционные обозначения', 'LCSC', 'Наличие LCSC 27.10.2026', 'Цена LCSC', 'Примечание'])
    for r in rows:
        lc = LCSC.get(r['mpn'], ('', '', ''))
        w.writerow([r['kind'], r['value'], r['fp'], r['mpn'], r['n1'], r['n2'], r['dnp'], r['refs'], lc[0], lc[1], lc[2], r['note']])

n1 = sum(r['n1'] for r in rows)
n2 = sum(r['n2'] for r in rows)
nd = sum(r['dnp'] for r in rows)
print('строк BOM', len(rows), '| деталей этап 1:', n1, '| допайка этап 2:', n2, '| не ставятся (перемычки выбора):', nd)
