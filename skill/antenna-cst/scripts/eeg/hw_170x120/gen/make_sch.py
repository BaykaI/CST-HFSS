# -*- coding: utf-8 -*-
"""Схема KiCad 10 (корневой лист + 6 листов) из design.py.

К каждому выводу — короткий провод и метка цепи: цепи межлистовые — глобальные метки, внутренние — локальные.
Список цепей получается точным по построению; проверка — check_netlist.py по нетлисту kicad-cli.
Запуск: python -I make_sch.py <папка проекта>
"""
import math
import os
import sys
import uuid as _uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import dump, flat_symbol, pins, q          # noqa: E402
import design                                         # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PROJECT = 'eeg_ads1299'
ROOT_UUID = str(_uuid.uuid5(_uuid.NAMESPACE_URL, PROJECT + '-root'))


def uid(*k):
    return str(_uuid.uuid5(_uuid.NAMESPACE_URL, PROJECT + '/' + '/'.join(map(str, k))))


def fmt(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def rot(x, y, deg):
    r = math.radians(deg)
    return (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r))


def prop(name, value, x, y, hide=False, ang=0, size=1.27):
    p = ['property', q(name), q(value), ['at', fmt(x), fmt(y), str(ang)]]
    if hide:
        p.append(['hide', 'yes'])
    p.append(['effects', ['font', ['size', fmt(size), fmt(size)]]])
    return p


# цепь -> листы, где она встречается
net_sheets = {}
for p in design.parts:
    for n in p['nets'].values():
        if n is not None:
            net_sheets.setdefault(n, set()).add(p['sheet'])
GLOBAL = {n for n, s in net_sheets.items() if len(s) > 1}

sheet_uuid = {key: uid('sheet', key) for key, _, _ in design.SHEETS}
problems = []
DATE = '2026-10-27'


def title_block(title, comment):
    return ['title_block', ['title', q(title)], ['date', q(DATE)], ['rev', q('A')],
            ['company', q('ЭЭГ/ЭМГ плата ADS1299')], ['comment', '1', q(comment)]]


def build_sheet(key, name, fname, page):
    items, used = [], {}
    for p in [p for p in design.parts if p['sheet'] == key]:
        lib_id = p['lib'] + ':' + p['sym']
        if lib_id not in used:
            used[lib_id] = flat_symbol(p['lib'], p['sym'])
        sym_pins = pins(p['lib'], p['sym'])
        known = {sp['num'] for sp in sym_pins}
        for n in p['nets']:
            if n not in known:
                problems.append((p['ref'], 'нет вывода ' + n))
        X, Y = round(p['x'] / 1.27) * 1.27, round(p['y'] / 1.27) * 1.27      # сетка соединений 1,27 мм
        ys = [sp['y'] for sp in sym_pins] or [0]
        xs = [sp['x'] for sp in sym_pins] or [0]
        is_power = p['ref'].startswith('#')
        two_pin = len(sym_pins) == 2 and p['rot'] in (0, 180)
        if two_pin:          # подписи справа от вертикальной детали
            ref_at = (X + 1.6, Y - 0.8, 0)
            val_at = (X + 1.6, Y + 0.8, 0)
        else:
            top, bot = Y - max(ys) - 2.54, Y - min(ys) + 2.54
            ref_at = (X + min(xs), top - 1.5, 0)
            val_at = (X + min(xs), bot + 1.5, 0)
        s = ['symbol', ['lib_id', q(lib_id)], ['at', fmt(X), fmt(Y), str(p['rot'])], ['unit', '1'],
             ['exclude_from_sim', 'no'], ['in_bom', 'yes' if p['bom'] and not is_power else 'no'],
             ['on_board', 'no' if is_power else 'yes'], ['dnp', 'yes' if p['dnp'] else 'no'],
             ['uuid', q(uid('sym', p['ref']))]]
        rp = prop('Reference', p['ref'], ref_at[0], ref_at[1], hide=is_power, size=1.0)
        vp = prop('Value', p['value'], val_at[0], val_at[1], size=1.0)
        if two_pin:
            rp[-1].append(['justify', 'left'])
            vp[-1].append(['justify', 'left'])
        s += [rp, vp, prop('Footprint', p['fp'], X, Y, hide=True), prop('Datasheet', '', X, Y, hide=True),
              prop('MPN', p['mpn'], X, Y, hide=True), prop('Примечание', p['note'], X, Y, hide=True)]
        for sp in sym_pins:
            s.append(['pin', q(sp['num']), ['uuid', q(uid('pin', p['ref'], sp['num']))]])
        path = '/' + ROOT_UUID + '/' + sheet_uuid[key]
        s.append(['instances', ['project', q(PROJECT), ['path', q(path), ['reference', q(p['ref'])], ['unit', '1']]]])
        items.append(s)
        for sp in sym_pins:
            if sp['num'] not in p['nets']:
                if sp['type'] != 'no_connect' and not is_power:
                    problems.append((p['ref'], 'вывод не описан: ' + sp['num'] + ' ' + sp['name']))
                continue
            net = p['nets'][sp['num']]
            px, py = rot(sp['x'], sp['y'], p['rot'])
            ax, ay = X + px, Y - py
            out = (sp['a'] + p['rot'] + 180) % 360
            if net is None:
                items.append(['no_connect', ['at', fmt(ax), fmt(ay)], ['uuid', q(uid('nc', p['ref'], sp['num']))]])
                continue
            dx, dy = round(math.cos(math.radians(out))), -round(math.sin(math.radians(out)))
            L = 2.54
            bx, by = ax + dx * L, ay + dy * L
            items.append(['wire', ['pts', ['xy', fmt(ax), fmt(ay)], ['xy', fmt(bx), fmt(by)]],
                          ['stroke', ['width', '0'], ['type', 'solid']], ['uuid', q(uid('w', p['ref'], sp['num']))]])
            just = 'right' if out in (180, 270) else 'left'
            if net in GLOBAL:
                items.append(['global_label', q(net), ['shape', 'passive'], ['at', fmt(bx), fmt(by), str(out)],
                              ['fields_autoplaced', 'yes'],
                              ['effects', ['font', ['size', '1.1', '1.1']], ['justify', just]],
                              ['uuid', q(uid('gl', p['ref'], sp['num']))],
                              ['property', q('Intersheetrefs'), q('${INTERSHEET_REFS}'),
                               ['at', fmt(bx), fmt(by), '0'],
                               ['effects', ['font', ['size', '1.1', '1.1']], ['hide', 'yes']]]])
            else:
                items.append(['label', q(net), ['at', fmt(bx), fmt(by), str(out)],
                              ['effects', ['font', ['size', '1.1', '1.1']], ['justify', just, 'bottom']],
                              ['uuid', q(uid('l', p['ref'], sp['num']))]])
    for i, (sk, x, y, t, size) in enumerate(design.texts):
        if sk == key:
            items.append(['text', q(t), ['exclude_from_sim', 'no'], ['at', fmt(x), fmt(y), '0'],
                          ['effects', ['font', ['size', fmt(size), fmt(size)]], ['justify', 'left', 'bottom']],
                          ['uuid', q(uid('txt', key, i))]])
    sch = ['kicad_sch', ['version', '20260101'], ['generator', q('eeschema')], ['generator_version', q('10.0')],
           ['uuid', q(uid('screen', key))], ['paper', q('A3')],
           title_block(name, 'Лист генерируется скриптом hw/gen/make_sch.py из design.py — правки вносить туда'),
           ['lib_symbols'] + list(used.values())] + items + [['embedded_fonts', 'no']]
    with open(os.path.join(OUT, fname), 'w', encoding='utf-8', newline='\n') as f:
        f.write(dump(sch) + '\n')


def build_root():
    items = []
    x0, y0, w, h = 40, 60, 80, 40
    for i, (key, name, fname) in enumerate(design.SHEETS):
        x = x0 + (i % 3) * (w + 30)
        y = y0 + (i // 3) * (h + 40)
        items.append(['sheet', ['at', fmt(x), fmt(y)], ['size', fmt(w), fmt(h)],
                      ['exclude_from_sim', 'no'], ['in_bom', 'yes'], ['on_board', 'yes'], ['dnp', 'no'],
                      ['fields_autoplaced', 'yes'], ['stroke', ['width', '0.1524'], ['type', 'solid']],
                      ['fill', ['color', '0', '0', '0', '0.0000']], ['uuid', q(sheet_uuid[key])],
                      ['property', q('Sheetname'), q(name), ['at', fmt(x), fmt(y - 0.7), '0'],
                       ['effects', ['font', ['size', '1.5', '1.5']], ['justify', 'left', 'bottom']]],
                      ['property', q('Sheetfile'), q(fname), ['at', fmt(x), fmt(y + h + 0.6), '0'],
                       ['effects', ['font', ['size', '1.27', '1.27']], ['justify', 'left', 'top']]],
                      ['instances', ['project', q(PROJECT), ['path', q('/' + ROOT_UUID), ['page', q(str(i + 2))]]]]])
    notes = [
        'ЭЭГ/ЭМГ отладочная плата: 4 × ADS1299 (32 канала; этап 1 — 16, ADS1299 №3, №4 и их обвязка DNP).',
        'Шина SPI общая (SCLK, DIN, DOUT), отдельный CS на каждый чип; START, RESET, PWDN — общие; такт и DRDY — от №1.',
        'Режим ЭЭГ/ЭМГ задаётся программно: SRB1 (MISC1) — общий референс, иначе биполярные пары IN+/IN−.',
        'Питание: 5 В от отладочной платы ESP32-S3 -> AVDD 5,0 В (TPS61040 + LT3042), DVDD 3,3 В (TPS7A20). Земля общая.',
        'Регистрация на человеке — только от пауэрбанка или через USB-изолятор с изолированным питанием ≥ 2 Вт.',
    ]
    for i, t in enumerate(notes):
        items.append(['text', q(t), ['exclude_from_sim', 'no'], ['at', '30', fmt(25 + 6 * i), '0'],
                      ['effects', ['font', ['size', '2', '2']], ['justify', 'left', 'bottom']],
                      ['uuid', q(uid('roottxt', i))]])
    sch = ['kicad_sch', ['version', '20260101'], ['generator', q('eeschema')], ['generator_version', q('10.0')],
           ['uuid', q(ROOT_UUID)], ['paper', q('A3')],
           title_block('ЭЭГ/ЭМГ плата на ADS1299 — структура', 'Корневой лист'),
           ['lib_symbols']] + items + [['sheet_instances', ['path', q('/'), ['page', q('1')]]], ['embedded_fonts', 'no']]
    with open(os.path.join(OUT, PROJECT + '.kicad_sch'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(dump(sch) + '\n')


os.makedirs(OUT, exist_ok=True)
for i, (key, name, fname) in enumerate(design.SHEETS):
    build_sheet(key, name, fname, i + 2)
build_root()
if problems:
    print('ОШИБКИ:', problems)
    sys.exit(1)
pro = os.path.join(OUT, PROJECT + '.kicad_pro')
if not os.path.exists(pro):
    with open(pro, 'w', encoding='utf-8') as f:
        f.write('{\n  "meta": {"filename": "%s.kicad_pro", "version": 3},\n  "sheets": [["%s", "Root"]]\n}\n'
                % (PROJECT, ROOT_UUID))
refs = [p['ref'] for p in design.parts]
dup = {r for r in refs if refs.count(r) > 1}
if dup:
    print('ДУБЛИ ОБОЗНАЧЕНИЙ:', sorted(dup))
    sys.exit(1)
print('ok: деталей', len(design.parts), ', глобальных цепей', len(GLOBAL), ', цепей всего', len(net_sheets))
