# -*- coding: utf-8 -*-
r"""Архив для производства (без чертежей): фотошаблоны и сверловка для Резонита, координаты установки, перечень в Excel.
-> C:\WORK\eeg\Производство_157x110\  и  C:\WORK\eeg\Производство_157x110.zip
Запуск (после build.sh и build_pcb.sh): python -I gen/make_fab.py"""
import csv
import datetime
import os
import re
import shutil
import subprocess
import sys
import zipfile

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import design                                                # noqa: E402

KC = r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
PCB = os.path.join(HW, 'eeg_ads1299.kicad_pcb')
_m = re.search(r'\(gr_rect\s*\(start 0 0\)\s*\(end ([\d.]+) ([\d.]+)\)', open(PCB, encoding='utf-8').read())
BW, BH = float(_m.group(1)), float(_m.group(2))             # контур платы (Edge.Cuts), мм
SIZE = '%gx%g' % (round(BW), round(BH))
OUT = os.path.normpath(os.path.join(HW, '..', 'Производство_%s' % SIZE))
TODAY = datetime.date.today().strftime('%d.%m.%Y')
problems = []


def run(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        problems.append(' '.join(args[1:4]) + ': ' + (r.stderr or r.stdout)[-300:])


def write(path, text):
    with open(path, 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write(text.strip('\n') + '\n')


if os.path.isdir(OUT):
    shutil.rmtree(OUT)
G = os.path.join(OUT, 'Gerber')
M = os.path.join(OUT, 'Монтаж')
os.makedirs(G)
os.makedirs(M)

# ---------------------------------------------------------------- фотошаблоны, сверловка
LAYERS = 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'
run([KC, 'pcb', 'export', 'gerbers', '-o', G + os.sep, '--layers', LAYERS, '--subtract-soldermask', PCB])
run([KC, 'pcb', 'export', 'drill', '-o', G + os.sep, '--format', 'excellon', '--excellon-units', 'mm',
     '--excellon-separate-th', PCB])
for f in os.listdir(G):                       # задание Gerber со структурой-заглушкой KiCad — не выдавать (структура — README);
    if f.endswith('.gbrjob') or 'B_Silkscreen' in f or 'B_Paste' in f:   # низ без маркировки и пасты — пустые файлы
        os.remove(os.path.join(G, f))             # (в маркировке низа только вырезы маски) завод примет за двустороннюю
gfiles = sorted(os.listdir(G))
ZIP_G = 'eeg_ads1299_%s_gerber_drill.zip' % SIZE
with zipfile.ZipFile(os.path.join(OUT, ZIP_G), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in gfiles:
        if not f.endswith('.pdf'):
            z.write(os.path.join(G, f), f)

# ---------------------------------------------------------------- координаты установки
run([KC, 'pcb', 'export', 'pos', '-o', os.path.join(M, 'Координаты_этап1.csv'), '--format', 'csv', '--units', 'mm',
     '--side', 'front', '--exclude-dnp', '--use-drill-file-origin', PCB])
run([KC, 'pcb', 'export', 'pos', '-o', os.path.join(M, 'Координаты_все.csv'), '--format', 'csv', '--units', 'mm',
     '--side', 'front', '--use-drill-file-origin', PCB])

# ---------------------------------------------------------------- этап установки каждого обозначения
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
    """C101, C102, C105 … -> «C101, C102, C105» с диапазонами для подряд идущих номеров: C101–C104"""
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


def price(s):
    m = re.search(r'\$\s*([\d\s]+(?:[.,]\d+)?)', s or '')
    return float(m.group(1).replace(' ', '').replace(',', '.')) if m else None


# ---------------------------------------------------------------- перечень в Excel
rows = list(csv.reader(open(os.path.join(HW, 'out', 'eeg_ads1299_bom.csv'), encoding='utf-8-sig'), delimiter=';'))
hdr, body = rows[0], rows[1:]
col = {h: i for i, h in enumerate(hdr)}
wb = Workbook()
ws = wb.active
ws.title = 'Перечень'
ARIAL = 'Arial'
f_norm = Font(name=ARIAL, size=9)
f_bold = Font(name=ARIAL, size=9, bold=True)
f_head = Font(name=ARIAL, size=9, bold=True, color='FFFFFF')
f_title = Font(name=ARIAL, size=12, bold=True)
f_input = Font(name=ARIAL, size=10, bold=True, color='0000FF')
f_note = Font(name=ARIAL, size=8, italic=True, color='555555')
fill_head = PatternFill('solid', fgColor='2F5D50')
fill_input = PatternFill('solid', fgColor='FFFF00')
fill_st2 = PatternFill('solid', fgColor='EEF3F8')
fill_tot = PatternFill('solid', fgColor='E8E8E8')
thin = Side(style='thin', color='B0B0B0')
box = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical='top')
center = Alignment(horizontal='center', vertical='top')

ws['A1'] = 'Перечень элементов — плата усилителя биопотенциалов ЭЭГ/ЭМГ, 4 × ADS1299, %s мм' % SIZE.replace('x', ' × ')
ws['A1'].font = f_title
ws['A2'] = ('Этап 1 — каналы 1–16 (ADS1299 №1, №2); этап 2 — допайка каналов 17–32 (№3, №4). Количества — на одну плату. '
            'Плата отладки ESP32-S3-DevKitC-1 (клон) покупается отдельно и вставляется в гнёзда J5, J6.')
ws['A2'].font = f_note
ws['A3'] = 'Количество плат:'
ws['A3'].font = f_bold
ws['C3'] = 1
ws['C3'].font = f_input
ws['C3'].fill = fill_input
ws['C3'].alignment = Alignment(horizontal='center')
ws['C3'].comment = Comment('Ввод: сколько плат собирать. Столбцы «К заказу» и «Сумма» пересчитываются.', 'Claude')
ws['D3'] = ('← жёлтая ячейка — ввод. Цены — каталог LCSC на 27.10.2026, за 1 шт. при наименьшей партии; пустая цена — '
            'в каталоге не найдено, уточнить у поставщика (резисторы, конденсаторы, разъёмы, светодиоды).')
ws['D3'].font = f_note

HEAD = ['№', 'Тип', 'Номинал', 'Корпус / посадочное место', 'MPN / аналог', 'Этап 1, шт', 'Этап 2, шт',
        'Не уст., шт', 'Обозначения — этап 1', 'Обозначения — этап 2 и не уст.', 'LCSC', 'Наличие LCSC 27.10.2026',
        'Цена LCSC, $/шт', 'К заказу этап 1, шт', 'Сумма этап 1, $', 'К заказу этап 2, шт', 'Сумма этап 2, $',
        'Примечание']
WID = [4, 12, 14, 26, 30, 7, 7, 7, 30, 30, 10, 22, 9, 9, 10, 9, 10, 46]
R0 = 5
for j, (h, wdt) in enumerate(zip(HEAD, WID), 1):
    c = ws.cell(row=R0, column=j, value=h)
    c.font = f_head
    c.fill = fill_head
    c.alignment = Alignment(wrap_text=True, horizontal='center', vertical='center')
    c.border = box
    ws.column_dimensions[get_column_letter(j)].width = wdt
ws.row_dimensions[R0].height = 30

r = R0
for i, row in enumerate(body, 1):
    r += 1
    refs = [x.strip() for x in row[col['Позиционные обозначения']].split(',') if x.strip()]
    r1 = [x for x in refs if STAGE.get(x, 1) == 1]
    r2 = [x for x in refs if STAGE.get(x, 1) != 1]
    pr_txt = row[col['Цена LCSC']]
    pv = price(pr_txt)
    note = row[col['Примечание']]
    if pr_txt and pv is not None and '(' in pr_txt:
        note = (pr_txt[pr_txt.index('('):] + '; ' + note).strip('; ')
    lcsc = row[col['LCSC']] if row[col['LCSC']] not in ('—', '') else ''
    vals = [i, row[col['Тип']], row[col['Номинал']], row[col['Посадочное место']], row[col['MPN / аналог']],
            int(row[col['Этап 1, шт']] or 0), int(row[col['Этап 2 (допайка), шт']] or 0),
            int(row[col['Не устанавливается, шт']] or 0), ranges(r1), ranges(r2), lcsc,
            row[col['Наличие LCSC 27.10.2026']], pv,
            '=F%d*$C$3' % r, '=IF(M%d="","",N%d*M%d)' % (r, r, r),
            '=G%d*$C$3' % r, '=IF(M%d="","",P%d*M%d)' % (r, r, r), note]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_norm
        c.border = box
        c.alignment = center if j in (1, 6, 7, 8, 11, 14, 16) else wrap
        if j == 13 and v is not None:
            c.font = Font(name=ARIAL, size=9, color='0000FF')      # введённое значение (из каталога)
        if j in (13, 15, 17):
            c.number_format = '$#,##0.00;-$#,##0.00;"-"'
        if j in (6, 7, 8, 14, 16):
            c.number_format = '0;-0;"-"'
    if int(row[col['Этап 1, шт']] or 0) == 0:
        for j in range(1, len(HEAD) + 1):
            ws.cell(row=r, column=j).fill = fill_st2
RL = r
rt = RL + 1
ws.cell(row=rt, column=2, value='Итого').font = f_bold
for j, letter in ((6, 'F'), (7, 'G'), (8, 'H'), (14, 'N'), (15, 'O'), (16, 'P'), (17, 'Q')):
    c = ws.cell(row=rt, column=j, value='=SUM(%s%d:%s%d)' % (letter, R0 + 1, letter, RL))
    c.font = f_bold
    c.number_format = '$#,##0.00' if letter in ('O', 'Q') else '0'
    c.alignment = Alignment(horizontal='center')
for j in range(1, len(HEAD) + 1):
    ws.cell(row=rt, column=j).fill = fill_tot
    ws.cell(row=rt, column=j).border = box
ws.cell(row=rt + 1, column=2, value=('Сумма — только по позициям с ценой LCSC (микросхемы, дроссели, диод); пассивные, '
                                     'разъёмы и светодиоды в сумму не входят. Строки с голубой заливкой — только этап 2.')).font = f_note
ws.cell(row=rt + 2, column=2, value='Источник: gen/design.py → gen/make_bom.py (цены и наличие — каталог LCSC, 27.10.2026). '
                                    'Собрано %s.' % TODAY).font = f_note
ws.freeze_panes = ws.cell(row=R0 + 1, column=3)
ws.auto_filter.ref = 'A%d:%s%d' % (R0, get_column_letter(len(HEAD)), RL)
ws.sheet_view.zoomScale = 90
ws.page_setup.orientation = 'landscape'
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.calculation.fullCalcOnLoad = True
XLSX = os.path.join(OUT, 'Перечень_ЭЭГ_ADS1299_%s.xlsx' % SIZE)
wb.save(XLSX)

# ---------------------------------------------------------------- README
n1 = sum(1 for v in STAGE.values() if v == 1)
n2 = sum(1 for v in STAGE.values() if v == 2)
gl = []
for f in gfiles:
    what = {'F_Cu': 'слой 1 — верхний, элементы и входы', 'In1_Cu': 'слой 2 — внутренний, сплошная земля',
            'In2_Cu': 'слой 3 — внутренний, питание AVDD/DVDD и земля', 'B_Cu': 'слой 4 — нижний, цифровые цепи',
            'F_Mask': 'маска верх', 'B_Mask': 'маска низ', 'F_Silkscreen': 'маркировка верх',
            'B_Silkscreen': 'маркировка низ (пустой)', 'F_Paste': 'трафарет пасты верх', 'B_Paste': 'трафарет низ (пустой)',
            'Edge_Cuts': 'контур платы'}
    s = next((v for k, v in what.items() if k in f), '')
    if f.endswith('.drl'):
        s = 'сверловка, ' + ('металлизированные' if '-PTH' in f else 'неметаллизированные') + ' отверстия (Excellon, мм)'
    elif f.endswith('.pdf'):
        s = 'карта сверловки'
    elif f.endswith('.gbrjob'):
        s = 'задание (Gerber job)'
    gl.append('  %-42s %s' % (f, s))
write(os.path.join(OUT, 'README.txt'), '''
Плата усилителя биопотенциалов ЭЭГ/ЭМГ, 4 × ADS1299 — файлы для производства (%(date)s)

Изготовление платы (Резонит): загрузить ТОЛЬКО %(zip)s — в нём каждый слой один раз
  (не весь этот архив и не папку Gerber вместе с zip: завод увидит каждый слой дважды — «более 1 слоя …»).
  Слоёв в zip 9 + 2 сверловки: медь 1–4, маски, маркировка верха, трафарет пасты верха, контур; низ без маркировки
  и пасты — их файлов нет. Порядок слоёв записан в самих файлах: F.Cu = L1, In1.Cu = L2, In2.Cu = L3, B.Cu = L4.
  Размер ............... %(w)s × %(h)s мм, прямоугольник
  Слоёв ................ 4: F.Cu – In1.Cu – In2.Cu – B.Cu, толщина 1,6 мм, FR4 (Tg не ниже 135 °C)
  Структура ............ тонкий препрег (~0,2 мм) между слоями 1–2 и 3–4, ядро между 2–3 — согласовать с заводом
                         при заказе (важно: земля In1 близко под верхним слоем, In2 — близко над нижним)
  Медь ................. внутренние 35 мкм, наружные 18 мкм + металлизация
  Дорожка/зазор ........ не менее 0,15 / 0,15 мм (4 класс)
  Переходные ........... отверстие 0,3 мм / площадка 0,6 мм, закрыты маской с двух сторон
  Отверстия выводов .... 1,0 мм металлизированные, выводы земли — с термобарьерами; крепёжные 5 × 3,2 мм без металлизации
  Покрытие ............. иммерсионное золото (шаг TQFP-64 0,5 мм, LGA-14)
  Маска / маркировка ... зелёная с двух сторон / белая, только верх: шрифт 1,0 мм, линия 0,15 мм
  Электроконтроль ...... 100 %%
  DRC KiCad: 0 ошибок, 0 предупреждений; сверка со схемой — без расхождений.

Монтаж (все элементы сверху):
  Перечень_ЭЭГ_ADS1299_%(size)s.xlsx — перечень с количествами по этапам, обозначениями, LCSC и ценами
  Перечень_для_ChipDip.xlsx — закупка: требования для подбора аналога, поиск ChipDip, ячейки цен, итог
  Перечень_для_ChipDip_проверка.xlsx — корзина ChipDip от 28.10.2026, сверенная с перечнем: вердикт по каждой
      позиции (ЗАМЕНИТЬ / ДОПУСТИМО / СРОК / OK), ссылки на товары, итог
  Монтаж\\Координаты_этап1.csv — этап 1, каналы 1–16 (%(n1)d элементов)
  Монтаж\\Координаты_все.csv    — все места, включая этап 2 (%(n2)d элементов допайки)
  Начало координат — левый нижний угол платы (X вправо, Y вверх, значения положительные); мм;
  поворот — градусы против часовой стрелки.
  После пайки отмыть флюс: входы ADS1299 высокоомные. Плату отладки ESP32-S3 не паять — гнёзда J5, J6.

Зачем 4 слоя:
  1. Слой 2 — сплошная земля в 0,2 мм под верхним слоем: у каждой дорожки обратный ток идёт прямо под ней,
     петли минимальные — меньше наводки 50 Гц и перекрёстных помех на входы с сигналом в микровольты.
  2. Цифровые линии (SPI, такт) — на нижнем слое, входы — на верхнем; между ними два сплошных слоя меди,
     они экранируют входы от фронтов цифры.
  3. Питание AVDD — сплошной слоем под аналоговой зоной: каждый вывод и конденсатор развязки — коротким переходным,
     без длинных дорожек питания между входами.
  4. Четыре микросхемы на общей шине требуют пересечений; на 2 слоях это ~100 перемычек и разрезанная земля.
  5. Без сплошных слоёв плата была бы крупнее; 157 × 110 мм — за счёт них.

Файлы Gerber:
%(gl)s
'''.strip() % dict(date=TODAY, zip=ZIP_G, w=('%.1f' % BW).replace('.', ','), h=('%.1f' % BH).replace('.', ','),
                   size=SIZE, n1=n1, n2=n2, gl='\n'.join(gl)))

# ---------------------------------------------------------------- перечень для закупки на ChipDip
r_ = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'make_bom_chipdip.py')], capture_output=True, text=True,
                    encoding='utf-8', errors='replace')
if r_.returncode != 0:
    problems.append('make_bom_chipdip: ' + (r_.stderr or r_.stdout)[-300:])

# ---------------------------------------------------------------- проверка корзины ChipDip (если выгрузка корзины есть)
CART = os.path.normpath(os.path.join(HW, '..', 'docs', 'ChipDip_корзина_28.10.2026.csv'))
if os.path.isfile(CART):
    r_ = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'check_chipdip_cart.py'), CART], capture_output=True,
                        text=True, encoding='utf-8', errors='replace')
    if r_.returncode != 0:
        problems.append('check_chipdip_cart: ' + (r_.stderr or r_.stdout)[-300:])

# ---------------------------------------------------------------- общий архив
ZIP_ALL = OUT + '.zip'
with zipfile.ZipFile(ZIP_ALL, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if os.path.basename(root) == 'Gerber':    # фотошаблоны — один раз, во вложенном zip для завода (иначе дубли слоёв)
            continue
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.join(os.path.basename(OUT), os.path.relpath(full, OUT)))
print('папка:', OUT)
print('архив:', ZIP_ALL, '%.0f КБ' % (os.path.getsize(ZIP_ALL) / 1024))
print('перечень:', XLSX, 'строк', len(body), 'этап 1 позиций', n1, 'этап 2', n2)
print('проблем:', len(problems))
for p in problems:
    print('  ', p)
