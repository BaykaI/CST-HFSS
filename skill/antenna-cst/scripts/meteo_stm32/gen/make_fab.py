# -*- coding: utf-8 -*-
"""Производственный пакет платы метеостанции: Gerber + сверловка, BOM (CSV/XLSX), координаты монтажа, проект KiCad,
изображения, README с параметрами заказа. Чертежи не делаются (по просьбе пользователя).
Запуск (системный Python): python make_fab.py  ->  ..\\Производство_120x92\\ и ..\\Производство_120x92.zip"""
import csv
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PCB = os.path.join(ROOT, 'Meteostation_STM32.kicad_pcb')
OUT = os.path.join(ROOT, 'Производство_120x92')
NAME = 'Meteostation_STM32'


def run(*a):
    r = subprocess.run([CLI, *a], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        print(r.stdout, r.stderr)
        raise SystemExit('kicad-cli: ошибка')


if os.path.isdir(OUT):
    shutil.rmtree(OUT)
G = os.path.join(OUT, '01_Gerber')
os.makedirs(G)
run('pcb', 'export', 'gerbers', '--layers', 'F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts',
    '--no-protel-ext', '--subtract-soldermask', '--use-drill-file-origin', '-o', G + os.sep, PCB)
run('pcb', 'export', 'drill', '--format', 'excellon', '--excellon-units', 'mm', '--excellon-separate-th',
    '--drill-origin', 'plot', '--generate-map', '--map-format', 'gerberx2', '-o', G + os.sep, PCB)
zg = os.path.join(OUT, NAME + '_gerber.zip')
with zipfile.ZipFile(zg, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(G)):
        z.write(os.path.join(G, f), f)

# ---------------------------------------------------------------- BOM из нетлиста схемы (поля символов)
NL = ET.parse(os.path.join(ROOT, 'net.xml')).getroot()
FP_MAP = {
    'Meteostation:STM32G071CBT6_LQFP48_ST': 'Package_QFP:LQFP-48_7x7mm_P0.5mm',
    'Meteostation:Samtec_FTSH-105-01-L-DV-K': 'Samtec FTSH-105-01-L-DV-K (2x05 1,27 SMD)',
    'Meteostation:TI_VAL0015A_TPS552852_3.5x2.5': 'TI VAL0015A (WQFN-HR-15 3,5x2,5)',
    'Meteostation:L_Coilcraft_XGL6030': 'Coilcraft XGL6030',
    'Meteostation:Phoenix_MKDSN_1.5_2_5.08_1729128': 'Phoenix MKDSN 1,5/2-5,08 (1729128)',
}
rows = {}
dnp = []
for c in NL.find('components'):
    ref = c.get('ref')
    f = {x.get('name'): (x.text or '') for x in c.find('fields')} if c.find('fields') is not None else {}
    if any(p.get('name') == 'dnp' for p in c.iter('property')):
        dnp.append(ref)
        continue
    fp = c.findtext('footprint')
    fp = FP_MAP.get(fp, fp.split(':')[-1])
    key = (c.findtext('value'), fp, f.get('MPN', ''))
    rows.setdefault(key, []).append(ref)


def natkey(r):
    import re
    m = re.match(r'([A-Za-z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


bom = []
for (val, fp, mpn), refs in rows.items():
    refs.sort(key=natkey)
    bom.append([', '.join(refs), len(refs), val, fp, mpn])
bom.sort(key=lambda r: natkey(r[0].split(',')[0]))
hdr = ['Позиционные обозначения', 'Кол-во', 'Номинал', 'Корпус', 'MPN']
with open(os.path.join(OUT, NAME + '_BOM.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(hdr)
    w.writerows(bom)
    if dnp:
        w.writerow([])
        w.writerow(['Не устанавливать (DNP): ' + ', '.join(dnp)])
try:
    import openpyxl
    from openpyxl.styles import Font, Alignment
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'BOM'
    ws.append(hdr)
    for r in bom:
        ws.append(r)
    if dnp:
        ws.append([])
        ws.append(['Не устанавливать (DNP): ' + ', '.join(dnp)])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for col, wd in zip('ABCDE', (42, 8, 22, 46, 26)):
        ws.column_dimensions[col].width = wd
    for row in ws.iter_rows(min_row=2):
        row[0].alignment = Alignment(wrap_text=True, vertical='top')
    wb.save(os.path.join(OUT, NAME + '_BOM.xlsx'))
except ImportError:
    print('openpyxl нет — BOM только CSV')

# ---------------------------------------------------------------- координаты монтажа (от левого нижнего угла)
run('pcb', 'export', 'pos', '--side', 'front', '--format', 'csv', '--units', 'mm', '--use-drill-file-origin',
    '--exclude-dnp', '-o', os.path.join(OUT, NAME + '_CPL_top.csv'), PCB)

# ---------------------------------------------------------------- проект KiCad
K = os.path.join(OUT, '02_KiCad')
os.makedirs(K)
for f in (NAME + '.kicad_pcb', NAME + '.kicad_pro', NAME + '.kicad_sch', '02_Interfaces.kicad_sch', '03_GSM.kicad_sch',
          '04_Bucks.kicad_sch'):
    shutil.copy2(os.path.join(ROOT, f), K)
shutil.copytree(os.path.join(ROOT, 'meteo.pretty'), os.path.join(K, 'meteo.pretty'))
with open(os.path.join(K, 'fp-lib-table'), 'w', encoding='utf-8') as fh:
    fh.write('(fp_lib_table\n  (version 7)\n  (lib (name "meteo")(type "KiCad")(uri "${KIPRJMOD}/meteo.pretty")(options "")(descr "посадки проекта"))\n)\n')
run('pcb', 'export', 'step', '--subst-models', '--force', '-o', os.path.join(K, NAME + '.step'), PCB)

# ---------------------------------------------------------------- изображения
I = os.path.join(OUT, '03_Изображения')
os.makedirs(I)
run('pcb', 'render', '--side', 'top', '--width', '2400', '--height', '1840', '--quality', 'high', '-o', os.path.join(I, 'верх.png'), PCB)
run('pcb', 'render', '--side', 'bottom', '--width', '2400', '--height', '1840', '--quality', 'high', '-o', os.path.join(I, 'низ.png'), PCB)
run('pcb', 'render', '--width', '2400', '--height', '1800', '--quality', 'high', '--rotate', '-45,0,25', '-o',
    os.path.join(I, 'изометрия.png'), PCB)
for f in ('v_F.png', 'v_B.png'):
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        shutil.copy2(p, os.path.join(I, {'v_F.png': 'медь_верх_по_цепям.png', 'v_B.png': 'медь_низ_по_цепям.png'}[f]))

shutil.copy2(os.path.join(HERE, 'README_fab.md'), os.path.join(OUT, 'README.md'))
zp = OUT + '.zip'
if os.path.exists(zp):
    os.remove(zp)
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for dp, dn, fn in os.walk(OUT):
        for f in fn:
            ap = os.path.join(dp, f)
            z.write(ap, os.path.relpath(ap, os.path.dirname(OUT)))
print('пакет:', OUT, '| позиций BOM', len(bom), '| DNP', dnp)
