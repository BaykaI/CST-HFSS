# -*- coding: utf-8 -*-
"""Метеостанция STM32 (ред. A7): контур, расстановка всех деталей по нетлисту схемы.

Плата двусторонняя, детали сверху. Зоны:
  слева  — силовая часть: клеммники АКБ и выхода 12 В рядом на левой кромке, предохранитель, защита от переполюсовки,
           узел SYS_RAW, повышающе-понижающий 12 В (DA5) у клеммника выхода, ниже понижающие 5 В (DA4) и 3,3 В (DA2);
  слева внизу — колодка модуля SIM800L (модуль 40 × 28 над платой, под ним только плоские детали);
  в центре — STM32G071 (DD1), обвязка, SWD, сброс, BOOT0; внизу USB-C + CH340C;
  сверху и справа — разъёмы датчиков и расширения с защитой.
Координаты в мм, начало — левый верхний угол, ось Y вниз. Запуск: KiCad python -I place.py
"""
import math
import os
import sys
import xml.etree.ElementTree as ET

import pcbnew
from pcbnew import VECTOR2I, FromMM

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
PRJ_LIB = os.path.join(ROOT, 'meteo.pretty')
EEG_LIB = r"C:\WORK\eeg\hw\eeg.pretty"
W, H = 120.0, 92.0
F, B = pcbnew.F_Cu, pcbnew.B_Cu

# посадочные места библиотеки проекта Meteostation (её нет в проекте) -> стандартные/свои
FP_MAP = {
    'Meteostation:STM32G071CBT6_LQFP48_ST': 'Package_QFP:LQFP-48_7x7mm_P0.5mm',
    'Meteostation:Samtec_FTSH-105-01-L-DV-K': 'Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD',
    'Meteostation:TI_VAL0015A_TPS552852_3.5x2.5': 'meteo:TI_VAL0015A_WQFN-HR-15_3.5x2.5mm',
    'Meteostation:L_Coilcraft_XGL6030': 'Inductor_SMD:L_Coilcraft_XAL6030-XXX',
    'Meteostation:Phoenix_MKDSN_1.5_2_5.08_1729128':
        'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
}

# ------------------------------------------------------------------ нетлист
NL = ET.parse(os.path.join(ROOT, 'net.xml')).getroot()
PARTS = {}
for c in NL.find('components'):
    ref = c.get('ref')
    dnp = any(p.get('name') == 'dnp' for p in c.iter('property'))
    fields = {f.get('name'): (f.text or '') for f in c.find('fields')} if c.find('fields') is not None else {}
    fields.pop('Footprint', None)
    path = c.find('sheetpath').get('tstamps') + c.findtext('tstamps')
    PARTS[ref] = dict(ref=ref, value=c.findtext('value'), fp=FP_MAP.get(c.findtext('footprint'), c.findtext('footprint')),
                      nets={}, dnp=dnp, fields=fields, path=path)


def short(n):
    """Имена цепей вложенных листов — без пути листа."""
    if n.startswith('/'):
        n = n.rsplit('/', 1)[1]
    if n.startswith('unconnected-'):
        return ''
    return n


for n in NL.find('nets'):
    nm = short(n.get('name'))
    for nd in n:
        if nm:
            PARTS[nd.get('ref')]['nets'][nd.get('pin')] = nm

# ------------------------------------------------------------------ плата
board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
_nets = {}


def P(x, y):
    return VECTOR2I(FromMM(x), FromMM(y))


def net(name):
    if name not in _nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        _nets[name] = n
    return _nets[name]


FP = {}


def load(fpname):
    lib, name = fpname.split(':')
    path = {'meteo': PRJ_LIB, 'eeg': EEG_LIB}.get(lib, os.path.join(LIB, lib + '.pretty'))
    fp = pcbnew.FootprintLoad(path, name)
    assert fp is not None, fpname
    return fp


def put(ref, x, y, rot=0):
    p = PARTS[ref]
    fp = load(p['fp'])
    fp.SetReference(ref)
    fp.SetValue(p['value'])
    board.Add(fp)
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(rot)
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(VECTOR2I(FromMM(1.0), FromMM(1.0)))
    fp.Reference().SetTextThickness(FromMM(0.15))
    if p['dnp']:
        fp.SetDNP(True)
        fp.SetExcludedFromBOM(True)
        fp.SetExcludedFromPosFiles(True)
    fp.SetPath(pcbnew.KIID_PATH(p['path']))          # связь с символом схемы (обновление платы из схемы)
    for fname, fval in p['fields'].items():          # поля символа (MPN, Datasheet, Description...) — в посадочное место
        fld = fp.GetField(fname) if fp.HasField(fname) else None
        if fld is None:
            fld = pcbnew.PCB_FIELD(fp, fp.GetNextFieldOrdinal(), fname)
            fld.SetVisible(False)
            fld.SetLayer(pcbnew.F_Fab)
            fp.Add(fld)
        fld.SetText(fval)
    for pad in fp.Pads():
        n = p['nets'].get(pad.GetNumber())
        if n:
            pad.SetNet(net(n))
    FP[ref] = fp
    return fp


def put_local(ref, ox, oy, orot, lx, ly, lrot):
    """Деталь узла: координаты в системе узла (ox, oy, поворот orot)."""
    a = math.radians(orot)
    gx = ox + lx * math.cos(a) + ly * math.sin(a)
    gy = oy - lx * math.sin(a) + ly * math.cos(a)
    return put(ref, gx, gy, (lrot + orot) % 360)


def to_global(ox, oy, orot, lx, ly):
    a = math.radians(orot)
    return ox + lx * math.cos(a) + ly * math.sin(a), oy - lx * math.sin(a) + ly * math.cos(a)


# ================================================================== силовая часть
# клеммники: ввод проводов к левой кромке (поворот 270)
XT_X = 6.0
Y_XP13, Y_XP14 = 10.0, 26.0
DA5_O = (27.305, 27.94, 180)       # TPS552852: силовые выводы вверх (к входу/выходу), дроссель вниз
TPS_A = (6.35, 50.165, 0)       # DA2 3,3 В (узел TPS62933 в локальной системе, узлы на сетке 0,635)
TPS_C = (31.75, 50.165, 0)      # DA4 5 В — правее, ближе к колодке модуля SIM800L
TPS_PARTS = {'DA4': dict(U='DA4', L='L4', CI='C44', CH='C45', CB='C46', CS='C49', CO1='C47', CO2='C48',
                         RE1='R41', RE2='R42', RF1='R43', RF2='R44'),
             'DA2': dict(U='DA2', L='L2', CI='C32', CH='C33', CB='C34', CS='C37', CO1='C35', CO2='C36',
                         RE1='R33', RE2='R34', RF1='R35', RF2='R36')}


def build_power():
    put('XP13', XT_X, Y_XP13, 270)
    put('XP14', XT_X, Y_XP14, 270)
    put('FU1', 16.0, 6.0, 0)
    put('Q1', 38.0, 8.5, 180)
    put('R52', 43.2, 3.0, 0)
    put('VD12', 47.2, 5.6, 180)
    put('VD11', 50.0, 11.5, 90)
    put('R4', 10.5, 4.2, 0)
    ox, oy, orot = DA5_O
    put_local('DA5', ox, oy, orot, 0, 0, 0)
    put_local('L5', ox, oy, orot, 0, -7.5, 0)
    put_local('C55', ox, oy, orot, -1.25, -2.8, 90)
    put_local('C56', ox, oy, orot, 1.25, -2.8, 90)
    put_local('C51', ox, oy, orot, -2.4, 3.8, 0)
    put_local('C52', ox, oy, orot, -2.4, 6.25, 0)
    put_local('C59', ox, oy, orot, 2.4, 3.8, 180)
    put_local('C60', ox, oy, orot, 2.4, 6.25, 180)
    put('C50', 31.5, 15.9, 180)
    put('C58', 17.5, 15.0, 0)
    put('FU4', 14.0, 23.0, 270)
    put('VD20', 14.2, 30.6, 270)
    # мелочь DA5: каждый вывод выведен отводом на свой ряд сетки (make_board.py), детали — у концов отводов
    for ref, x, y, r in (('R45', 33.4, 26.25, 270), ('R46', 34.9, 26.85, 0), ('R48', 31.9, 27.75, 0), ('R47', 81.8, 50.4, 90),
                         ('R50', 21.21, 26.25, 270), ('R51', 19.4, 26.62, 180), ('R49', 22.71, 27.25, 180),
                         ('C53', 22.23, 28.74, 270), ('C54', 24.2, 27.85, 270), ('C57', 23.0, 30.5, 180)):
        put(ref, x, y, r)
    for o, d in ((TPS_C, TPS_PARTS['DA4']), (TPS_A, TPS_PARTS['DA2'])):
        ox, oy, orot = o
        put_local(d['U'], ox, oy, orot, 0, 0, 0)
        put_local(d['L'], ox, oy, orot, 7.35, 0, 0)
        put_local(d['CH'], ox, oy, orot, -1.25, 2.15, 0)
        put_local(d['CI'], ox, oy, orot, -2.3, 4.6, 0)
        put_local(d['CB'], ox, oy, orot, 2.25, 0.6, 270)
        put_local(d['CO1'], ox, oy, orot, 13.3, 2.3, 270)
        put_local(d['CO2'], ox, oy, orot, 16.65, 2.3, 270)
        put_local(d['CS'], ox, oy, orot, 2.15, -2.45, 90)
        put_local(d['RF2'], ox, oy, orot, 0.6, -2.9, 90)
        put_local(d['RF1'], ox, oy, orot, 0.6, -5.95, 270)
        put_local(d['RE2'], ox, oy, orot, -2.3, -2.15, 180)
        put_local(d['RE1'], ox, oy, orot, -2.3, -3.75, 0)


build_power()

# ================================================================== модуль SIM800L (слева внизу)
# Колодка 1×7 вертикально у правого края зоны модуля; модуль ~40 × 28 лежит над платой влево (SIM_ZONE).
# Под модулем — только плоские детали его обвязки; C14 (470 мкФ, высота 10,5 мм) — снаружи, у вывода 5VIN.
A2_X, A2_Y = 44.6, 62.0
SIM_ZONE = (3.0, 57.0, 46.6, 88.6)


def build_gsm():
    put('A2', A2_X, A2_Y, 0)
    put('C14', 53.0, 66.2, 270)
    put('C15', 41.0, 62.0, 270)
    put('C16', 38.0, 61.6, 90)
    put('C17', 36.0, 61.6, 90)
    put('D2', 41.0, 66.2, 90)
    for ref, y in (('VD29', 68.4), ('R91', 70.3), ('VD28', 72.2), ('R90', 74.1), ('VD14', 76.0)):
        put(ref, 40.4, y, 0)
    put('R92', 36.4, 66.4, 90)
    put('VT2', 40.0, 79.6, 0)
    put('R31', 36.4, 79.6, 90)


build_gsm()

# ================================================================== микроконтроллер, отладка
MCU = (78.0, 40.0)


def build_mcu():
    x, y = MCU
    put('DD1', x, y, 0)
    # питание слева (выводы 4 VBAT, 5 VREF+, 6 VDD, 7 VSS) — развязка вплотную, отводы в make_board.py
    put('C6', 70.9, 40.45, 270)          # VDD 100 нФ
    put('C5', 69.2, 40.45, 270)          # VDD 4,7 мкФ
    put('C3', 67.5, 40.45, 270)          # VBAT/VDD 100 нФ
    put('C2', 71.1, 37.3, 90)           # VREF+ 100 нФ
    put('C1', 69.4, 37.3, 90)           # VREF+ 1 мкФ
    put('R1', 67.7, 37.3, 90)           # VREF+ <- +3V3 (0 Ом)
    put('C4', x - 7.6, y + 6.4, 90)      # NRST
    put('R2', x - 9.4, y + 6.4, 90)
    put('R8', x - 11.2, y + 7.4, 90)     # делитель АКБ (низ) у PA1 12
    put('C8', x - 9.4, y + 9.6, 90)
    put('XP1', 98.0, 50.0, 0)
    put('DA10', 91.4, 50.0, 0)
    put('R5', 91.0, 57.6, 90)
    put('R6', 89.2, 57.6, 90)
    put('XP2', 95.0, 60.0, 90)
    put('SB1', 101.0, 70.0, 0)
    put('HL1', 90.4, 66.0, 0)
    put('R9', 87.0, 66.0, 0)


build_mcu()

# ================================================================== USB-C + CH340C (внизу)
USB_X = 80.0


def build_usb():
    x = USB_X
    put('XS1', x, H - 5.0, 0)
    put('DA1', x, 77.0, 90)
    put('R22', x - 4.0, 77.0, 90)
    put('R23', x + 4.0, 77.0, 90)
    put('VD21', x - 5.6, 77.0, 90)
    put('VD22', x + 5.6, 77.0, 90)
    put('D1', x - 9.4, 77.0, 90)
    put('C11', x - 7.6, 77.0, 90)
    put('R24', x + 7.6, 83.0, 90)
    put('DD10', x, 69.4, 90)
    put('C100', x + 6.8, 72.0, 90)


build_usb()

# ================================================================== разъёмы датчиков и расширения
TOP_Y = 6.0
TOP = [('XP3', 57.0), ('XP4', 72.0), ('XP5', 87.0), ('XP7', 102.0)]
RIGHT_X = 116.6
RIGHT = [('XP8', 14.0), ('XP6', 34.0), ('XP9', 49.0), ('XP11', 58.5)]


def build_conn():
    for ref, x in TOP:
        put(ref, x, TOP_Y, 0)
    for ref, y in RIGHT:
        put(ref, RIGHT_X, y, 270)
    put('L1', 56.0, 18.4, 0)
    put('FU5', 56.0, 21.8, 0)
    put('C9', 60.2, 18.6, 90)
    put('C10', 62.0, 18.6, 90)
    put('R10', 65.0, 16.2, 270)
    put('R12', 66.8, 16.2, 270)
    put('R11', 68.8, 16.2, 90)
    put('R13', 70.6, 16.2, 90)
    esd = {'XP3': ('VD13', 'VD1', 'VD2'), 'XP4': ('VD15', 'VD7', 'VD10'), 'XP5': ('VD25', 'VD8', 'VD9'),
           'XP7': ('VD26', 'VD6', None)}
    for ref, x in TOP:
        for k, vd in enumerate(esd[ref]):
            if vd:
                put(vd, x + 2.5 * (0, 2, 3)[k] if ref != 'XP7' else x + 2.5 * k, TOP_Y + 6.7, 90)
    put('R14', 100.6, 16.2, 90)
    put('R16', 102.4, 16.2, 90)
    xv, xr = RIGHT_X - 7.4, RIGHT_X - 10.2
    for k, (vd, r) in enumerate((('VD27', None), ('VD24', 'R18'), ('VD16', 'R19'), ('VD23', 'R20'), ('VD17', 'R21'))):
        yy = RIGHT[0][1] + 2.5 * k
        put(vd, xv, yy, 0)
        if r:
            put(r, xr, yy, 0)
    for k, (vd, r) in ((0, ('VD4', None)), (2, ('VD3', 'R15')), (3, ('VD5', 'R17'))):
        yy = RIGHT[1][1] + 2.5 * k
        put(vd, xv, yy, 0)
        if r:
            put(r, xr, yy, 180 if r == 'R17' else 0)       # вывод «_IO» — к разъёму
    put('VD18', xv, RIGHT[2][1], 0)
    put('FU2', xr - 1.0, RIGHT[2][1], 0)
    put('VD19', xv, RIGHT[3][1], 0)
    put('FU3', xr - 1.0, RIGHT[3][1], 0)


build_conn()

# крепёжные отверстия M3
HOLES = [(3.5, 3.4), (W - 3.5, 3.4), (3.5, H - 3.4), (W - 3.5, H - 3.4)]


def build_mech():
    for k, (x, y) in enumerate(HOLES, 1):
        fp = load('MountingHole:MountingHole_3.2mm_M3')
        fp.SetReference('H%d' % k)
        fp.Reference().SetVisible(False)
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        board.Add(fp)
        fp.SetPosition(P(x, y))
        FP['H%d' % k] = fp


build_mech()

# ------------------------------------------------------------------ проверка: всё ли расставлено, пересечения двориков
def courtyard_check():
    boxes = []
    for ref, fp in FP.items():
        sh = fp.GetCourtyard(F)
        if sh.OutlineCount() == 0:
            continue
        bb = sh.BBox()
        boxes.append((ref, bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6))
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            ox = min(a[3], b[3]) - max(a[1], b[1])
            oy = min(a[4], b[4]) - max(a[2], b[2])
            if ox > 0.01 and oy > 0.01:
                bad.append('%s-%s %.2fx%.2f' % (a[0], b[0], ox, oy))
    for (r, l, t, rr, bt) in boxes:
        if not r.startswith('H') and r != 'XS1' and (l < 0.3 or t < 0.3 or rr > W - 0.3 or bt > H - 0.3):
            bad.append('%s за краем (%.1f,%.1f,%.1f,%.1f)' % (r, l, t, rr, bt))
    return bad


def outline():
    R = 2.0
    pts = []
    for cx, cy, a0 in ((W - R, R, 270), (W - R, H - R, 0), (R, H - R, 90), (R, R, 180)):
        for k in range(7):
            a = math.radians(a0 + 15 * k)
            pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1))
        board.Add(s)


outline()
if __name__ == '__main__':
    out = os.path.join(ROOT, 'place_test.kicad_pcb')
    pcbnew.SaveBoard(out, board)
    print('не расставлено:', sorted(set(PARTS) - set(FP)))
    print('пересечения:', courtyard_check())
