# -*- coding: utf-8 -*-
r"""Производственный пакет платы ЭЭГ/ЭМГ на ADS1299 -> C:\WORK\eeg\Плата_ЭЭГ-ЭМГ_ADS1299
  01_Gerber      — файлы фотошаблонов, сверловка, README для Резонита, zip для загрузки
  02_KiCad       — проект KiCad 10, библиотека посадок, исходники генератора, модель STEP
  03_Чертежи     — ЕСКД: плата печатная (МГТУ.758755.361), сборочный чертёж и перечень (МГТУ.468332.362СБ/ПЭ3);
                   наглядный комплект
  04_Монтаж      — перечень для закупки (полный и этап 1), координаты установки (этап 1 и полная)
  05_Схема       — схема (PDF), записки по схеме и отступлениям от ТЗ
  06_Изображения — 3D-виды, слои меди, знак solkon
  ПАСПОРТ.txt
Порядок: bash build.sh (схема) -> bash build_pcb.sh (плата) -> KiCad-python pkg_data.py -> python -I make_package.py"""
import csv
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import zipfile

import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, r'C:\WORK\gostlib')
sys.path.insert(0, HERE)
import eskd                                                  # noqa: E402
from eskd import Sheet, V, S25, S35, S50, LW_MAIN, LW_THIN, LS_HIDDEN, LS_PHANTOM, cw   # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages        # noqa: E402
from matplotlib.patches import Circle                       # noqa: E402
import design                                               # noqa: E402

PKG = r'C:\WORK\eeg\Плата_ЭЭГ-ЭМГ_ADS1299'
KC = r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
PCB = os.path.join(HW, 'eeg_ads1299.kicad_pcb')
CODE_PCB = 'МГТУ.758755.361'
CODE_ASM = 'МГТУ.468332.362'
TITLE_ASM = 'Плата усилителя\nбиопотенциалов ЭЭГ/ЭМГ'
W, H = 170.0, 120.0
D = json.load(open(os.path.join(HW, 'out', 'pkg_data.json'), encoding='utf-8'))
FPS = {f['ref']: f for f in D['fps']}
TODAY = datetime.date.today().strftime('%d.%m.%Y')
problems = []


def run(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        problems.append('%s: %s' % (os.path.basename(args[0]) + ' ' + ' '.join(args[1:4]), (r.stderr or r.stdout)[-300:]))
    return r


def fdia(v):
    t = ('%.2f' % v).rstrip('0')
    return (t + '0' if t.endswith('.') else t).replace('.', ',')


def tnotes_at(sh, items, start, x, y, width, size=S35, step=6.0):
    """ТТ колонкой с продолжением нумерации (как eskd.tnotes): текст снизу вверх от y"""
    import textwrap
    nch = max(20, int(width / cw(size) * 0.97))
    lines = []
    for i, t in enumerate(items, start):
        lines += textwrap.wrap('%d. %s' % (i, t), nch, subsequent_indent='    ')
    yy = y + step * (len(lines) - 1)
    for t in lines:
        sh.text(x, yy, t, ha='left', size=size)
        yy -= step


def fnum(v, nd=1):
    s = ('%.' + str(nd) + 'f') % v
    s = s.rstrip('0').rstrip('.') if '.' in s else s
    return s.replace('.', ',')


def write(path, text):
    with open(path, 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write(text.strip('\n') + '\n')


# ======================================================================== этапы установки по описанию схемы
STAGE = {}                                  # обозначение -> 1 | 2 | 0 (не устанавливается)
PART = {}
for p in design.parts:
    if not p['bom'] or p['ref'].startswith('#'):
        continue
    PART[p['ref']] = p
    if p.get('opt') or (p['dnp'] and p['sheet'] not in ('adc3', 'adc4')):
        STAGE[p['ref']] = 0
    elif p['sheet'] in ('adc3', 'adc4'):
        STAGE[p['ref']] = 2
    else:
        STAGE[p['ref']] = 1


def refkey(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


# ======================================================================== папки
if os.path.isdir(PKG):
    shutil.rmtree(PKG)
DIRS = {k: os.path.join(PKG, v) for k, v in (('g', '01_Gerber'), ('k', '02_KiCad'), ('d', '03_Чертежи'),
                                             ('m', '04_Монтаж'), ('s', '05_Схема'), ('i', '06_Изображения'))}
for d_ in DIRS.values():
    os.makedirs(d_)

# ======================================================================== 01 фотошаблоны и сверловка
G = DIRS['g']
LAYERS = 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'
run([KC, 'pcb', 'export', 'gerbers', '-o', G + os.sep, '--layers', LAYERS, '--subtract-soldermask', PCB])
run([KC, 'pcb', 'export', 'drill', '-o', G + os.sep, '--format', 'excellon', '--excellon-units', 'mm',
     '--excellon-separate-th', '--generate-map', '--map-format', 'pdf', PCB])
gfiles = sorted(f for f in os.listdir(G) if not f.endswith('.zip'))
with zipfile.ZipFile(os.path.join(G, 'eeg_ads1299_gerber_drill.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in gfiles:
        if not f.endswith('.pdf'):
            z.write(os.path.join(G, f), f)

holes = D['holes']
n_via = sum(1 for h in holes if h['kind'] == 'via')
HOLE_GROUPS = []                            # (знак, d, площадка, металлизация, кол.)
for key in sorted({(h['d'], h['pad'] if h['pth'] else 0, h['pth'], h['kind'] == 'via') for h in holes}):
    d_, pad, pth, isvia = key
    n = sum(1 for h in holes if (h['d'], h['pad'] if h['pth'] else 0, h['pth'], h['kind'] == 'via') == key)
    HOLE_GROUPS.append((d_, pad, pth, isvia, n))
LAYER_TABLE = [('1', 'F.Cu (верхний)', 'элементы, входные цепи, сигналы, земля', '35*'),
               ('2', 'In1.Cu (внутр. 1)', 'земля, сплошной слой', '35'),
               ('3', 'In2.Cu (внутр. 2)', 'питание AVDD (аналоговая зона), DVDD (полоса), земля', '35'),
               ('4', 'B.Cu (нижний)', 'цифровые сигналы, земля', '35*')]
ext = {'F_Cu': 'слой 1, верхний (элементы)', 'In1_Cu': 'слой 2, внутренний — земля', 'In2_Cu': 'слой 3, внутренний — питание',
       'B_Cu': 'слой 4, нижний', 'F_Mask': 'маска верх', 'B_Mask': 'маска низ', 'F_Silkscreen': 'маркировка верх',
       'B_Silkscreen': 'маркировка низ (пустой)', 'F_Paste': 'трафарет пасты верх', 'B_Paste': 'трафарет низ (пустой)',
       'Edge_Cuts': 'контур платы'}
flist = []
for f in gfiles:
    what = next((v for k, v in ext.items() if k in f), '')
    if f.endswith('.drl'):
        what = 'сверловка ' + ('металлизированных' if '-PTH' in f else 'неметаллизированных') + ' отверстий (Excellon, мм)'
    elif f.endswith('.pdf'):
        what = 'карта сверловки'
    elif f.endswith('.gbrjob'):
        what = 'задание (Gerber job)'
    flist.append('  %-44s %s' % (f, what))
write(os.path.join(G, 'README.txt'), '''
Плата усилителя биопотенциалов ЭЭГ/ЭМГ на ADS1299 — файлы для изготовления (Резонит)
Обозначение: %s (плата печатная), сборка %s. Дата: %s.

Заказ: загрузить eeg_ads1299_gerber_drill.zip (все слои + сверловка).
  Размер платы ............ 170 × 120 мм, прямоугольник, углы прямые
  Слоёв ................... 4, порядок: F.Cu – In1.Cu – In2.Cu – B.Cu
  Толщина ................. 1,6 мм, стеклотекстолит FR4 (Tg не ниже 135 °C), стандартная структура завода
  Медь .................... внутренние 35 мкм, наружные 18 мкм + металлизация (итог ~35 мкм)
  Наименьшая дорожка/зазор  0,15 / 0,15 мм (4 класс по ГОСТ Р 53429)
  Переходные .............. ⌀0,3 мм отверстие / ⌀0,6 мм площадка, %d шт., закрыты маской с двух сторон
  Отверстия выводов ....... ⌀1,0 и ⌀1,3 мм металлизированные; крепёжные 4 × ⌀3,2 мм без металлизации
  Медь до края ............ не ближе 0,3 мм (заливки — 0,4 мм)
  Покрытие ................ иммерсионное золото (ENIG): шаг TQFP-64 0,5 мм и LGA-14
  Маска ................... зелёная, две стороны;  маркировка — белая, только верх
  Волновое сопротивление .. не контролируется
  Электроконтроль ......... 100 %%
Структура слоёв и таблица отверстий — на чертеже 03_Чертежи\\%s.pdf.

Файлы:
%s
'''.strip() % (CODE_PCB, CODE_ASM, TODAY, n_via, CODE_PCB, '\n'.join(flist)))

# ======================================================================== 02 проект KiCad
K = DIRS['k']
for f in os.listdir(HW):
    if f.endswith(('.kicad_pro', '.kicad_pcb', '.kicad_sch')) or f in ('fp-lib-table', 'sym-lib-table'):
        shutil.copy2(os.path.join(HW, f), K)
shutil.copytree(os.path.join(HW, 'eeg.pretty'), os.path.join(K, 'eeg.pretty'))
shutil.copytree(HERE, os.path.join(K, 'gen'), ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
run([KC, 'pcb', 'export', 'step', '-o', os.path.join(K, 'eeg_ads1299.step'), '--subst-models', '--force', PCB])
write(os.path.join(K, 'README.txt'), '''
Проект KiCad 10 (открыть eeg_ads1299.kicad_pro). Свои посадки — eeg.pretty (подключены через fp-lib-table проекта).
Схема и плата построены скриптами из папки gen (единственный источник: gen\\design.py — схема, pcb_place.py — расстановка,
make_pcb.py — трассировка и заливки). Пересборка:
  bash gen/build.sh        схема: ERC, сверка нетлиста, PDF, перечень
  bash gen/build_pcb.sh    плата: генерация, нормы, чистка обрывков заливки, DRC со сверкой со схемой
  bash gen/build_pcb.sh && "C:/Program Files/KiCad/10.0/bin/python.exe" -I gen/pcb_checks.py   проверки ТЗ
Правка вручную в KiCad возможна, но следующая пересборка её перезапишет.
eeg_ads1299.step — модель платы с элементами (формат STEP).
''')

# ======================================================================== 04 монтаж
M = DIRS['m']
src_bom = os.path.join(HW, 'out', 'eeg_ads1299_bom.csv')
shutil.copy2(src_bom, os.path.join(M, 'Перечень_закупки_полный.csv'))
rows = list(csv.reader(open(src_bom, encoding='utf-8-sig'), delimiter=';'))
hdr, body = rows[0], rows[1:]
i1 = hdr.index('Этап 1, шт')
with open(os.path.join(M, 'Перечень_этап1.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w_ = csv.writer(f, delimiter=';')
    w_.writerow(['Тип', 'Номинал', 'Посадочное место', 'MPN / аналог', 'Кол., шт', 'Позиционные обозначения', 'LCSC', 'Примечание'])
    for r in body:
        if int(r[i1] or 0) > 0:
            refs = [x.strip() for x in r[hdr.index('Позиционные обозначения')].split(',')]
            refs1 = [x for x in refs if STAGE.get(x, 1) == 1]
            w_.writerow([r[0], r[1], r[2], r[3], r[i1], ', '.join(refs1), r[hdr.index('LCSC')], r[hdr.index('Примечание')]])
run([KC, 'pcb', 'export', 'pos', '-o', os.path.join(M, 'Координаты_этап1.csv'), '--format', 'csv', '--units', 'mm',
     '--side', 'front', '--exclude-dnp', PCB])
run([KC, 'pcb', 'export', 'pos', '-o', os.path.join(M, 'Координаты_все.csv'), '--format', 'csv', '--units', 'mm',
     '--side', 'front', PCB])
n1 = sum(1 for v in STAGE.values() if v == 1)
n2 = sum(1 for v in STAGE.values() if v == 2)
n0 = sum(1 for v in STAGE.values() if v == 0)
write(os.path.join(M, 'README.txt'), '''
Монтаж. Все элементы — на верхней стороне. Начало координат — левый верхний угол платы (X вправо, Y вниз в KiCad;
в файлах координат Y со знаком минус), единицы мм, поворот — в градусах против часовой стрелки.
  Этап 1 (каналы 1–16: ADS1299 №1 и №2) ... %d элементов — Перечень_этап1.csv, Координаты_этап1.csv
  Этап 2 (допайка каналов 17–32: №3 и №4) .. %d элементов — в полном перечне колонка «Этап 2»
  Не устанавливаются ........................ %d (резерв, перемычки по выбору)
Перечень_закупки_полный.csv — все позиции с количествами по этапам, MPN, номерами и наличием LCSC на 27.10.2026.
Координаты_все.csv — все места, включая этап 2 (для допайки).
Плату отладки ESP32-S3-DevKitC-1 (клон, ряды через 25,4 мм) не паять — вставляется в гнёзда J5, J6.
После пайки отмыть плату от флюса: входы ADS1299 высокоомные, остатки флюса дают утечки и шум.
'''.strip() % (n1, n2, n0))

# ======================================================================== 05 схема
S_ = DIRS['s']
run([KC, 'sch', 'export', 'pdf', '-o', os.path.join(S_, 'Схема_eeg_ads1299.pdf'), os.path.join(HW, 'eeg_ads1299.kicad_sch')])
for f, nm in (('schematic_notes.md', 'Записка_по_схеме.md'), ('decisions.md', 'Отступления_от_ТЗ.md')):
    shutil.copy2(os.path.join(HW, '..', 'docs', f), os.path.join(S_, nm))

# ======================================================================== 06 изображения
I_ = DIRS['i']
for f, nm in (('render_top.png', 'Вид_сверху.png'), ('render_bottom.png', 'Вид_снизу.png'), ('render_3d.png', 'Вид_3D.png'),
              ('layer_F.png', 'Слой1_F.Cu.png'), ('layer_In1.png', 'Слой2_In1.Cu_земля.png'),
              ('layer_In2.png', 'Слой3_In2.Cu_питание.png'), ('layer_B.png', 'Слой4_B.Cu.png')):
    shutil.copy2(os.path.join(HW, 'out', f), os.path.join(I_, nm))
shutil.copy2(os.path.join(HERE, 'art', 'solkon_check.png'), os.path.join(I_, 'Знак_solkon.png'))


# ======================================================================== 03 чертежи ЕСКД
DR = DIRS['d']


def board_pts(v, x, y):
    return v.p(x, -y)


# ---------------------------------------------------------------- плата печатная, A2 2:1
def sheet_pcb():
    sh = Sheet('A2', title='Плата печатная', code=CODE_PCB, material='Стеклотекстолит FR4 1,6 мм',
               scale=eskd.scale_str(2), mass='0,065')
    k = 2
    ox, oy = 52, 380
    v = V(sh, ox, oy, k)
    P = lambda x, y: v.p(x, -y)                                  # noqa: E731
    sh.poly([P(0, 0), P(W, 0), P(W, H), P(0, H)], LW_MAIN)
    # отверстия
    marks = {}
    for (d_, pad, pth, isvia, n) in HOLE_GROUPS:
        marks[(d_, pth, isvia)] = n
    for h in holes:
        c = P(h['x'], h['y'])
        if h['kind'] == 'via':
            sh.ax.add_patch(Circle(c, 0.32, fc='k', ec='none'))
        elif not h['pth']:
            sh.circle(c, h['d'] / 2 * k, LW_MAIN, track=False)
            sh.cross(c, h['d'] / 2 * k, ext=2.0)
        elif h['d'] < 1.2:
            sh.circle(c, 0.8, LW_THIN, track=False)
        else:
            sh.circle(c, 1.2, LW_THIN, track=False)
            sh.line((c[0] - 1.2, c[1]), (c[0] + 1.2, c[1]), LW_THIN, track=False)
            sh.line((c[0], c[1] - 1.2), (c[0], c[1] + 1.2), LW_THIN, track=False)
    # размеры
    sh.dim(P(0, H), P(W, H), -34, '170±0,2', 'h')
    sh.dim(P(0, H), P(108.6, H - 3.2), -22, '108,6*', 'h')
    sh.dim(P(0, H), P(3.2, H - 3.2), -12, '3,2*', 'h')
    sh.dim(P(0, 0), P(166.8, 3.2), 14, '166,8*', 'h')
    sh.dim(P(0, 0), P(0, H), -22, '120±0,2', 'v')
    sh.dim(P(0, H), P(3.2, H - 3.2), -12, '3,2*', 'v')
    sh.dim(P(W, 0), P(W - 3.2, 3.2), 12, '3,2*', 'v')
    # крепёжные отверстия - выноской с полкой «4 отв. ⌀…» (замечание рецензента 13.11, п. 3); позиционного допуска
    # в исходных данных нет (положение по файлу сверловки, размеры справочные) - рамку не ставим
    hb = min((FPS['H%d' % i] for i in range(1, 5)), key=lambda f: abs(f['x'] - 108.6) + abs(f['y'] - (H - 3.2)))
    hc = P(hb['x'], hb['y'])
    sh.leader((hc[0] + 3.2 * 0.707, hc[1] - 3.2 * 0.707), (hc[0] + 30, hc[1] - 16), '4 отв. ⌀3,2+0,1', size=S35)
    sh.text(ox, oy - k * H - 48, 'Вид со стороны установки элементов (слой 1). Отверстия по таблице отверстий.',
            ha='left', size=S35)
    # таблица отверстий (знаки рисуются поверх пустых ячеек)
    tx, ty = 410, 405
    rows = []
    for (d_, pad, pth, isvia, n) in HOLE_GROUPS:
        rows.append(['', fdia(d_), fdia(pad) if pth else '-', 'есть' if pth else 'нет',
                     'переходное' if isvia else ('крепёжное' if not pth else 'выводы'), str(n)])
    widths = [16, 22, 24, 22, 28, 14]
    yb = sh.table(tx, ty, ['Знак', '⌀ отв., мм', '⌀ площ., мм', 'Металлиз.', 'Назначение', 'Кол.'], rows, widths, h=8,
                  title='Таблица отверстий')
    for i, (d_, pad, pth, isvia, n) in enumerate(HOLE_GROUPS):
        c = (tx + 8, ty - 8 * (i + 1) - 4)
        if isvia:
            sh.ax.add_patch(Circle(c, 0.32, fc='k', ec='none'))
        elif not pth:
            sh.circle(c, 2.4, LW_MAIN, track=False)
            sh.line((c[0] - 3.2, c[1]), (c[0] + 3.2, c[1]), LW_THIN, ls=eskd.LS_CENTER, track=False)
            sh.line((c[0], c[1] - 3.2), (c[0], c[1] + 3.2), LW_THIN, ls=eskd.LS_CENTER, track=False)
        elif d_ < 1.2:
            sh.circle(c, 0.8, LW_THIN, track=False)
        else:
            sh.circle(c, 1.2, LW_THIN, track=False)
            sh.line((c[0] - 1.2, c[1]), (c[0] + 1.2, c[1]), LW_THIN, track=False)
            sh.line((c[0], c[1] - 1.2), (c[0], c[1] + 1.2), LW_THIN, track=False)
    yb = sh.table(tx, yb - 16, ['Слой', 'Файл', 'Назначение', 'Медь, мкм'],
                  [[a, b_, c_, d_] for a, b_, c_, d_ in LAYER_TABLE], [12, 32, 112, 20], h=8, title='Структура слоёв')
    sh.text(tx, yb - 5, '* С учётом металлизации.', ha='left', size=S25)
    sh.tnotes([
        '* Размеры для справок.',
        'Плату изготовить по файлам фотошаблонов и файлу сверловки (01_Gerber); конфигурация, размеры и расположение '
        'элементов проводящего рисунка, маски и маркировки по файлам.',
        'Плата четырёхслойная, толщина 1,6±0,16 мм, стеклотекстолит FR4 (Tg не ниже 135 °C); '
        'фольга внутренних слоёв 35 мкм, наружных 18 мкм с металлизацией до 35 мкм; структура слоёв по таблице.',
        'Класс точности 4 по ГОСТ Р 53429-2009; наименьшие ширина проводника и зазор 0,15 мм.',
        'Толщина меди в металлизированных отверстиях не менее 20 мкм.',
        'Переходные отверстия ⌀0,3 мм закрыть паяльной маской с двух сторон.',
        'Покрытие контактных площадок: иммерсионное золото.',
        'Паяльная маска зелёная, с двух сторон; маркировка белая, на верхней стороне.',
        'Волновое сопротивление проводников не нормируется.',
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
    sh = Sheet('A1', title=TITLE_ASM + '\nСборочный чертёж', code=CODE_ASM + 'СБ', scale=eskd.scale_str(4), mass='0,1')
    k = 4
    ox, oy = 45, 570
    v = V(sh, ox, oy, k)
    P = lambda x, y: v.p(x, -y)                                  # noqa: E731

    def L(p, q, w=0.35, ls='-'):
        sh.line(p, q, w, ls=ls)
        seg_add(p, q)
    corners = [P(0, 0), P(W, 0), P(W, H), P(0, H)]
    for a, b_ in zip(corners, corners[1:] + corners[:1]):
        L(a, b_, LW_MAIN)
    for ref in ('H1', 'H2', 'H3', 'H4'):
        f = FPS[ref]
        sh.circle(P(f['x'], f['y']), 1.6 * k, LW_MAIN, track=False)
        sh.cross(P(f['x'], f['y']), 1.6 * k, ext=2.0)
    # плата отладки ESP32-S3 — смежное изделие (штрихпунктир с двумя точками), справочно
    j5, j6 = FPS['J5'], FPS['J6']
    xs = [p_[0] for p_ in j5['pads']] + [p_[2] for p_ in j5['pads']]
    dx0, dx1 = min(xs) - 2.0, max(xs) + 7.4
    dy0, dy1 = (j5['y'] + j6['y']) / 2 - 14.0, (j5['y'] + j6['y']) / 2 + 14.0
    ph = [P(dx0, dy0), P(dx1, dy0), P(dx1, dy1), P(dx0, dy1)]
    for a, b_ in zip(ph, ph[1:] + ph[:1]):
        sh.line(a, b_, LW_THIN, ls=LS_PHANTOM, track=False)
    texts = []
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
                        seg_add((c[0] + r * math.cos(a0), c[1] + r * math.sin(a0)), (c[0] + r * math.cos(a1), c[1] + r * math.sin(a1)))
        else:                                                     # контрольные точки — по площадке
            pd = f['pads'][0]
            c, r = P((pd[0] + pd[2]) / 2, (pd[1] + pd[3]) / 2), (pd[2] - pd[0]) / 2 * k
            sh.circle(c, r, w, ls=ls, track=False)
            for i in range(16):
                a0, a1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
                seg_add((c[0] + r * math.cos(a0), c[1] + r * math.sin(a0)), (c[0] + r * math.cos(a1), c[1] + r * math.sin(a1)))
    # габариты и выноска — до подписей, чтобы подписи их обходили
    sh.dim(P(0, H), P(W, H), -9, '170*', 'h')
    sh.dim(P(0, 0), P(0, H), -14, '120*', 'v')
    lx, ly = P(dx1 - 4, dy0 + 2)
    sh.leader((lx, ly), (lx + 10, ly + 30), 'Плата отладки ESP32-S3-DevKitC-1', size=S35)
    for p_, q_ in sh.segs:
        seg_add(p_, q_)
    # обозначения: внутри корпуса вдоль длинной стороны, иначе рядом снаружи
    placed = []
    fails = []
    art = {}

    def place(f, outside_only=False):
        lab = f['ref'] + ('*' if STAGE.get(f['ref'], 1) == 0 else '')
        x0, y0 = P(f['crtyd'][0], f['crtyd'][3])
        x1, y1 = P(f['crtyd'][2], f['crtyd'][1])
        if f['fab']:
            fx = [P(*q)[0] for kind, g in f['fab'] for q in (g if kind != 'circle' else [g[0]])]
            fy = [P(*q)[1] for kind, g in f['fab'] for q in (g if kind != 'circle' else [g[0]])]
            bx0, bx1, by0, by1 = min(fx), max(fx), min(fy), max(fy)
        else:
            bx0, by0, bx1, by1 = x0, y0, x1, y1
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        vert = (by1 - by0) > (bx1 - bx0) * 1.15
        cands = []
        for size in (S35, S25, 1.8 / 3.5):
            for rot in ((90, 0) if vert else (0, 90)):
                tw = cw(size) * len(lab) + 0.4               # внутри корпуса — по средней ширине знака
                th = 3.5 * size * 1.02
                ww, hh = (tw, th) if rot == 0 else (th, tw)
                cands.append((size, rot, cx, cy, ww, hh, True))
        for size in (S25, 1.8 / 3.5):
            tw = cw(size) * len(lab) * 1.12 + 0.8
            th = 3.5 * size * 1.3
            for rot in (0, 90):
                ww, hh = (tw, th) if rot == 0 else (th, tw)
                for sx in (0, -3, 3, -6, 6):
                    cands += [(size, rot, cx + sx, y1 + 1.0 + hh / 2, ww, hh, False),
                              (size, rot, cx + sx, y0 - 1.0 - hh / 2, ww, hh, False)]
                for sy in (0, -3, 3, -6, 6):
                    cands += [(size, rot, x1 + 1.0 + ww / 2, cy + sy, ww, hh, False),
                              (size, rot, x0 - 1.0 - ww / 2, cy + sy, ww, hh, False)]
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
    # второй проход: подписи, на которые жалуется проверка листа, — наружу с запасом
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
        'Элементы, изображённые штриховыми линиями, устанавливаются на этапе 2 (каналы 17–32: микросхемы U3, U4 '
        'с обвязкой и соединители J3, J4); элементы, отмеченные *, не устанавливаются (резерв).',
        'Элементы поверхностного монтажа паять групповой пайкой оплавлением паяльной пасты, выводные (J1–J8) '
        'пайкой волной или паяльником; требования к паяным соединениям по ГОСТ Р МЭК 61191-1-2010, класс 2.',
        'Микросхемы U1–U4 (ADS1299) и U8 чувствительны к электростатическим разрядам; работать с заземлением.',
        'После пайки плату отмыть от остатков флюса; входные цепи высокоомные, остатки флюса не допускаются.',
        'Плату отладки ESP32-S3-DevKitC-1 не паять: устанавливается в гнёзда J5, J6 антенной к краю платы '
        '(контур показан штрихпунктирной линией с двумя точками).',
        'Плату печатную %s изготовить по её чертежу.' % CODE_PCB,
    ]
    tnotes_at(sh, notes[:4], 1, 26, 12, 300)
    tnotes_at(sh, notes[4:], 5, 335, 12, 300)
    return sh


def fix_tnotes_numbering(sh):
    pass


# ---------------------------------------------------------------- перечень элементов ПЭ3, A4
KIND_HEAD = {'C': 'Конденсаторы', 'R': 'Резисторы', 'U': 'Микросхемы', 'Y': 'Генераторы', 'D': 'Диоды и сборки защиты',
             'L': 'Дроссели', 'FB': 'Фильтры ферритовые', 'J': 'Соединители', 'TP': 'Точки контрольные', 'H': 'Крепёж'}


def pe3_rows():
    groups = {}
    for ref, p in PART.items():
        pre = refkey(ref)[0]
        groups.setdefault(pre, []).append(ref)
    rows = []
    order = ['C', 'D', 'FB', 'J', 'L', 'R', 'TP', 'U', 'Y']
    for pre in order + sorted(set(groups) - set(order)):
        if pre not in groups:
            continue
        refs = sorted(groups[pre], key=refkey)
        rows.append(('', KIND_HEAD.get(pre, pre), '', ''))
        run_, prev = [], None
        for r in refs:
            p = PART[r]
            name = name_of(p)
            st = STAGE[r]
            key = (name, st)
            if run_ and key == prev:
                run_.append(r)
            else:
                if run_:
                    rows.append(flush(run_, prev))
                run_, prev = [r], key
        if run_:
            rows.append(flush(run_, prev))
        rows.append(('', '', '', ''))
    return rows[:-1]


def name_of(p):
    sym, val, mpn = p['sym'], p['value'], p['mpn']
    fp = p['fp'].split(':')[-1]
    size = re.search(r'_(0402|0603|0805|1206)_', fp)
    sz = size.group(1) if size else ''
    if sym == 'C_Small':
        return 'Конденсатор %s %s%s' % (sz, val.replace('u', ' мкФ').replace('n', ' нФ').replace('p', ' пФ'),
                                        (' ' + mpn) if mpn else '')
    if sym == 'R_Small':
        v = val.replace('R', ' Ом').replace('k', ' кОм') if not val[-1].isdigit() else val + ' Ом'
        return 'Резистор %s %s%s' % (sz, v, (' ' + mpn) if mpn else '')
    if sym.startswith('TestPoint'):
        return 'Точка контрольная (площадка ⌀1,5)'
    return '%s %s' % (val, ('(' + mpn + ')') if mpn and mpn != val else '')


def flush(run_, key):
    name, st = key
    pos = run_[0] if len(run_) == 1 else ('%s, %s' % (run_[0], run_[1]) if len(run_) == 2 else '%s…%s' % (run_[0], run_[-1]))
    note = {1: '', 2: 'этап 2', 0: 'не устанавл.'}[st]
    return (pos, name, str(len(run_)), note)


def sheets_pe3():
    rows = pe3_rows()
    widths = [20, 110, 10, 45]
    out = []
    i = 0
    page = 1
    pages = []
    while i < len(rows):
        n = 24 if page == 1 else 29
        pages.append(rows[i:i + n])
        i += n
        page += 1
    for pi, chunk in enumerate(pages, 1):
        sh = Sheet('A4', title=TITLE_ASM + '\nПеречень элементов', code=CODE_ASM + 'ПЭ3', sheet=str(pi),
                   sheets=str(len(pages)), form='1' if pi == 1 else '2a')
        x0, ytop = 20, 278                     # ниже графы 26
        hh = 15
        hrow = 8
        sh.rect(x0, ytop - hh, 185, hh, LW_MAIN, track=False)
        xx = x0
        for wc, t in zip(widths, ['Поз.\nобозна-\nчение', 'Наименование', 'Кол.', 'Примечание']):
            sh.text(xx + wc / 2, ytop - hh / 2, t, size=S35 if '\n' not in t else S25, track=False)
            xx += wc
            if xx < x0 + 185:
                sh.line((xx, ytop), (xx, sh.stamp_top), LW_MAIN, track=False)
        y = ytop - hh
        for r in chunk:
            pos, name, n, note = r
            is_head = not pos and name
            maxw = widths[1] - 2
            sz = S35
            while cw(sz) * len(name) > maxw and sz > 0.55:
                sz -= 0.02
            if is_head:
                sh.text(x0 + widths[0] + widths[1] / 2, y - hrow / 2, name, size=S35, track=False)
            else:
                sh.text(x0 + 1.5, y - hrow / 2, pos, ha='left', size=min(S35, (widths[0] - 2) / (cw(1.0) * max(len(pos), 1))), track=False)
                sh.text(x0 + widths[0] + 1.5, y - hrow / 2, name, ha='left', size=sz, track=False)
                sh.text(x0 + widths[0] + widths[1] + widths[2] / 2, y - hrow / 2, n, size=S35, track=False)
                sh.text(x0 + 185 - widths[3] + 1.5, y - hrow / 2, note, ha='left', size=S35, track=False)
            sh.line((x0, y - hrow), (x0 + 185, y - hrow), LW_THIN, track=False)
            y -= hrow
        out.append(sh)
    return out


# ---------------------------------------------------------------- вывод ЕСКД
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
import simple as sp                                          # noqa: E402
from matplotlib.patches import Rectangle                     # noqa: E402

GCOL = {'inp': ('#9ec5ea', '#2f6fa8', 'входы: разъёмы, защита, фильтры'),
        'adc': ('#a8d5a2', '#2e7d32', 'ADS1299 и развязка'),
        'pwr': ('#f5c08a', '#b0601c', 'питание'),
        'clk': ('#d2b6e8', '#6a3d9a', 'генератор 2,048 МГц'),
        'esp': ('#d9d9d9', '#555555', 'гнёзда платы отладки ESP32-S3'),
        'imu': ('#a6e0dc', '#1f7f78', 'датчик движения LSM6DSO'),
        'trig': ('#f4a6a6', '#b22222', 'триггерный вход с оптроном'),
        'led': ('#f6e58d', '#a08a00', 'светодиоды'),
        'misc': ('#ececec', '#777777', 'подтяжки, согласующие резисторы'),
        'tp': ('#ffffff', '#000000', 'контрольные точки')}


def group_of(ref):
    p = PART.get(ref)
    sheet = p['sheet'] if p else ''
    pre, num = refkey(ref)
    if ref in ('Y1', 'R182', 'R183', 'C182'):
        return 'clk'
    if pre == 'TP':
        return 'tp'
    if ref in ('J1', 'J2', 'J3', 'J4') or (pre == 'D' and num >= 100):
        return 'inp'
    if sheet.startswith('adc'):
        if pre in ('R', 'C') and (num % 100 <= 32 or num % 100 in (63, 65)):
            return 'inp'
        return 'adc'
    if sheet == 'power':
        return 'led' if ref in ('D2', 'R505') else 'pwr'
    if ref in ('J5', 'J6'):
        return 'esp'
    if ref in ('U8', 'R619', 'R620', 'C604', 'C605', 'C606'):
        return 'imu'
    if ref in ('J7', 'U9', 'D3', 'R621', 'R622'):
        return 'trig'
    if ref in ('D4', 'D5', 'R623', 'R624'):
        return 'led'
    return 'misc'


HEAD = 'Плата усилителя биопотенциалов ЭЭГ/ЭМГ (%s)' % CODE_ASM
FOOT = 'Вид сверху, размеры в мм. КД ЕСКД: %s (плата печатная), %sСБ, %sПЭ3. Файлы для завода — 01_Gerber.' % (
    CODE_PCB, CODE_ASM, CODE_ASM)
S = sp.Simple(HEAD, 2)


def simple_sheet1():
    fig, ax = S.new_sheet(1, 'Общий вид: что где на плате', FOOT)
    k, ox, oy = 1.5, 10.0, 268.0
    Pm = lambda x, y: (ox + k * x, oy - k * y)                 # noqa: E731
    sp.fill(ax, [Pm(0, 0), Pm(W, 0), Pm(W, H), Pm(0, H)], '#2f6b3a', ec='#1d4425', lw=0.8, z=1, alpha=0.18)
    for ref in ('H1', 'H2', 'H3', 'H4'):
        f = FPS[ref]
        ax.add_patch(Circle(Pm(f['x'], f['y']), 1.6 * k, fc='white', ec='#555555', lw=0.6, zorder=3))
    j5, j6 = FPS['J5'], FPS['J6']
    xs = [p_[0] for p_ in j5['pads']] + [p_[2] for p_ in j5['pads']]
    dx0, dx1 = min(xs) - 2.0, max(xs) + 7.4
    dy0, dy1 = (j5['y'] + j6['y']) / 2 - 14.0, (j5['y'] + j6['y']) / 2 + 14.0
    sp.fill(ax, [Pm(dx0, dy0), Pm(dx1, dy0), Pm(dx1, dy1), Pm(dx0, dy1)], '#d9d9d9', ec='#555555', lw=0.7, z=2,
            alpha=0.35, ls='--')
    for f in D['fps']:
        if f['board_only'] or f['ref'].startswith(('H', 'LOGO')):
            continue
        g = group_of(f['ref'])
        fc, ec, _ = GCOL[g]
        x0, y0, x1, y1 = f['crtyd']
        st2 = STAGE.get(f['ref'], 1) != 1
        if g == 'tp':
            ax.add_patch(Circle(Pm((x0 + x1) / 2, (y0 + y1) / 2), 0.75 * k, fc='white', ec='k', lw=0.5, zorder=4))
            continue
        ax.add_patch(Rectangle(Pm(x0, y1), (x1 - x0) * k, (y1 - y0) * k, fc=fc, ec=ec, lw=0.4, zorder=3,
                               alpha=0.35 if st2 else 1.0, hatch='////' if st2 else None))
    labels = []
    for kk in range(1, 5):
        xc = 25.0 + 40 * (kk - 1)
        st = '' if kk <= 2 else '\n(этап 2)'
        labels.append((Pm(xc, 38.5), 'Каналы %d–%d\nJ%d → ADS1299 N%d%s' % (8 * kk - 7, 8 * kk, kk, kk, st)))
        labels.append((Pm(xc, 62.5), 'N%d%s' % (kk, ' — ведущая:\nтакт, BIAS' if kk == 1 else '')))
    labels += [(Pm(70, 95.5), 'Питание: 5 В от платы отладки → буст 6,4 В →\nLT3042: AVDD 5,0 В;  TPS7A20: DVDD 3,3 В'),
               (Pm(85.5, 76.5), 'Генератор 2,048 МГц (Y1)'),
               (Pm(140, 97.0), 'Плата отладки ESP32-S3-DevKitC-1\nвставляется в гнёзда J5, J6'),
               (Pm(132, 110.5), 'LSM6DSO (U8)'),
               (Pm(12.5, 112.0), 'Триггер J7\n1 = +, 2 = −'),
               (Pm(50, 110.5), 'Светодиоды D2 D4 D5'),
               (Pm(40, 112.5), ''), ]
    for (x, y), s in labels:
        if s:
            sp.txt(ax, x, y, s, fs=7.2, ha='center', box=True, z=21)
    sp.lead(ax, Pm(19.5, 114.6), (Pm(19.5, 114.6)[0] + 8, Pm(19.5, 114.6)[1] - 15), 'знак solkon (шелкография)', fs=7)
    # справа: легенда, состав, характеристики
    x = 278.0
    y = sp.block(ax, x, 270, ['Цвет — функциональная группа элементов; штриховка — этап 2 (каналы 17–32, '
                              'на этапе 1 не паяются); кружки — контрольные точки.'], 132, fs=7.5, title='Обозначения')
    items = [(GCOL[g][0], GCOL[g][1], GCOL[g][2]) for g in ('inp', 'adc', 'pwr', 'clk', 'esp', 'imu', 'trig', 'led', 'misc')]
    y = sp.swatch_grid(ax, x, y - 3, items, fs=6.8, ncol=2, colw=67, dy=5.0)
    rows = [['Блок', 'Позиции', 'Этап'],
            ['Входы 1–16', 'J1, J2, D101–D205, R/C1xx–2xx', '1'],
            ['АЦП 1–16', 'U1 (ведущая), U2', '1'],
            ['Входы и АЦП 17–32', 'J3, J4, U3, U4 с обвязкой', '2'],
            ['Питание', 'U5 (буст), U6 (LT3042), U7, L1–L3', '1'],
            ['Такт', 'Y1 2,048 МГц, общий', '1'],
            ['Связь', 'J5, J6 — плата ESP32-S3', '1'],
            ['Датчики', 'U8 LSM6DSO, J7/U9 триггер', '1'],
            ['Индикация', 'D2 питание, D4 связь, D5 запись', '1']]
    y = sp.table(ax, x, y - 4, [40, 78, 14], rows, fs=7.0, aligns=['left', 'left', 'center'])
    y = sp.block(ax, x, y - 5, [
        '32 канала ЭЭГ/ЭМГ (этап 1 — 16): 4 × ADS1299, 24 бит, 250 Гц – 16 кГц, усиление 1–24.',
        'Каждый вход: защита TPD4E05U06, фильтр 4,99 кОм + 1 нФ C0G (≈32 кГц).',
        'Общий опорный электрод — вывод 17 разъёмов (SRB1), электрод смещения — вывод 18 (BIAS, ток ограничен '
        '100 кОм на разъём).',
        'Питание от USB платы отладки (5 В): AVDD 5,0 В малошумящим LT3042, DVDD 3,3 В.',
        'Связь: SPI с отдельными CS, общий такт и START; Wi-Fi платы ESP32-S3.',
        'Плата 170 × 120 мм, 4 слоя: внутренний 1 — сплошная земля, внутренний 2 — питание.'],
        132, fs=7.3, title='Главное', num='-')
    return fig, ax


def simple_sheet2():
    fig, ax = S.new_sheet(2, 'Подключение и отладка', FOOT)
    # разъём электродов: вид сверху, ключ к краю платы
    x0, ytop = 12.0, 268.0
    sp.txt(ax, x0, ytop, 'Разъём электродов J1…J4 (IDC 2×10, вид сверху)', fs=8.5, weight='bold', va='top')
    pitch = 9.0
    bx, by = x0 + 6, ytop - 38
    # как на плате: край платы сверху, ключ и ряд нечётных выводов — внутрь платы (вниз)
    ax.add_patch(Rectangle((bx - 5, by - 6), pitch * 9 + 10, 21, fc='#333333', ec='k', lw=0.8, zorder=3))
    ax.add_patch(Rectangle((bx + pitch * 4.5 - 6, by - 8.5), 12, 2.5, fc='#333333', ec='k', lw=0.8, zorder=3))
    names = {}
    for ch in range(1, 9):
        names[2 * ch - 1] = 'IN%d+' % ch
        names[2 * ch] = 'IN%d−' % ch
    names.update({17: 'REF', 18: 'BIAS', 19: 'GND', 20: 'GND'})
    for pin in range(1, 21):
        col = (pin - 1) // 2
        odd = pin % 2 == 1
        cx, cy = bx + col * pitch, by + (0 if odd else 9)
        ax.add_patch(Rectangle((cx - 1.2, cy - 1.2), 2.4, 2.4, fc='#d4a94a', ec='k', lw=0.4, zorder=4))
        sp.txt(ax, cx, by - 14.5 if odd else by + 19.5, '%d\n%s' % (pin, names[pin]), fs=6.3, ha='center', z=21)
    sp.txt(ax, bx - 7, by, '1 ►', fs=7, ha='right')
    sp.txt(ax, bx + pitch * 9 + 7, by + 26.5, '↑ край платы', fs=6.8, ha='right')
    sp.txt(ax, bx + pitch * 4.5 + 8, by - 7.3, '← ключ: внутрь платы', fs=6.5, ha='left')
    rows = [['Разъём', 'Каналы', 'Микросхема', 'Этап'], ['J1', '1–8', 'N1 (U1), ведущая', '1'],
            ['J2', '9–16', 'N2 (U2)', '1'], ['J3', '17–24', 'N3 (U3)', '2'], ['J4', '25–32', 'N4 (U4)', '2']]
    y = sp.table(ax, x0, by - 24, [20, 22, 40, 14], rows, fs=7.2, aligns=['center', 'center', 'left', 'center'])
    y = sp.block(ax, x0, y - 4, [
        'REF (17) — общий опорный электрод: через 4,99 кОм на SRB1 всех микросхем; на всех разъёмах один и тот же.',
        'BIAS (18) — электрод смещения (правое ухо/лоб): выход N1 через 100 кОм на каждый разъём.',
        'Неиспользуемые входы оставить свободными и выключить в регистрах CHnSET.'], 110, fs=7.2, num='-')
    # гнёзда ESP32-S3
    xe = 140.0
    sp.txt(ax, xe, ytop, 'Плата отладки ESP32-S3: занятые выводы', fs=8.5, weight='bold', va='top')
    io_l = ['3V3', '3V3', 'RST', '4', '5', '6', '7', '15', '16', '17', '18', '8', '3', '46', '9', '10', '11', '12', '13', '14',
            '5Vin', 'GND']
    io_r = ['GND', 'TX', 'RX', '1', '2', '42', '41', '40', '39', '38', '37', '36', '35', '0', '45', '48', '47', '21', '20', '19',
            'GND', 'GND']
    SIG = {'PWDN_N': 'PWDN (все ADS)', 'RESET_N': 'RESET (все ADS)', 'START_E': 'START (все ADS)', 'DRDY_N': 'DRDY от N1',
           'CLK_EN': 'включение генератора', 'CS1_E': 'CS N1', 'CS2_E': 'CS N2', 'CS3_E': 'CS N3', 'CS4_E': 'CS N4',
           'MOSI_E': 'SPI MOSI (DIN)', 'SCLK_E': 'SPI SCLK', 'MISO_E': 'SPI MISO (DOUT)', 'IMU_SDA': 'I2C SDA (U8)',
           'IMU_SCL': 'I2C SCL (U8)', 'IMU_INT': 'прерывание U8', 'TRIG': 'триггер (оптрон U9)', 'LED_LINK': 'светодиод D4',
           'LED_REC': 'светодиод D5', '+5V_DK': 'питание платы 5 В', '+3V3': '3,3 В отладки (подтяжки, U8)'}
    rows = [['Гнездо.вывод', 'GPIO', 'Сигнал']]
    for jn, io in (('J5', io_l), ('J6', io_r)):
        nets = PART[jn]['nets']
        for pin in range(1, 23):
            n = nets.get(str(pin))
            if n and n != 'GND' and n in SIG:
                rows.append(['%s.%d' % (jn, pin), ('IO' + io[pin - 1]) if io[pin - 1].isdigit() else io[pin - 1], SIG[n]])
    y2 = sp.table(ax, xe, ytop - 7, [24, 16, 50], rows, fs=6.8, aligns=['center', 'center', 'left'])
    sp.block(ax, xe, y2 - 4, ['Не занимать: IO35–37 (PSRAM), IO19/20 (USB), IO0, 3, 45, 46 (стяжки).',
                              'Плата отладки — антенной к правому краю, за край платы.'], 92, fs=7.0, num='-')
    # контрольные точки
    xt = 238.0
    sp.txt(ax, xt, ytop, 'Контрольные точки', fs=8.5, weight='bold', va='top')
    rows = [['Точки', 'Цепь', 'Норма'],
            ['TPk01 (k = 1…4)', 'AVDD', '5,0 В'], ['TPk02', 'земля', '—'], ['TPk03', 'DVDD', '3,3 В'],
            ['TPk04', 'VREFP Nk', '4,5 В'], ['TPk05', 'DRDY Nk', 'импульсы'], ['TPk06', 'CS Nk', '—'],
            ['TP501', '+5 В', '5,0 В'], ['TP502 / TP503', 'буст 6,4 В / после фильтра', '≈6,4 В'],
            ['TP504 / TP505', 'AVDD / DVDD у стабилизаторов', '5,0 / 3,3 В'], ['TP506, TP507, TP611', 'земля', '—'],
            ['TP601 / TP602', '3,3 В / 5 В платы отладки', '3,3 / 5 В'],
            ['TP603 / TP604 / TP605', 'SCLK / MOSI / MISO', 'SPI'], ['TP606', 'START', '—'],
            ['TP607', 'такт ADS 2,048 МГц', 'меандр'], ['TP608', 'DRDY', '—'], ['TP609', 'триггер', '—'],
            ['TP610', 'включение генератора', '3,3 В']]
    y3 = sp.table(ax, xt, ytop - 7, [40, 52, 22], rows, fs=6.8, aligns=['left', 'left', 'center'])
    # порядок подключения
    sp.block(ax, xt, y3 - 6, [
        'Вставить плату отладки ESP32-S3-DevKitC-1 в гнёзда J5, J6 (антенна за правый край).',
        'Подать питание по USB платы отладки: горит D2; проверить TP501 = 5 В, TP504 = 5,0 В, TP505 = 3,3 В.',
        'Прошивка: включить генератор (IO15 = 1), сбросить ADS (RESET), START общий; читать N1/N2 по своим CS, '
        'готовность — по DRDY N1.',
        'Подключить электроды кабелем IDC-20 к J1 (каналы 1–8) и J2 (9–16): REF — вывод 17, BIAS — вывод 18.',
        'Триггер: 3,3–12 В на J7 (1 = +, 2 = −), на IO41 — инверсный уровень.',
        'Светодиоды: D2 — питание, D4 — связь (IO40), D5 — запись (IO39).'], 172, fs=7.2, title='Как подключить', num='1.')
    return fig, ax


with PdfPages(os.path.join(DR, 'Наглядный_чертёж.pdf')) as pdf:
    for i, fn in enumerate((simple_sheet1, simple_sheet2), 1):
        fig, ax = fn()
        bad = sp.check(fig, ax, 'наглядный лист %d' % i)
        if bad:
            problems.append('наглядный лист %d: наездов %d' % (i, bad))
        S.save(pdf, fig, os.path.join(DR, 'Наглядный_лист%d.png' % i))
# ======================================================================== паспорт
n_parts = len(STAGE)
write(os.path.join(PKG, 'ПАСПОРТ.txt'), '''
ПЛАТА УСИЛИТЕЛЯ БИОПОТЕНЦИАЛОВ ЭЭГ/ЭМГ НА ADS1299 — паспорт пакета
Обозначение: %(asm)s (сборка), %(pcb)s (плата печатная). Дата выпуска пакета: %(date)s.
Знак на плате: подпись «solkon» (шелкография, левый нижний угол).

1. Назначение
Отладочная плата для съёма ЭЭГ/ЭМГ: 32 дифференциальных канала (этап 1 — 16), передача данных платой отладки
ESP32-S3 (Wi-Fi). Требования — ТЗ «ТЗ_ЭЭГ-ЭМГ_плата_ADS1299.docx»; принятые отступления — 05_Схема\\Отступления_от_ТЗ.md.

2. Основные характеристики
  Каналы ................. 32 (4 × ADS1299, 24 бит), этап 1 — каналы 1–16 (N1, N2)
  Частота выборок ........ 250 Гц – 16 кГц, усиление 1–24 (регистры ADS1299)
  Входы .................. 4 разъёма IDC 2×10: нечётные выводы — INx+, чётные — INx−, 17 — REF (SRB1),
                           18 — BIAS, 19–20 — земля
  Защита и фильтр входа .. TPD4E05U06 у разъёма; 4,99 кОм + 1 нФ C0G 1 %% на землю на каждом входе (≈32 кГц)
  Смещение (BIAS) ........ выход N1 (392 кОм ‖ 10 нФ), на каждый разъём через 100 кОм (не более 50 мкА)
  Такт ................... общий генератор 2,048 МГц, включается выводом IO15; CLKSEL = 0 у всех ADS1299
  Связь .................. SPI с отдельными CS (IO10/9/14/8), общие START/RESET/PWDN, DRDY от N1
  Питание ................ 5 В от USB платы отладки (или J8); буст TPS61040 6,4 В → фильтр → LT3042 AVDD 5,0 В;
                           TPS7A2033 DVDD 3,3 В
  Прочее ................. датчик движения LSM6DSO (I2C), триггерный вход с оптроном (3,3–12 В), 3 светодиода
  Плата .................. 170 × 120 × 1,6 мм, 4 слоя: 1 — элементы и входы, 2 — сплошная земля,
                           3 — AVDD (аналоговая зона) / DVDD (полоса у микросхем) / земля, 4 — цифровые цепи и земля

3. Состав
  Элементов в схеме ...... %(n)d: этап 1 — %(n1)d, этап 2 — %(n2)d, не устанавливаются — %(n0)d
  Перечни ................ 04_Монтаж (закупка с номерами LCSC и наличием на 27.10.2026), 03_Чертежи — ПЭ3
  Плата отладки .......... ESP32-S3-DevKitC-1 (клон, ряды гнёзд через 25,4 мм) — покупная, вставляется в J5, J6

4. Изготовление и сборка
  Плата печатная — 01_Gerber (README с параметрами заказа), чертёж %(pcb)s.
  Сборка — сборочный чертёж %(asm)sСБ, координаты 04_Монтаж; этап 1 — без элементов этапа 2 (на чертеже штриховые).
  После пайки обязательно отмыть флюс (высокоомные входы).

5. Проверка после сборки
  1) Без платы отладки: сопротивление +5 В – земля и AVDD – земля не меньше единиц кОм (нет КЗ).
  2) С платой отладки по USB: D2 горит; TP501 = 5 В, TP502 ≈ 6,4 В, TP504 = 5,0 В, TP505 = 3,3 В, TP601 = 3,3 В.
  3) IO15 = 1 — на TP607 меандр 2,048 МГц; TPk04 (VREFP) = 4,5 В после включения опоры.
  4) Чтение ID ADS1299 (регистр 0x00) по каждому CS; тестовый сигнал (CONFIG2) — на всех каналах.
  5) Входы закорочены: шум в полосе 0,5–70 Гц — порядка 1 мкВ (ср. кв.) при усилении 24.
  Указания прошивке — 05_Схема\\Записка_по_схеме.md (п. 4а).

6. Проверка проекта
  DRC KiCad — 0 ошибок, 0 предупреждений, 0 неподключённых, расхождений со схемой нет;
  проверки ТЗ по разводке (сплошная земля, входы без переходных и только на верхнем слое, симметрия входов,
  развязка у выводов, цифра вне аналоговой зоны, без прямых углов) — gen\\pcb_checks.py, 9 из 9.

7. Файлы
  01_Gerber ........ фотошаблоны, сверловка, карта сверловки, zip для заказа, README
  02_KiCad ......... проект KiCad 10, eeg.pretty, исходники генератора (gen), модель STEP
  03_Чертежи ....... ЕСКД: %(pcb)s Плата печатная (PDF, PNG, DXF), %(asm)sСБ (A1, 4:1), %(asm)sПЭ3;
                     Наглядный_чертёж.pdf + Наглядный_лист1/2.png
  04_Монтаж ........ перечни (полный, этап 1), координаты установки (этап 1, все), README
  05_Схема ......... схема PDF, записка по схеме, отступления от ТЗ
  06_Изображения ... 3D-виды, слои меди, знак solkon
'''.strip() % dict(asm=CODE_ASM, pcb=CODE_PCB, date=TODAY, n=n_parts, n1=n1, n2=n2, n0=n0))

print('пакет:', PKG)
print('проблем: %d' % len(problems))
for p in problems:
    print('  ', p)
