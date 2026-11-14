# -*- coding: utf-8 -*-
r"""Перечень для закупки на ChipDip: требования к каждой позиции (для подбора аналога), поиск ChipDip по номеру,
ячейки под выбранный товар и цену, итог формулами. -> C:\WORK\eeg\Производство_157x110\Перечень_для_ChipDip.xlsx
Запуск: python -I gen/make_bom_chipdip.py (после build.sh)"""
import csv
import datetime
import os
import re
import sys
from urllib.parse import quote

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import design                                                # noqa: E402

PCB = os.path.join(HW, 'eeg_ads1299.kicad_pcb')
_m = re.search(r'\(gr_rect\s*\(start 0 0\)\s*\(end ([\d.]+) ([\d.]+)\)', open(PCB, encoding='utf-8').read())
SIZE = '%gx%g' % (round(float(_m.group(1))), round(float(_m.group(2))))
OUT = os.path.normpath(os.path.join(HW, '..', 'Производство_%s' % SIZE, 'Перечень_для_ChipDip.xlsx'))
TODAY = datetime.date.today().strftime('%d.%m.%Y')

STAGE = {}
for p in design.parts:
    if not p['bom'] or p['ref'].startswith('#'):
        continue
    if p.get('opt') or (p['dnp'] and p['sheet'] not in ('adc3', 'adc4')):
        STAGE[p['ref']] = 0
    elif p['sheet'] in ('adc3', 'adc4'):
        STAGE[p['ref']] = 2
    else:
        STAGE[p['ref']] = 1


def refkey(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def ranges(refs):
    refs = sorted(refs, key=refkey)
    out, run_ = [], []
    for r in refs:
        if run_ and refkey(r)[0] == refkey(run_[-1])[0] and refkey(r)[1] == refkey(run_[-1])[1] + 1:
            run_.append(r)
        else:
            if run_:
                out.append(run_)
            run_ = [r]
    if run_:
        out.append(run_)
    return ', '.join(g[0] if len(g) == 1 else ('%s, %s' % (g[0], g[1]) if len(g) == 2 else '%s–%s' % (g[0], g[-1]))
                     for g in out)


def size_of(fp):
    m = re.search(r'_(0402|0603|0805|1206|1210)_', fp)
    return m.group(1) if m else ''


def val_ru(v):
    v = v.replace('.', ',')
    for a, b in (('uH', ' мкГн'), ('u', ' мкФ'), ('n', ' нФ'), ('p', ' пФ')):
        if v.endswith(a):
            return v[:-len(a)] + b
    if v.endswith('R'):
        return v[:-1] + ' Ом'
    if v.endswith('k'):
        return v[:-1] + ' кОм'
    return v


# требования для подбора аналога, поисковый номер и варианты — по особым позициям
SPECIAL = {
    'SX3M2.048M20F30TNN': ('Генератор 2,048 МГц, 3,3 В, КМОП, корпус 3,2 × 2,5 мм, 4 вывода; вывод 1 — разрешение '
                           'выхода (OE): «1» — работа, «0» — выход в высокоимпедансном состоянии. Стабильность ±50 ppm и лучше.',
                           'SX3M2.048M20F30TNN',
                           'С подтверждённым даташитом: SiTime SiT8008BI-21-33E-2.048000 (OE, 3,2 × 2,5) — перед заменой '
                           'сверю посадку; генераторы со «standby» (ST) вместо OE не годятся'),
    'ADS1299IPAGR': ('АЦП ADS1299, TQFP-64. Только 8-канальный ADS1299 (ADS1299-4/-6 не подходят). Суффикс R — катушка, '
                     'годится и ADS1299IPAG.', 'ADS1299', ''),
    'LSM6DSOTR': ('Датчик движения LSM6DSO, LGA-14 2,5 × 3 мм (годится LSM6DSOTR или LSM6DSO).', 'LSM6DSO', ''),
    'LT3042EMSE#PBF': ('Стабилизатор LT3042 в корпусе MSOP-10 с теплоотводящей площадкой (MSE). Аналогов с той же '
                       'цоколёвкой нет; LT3042EMSE#TRPBF — то же на катушке.', 'LT3042EMSE', ''),
    'TPD4E05U06DQAR': ('Защита ESD TPD4E05U06, корпус USON-10 (DQA). Только этот номер — разводка проходит сквозь корпус.',
                       'TPD4E05U06', ''),
    'TPS61040DBVR': ('Повышающий преобразователь TPS61040, SOT-23-5 (DBV); TPS61040DBVT — то же на малой катушке.',
                     'TPS61040', ''),
    'TPS7A2033PDBVR': ('Стабилизатор 3,3 В TPS7A2033, SOT-23-5 (DBV); вывод 4 — не подключён.', 'TPS7A2033', ''),
    'BLM21PG221SN1D': ('Ферритовый фильтр 0805, 220 Ом на 100 МГц, ток не менее 2 А.', 'BLM21PG221SN1D', ''),
    'B5819W-TP': ('Диод Шоттки 1 А, 40 В, SOD-123 (B5819W).', 'B5819W', ''),
    'LQH32CN100K53L': ('Дроссель 10 мкГн, корпус 1210 (3,2 × 2,5 мм), ток не менее 300 мА, сопротивление не более 0,3 Ом.',
                       'LQH32CN100K53L', ''),
    'VLS3015ET-100M': ('Дроссель 10 мкГн экранированный 3 × 3 × 1,5 мм, ток насыщения не менее 0,6 А, сопротивление не '
                       'более 0,3 Ом.', 'VLS3015ET-100M',
                       'VLS3015ET-100M не рекомендован для новых разработок: преемник TDK VLS3015CX-100M-1; '
                       'точно под посадку на плате — Taiyo Yuden NR3015T100M'),
    'KT-0603Y': ('Светодиод 0603 жёлтый (любой, прямой ток 2–20 мА).', 'светодиод 0603 жёлтый', ''),
    'KT-0603G': ('Светодиод 0603 зелёный (любой, прямой ток 2–20 мА).', 'светодиод 0603 зелёный', ''),
    'KT-0603R': ('Светодиод 0603 красный (любой, прямой ток 2–20 мА).', 'светодиод 0603 красный', ''),
}
CONN = {   # соединители: по названию
    'вилка IDC': ('Вилка IDC 2 × 10, шаг 2,54, прямая, с ключом, БЕЗ защёлок (BH-20, DS1013-20S); ширина корпуса '
                  'не более 34 мм.', 'DS1013-20S', ''),
    'гнездо PBS-22': ('Гнездо однорядное 1 × 22, шаг 2,54, прямое (PBS-22) — под плату отладки ESP32-S3; высота ~8,5 мм.',
                      'PBS-22', ''),
    'штыри 1×2': ('Штыревой разъём 1 × 2, шаг 2,54, прямой (PLS-2).', 'PLS-2', ''),
}


def spec(row):
    typ, val, fp, mpn = row['Тип'], row['Номинал'], row['Посадочное место'], row['MPN / аналог']
    key = mpn.split(' (')[0].strip()
    if key in SPECIAL:
        return SPECIAL[key]
    for k, v in CONN.items():
        if mpn.startswith(k):
            return v
    sz = size_of('_' + fp + '_')
    par = re.search(r'\((.*)\)', mpn)
    par = par.group(1) if par else ''
    if typ == 'Резистор':
        tol = '0,1 %, ТКС ≤ 25 ppm' if key.startswith('RT') else ('перемычка' if val in ('0R',) else
                                                                  ('5 %' if 'JR' in key else '1 %'))
        if val == '0R':
            return ('Перемычка 0 Ом, %s.' % sz, key, 'любая 0 Ом нужного типоразмера')
        return ('Резистор %s, %s, %s.' % (sz, val_ru(val.replace(' 0.1%', '')), tol), key,
                'любой %s %s ±%s' % (sz, val_ru(val.replace(' 0.1%', '')), tol.split(',')[0]))
    if typ == 'Конденсатор':
        diel = 'C0G (NP0)' if 'C0G' in par else ('X7R' if 'X7R' in par else ('X5R' if 'X5R' in par else ''))
        tol = ', ±1 %' if '1 %' in par else ''
        volt = re.search(r'(\d+(?:,\d+)?) В', par)
        volt = volt.group(1) if volt else ''
        need = 'Конденсатор керамический %s, %s, %s%s, не менее %s В.' % (sz, val_ru(val), diel, tol, volt)
        alt = 'любой %s %s %s%s ≥ %s В' % (sz, val_ru(val), diel, tol, volt)
        if diel == 'C0G (NP0)' and tol:
            need += ' Только C0G/NP0 ±1 % (входной фильтр — согласование каналов).'
        return (need, key, alt)
    return ('%s %s' % (typ, val), key, '')


rows = list(csv.DictReader(open(os.path.join(HW, 'out', 'eeg_ads1299_bom.csv'), encoding='utf-8-sig'), delimiter=';'))

wb = Workbook()
ws = wb.active
ws.title = 'Закупка ChipDip'
AR = 'Arial'
f9, f9b = Font(name=AR, size=9), Font(name=AR, size=9, bold=True)
f_head = Font(name=AR, size=9, bold=True, color='FFFFFF')
f_in = Font(name=AR, size=9, color='0000FF')
f_link = Font(name=AR, size=9, color='0563C1', underline='single')
f_note = Font(name=AR, size=8, italic=True, color='555555')
fill_head = PatternFill('solid', fgColor='2F5D50')
fill_in = PatternFill('solid', fgColor='FFFF00')
fill_st2 = PatternFill('solid', fgColor='EEF3F8')
fill_tot = PatternFill('solid', fgColor='E8E8E8')
thin = Side(style='thin', color='B0B0B0')
box = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical='top')
center = Alignment(horizontal='center', vertical='top', wrap_text=True)

ws['A1'] = 'Закупка на ChipDip — плата усилителя биопотенциалов ЭЭГ/ЭМГ, 4 × ADS1299, %s мм' % SIZE.replace('x', ' × ')
ws['A1'].font = Font(name=AR, size=12, bold=True)
ws['A2'] = ('Как заполнять: по ссылке «поиск» найти товар, подходящий под «Требования»; ссылку на карточку ChipDip — в столбец L, '
            'цену за штуку в рублях — в M (с учётом цены от нужного количества). Жёлтые ячейки — ввод, остальное считается само. '
            'Пример заполнения L и M: https://www.chipdip.ru/product/… и 12,50.')
ws['A2'].font = f_note
ws['A3'] = 'Количество плат:'
ws['A3'].font = f9b
ws['D3'] = 1
ws['A4'] = 'Покупать этап 2 (каналы 17–32)?'
ws['A4'].font = f9b
ws['D4'] = 'нет'
for c in ('D3', 'D4'):
    ws[c].font = Font(name=AR, size=10, bold=True, color='0000FF')
    ws[c].fill = fill_in
    ws[c].alignment = Alignment(horizontal='center')
dv = DataValidation(type='list', formula1='"да,нет"', allow_blank=False)
ws.add_data_validation(dv)
dv.add('D4')
ws['D4'].comment = Comment('«да» — в «К покупке» добавляются элементы этапа 2 (U3, U4, J3, J4 и их обвязка).', 'Claude')
ws['E3'] = 'Запас на мелкие резисторы и конденсаторы, шт на позицию:'
ws['E3'].font = f9b
ws['H3'] = 2
ws['H3'].font = Font(name=AR, size=10, bold=True, color='0000FF')
ws['H3'].fill = fill_in
ws['H3'].alignment = Alignment(horizontal='center')
ws['H3'].comment = Comment('Добавляется к количеству резисторов и конденсаторов 0603/0805 (теряются при монтаже). 0 — без запаса.',
                           'Claude')

HEAD = ['№', 'Позиция', 'Требования (для подбора аналога)', 'Номер детали (основной)', 'Допустимая замена',
        'Этап 1, шт', 'Этап 2, шт', 'Запас, шт', 'К покупке, шт', 'Обозначения на плате', 'Поиск ChipDip',
        'ChipDip: ссылка на выбранный товар', 'Цена ChipDip, ₽/шт', 'Сумма, ₽', 'Примечание']
WID = [4, 16, 44, 22, 32, 7, 7, 7, 8, 22, 9, 30, 10, 11, 30]
R0 = 6
for j, (h, w) in enumerate(zip(HEAD, WID), 1):
    c = ws.cell(row=R0, column=j, value=h)
    c.font, c.fill, c.border = f_head, fill_head, box
    c.alignment = Alignment(wrap_text=True, horizontal='center', vertical='center')
    ws.column_dimensions[get_column_letter(j)].width = w
ws.row_dimensions[R0].height = 30


def put_row(r, n, pos, need, mpn, alt, q1, q2, small, refs, search, note, st2_only):
    vals = [n, pos, need, mpn, alt, q1, q2, '=$H$3' if small else 0,
            '=F{r}*$D$3+IF($D$4="да",G{r}*$D$3,0)+IF(F{r}+IF($D$4="да",G{r},0)>0,H{r},0)'.format(r=r),
            refs, 'поиск', None, None, '=IF(M{r}="","",I{r}*M{r})'.format(r=r), note]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v)
        c.font, c.border = f9, box
        c.alignment = center if j in (1, 6, 7, 8, 9, 11) else wrap
        if j in (6, 7, 8, 9):
            c.number_format = '0;-0;"-"'
        if j in (12, 13):
            c.fill = fill_in
            c.font = f_in
        if j in (13, 14):
            c.number_format = '#,##0.00 "₽";-#,##0.00 "₽";""'
    lk = ws.cell(row=r, column=11)
    lk.hyperlink = 'https://www.chipdip.ru/search?searchtext=' + quote(search)
    lk.font = f_link
    if st2_only:
        for j in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14, 15):
            ws.cell(row=r, column=j).fill = fill_st2


r = R0
for i, row in enumerate(rows, 1):
    r += 1
    need, search, alt = spec(row)
    refs = [x.strip() for x in row['Позиционные обозначения'].split(',') if x.strip()]
    q1 = int(row['Этап 1, шт'] or 0)
    q2 = int(row['Этап 2 (допайка), шт'] or 0)
    small = row['Тип'] in ('Резистор', 'Конденсатор')
    pos = '%s %s' % (row['Тип'], val_ru(row['Номинал']) if row['Тип'] in ('Резистор', 'Конденсатор', 'Дроссель') else row['Номинал'])
    if row['Номинал'] == '2.048MHz':
        pos = 'Генератор 2,048 МГц'
    elif row['Тип'] == 'Соединитель':
        pos = 'Разъём: ' + row['Номинал']
    note = row['Примечание'] if row['Тип'] == 'Микросхема' else ''
    put_row(r, i, pos, need, row['MPN / аналог'].split(' (')[0] if row['Тип'] != 'Соединитель' else row['MPN / аналог'],
            alt, q1, q2, small, ranges(refs), search, note, q1 == 0)
RL = r
# покупное, не на плате
r += 1
ws.cell(row=r, column=2, value='Покупное, не паяется на плату').font = f9b
r += 1
RD = r
put_row(r, '', 'Плата отладки ESP32-S3', 'ESP32-S3-DevKitC-1 N16R8 (клон с двумя USB-C), ряды выводов через 25,4 мм — '
        'проверить по фото/чертежу продавца; распиновка как у оригинала DevKitC-1.', 'ESP32-S3-DevKitC-1 N16R8', '',
        1, 0, False, 'в гнёзда J5, J6', 'ESP32-S3-DevKitC-1', 'одна на плату', False)
RE = r
# итоги
r += 2
RT = r
ws.cell(row=RT, column=2, value='Итого по плате').font = f9b
ws.cell(row=RT, column=14, value='=SUM(N%d:N%d)' % (R0 + 1, RL))
ws.cell(row=RT + 1, column=2, value='Итого с покупным').font = f9b
ws.cell(row=RT + 1, column=14, value='=N%d+SUM(N%d:N%d)' % (RT, RD, RE))
ws.cell(row=RT + 2, column=2, value='Не найдено (нет цены), позиций').font = f9b
ws.cell(row=RT + 2, column=14, value='=SUMPRODUCT((I%d:I%d>0)*(M%d:M%d=""))' % (R0 + 1, RE, R0 + 1, RE))
for rr in (RT, RT + 1, RT + 2):
    for j in range(1, len(HEAD) + 1):
        ws.cell(row=rr, column=j).fill = fill_tot
        ws.cell(row=rr, column=j).border = box
    ws.cell(row=rr, column=14).font = f9b
    ws.cell(row=rr, column=14).number_format = '#,##0.00 "₽"' if rr < RT + 2 else '0'
    ws.cell(row=rr, column=14).alignment = Alignment(horizontal='right')
ws.cell(row=RT + 3, column=2, value=('«Итого» учитывает только строки с ценой; «Не найдено» — сколько нужных позиций ещё без цены. '
                                    'Голубые строки — только этап 2. Ответные кабельные розетки IDC-20 и шлейф к электродам '
                                    'в перечень не входят. Собрано %s.' % TODAY)).font = f_note

ws.freeze_panes = ws.cell(row=R0 + 1, column=3)
ws.auto_filter.ref = 'A%d:%s%d' % (R0, get_column_letter(len(HEAD)), RL)
ws.sheet_view.zoomScale = 90
ws.page_setup.orientation = 'landscape'
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
print(OUT, '| позиций', len(rows), '| данные строк %d–%d, покупное %d, итоги %d–%d' % (R0 + 1, RL, RD, RT, RT + 2))
