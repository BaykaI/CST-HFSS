# -*- coding: utf-8 -*-
r"""Проверка корзины ChipDip (выгрузка CSV) против перечня закупки: ссылки на выбранные товары (поиск по номенклатурному
номеру ChipDip), цены, количество в корзине, вердикт по каждой позиции, итог.
Вход: Перечень_для_ChipDip.xlsx (make_bom_chipdip.py) + CSV корзины. Выход: Перечень_для_ChipDip_проверка.xlsx.
Запуск: python -I gen/check_chipdip_cart.py <корзина.csv>"""
import csv
import os
import re
import sys

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, '..'))
PCB = os.path.join(HW, 'eeg_ads1299.kicad_pcb')
_m = re.search(r'\(gr_rect\s*\(start 0 0\)\s*\(end ([\d.]+) ([\d.]+)\)', open(PCB, encoding='utf-8').read())
SIZE = '%gx%g' % (round(float(_m.group(1))), round(float(_m.group(2))))
DIR = os.path.normpath(os.path.join(HW, '..', 'Производство_%s' % SIZE))
SRC = os.path.join(DIR, 'Перечень_для_ChipDip.xlsx')
OUT = os.path.join(DIR, 'Перечень_для_ChipDip_проверка.xlsx')

cart = [r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'), delimiter=';') if r['Номенклатурный номер']]
CART = {r['Номенклатурный номер']: r


        for r in cart}


def num(s):
    return float(str(s).replace(',', '.').replace('\xa0', '').replace(' ', '') or 0)


# номер детали в перечне (начало строки) -> номенклатурный номер ChipDip в корзине; вердикт проверки
MAP = {
    'SX3M2.048M20F30TNN': '8015840475', 'ADS1299IPAGR': '8028547080', 'LSM6DSOTR': '9000533974', 'LT3042EMSE#PBF': '8061997091',
    'TPD4E05U06DQAR': '9001599964', 'TPS61040DBVR': '9000071442', 'TPS7A2033PDBVR': '9001599996',
    'штыри 1×2': '503502725', 'вилка IDC': '22424', 'гнездо PBS-22': None,
    'LQH32CN100K53L': '8017532917', 'VLS3015ET-100M': '8062104647', 'BLM21PG221SN1D': '480239265', 'B5819W-TP': '8044781283',
    'KT-0603Y': '9000811936', 'KT-0603G': '9000811934', 'KT-0603R': '8543600867',
    'RC0805JR-070RL': '8043836057', 'RC0603FR-07100KL': '9000632023', 'RC0805FR-07100KL': '9000079538',
    'RC0603FR-0710KL': '9002022161', 'RC0603FR-071RL': '8045998246', 'RC0805FR-071RL': '9000412162', 'RC0603FR-071KL': '9000079676',
    'RC0603FR-0724KL': '9000176521', 'RC0603FR-0733RL': '9000179826', 'RC0603FR-07392KL': '8004162082', 'RC0603FR-074K7L': '9000959959',
    'RC0603FR-074K99L': '9000253003', 'RC0805FR-074K99L': '9000427355', 'RC0603FR-07470RL': '8059891699', 'RC0603FR-0747RL': '9000350302',
    'RT0603BRD0749K9L': '8008527966', 'CL10B104KB8NNNC': '9000150787', 'CL31A107MQHNNNE': '9000287922', 'CL10C103JB8NNNC': '8004084128',
    'CL21A106KAYNNNE': '8001777426', 'CL31A106KAHNNNE': '9000222754', 'CL10C102FB8NNNC': '8003776691', 'CL10B105KO8NNNC': '9000210166',
    'CL31A226KAHNNNE': '9000413179', 'CL21A475KAQNNNE': '9000695588', 'CL10C471JB8NNNC': '8001793745',
    'ESP32-S3-DevKitC-1': None,
}
BAD, WARN, LATE, OK = 'ЗАМЕНИТЬ', 'ДОПУСТИМО', 'СРОК', 'OK'
CHECK = {
    'штыри 1×2': (BAD, 'В корзине PBS2-2 — ГНЕЗДО с шагом 2,0 мм. Нужна ВИЛКА штыревая 1 × 2 с шагом 2,54 мм '
                       '(PLS-2 или отломить 2 штыря от PLS-40): посадка J8 — PinHeader 2,54.'),
    'гнездо PBS-22': (BAD, 'НЕТ В КОРЗИНЕ: 2 гнезда однорядных 1 × 22, шаг 2,54 (PBS-22) под плату отладки. '
                           'Можно 2 × PBS-40 и отрезать по 22 (одно место на резе теряется).'),
    'CL10C102FB8NNNC': (WARN, 'CL10C102JB8NNND — допуск ±5 % вместо ±1 %. Разброс RC пар входов снижает подавление синфазной '
                              'помехи 50 Гц до ~76 дБ в худшем случае (с ±1 % ~90 дБ); разбаланс сопротивлений электродов '
                              '(1 кОм ≈ 70 дБ) обычно влияет сильнее. Есть ±1 % (CL10C102FB8NNNC, Murata GRM1885C1H102FA01D) — '
                              'лучше его, нет — эти годятся.'),
    'CL10C103JB8NNNC': (WARN, 'CL10C103JA8NNNC — 25 В вместо 50 В. На C180 (обратная связь bias) не больше 5 В — годится.'),
    'RC0603FR-07470RL': (BAD, '100 ₽ за резистор (сторонний склад). Взять любой 0603 470 Ом 1 % со склада ChipDip за 2–6 ₽, '
                              'как остальные резисторы.'),
    'RC0603FR-0710KL': (LATE, 'Поставка после 11 декабря. Взять 0603 10 кОм 1 % со склада (как 1 кОм «Тайвань»).'),
    'LT3042EMSE#PBF': (LATE, 'Поставка 13 декабря. Аналогов с той же цоколёвкой нет — этот срок и определяет дату сборки.'),
    'VLS3015ET-100M': (LATE, '13 декабря. Со склада годится экранированный 10 мкГн 3 × 3 мм, ток насыщения ≥ 0,6 А, '
                             'R ≤ 0,3 Ом (Taiyo Yuden NR3015T100M — точно под посадку, TDK VLS3015CX-100M-1).'),
    'SX3M2.048M20F30TNN': (LATE, '6 декабря; та же деталь, что в схеме. Поведение вывода EN по документации не подтверждено.'),
    'LQH32CN100K53L': (LATE, '6 декабря (кратно 5). Со склада годится любой 1210 10 мкГн, ток ≥ 300 мА, R ≤ 0,3 Ом.'),
    'B5819W-TP': (LATE, '6 декабря, 20 шт. (ChipNobo). Со склада годится любой Шоттки 1 А 40 В в SOD-123 '
                        '(B5819W другого производителя, Diodes 1N5819HW).'),
    'ESP32-S3-DevKitC-1': (BAD, 'НЕТ В КОРЗИНЕ — купить отдельно (клон с двумя USB-C, ряды через 25,4 мм).'),
    'KT-0603Y': (OK, 'GNL-0603YC — 0603 жёлтый.'), 'KT-0603G': (OK, 'GNL-0603GC — 0603 зелёный.'),
    'KT-0603R': (OK, 'L-C191KRCT — 0603 красный.'),
    'RC0805JR-070RL': (OK, '0805 0 Ом.'), 'RC0603FR-07100KL': (OK, 'больше нужного — запас.'),
}
COLOR = {BAD: 'F4B6B6', WARN: 'FFE699', LATE: 'FCE4D6', OK: 'C6EFCE'}

wb = load_workbook(SRC)
ws = wb['Закупка ChipDip']
AR = 'Arial'
thin = Side(style='thin', color='B0B0B0')
box = Border(left=thin, right=thin, top=thin, bottom=thin)
f9, f9b = Font(name=AR, size=9), Font(name=AR, size=9, bold=True)
f_link = Font(name=AR, size=9, color='0563C1', underline='single')
f_head = Font(name=AR, size=9, bold=True, color='FFFFFF')
fill_head = PatternFill('solid', fgColor='2F5D50')
R0 = 6
for col, title, wdt in ((16, 'В корзине, шт', 8), (17, 'Сумма по корзине, ₽', 11), (18, 'Проверка', 9), (19, 'Комментарий проверки', 48)):
    c = ws.cell(row=R0, column=col, value=title)
    c.font, c.fill, c.border = f_head, fill_head, box
    c.alignment = Alignment(wrap_text=True, horizontal='center', vertical='center')
    ws.column_dimensions[c.column_letter].width = wdt
ws.cell(row=R0, column=12).value = 'ChipDip: выбранный товар (номенклатурный номер)'

used = set()
rows_data = []
last_data = R0
for r in range(R0 + 1, ws.max_row + 1):
    d = ws.cell(row=r, column=4).value
    if not d:
        continue
    key = next((k for k in MAP if str(d).startswith(k)), None)
    if key is None:
        continue
    last_data = max(last_data, r)
    cid = MAP[key]
    item = CART.get(cid) if cid else None
    need1 = ws.cell(row=r, column=6).value or 0
    verdict = CHECK.get(key)
    qc = 0
    if item:
        L = ws.cell(row=r, column=12, value='№ %s — %s' % (cid, item['Наименование'][:70]))
        L.hyperlink = 'https://www.chipdip.ru/search?searchtext=' + cid
        L.font = f_link
        ws.cell(row=r, column=13, value=num(item['Цена, RUB']))
        if cid not in used and need1 > 0:
            qc = int(item['Кол-во'])
            used.add(cid)
        if verdict is None:
            verdict = (OK, '' if qc or need1 == 0 else 'тот же товар — в строке выше')
        if item['Дата доставки'] and verdict[0] == OK and 'октября' not in item['Дата доставки']:
            verdict = (OK, (verdict[1] + ' ' if verdict[1] else '') + 'Доставка: %s.' % item['Дата доставки'])
    elif verdict is None:
        verdict = (OK, 'этап 2 — сейчас не покупается') if need1 == 0 else (BAD, 'нет в корзине')
    if need1 == 0 and verdict[0] == OK:
        verdict = (OK, 'этап 2 — сейчас не покупается' + ('; цена для оценки' if item else ''))
    ws.cell(row=r, column=16, value=qc if item else 0)
    ws.cell(row=r, column=17, value='=IF(M{r}="","",P{r}*M{r})'.format(r=r))
    v = ws.cell(row=r, column=18, value=verdict[0])
    ws.cell(row=r, column=19, value=verdict[1])
    for col in (16, 17, 18, 19):
        c = ws.cell(row=r, column=col)
        c.font, c.border = f9, box
        c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if col in (16, 18) else 'left')
    ws.cell(row=r, column=17).number_format = '#,##0.00 "₽";-#,##0.00 "₽";""'
    ws.cell(row=r, column=16).number_format = '0;-0;"-"'
    v.fill = PatternFill('solid', fgColor=COLOR[verdict[0]])
    v.font = f9b
    rows_data.append(r)

missing = [c for c in CART if c not in used]
# итоги по корзине — в строках итогов (ищем «Итого по плате»)
rt = next(r for r in range(1, ws.max_row + 1) if ws.cell(row=r, column=2).value == 'Итого по плате')
rd = next(r for r in range(1, ws.max_row + 1) if ws.cell(row=r, column=2).value == 'Плата отладки ESP32-S3')
ws.cell(row=rt, column=17, value='=SUM(Q%d:Q%d)' % (R0 + 1, rd - 2))
ws.cell(row=rt + 1, column=17, value='=Q%d+SUM(Q%d:Q%d)' % (rt, rd, rd))
for rr in (rt, rt + 1):
    c = ws.cell(row=rr, column=17)
    c.font = f9b
    c.number_format = '#,##0.00 "₽"'
    c.border = box
nb = sum(1 for r in rows_data if ws.cell(row=r, column=18).value == BAD)
nw = sum(1 for r in rows_data if ws.cell(row=r, column=18).value == WARN)
nl = sum(1 for r in rows_data if ws.cell(row=r, column=18).value == LATE)
ws.cell(row=rt + 2, column=17, value='заменить/добавить: %d; допустимо: %d; срок: %d' % (nb, nw, nl)).font = f9b
ws.cell(row=2, column=1).value = ('Проверка корзины ChipDip: столбцы L, M, P заполнены из выгрузки корзины; R — вердикт (ЗАМЕНИТЬ — '
                                  'не подходит или нет в корзине, ДОПУСТИМО — отступление от требований без вреда, СРОК — долгая '
                                  'поставка, OK — подходит), S — пояснение. «Сумма, ₽» (N) — по нужному количеству, «Сумма по '
                                  'корзине» (Q) — по количеству в корзине (с кратностью продажи).')
ws.auto_filter.ref = 'A%d:S%d' % (R0, last_data)
wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
s = sum(num(r['Сумма, RUB']) for r in cart)
print(OUT)
print('корзина: %d строк, %.2f ₽; не сопоставлено: %s; заменить %d, допустимо %d, срок %d' % (len(cart), s, missing, nb, nw, nl))
