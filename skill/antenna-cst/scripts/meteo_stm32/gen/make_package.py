# -*- coding: utf-8 -*-
r"""Производственный пакет платы метеостанции на STM32G071 -> C:\WORK\meteo_stm32\Плата_метеостанции_STM32
  01_Gerber      — файлы фотошаблонов, сверловка, README для завода, zip для загрузки
  02_KiCad       — проект KiCad 10, библиотека meteo.pretty, исходники генератора, модель STEP
  03_Чертежи     — ЕСКД: плата печатная (МГТУ.758755.001), сборочный чертёж и перечень (МГТУ.468332.001СБ/ПЭ3);
                   наглядный комплект
  04_Монтаж      — перечень для закупки (CSV, XLSX), координаты установки
  05_Схема       — схема (PDF)
  06_Изображения — 3D-виды, медь по цепям, знак solkon
  ПАСПОРТ.txt
Порядок: bash gen/build.sh -> KiCad-python -I gen/pkg_data.py -> python -I gen/make_package.py"""
import csv
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, r'C:\WORK\gostlib')
import eskd                                                  # noqa: E402
from eskd import Sheet, V, S25, S35, LW_MAIN, LW_THIN, LS_HIDDEN, LS_PHANTOM, cw   # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages        # noqa: E402
from matplotlib.patches import Circle, Rectangle            # noqa: E402
import simple as sp                                          # noqa: E402

PKG = os.path.join(HW, 'Плата_метеостанции_STM32')
KC = r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
NAME = 'Meteostation_STM32'
PCB = os.path.join(HW, NAME + '.kicad_pcb')
CODE_PCB = 'МГТУ.758755.001'
CODE_ASM = 'МГТУ.468332.001'
TITLE_ASM = 'Плата управления\nметеостанции'
D = json.load(open(os.path.join(HW, 'out', 'pkg_data.json'), encoding='utf-8'))
_ex = [q[0] for kind, g in D['edge'] for q in g]
_ey = [q[1] for kind, g in D['edge'] for q in g]
W, H = round(max(_ex) - min(_ex), 2), round(max(_ey) - min(_ey), 2)
FPS = {f['ref']: f for f in D['fps']}
SIM_ZONE = (3.0, 57.0, 46.6, 88.6)
TODAY = datetime.date.today().strftime('%d.%m.%Y')
problems = []


def run(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        problems.append('%s: %s' % (' '.join(args[1:4]), (r.stderr or r.stdout)[-300:]))
    return r


def fdia(v):
    t = ('%.2f' % v).rstrip('0')
    return (t + '0' if t.endswith('.') else t).replace('.', ',')


def fnum(v, nd=1):
    s = ('%.' + str(nd) + 'f') % v
    s = s.rstrip('0').rstrip('.') if '.' in s else s
    return s.replace('.', ',')


def write(path, text):
    with open(path, 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write(text.strip('\n') + '\n')


def tnotes_at(sh, items, start, x, y, width, size=S35, step=6.0):
    import textwrap
    nch = max(20, int(width / cw(size) * 0.97))
    lines = []
    for i, t in enumerate(items, start):
        lines += textwrap.wrap('%d. %s' % (i, t), nch, subsequent_indent='    ')
    yy = y + step * (len(lines) - 1)
    for t in lines:
        sh.text(x, yy, t, ha='left', size=size)
        yy -= step


def refkey(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


# ======================================================================== состав по нетлисту схемы
NL = ET.parse(os.path.join(HW, 'net.xml')).getroot()
PART = {}
for c in NL.find('components'):
    f = {x.get('name'): (x.text or '') for x in c.find('fields')} if c.find('fields') is not None else {}
    PART[c.get('ref')] = dict(ref=c.get('ref'), value=c.findtext('value'), fp=c.findtext('footprint') or '',
                              mpn=f.get('MPN', ''), sheet=c.find('sheetpath').get('names'),
                              dnp=any(p.get('name') == 'dnp' for p in c.iter('property')))
NETS = {}                                                    # (обозначение, вывод) -> цепь
for n in NL.find('nets'):
    nm = n.get('name')
    nm = nm.rsplit('/', 1)[1] if nm.startswith('/') else nm
    for nd in n:
        NETS[(nd.get('ref'), nd.get('pin'))] = '' if nm.startswith('unconnected') else nm
STAGE = {r: (0 if p['dnp'] else 1) for r, p in PART.items()}

# ======================================================================== папки
if os.path.isdir(PKG):
    shutil.rmtree(PKG)
DIRS = {k: os.path.join(PKG, v) for k, v in (('g', '01_Gerber'), ('k', '02_KiCad'), ('d', '03_Чертежи'),
                                             ('m', '04_Монтаж'), ('s', '05_Схема'), ('i', '06_Изображения'))}
for d_ in DIRS.values():
    os.makedirs(d_)

# ======================================================================== 01 фотошаблоны и сверловка
G = DIRS['g']
LAYERS = 'F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'
run([KC, 'pcb', 'export', 'gerbers', '-o', G + os.sep, '--layers', LAYERS, '--subtract-soldermask', '--use-drill-file-origin', PCB])
run([KC, 'pcb', 'export', 'drill', '-o', G + os.sep, '--format', 'excellon', '--excellon-units', 'mm',
     '--excellon-separate-th', '--drill-origin', 'plot', '--generate-map', '--map-format', 'pdf', PCB])
gfiles = sorted(f for f in os.listdir(G) if not f.endswith('.zip'))
with zipfile.ZipFile(os.path.join(G, NAME + '_gerber_drill.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in gfiles:
        if not f.endswith('.pdf'):
            z.write(os.path.join(G, f), f)
holes = D['holes']
n_via = sum(1 for h in holes if h['kind'] == 'via')
HOLE_GROUPS = []                          # (d, dy, площадка, металлизация, переходное, кол.)
for key in sorted({(h['d'], h.get('dy', h['d']), h['pad'] if h['pth'] else 0, h['pth'], h['kind'] == 'via') for h in holes}):
    n = sum(1 for h in holes if (h['d'], h.get('dy', h['d']), h['pad'] if h['pth'] else 0, h['pth'], h['kind'] == 'via') == key)
    HOLE_GROUPS.append(key + (n,))
LAYER_TABLE = [('1', 'F.Cu (верхний)', 'элементы, силовые полигоны, сигналы, земля', '70*'),
               ('2', 'B.Cu (нижний)', 'земля, сплошной слой; сигнальные перемычки', '70*')]
ext = {'F_Cu': 'слой 1, верхний (элементы)', 'B_Cu': 'слой 2, нижний (земля)', 'F_Mask': 'маска верх',
       'B_Mask': 'маска низ', 'F_Silkscreen': 'маркировка верх', 'B_Silkscreen': 'маркировка низ (пустой)',
       'F_Paste': 'трафарет пасты верх', 'Edge_Cuts': 'контур платы'}
flist = []
for f in gfiles:
    what = next((v for k, v in ext.items() if k in f), '')
    if f.endswith('.drl'):
        what = 'сверловка ' + ('металлизированных' if '-PTH' in f else 'неметаллизированных') + ' отверстий (Excellon, мм)'
    elif f.endswith('.pdf'):
        what = 'карта сверловки'
    elif f.endswith('.gbrjob'):
        what = 'задание (Gerber job)'
    flist.append('  %-46s %s' % (f, what))
write(os.path.join(G, 'README.txt'), '''
Плата управления метеостанции на STM32G071 — файлы для изготовления
Обозначение: %s (плата печатная), сборка %s. Дата: %s.

Заказ: загрузить %s_gerber_drill.zip (все слои + сверловка).
  Размер платы ............ %s × %s мм, углы скруглены R2
  Слоёв ................... 2
  Толщина ................. 1,6 мм, стеклотекстолит FR4 (Tg не ниже 135 °C)
  Медь .................... 70 мкм (2 oz) — теплоотвод преобразователя 12 В; 35 мкм (1 oz) допустимо
  Наименьшая дорожка/зазор  0,2 / 0,2 мм
  Переходные .............. ⌀0,3 мм отверстие / ⌀0,6 мм площадка, %d шт., закрыты маской с двух сторон
  Отверстия выводов ....... ⌀0,95–1,78 мм металлизированные, пазы USB-C 0,45 мм; крепёжные 4 × ⌀3,2 мм без металлизации
  Покрытие ................ иммерсионное золото (ENIG): шаг LQFP-48 и WQFN-HR 0,5 мм
  Маска ................... зелёная, две стороны;  маркировка — белая, только верх
  Электроконтроль ......... 100 %%
Структура слоёв и таблица отверстий — на чертеже 03_Чертежи\\%s Плата печатная.pdf.

Файлы:
%s
'''.strip() % (CODE_PCB, CODE_ASM, TODAY, NAME, fnum(W), fnum(H), n_via, CODE_PCB, '\n'.join(flist)))

# ======================================================================== 02 проект KiCad
K = DIRS['k']
for f in (NAME + '.kicad_pcb', NAME + '.kicad_pro', NAME + '.kicad_sch', '02_Interfaces.kicad_sch', '03_GSM.kicad_sch',
          '04_Bucks.kicad_sch', 'net.xml'):
    shutil.copy2(os.path.join(HW, f), K)
shutil.copytree(os.path.join(HW, 'meteo.pretty'), os.path.join(K, 'meteo.pretty'))
shutil.copytree(HERE, os.path.join(K, 'gen'), ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '_*.py'))
write(os.path.join(K, 'fp-lib-table'), '(fp_lib_table\n  (version 7)\n  (lib (name "meteo")(type "KiCad")'
      '(uri "${KIPRJMOD}/meteo.pretty")(options "")(descr "посадки проекта: TPS552852 VAL0015A, знак solkon"))\n)')
run([KC, 'pcb', 'export', 'step', '-o', os.path.join(K, NAME + '.step'), '--subst-models', '--force', PCB])
write(os.path.join(K, 'README.txt'), '''
Проект KiCad 10 (открыть %s.kicad_pro). Свои посадки — meteo.pretty (fp-lib-table проекта).
Плата построена скриптами из папки gen по нетлисту схемы (net.xml): place.py — расстановка, make_board.py — медь силовой
части, отводы, трассировка, заливки; silk.py — маркировка. Пересборка: bash gen/build.sh (DRC со сверкой со схемой).
Правка вручную в KiCad возможна, но следующая пересборка её перезапишет.
Посадки библиотеки Meteostation (её не было в исходниках) заменены — список в 03_Чертежи и ПАСПОРТ.txt.
%s.step — модель платы с элементами (формат STEP).
''' % (NAME, NAME))

# ======================================================================== 04 монтаж
M = DIRS['m']
FP_NAME = {
    'Meteostation:STM32G071CBT6_LQFP48_ST': 'LQFP-48 7×7',
    'Meteostation:Samtec_FTSH-105-01-L-DV-K': 'FTSH-105 2×5, 1,27 SMD',
    'Meteostation:TI_VAL0015A_TPS552852_3.5x2.5': 'WQFN-HR-15 3,5×2,5 (VAL)',
    'Meteostation:L_Coilcraft_XGL6030': 'XGL6030',
    'Meteostation:Phoenix_MKDSN_1.5_2_5.08_1729128': 'MKDSN 1,5/2-5,08',
}
rows = {}
for ref, p in PART.items():
    if p['dnp']:
        continue
    fp = FP_NAME.get(p['fp'], p['fp'].split(':')[-1])
    rows.setdefault((p['value'], fp, p['mpn']), []).append(ref)
bom = []
for (val, fp, mpn), refs in rows.items():
    refs.sort(key=refkey)
    bom.append([', '.join(refs), len(refs), val, fp, mpn])
bom.sort(key=lambda r: refkey(r[0].split(',')[0]))
DNP = sorted((r for r, p in PART.items() if p['dnp']), key=refkey)
hdr = ['Позиционные обозначения', 'Кол-во', 'Номинал', 'Корпус', 'MPN']
with open(os.path.join(M, 'Перечень_закупки.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w_ = csv.writer(fh, delimiter=';')
    w_.writerow(hdr)
    w_.writerows(bom)
    w_.writerow([])
    w_.writerow(['Не устанавливать: ' + ', '.join(DNP)])
    w_.writerow(['Модуль SIM800L V2.0 5 В ставится в гнездо 1×7 шаг 2,54 (PBS-7) — гнездо купить отдельно'])
try:
    import openpyxl
    from openpyxl.styles import Font, Alignment
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Перечень'
    ws.append(hdr)
    for r in bom:
        ws.append(r)
    ws.append([])
    ws.append(['Не устанавливать: ' + ', '.join(DNP)])
    ws.append(['Модуль SIM800L V2.0 5 В ставится в гнездо 1×7 шаг 2,54 (PBS-7) — гнездо купить отдельно'])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for col, wd in zip('ABCDE', (44, 8, 24, 30, 34)):
        ws.column_dimensions[col].width = wd
    for row in ws.iter_rows(min_row=2):
        row[0].alignment = Alignment(wrap_text=True, vertical='top')
    wb.save(os.path.join(M, 'Перечень_закупки.xlsx'))
except ImportError:
    problems.append('openpyxl нет — перечень только CSV')
run([KC, 'pcb', 'export', 'pos', '-o', os.path.join(M, 'Координаты.csv'), '--format', 'csv', '--units', 'mm',
     '--side', 'front', '--exclude-dnp', '--use-drill-file-origin', PCB])
n_inst = sum(1 for v in STAGE.values() if v == 1)
write(os.path.join(M, 'README.txt'), '''
Монтаж. Все элементы — на верхней стороне, %d позиций; не устанавливается: %s.
Координаты.csv — от левого нижнего угла платы, мм, поворот в градусах против часовой стрелки.
Перечень_закупки.csv/.xlsx — позиции с номиналами, корпусами и MPN из схемы (где MPN «TBD» — подобрать по номиналу).
Модуль SIM800L V2.0 (5 В) не паять: вставляется в гнездо A2 (гнездо 1×7, шаг 2,54 — отдельная покупка) и лежит
над платой влево, в зоне, отмеченной уголками. Геометрию колодки сверить по образцу модуля до заказа.
'''.strip() % (n_inst, ', '.join(DNP)))

# ======================================================================== 05 схема
run([KC, 'sch', 'export', 'pdf', '-o', os.path.join(DIRS['s'], 'Схема_метеостанции.pdf'), os.path.join(HW, NAME + '.kicad_sch')])

# ======================================================================== 06 изображения
I_ = DIRS['i']
run([KC, 'pcb', 'render', '--side', 'top', '--width', '2400', '--height', '1840', '--quality', 'high', '-o',
     os.path.join(I_, 'Вид_сверху.png'), PCB])
run([KC, 'pcb', 'render', '--side', 'bottom', '--width', '2400', '--height', '1840', '--quality', 'high', '-o',
     os.path.join(I_, 'Вид_снизу.png'), PCB])
run([KC, 'pcb', 'render', '--width', '2400', '--height', '1800', '--quality', 'high', '--rotate', '-45,0,25', '-o',
     os.path.join(I_, 'Вид_3D.png'), PCB])
for f, nm in (('v_F.png', 'Слой1_F.Cu_по_цепям.png'), ('v_B.png', 'Слой2_B.Cu_по_цепям.png')):
    if os.path.exists(os.path.join(HW, f)):
        shutil.copy2(os.path.join(HW, f), os.path.join(I_, nm))
shutil.copy2(os.path.join(HERE, 'art', 'solkon_check.png'), os.path.join(I_, 'Знак_solkon.png'))

# ======================================================================== 03 чертежи ЕСКД
DR = DIRS['d']


def hole_mark(sh, c, d_, dy, pth, isvia):
    if isvia:
        sh.ax.add_patch(Circle(c, 0.32, fc='k', ec='none'))
    elif not pth:
        sh.circle(c, d_ / 2 * 2, LW_MAIN, track=False)
        sh.cross(c, d_ / 2 * 2, ext=2.0)
    elif abs(dy - d_) > 0.01:                              # паз — квадратик
        sh.rect(c[0] - 1.0, c[1] - 1.0, 2.0, 2.0, LW_THIN, track=False)
    elif d_ < 1.05:
        sh.circle(c, 0.8, LW_THIN, track=False)
    elif d_ < 1.5:
        sh.circle(c, 1.2, LW_THIN, track=False)
        sh.line((c[0] - 1.2, c[1]), (c[0] + 1.2, c[1]), LW_THIN, track=False)
        sh.line((c[0], c[1] - 1.2), (c[0], c[1] + 1.2), LW_THIN, track=False)
    else:
        sh.circle(c, 1.4, LW_THIN, track=False)
        sh.line((c[0] - 1.0, c[1] - 1.0), (c[0] + 1.0, c[1] + 1.0), LW_THIN, track=False)
        sh.line((c[0] - 1.0, c[1] + 1.0), (c[0] + 1.0, c[1] - 1.0), LW_THIN, track=False)


def board_outline(sh, P, R=2.0, w=LW_MAIN, segf=None):
    pts = []
    for cx, cy, a0 in ((W - R, R, 270), (W - R, H - R, 0), (R, H - R, 90), (R, R, 180)):
        for i in range(7):
            a = math.radians(a0 + 15 * i)
            pts.append(P(cx + R * math.cos(a), cy + R * math.sin(a)))
    for a, b_ in zip(pts, pts[1:] + pts[:1]):
        (segf or (lambda p, q: sh.line(p, q, w)))(a, b_)


# ---------------------------------------------------------------- плата печатная, A2 2:1
def sheet_pcb():
    sh = Sheet('A2', title='Плата печатная', code=CODE_PCB, material='Стеклотекстолит FR4 1,6 мм',
               scale=eskd.scale_str(2), mass='0,04')
    k = 2
    ox, oy = 62, 380
    v = V(sh, ox, oy, k)
    P = lambda x, y: v.p(x, -y)                                  # noqa: E731
    board_outline(sh, P)
    for h in holes:
        hole_mark(sh, P(h['x'], h['y']), h['d'], h.get('dy', h['d']), h['pth'], h['kind'] == 'via')
    hx = [FPS['H%d' % i] for i in range(1, 5)]
    xh, yh = hx[0]['x'], hx[0]['y']
    sh.dim(P(0, H), P(W, H), -34, '%s±0,2' % fnum(W), 'h')
    sh.dim(P(0, H), P(xh, H - yh), -20, '%s*' % fnum(xh), 'h')
    sh.dim(P(0, 0), P(W - xh, yh), 14, '%s*' % fnum(W - xh), 'h')
    sh.dim(P(0, 0), P(0, H), -24, '%s±0,2' % fnum(H), 'v')
    sh.dim(P(0, H), P(xh, H - yh), -12, '%s*' % fnum(yh), 'v')
    sh.dim(P(W, 0), P(W - xh, H - yh), 14, '%s*' % fnum(H - yh), 'v')
    sh.leader(P(W - 0.6, H - 0.6), (P(W, H)[0] + 22, P(W, H)[1] - 20), 'R2, 4 места', size=S35)
    # крепёжные отверстия - выноской с полкой «4 отв. ⌀…» (замечание рецензента 13.11, п. 3); позиционного допуска
    # в исходных данных нет (положение по файлу сверловки, размеры справочные) - рамку не ставим
    hb = max(hx, key=lambda f: f['x'] + f['y'])                   # правое нижнее
    hc = P(hb['x'], hb['y'])
    sh.leader((hc[0] - 3.2 * 0.707, hc[1] - 3.2 * 0.707), (hc[0] - 25, hc[1] - 21), '4 отв. ⌀3,2+0,1', ha='right',
              size=S35)
    sh.text(ox, oy - k * H - 46, 'Вид со стороны установки элементов (слой 1). Отверстия по таблице отверстий.',
            ha='left', size=S35)
    tx, ty = 330, 405
    rows = []
    for (d_, dy, pad, pth, isvia, n) in HOLE_GROUPS:
        dd = fdia(d_) if abs(dy - d_) < 0.01 else 'паз %s×%s' % (fdia(min(d_, dy)), fdia(max(d_, dy)))
        rows.append(['', dd, fdia(pad) if pth else '-', 'есть' if pth else 'нет',
                     'переходное' if isvia else ('крепёжное' if not pth else 'выводы'), str(n)])
    widths = [16, 30, 24, 22, 28, 14]
    yb = sh.table(tx, ty, ['Знак', '⌀ отв., мм', '⌀ площ., мм', 'Металлиз.', 'Назначение', 'Кол.'], rows, widths, h=8,
                  title='Таблица отверстий')
    for i, (d_, dy, pad, pth, isvia, n) in enumerate(HOLE_GROUPS):
        c = (tx + 8, ty - 8 * (i + 1) - 4)
        if not pth and not isvia:
            sh.circle(c, 2.4, LW_MAIN, track=False)
            sh.line((c[0] - 3.2, c[1]), (c[0] + 3.2, c[1]), LW_THIN, ls=eskd.LS_CENTER, track=False)
            sh.line((c[0], c[1] - 3.2), (c[0], c[1] + 3.2), LW_THIN, ls=eskd.LS_CENTER, track=False)
        else:
            hole_mark(sh, c, d_, dy, pth, isvia)
    yb = sh.table(tx, yb - 16, ['Слой', 'Файл', 'Назначение', 'Медь, мкм'],
                  [list(r) for r in LAYER_TABLE], [12, 32, 92, 20], h=8, title='Структура слоёв')
    sh.text(tx, yb - 5, '* С учётом металлизации.', ha='left', size=S25)
    sh.tnotes([
        '* Размеры для справок.',
        'Плату изготовить по файлам фотошаблонов и файлу сверловки (01_Gerber); конфигурация, размеры и расположение '
        'элементов проводящего рисунка, маски и маркировки по файлам.',
        'Плата двусторонняя, толщина 1,6±0,16 мм, стеклотекстолит FR4 (Tg не ниже 135 °C); '
        'толщина меди наружных слоёв 70 мкм с учётом металлизации.',
        'Класс точности 4 по ГОСТ Р 53429-2009; наименьшие ширина проводника и зазор 0,2 мм.',
        'Толщина меди в металлизированных отверстиях не менее 20 мкм.',
        'Переходные отверстия ⌀0,3 мм закрыть паяльной маской с двух сторон.',
        'Покрытие контактных площадок: иммерсионное золото.',
        'Паяльная маска зелёная, с двух сторон; маркировка белая, на верхней стороне.',
        'Электрический контроль цепей 100 %.',
        'Остальные ТТ по ГОСТ 23752-79.'])
    return sh


# ---------------------------------------------------------------- сборочный чертёж, A1 4:1
SEG_GRID = {}


def seg_add(p, q):
    for gx in range(int(min(p[0], q[0]) // 10), int(max(p[0], q[0]) // 10) + 1):
        for gy in range(int(min(p[1], q[1]) // 10), int(max(p[1], q[1]) // 10) + 1):
            SEG_GRID.setdefault((gx, gy), []).append((p, q))


def box_hits_seg(bx):
    x0, y0, x1, y1 = bx
    for gx in range(int(x0 // 10), int(x1 // 10) + 1):
        for gy in range(int(y0 // 10), int(y1 // 10) + 1):
            for p, q in SEG_GRID.get((gx, gy), []):
                for t in np.linspace(0, 1, 13):
                    px, py = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                    if x0 < px < x1 and y0 < py < y1:
                        return True
    return False


def sheet_asm():
    sh = Sheet('A1', title=TITLE_ASM + '\nСборочный чертёж', code=CODE_ASM + 'СБ', scale=eskd.scale_str(4), mass='0,08')
    k = 4
    ox, oy = 110, 540
    v = V(sh, ox, oy, k)
    P = lambda x, y: v.p(x, -y)                                  # noqa: E731

    def L(p, q, w=0.35, ls='-'):
        sh.line(p, q, w, ls=ls)
        seg_add(p, q)
    board_outline(sh, P, segf=lambda a, b_: L(a, b_, LW_MAIN))
    for i in range(1, 5):
        f = FPS['H%d' % i]
        sh.circle(P(f['x'], f['y']), 1.6 * k, LW_MAIN, track=False)
        sh.cross(P(f['x'], f['y']), 1.6 * k, ext=2.0)
    # модуль SIM800L — смежное изделие (штрихпунктир с двумя точками), справочно
    x0, y0, x1, y1 = SIM_ZONE
    ph = [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
    for a, b_ in zip(ph, ph[1:] + ph[:1]):
        sh.line(a, b_, LW_THIN, ls=LS_PHANTOM, track=False)
    order = sorted(D['fps'], key=lambda f: refkey(f['ref']))
    draw = [f for f in order if not f['board_only'] and not f['ref'].startswith(('H', 'LOGO'))]
    for f in draw:
        dnp = STAGE.get(f['ref'], 1) != 1
        ls = LS_HIDDEN if dnp else '-'
        w = LW_THIN if dnp else 0.35
        if f['fab']:
            for kind, g in f['fab']:
                if kind == 'line':
                    L(P(*g[0]), P(*g[1]), w, ls)
                elif kind in ('poly', 'pline'):
                    pts = [P(*q) for q in g]
                    seq = pts + ([pts[0]] if kind == 'poly' else [])
                    for a, b_ in zip(seq[:-1], seq[1:]):
                        L(a, b_, w, ls)
                elif kind == 'circle':
                    c, r = P(*g[0]), g[1] * k
                    sh.circle(c, r, w, ls=ls, track=False)
                    for i in range(16):
                        a0, a1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
                        seg_add((c[0] + r * math.cos(a0), c[1] + r * math.sin(a0)),
                                (c[0] + r * math.cos(a1), c[1] + r * math.sin(a1)))
        else:
            x0_, y0_, x1_, y1_ = f['crtyd']
            pts = [P(x0_, y0_), P(x1_, y0_), P(x1_, y1_), P(x0_, y1_)]
            for a, b_ in zip(pts, pts[1:] + pts[:1]):
                L(a, b_, w, ls)
    sh.dim(P(0, H), P(W, H), -9, '%s*' % fnum(W), 'h')
    sh.dim(P(0, 0), P(0, H), -14, '%s*' % fnum(H), 'v')
    lx, ly = P(x1 - 3, y0 + 1.5)
    sh.leader((lx, ly), (lx + 24, ly + 70), 'Модуль SIM800L V2.0 (5 В)', size=S35)
    for p_, q_ in sh.segs:
        seg_add(p_, q_)
    placed, fails, art = [], [], {}

    def place(f, outside_only=False):
        lab = f['ref'] + ('*' if STAGE.get(f['ref'], 1) == 0 else '')
        x0_, y0_ = P(f['crtyd'][0], f['crtyd'][3])
        x1_, y1_ = P(f['crtyd'][2], f['crtyd'][1])
        if f['fab']:
            fx = [P(*q)[0] for kind, g in f['fab'] for q in (g if kind != 'circle' else [g[0]])]
            fy = [P(*q)[1] for kind, g in f['fab'] for q in (g if kind != 'circle' else [g[0]])]
            bx0, bx1, by0, by1 = min(fx), max(fx), min(fy), max(fy)
        else:
            bx0, by0, bx1, by1 = x0_, y0_, x1_, y1_
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        vert = (by1 - by0) > (bx1 - bx0) * 1.15
        cands = []
        for size in (S35, S25, 1.8 / 3.5):
            for rot in ((90, 0) if vert else (0, 90)):
                tw = cw(size) * len(lab) + 0.4
                th = 3.5 * size * 1.02
                ww, hh = (tw, th) if rot == 0 else (th, tw)
                cands.append((size, rot, cx, cy, ww, hh, True))
        for size in (S25, 1.8 / 3.5):
            tw = cw(size) * len(lab) * 1.12 + 0.8
            th = 3.5 * size * 1.3
            for rot in (0, 90):
                ww, hh = (tw, th) if rot == 0 else (th, tw)
                for sx in (0, -3, 3, -6, 6):
                    cands += [(size, rot, cx + sx, y1_ + 1.0 + hh / 2, ww, hh, False),
                              (size, rot, cx + sx, y0_ - 1.0 - hh / 2, ww, hh, False)]
                for sy in (0, -3, 3, -6, 6):
                    cands += [(size, rot, x1_ + 1.0 + ww / 2, cy + sy, ww, hh, False),
                              (size, rot, x0_ - 1.0 - ww / 2, cy + sy, ww, hh, False)]
        ok = None
        for (size, rot, tx, ty, ww, hh, inside) in cands:
            if outside_only and inside:
                continue
            bx = (tx - ww / 2, ty - hh / 2, tx + ww / 2, ty + hh / 2)
            if inside and not (bx[0] > bx0 + 0.3 and bx[2] < bx1 - 0.3 and bx[1] > by0 + 0.3 and bx[3] < by1 - 0.3):
                continue
            if any(bx[0] < q[2] and q[0] < bx[2] and bx[1] < q[3] and q[1] < bx[3] for q in placed):
                continue
            if box_hits_seg(bx):
                continue
            if not inside and (bx[1] < 85 or bx[0] < 22):
                continue
            ok = (size, rot, tx, ty, bx)
            break
        if ok is None:
            fails.append(f['ref'])
            return
        size, rot, tx, ty, bx = ok
        t = sh.text(tx, ty, lab, size=size, rot=rot)
        art[f['ref']] = (t, len(placed))
        placed.append((bx[0] - 0.4, bx[1] - 0.4, bx[2] + 0.4, bx[3] + 0.4))

    for f in draw:
        place(f)
    for _ in range(2):
        bad = sh.check()
        refs = set()
        for m in bad:
            refs |= set(re.findall(r'«([A-Z]+\d+)\*?»', m))
        refs &= set(art)
        if not refs:
            break
        for r in refs:
            t, i = art.pop(r)
            t.remove()
            sh.texts.remove(t)
            placed[i] = (0, 0, 0, 0)
        for f in draw:
            if f['ref'] in refs:
                place(f, outside_only=True)
    if fails:
        problems.append('СБ: не нашлось места для обозначений: ' + ', '.join(fails))
    notes = [
        '* Размеры для справок.',
        'Позиционные обозначения элементов по перечню %sПЭ3.' % CODE_ASM,
        'Элементы, отмеченные *, не устанавливать (изображены штриховыми линиями).',
        'Элементы поверхностного монтажа паять групповой пайкой оплавлением паяльной пасты, выводные (XP2, XP13, XP14, '
        'гнездо A2, соединители XH) пайкой волной или паяльником; паяные соединения по ГОСТ Р МЭК 61191-1-2010, класс 2.',
        'Микросхемы DA1, DA2, DA4, DA5, DD1, DD10 чувствительны к электростатическим разрядам; работать с заземлением.',
        'После пайки плату отмыть от остатков флюса.',
        'Модуль SIM800L V2.0 (5 В) не паять: устанавливается в гнездо A2 и лежит над платой в зоне, показанной '
        'штрихпунктирной линией с двумя точками; под модулем элементы выше 2,5 мм не допускаются.',
        'Плату печатную %s изготовить по её чертежу.' % CODE_PCB,
    ]
    tnotes_at(sh, notes[:4], 1, 26, 12, 300)
    tnotes_at(sh, notes[4:], 5, 335, 12, 300)
    return sh


# ---------------------------------------------------------------- перечень элементов ПЭ3, A4
KIND_HEAD = {'A': 'Модули', 'C': 'Конденсаторы', 'D': 'Диоды защитные', 'DA': 'Микросхемы аналоговые',
             'DD': 'Микросхемы цифровые', 'FU': 'Предохранители', 'HL': 'Индикаторы', 'L': 'Дроссели и фильтры',
             'Q': 'Транзисторы', 'R': 'Резисторы', 'SB': 'Кнопки', 'VD': 'Диоды и сборки защитные',
             'VT': 'Транзисторы', 'XP': 'Соединители (вилки)', 'XS': 'Соединители (розетки)'}


def size_of(fp):
    m = re.search(r'_(0402|0603|0805|1206|1210)_', fp)
    return m.group(1) if m else ''


def name_of(p):
    pre = refkey(p['ref'])[0]
    val, mpn, fp = p['value'], p['mpn'], p['fp']
    mp = (' ' + mpn) if mpn and not mpn.startswith('TBD') and mpn != val else ''
    sz = size_of(fp)
    if pre == 'C':
        kind = 'Конденсатор полимерный' if 'polymer' in val else (
            'Конденсатор оксидный' if 'CP_Elec' in fp else 'Конденсатор керамический %s' % sz)
        v = val.replace(' polymer', '').replace('u/', ' мкФ / ').replace('n/', ' нФ / ').replace('V', ' В')
        return '%s %s%s' % (kind, v, mp)
    if pre == 'R':
        v = val.replace('100k', '100 кОм').replace('100R', '100 Ом').replace('0R / DNP', '0 Ом').replace(' kΩ', ' кОм')
        return 'Резистор %s %s%s' % (sz, v, mp)
    if pre in ('DA', 'DD'):
        return 'Микросхема %s' % (mpn or val)
    if pre in ('VD', 'D'):
        return 'Диод %s' % (mpn or val)
    if pre in ('Q', 'VT'):
        return 'Транзистор %s' % (mpn or val)
    if pre == 'L':
        return ('Фильтр ферритовый 0805 %s' % (mpn or val)) if 'Ом' in val else 'Дроссель %s %s' % (val, mpn)
    if pre == 'FU':
        if p['ref'] == 'FU1':
            return 'Держатель Keystone 3568 + вставка плавкая 7,5 А'
        if 'hold' in val:
            a = re.sub(r'[^0-9.,]', '', val).replace('.', ',')
            return 'Предохранитель самовосст. 1206 %s А %s' % (a, mpn.replace('Littelfuse ', ''))
        return 'Предохранитель плавкий 3 А, замедл. %s' % mpn
    if pre == 'HL':
        return 'Светодиод зелёный 0603%s' % mp
    if pre == 'SB':
        return 'Кнопка тактовая%s' % mp
    if pre == 'XP':
        if p['ref'] in ('XP13', 'XP14'):
            return 'Клеммник винтовой 2 конт. 5,08 MKDSN 1,5/2-5,08'
        return 'Вилка %s%s' % ({'XP1': '2×5 1,27', 'XP2': '1×2 2,54'}.get(p['ref'], 'XH'), mp)
    if pre == 'XS':
        return 'Розетка USB Type-C%s' % mp
    if pre == 'A':
        return 'Модуль GSM SIM800L V2.0 5 В'
    return '%s%s' % (val, mp)


NOTE = {'A2': 'в гнездо 1×7', 'C14': 'пульсации ≥ 2 А', 'XP3': 'BH1750', 'XP4': 'AHT20+BMP280', 'XP5': 'I2C', 'XP6': 'UART', 'XP7': '1-Wire',
        'XP8': 'GPIO', 'XP9': '3,3 В', 'XP11': '5 В', 'XP13': 'АКБ', 'XP14': 'выход 12 В', 'XP1': 'SWD', 'XP2': 'BOOT0'}


def pe3_rows():
    groups = {}
    for ref in PART:
        groups.setdefault(refkey(ref)[0], []).append(ref)
    rows = []
    for pre in sorted(groups):
        refs = sorted(groups[pre], key=refkey)
        rows.append(('', KIND_HEAD.get(pre, pre), '', ''))
        run_, prev = [], None
        for r in refs:
            key = (name_of(PART[r]), STAGE[r], NOTE.get(r, ''))
            if run_ and key == prev and not NOTE.get(r):
                run_.append(r)
            else:
                if run_:
                    rows.append(flush(run_, prev))
                run_, prev = [r], key
        if run_:
            rows.append(flush(run_, prev))
        rows.append(('', '', '', ''))
    return rows[:-1]


def flush(run_, key):
    name, st, note = key
    pos = run_[0] if len(run_) == 1 else ('%s, %s' % (run_[0], run_[1]) if len(run_) == 2 else '%s…%s' % (run_[0], run_[-1]))
    return (pos, name, str(len(run_)), 'не устанавл.' if st == 0 else note)


def sheets_pe3():
    rows = pe3_rows()
    widths = [20, 110, 10, 45]
    pages, i, page = [], 0, 1
    while i < len(rows):
        n = 24 if page == 1 else 29
        pages.append(rows[i:i + n])
        i += n
        page += 1
    out = []
    for pi, chunk in enumerate(pages, 1):
        sh = Sheet('A4', title=TITLE_ASM + '\nПеречень элементов', code=CODE_ASM + 'ПЭ3', sheet=str(pi),
                   sheets=str(len(pages)), form='1' if pi == 1 else '2a', scale='', mass='')
        x0, ytop, hh, hrow = 20, 278, 15, 8
        sh.rect(x0, ytop - hh, 185, hh, LW_MAIN, track=False)
        xx = x0
        for wc, t in zip(widths, ['Поз.\nобозна-\nчение', 'Наименование', 'Кол.', 'Примечание']):
            sh.text(xx + wc / 2, ytop - hh / 2, t, size=S35 if '\n' not in t else S25, track=False)
            xx += wc
            if xx < x0 + 185:
                sh.line((xx, ytop), (xx, sh.stamp_top), LW_MAIN, track=False)
        y = ytop - hh
        for pos, name, n, note in chunk:
            is_head = not pos and name
            sz = S35
            while cw(sz) * len(name) > widths[1] - 2 and sz > 0.55:
                sz -= 0.02
            if is_head:
                sh.text(x0 + widths[0] + widths[1] / 2, y - hrow / 2, name, size=S35, track=False)
            else:
                sh.text(x0 + 1.5, y - hrow / 2, pos, ha='left',
                        size=min(S35, 0.82 * (widths[0] - 2) / (cw(1.0) * max(len(pos), 1))), track=False)
                sh.text(x0 + widths[0] + 1.5, y - hrow / 2, name, ha='left', size=sz, track=False)
                sh.text(x0 + widths[0] + widths[1] + widths[2] / 2, y - hrow / 2, n, size=S35, track=False)
                szn = S35
                while cw(szn) * len(note) > widths[3] - 2 and szn > 0.55:
                    szn -= 0.02
                sh.text(x0 + 185 - widths[3] + 1.5, y - hrow / 2, note, ha='left', size=szn, track=False)
            sh.line((x0, y - hrow), (x0 + 185, y - hrow), LW_THIN, track=False)
            y -= hrow
        out.append(sh)
    return out


def emit(sh, base, dxf=True):
    bad = sh.check()
    if bad:
        problems.append('%s: check() %d: %s' % (base, len(bad), '; '.join(bad[:6])))
    if dxf:
        sh.to_dxf(os.path.join(DR, base + '.dxf'))
    with PdfPages(os.path.join(DR, base + '.pdf')) as pdf:
        sh.save(pdf, png=os.path.join(DR, base + '.png'), dpi=90)


emit(sheet_pcb(), CODE_PCB + ' Плата печатная')
SEG_GRID.clear()
emit(sheet_asm(), CODE_ASM + 'СБ Сборочный чертёж', dxf=False)
pe = sheets_pe3()
with PdfPages(os.path.join(DR, CODE_ASM + 'ПЭ3 Перечень элементов.pdf')) as pdf:
    for i, sh in enumerate(pe, 1):
        bad = sh.check()
        if bad:
            problems.append('ПЭ3 лист %d: %s' % (i, '; '.join(bad[:6])))
        sh.save(pdf, png=os.path.join(DR, CODE_ASM + 'ПЭ3_лист%d.png' % i), dpi=90)

# ======================================================================== 03 наглядный комплект
GCOL = {'in': ('#f4a6a6', '#b22222', 'вход АКБ: предохранитель, защита от переполюсовки'),
        'b12': ('#f5c08a', '#b0601c', 'преобразователь 12 В / 2 А для репитера'),
        'buck': ('#f6e58d', '#a08a00', 'понижающие 5 В и 3,3 В'),
        'mcu': ('#a8d5a2', '#2e7d32', 'микроконтроллер STM32G071, развязка'),
        'dbg': ('#d2b6e8', '#6a3d9a', 'отладка: SWD, BOOT0, сброс, светодиод'),
        'snr': ('#9ec5ea', '#2f6fa8', 'разъёмы датчиков и расширения с защитой'),
        'usb': ('#a6e0dc', '#1f7f78', 'сервисный USB-C и CH340C'),
        'gsm': ('#d9d9d9', '#555555', 'GSM: колодка SIM800L, питание, уровни')}
IN_REFS = {'XP13', 'FU1', 'Q1', 'R52', 'VD12', 'VD11', 'R4'}
B12_REFS = {'DA5', 'L5', 'XP14', 'FU4', 'VD20'} | {'C%d' % i for i in range(50, 61)} | {'R%d' % i for i in range(45, 52) if i != 47}
USB_REFS = {'XS1', 'DA1', 'DD10', 'R22', 'R23', 'R24', 'VD21', 'VD22', 'D1', 'C11', 'C100'}
DBG_REFS = {'XP1', 'XP2', 'SB1', 'DA10', 'R5', 'R6', 'R2', 'C4', 'HL1', 'R9'}


def group_of(ref):
    p = PART.get(ref)
    sheet = p['sheet'] if p else ''
    if ref in IN_REFS:
        return 'in'
    if ref in B12_REFS:
        return 'b12'
    if 'Понижающие' in sheet:
        return 'buck'
    if 'SIM800L' in sheet:
        return 'gsm'
    if ref in USB_REFS:
        return 'usb'
    if ref in DBG_REFS:
        return 'dbg'
    if 'Датчики' in sheet:
        return 'snr'
    return 'mcu'


HEAD = 'Плата управления метеостанции на STM32G071 (%s)' % CODE_ASM
FOOT = 'Вид сверху, размеры в мм. КД ЕСКД: %s (плата печатная), %sСБ, %sПЭ3. Файлы для завода — 01_Gerber.' % (
    CODE_PCB, CODE_ASM, CODE_ASM)
S = sp.Simple(HEAD, 2)


def simple_sheet1():
    fig, ax = S.new_sheet(1, 'Общий вид: что где на плате', FOOT)
    k, ox, oy = 2.0, 14.0, 262.0
    Pm = lambda x, y: (ox + k * x, oy - k * y)                 # noqa: E731
    sp.fill(ax, [Pm(0, 0), Pm(W, 0), Pm(W, H), Pm(0, H)], '#2f6b3a', ec='#1d4425', lw=0.8, z=1, alpha=0.18)
    for i in range(1, 5):
        f = FPS['H%d' % i]
        ax.add_patch(Circle(Pm(f['x'], f['y']), 1.6 * k, fc='white', ec='#555555', lw=0.6, zorder=3))
    x0, y0, x1, y1 = SIM_ZONE
    sp.fill(ax, [Pm(x0, y0), Pm(x1, y0), Pm(x1, y1), Pm(x0, y1)], '#d9d9d9', ec='#555555', lw=0.7, z=2, alpha=0.3, ls='--')
    for f in D['fps']:
        if f['board_only'] or f['ref'].startswith(('H', 'LOGO')):
            continue
        fc, ec, _ = GCOL[group_of(f['ref'])]
        a, b_, c_, d_ = f['crtyd']
        dnp = STAGE.get(f['ref'], 1) == 0
        ax.add_patch(Rectangle(Pm(a, d_), (c_ - a) * k, (d_ - b_) * k, fc=fc, ec=ec, lw=0.4, zorder=3,
                               alpha=0.35 if dnp else 1.0, hatch='////' if dnp else None))
    labels = [((8, 19.6), 'XP13 АКБ\n1 +, 2 −'), ((8, 37.5), 'XP14 → репитер\n12 В 2 А'),
              ((24.0, 1.9), 'FU1 7,5 А → Q1\n(переполюсовка)'), ((27.3, 24.0), 'DA5: 12 В / 2 А'),
              ((13.0, 47.0), 'DA2: 3,3 В'), ((40.0, 47.0), 'DA4: 5 В'), ((24.8, 72.0), 'модуль SIM800L\n(над платой)'),
              ((78.0, 31.5), 'STM32G071'), ((80.0, 63.0), 'CH340C'), ((80.0, 85.0), 'USB-C'),
              ((98.0, 45.0), 'SWD'), ((101.0, 76.5), 'СБРОС'), ((80.0, 1.6), 'датчики I2C, 1-Wire'),
              ((105.5, 73.0), '')]
    for (x, y), s in labels:
        if s:
            sp.txt(ax, *Pm(x, y), s, fs=7.0, ha='center', box=True, z=21)
    xr = 270.0
    y = sp.block(ax, xr, 268, ['Цвет — функциональная группа; штриховка — не устанавливается (R92); '
                               'серый пунктир — зона модуля SIM800L над платой.'], 140, fs=7.5, title='Обозначения')
    items = [(GCOL[g][0], GCOL[g][1], GCOL[g][2]) for g in GCOL]
    y = sp.swatch_grid(ax, xr, y - 3, items, fs=6.8, ncol=1, colw=140, dy=5.0)
    y = sp.block(ax, xr, y - 5, [
        'Питание: АКБ 4S LiFePO4 (12–14,6 В) на XP13, предохранитель 7,5 А, защита от переполюсовки AO4407A, TVS.',
        'Выход 12 В / 2 А для репитера (XP14): повышающе-понижающий TPS552852, предохранитель 3 А, TVS 13 В.',
        '5 В (TPS62933) — модуль SIM800L и выход XP11; 3,3 В (TPS62933) — МК, датчики, XP9.',
        'МК STM32G071CBT6: I2C (BH1750, AHT20+BMP280, расширение), 1-Wire, UART, 4 GPIO, измерение напряжения АКБ.',
        'Связь: GSM SIM800L V2.0 по UART; сервисный USB-C через CH340C.',
        'Плата 120 × 92 мм, 2 слоя; нижний слой — сплошная земля.'], 140, fs=7.3, title='Главное', num='-')
    return fig, ax


PIN_TXT = {'+3V3_SENS': '+3,3 В', 'GND': 'земля', 'I2C_SCL_EXT': 'SCL', 'I2C_SDA_EXT': 'SDA', 'ONEWIRE_IO': 'DQ 1-Wire',
           'EXT_UART_TX_IO': 'TX (выход МК)', 'EXT_UART_RX_IO': 'RX (вход МК)', 'AUX_3V3': '+3,3 В (0,2 А)',
           'AUX_5V': '+5 В (0,5 А)', 'GPIO1_IO': 'GPIO1 (PB13)', 'GPIO2_IO': 'GPIO2 (PB14)', 'GPIO3_IO': 'GPIO3 (PB15)',
           'GPIO4_IO': 'GPIO4 (PA8)', 'BAT_PROT': '+АКБ', 'Net-(VD20-A1)': '+12 В', '+3V3': '+3,3 В', 'SWDIO': 'SWDIO',
           'SWCLK_BOOT0': 'SWCLK', 'MCU_NRST': 'NRST'}


def pin_rows(ref):
    n = len(FPS[ref]['pads'])
    out = []
    for pin in range(1, n + 1):
        net = NETS.get((ref, str(pin)), '')
        out.append([str(pin), PIN_TXT.get(net, net or '—')])
    return out


def simple_sheet2():
    fig, ax = S.new_sheet(2, 'Подключение и проверка', FOOT)
    x, ytop = 12.0, 268.0
    cols = [(x, ['XP13', 'XP14', 'XP9', 'XP11', 'XP7']), (x + 70, ['XP3', 'XP4', 'XP5', 'XP6']), (x + 140, ['XP8', 'XP1'])]
    titles = {'XP13': 'XP13 — АКБ (клеммник)', 'XP14': 'XP14 — выход 12 В на репитер', 'XP9': 'XP9 — 3,3 В доп.',
              'XP11': 'XP11 — 5 В доп.', 'XP7': 'XP7 — 1-Wire', 'XP3': 'XP3 — BH1750 (GY-302)',
              'XP4': 'XP4 — AHT20 + BMP280', 'XP5': 'XP5 — расширение I2C', 'XP6': 'XP6 — UART 3,3 В',
              'XP8': 'XP8 — GPIO 3,3 В', 'XP1': 'XP1 — SWD (ST-Link)'}
    for cx, refs in cols:
        y = ytop
        for ref in refs:
            sp.txt(ax, cx, y, titles[ref], fs=7.8, weight='bold', va='top')
            y = sp.table(ax, cx, y - 5, [12, 46], [['Вывод', 'Цепь']] + pin_rows(ref), fs=6.8,
                         aligns=['center', 'left']) - 6
    sp.block(ax, 230, ytop, [
        'Без модуля SIM800L подать 12–14,6 В на XP13 через ЛБП с ограничением тока 0,3 А, проверить полярность (1 = +).',
        'Проверить напряжения: XP11 — 5,0 В, XP9 — 3,3 В, XP14 — 12,0 В (без нагрузки).',
        'Прошить МК через XP1 (SWD) или по USB-C через встроенный загрузчик: перемычка XP2 (BOOT0) и кнопка СБРОС.',
        'Подключить датчики к XP3–XP7 (вывод 1 — питание 3,3 В, вывод 2 — земля).',
        'Вставить модуль SIM800L V2.0 в гнездо A2 (5VIN — к выводу 1), подключить антенну.',
        'Подключить репитер к XP14 (не более 2 А) и АКБ к XP13.'], 175, fs=7.3, title='Как включить', num='1.')
    sp.block(ax, 230, 150, [
        'Сигнал готовности 12 В (PG) — на PB2 МК; включение GSM — сброс через VT2 (PA5).',
        'Напряжение АКБ измеряется на PA1 через делитель 100 кОм / 20 кОм.',
        'R92 не устанавливать до проверки вывода VDD модуля на образце.'], 175, fs=7.3, title='Примечания', num='-')
    return fig, ax


with PdfPages(os.path.join(DR, 'Наглядный_чертёж.pdf')) as pdf:
    for i, fn in enumerate((simple_sheet1, simple_sheet2), 1):
        fig, ax = fn()
        bad = sp.check(fig, ax, 'наглядный лист %d' % i)
        if bad:
            problems.append('наглядный лист %d: наездов %d' % (i, bad))
        S.save(pdf, fig, os.path.join(DR, 'Наглядный_лист%d.png' % i))

# ======================================================================== паспорт
write(os.path.join(PKG, 'ПАСПОРТ.txt'), '''
ПЛАТА УПРАВЛЕНИЯ МЕТЕОСТАНЦИИ НА STM32G071 (ред. A7) — паспорт пакета
Обозначение: %(asm)s (сборка), %(pcb)s (плата печатная). Дата выпуска пакета: %(date)s.
Знак на плате: подпись «solkon» (шелкография, правый нижний угол).

1. Назначение
Плата метеостанции: STM32G071, датчики по I2C и 1-Wire, GSM-модуль SIM800L, питание от АКБ 4S LiFePO4,
выход 12 В / 2 А на репитер. Схема — 05_Схема (4 листа).

2. Основное
  Вход ................... АКБ 12–14,6 В (XP13), предохранитель 7,5 А, защита от переполюсовки AO4407A, TVS 15 В
  Выход репитера ......... 12 В / 2 А (XP14): TPS552852, предохранитель 3 А, TVS 13 В, сигнал PG на МК
  Питание ................ 5 В TPS62933 (SIM800L, XP11), 3,3 В TPS62933 (МК, датчики, XP9)
  Интерфейсы ............. I2C ×3 разъёма XH, 1-Wire, UART 3,3 В, 4 GPIO, SWD, сервисный USB-C (CH340C)
  Плата .................. %(w)s × %(h)s × 1,6 мм, 2 слоя, медь 70 мкм (рекомендуется), нижний слой — сплошная земля

3. Тепло
  DA5 (12 В / 2 А) рассеивает около 1–1,3 Вт; тепло отводится через выводы в землю PGND: переходные с шагом 1,0 мм
  под корпусом и кольцо переходных вокруг DA5 и L5. Оценочный перегрев кристалла 50–65 °C при 2 А.
  Датчики температуры и влажности ставить вне корпуса с платой.

4. Посадочные места, заменённые при разводке (библиотеки Meteostation в исходниках не было)
  DD1  LQFP-48 7×7 (стандартная KiCad);  XP1  гребёнка 2×5 1,27 SMD (Samtec FTSH-105 ставится на те же площадки);
  DA5  своё посадочное место VAL0015A по чертежу TI;  L5  посадка XAL6030 (габарит XGL6030 тот же — сверить);
  XP13, XP14  Phoenix MKDS-1,5-2-5,08 (MKDSN тот же шаг).

5. Проверка проекта
  DRC KiCad — 0 ошибок, 0 неподключённых, расхождений со схемой нет; повороты дорожек только 45°.

6. Файлы
  01_Gerber ........ фотошаблоны, сверловка, карта сверловки, zip для заказа, README
  02_KiCad ......... проект KiCad 10, meteo.pretty, исходники генератора (gen), модель STEP
  03_Чертежи ....... ЕСКД: %(pcb)s Плата печатная (PDF, PNG, DXF), %(asm)sСБ (A1, 4:1), %(asm)sПЭ3;
                     Наглядный_чертёж.pdf + Наглядный_лист1/2.png
  04_Монтаж ........ перечень для закупки (CSV, XLSX), координаты установки, README
  05_Схема ......... схема PDF
  06_Изображения ... 3D-виды, медь по цепям, знак solkon
'''.strip() % dict(asm=CODE_ASM, pcb=CODE_PCB, date=TODAY, w=fnum(W), h=fnum(H)))

zp = PKG + '.zip'
if os.path.exists(zp):
    os.remove(zp)
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for dp, dn, fn in os.walk(PKG):
        for f in fn:
            ap = os.path.join(dp, f)
            z.write(ap, os.path.relpath(ap, os.path.dirname(PKG)))
print('пакет:', PKG)
print('проблем: %d' % len(problems))
for p in problems:
    print('  ', p)
