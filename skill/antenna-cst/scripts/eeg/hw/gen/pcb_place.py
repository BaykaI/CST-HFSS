# -*- coding: utf-8 -*-
"""Плата ЭЭГ/ЭМГ на 4 × ADS1299: контур, слои, расстановка всех деталей из design.py.

Зоны (сверху вниз): разъёмы электродов у верхнего края -> ESD -> фильтры 4,99 кОм + 1 нФ -> ADS1299 (входами вверх)
-> цифровая полоса (шина на нижнем слое) -> питание слева, знак solkon и светодиоды в левом нижнем углу, отладка ESP32
справа внизу (антенна за правым краем). Компактный вариант 27.10.2026: шаг колонок 36 мм, плата отладки поднята к шине.
Координаты в мм, начало — левый верхний угол, ось Y вниз.
"""
import math
import os
import sys

import pcbnew
from pcbnew import VECTOR2I, FromMM

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design  # noqa: E402

LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
PRJ_LIB = os.path.normpath(os.path.join(HERE, '..', 'eeg.pretty'))
PITCH = 36.0                          # шаг колонок ADS1299 (разъёмы IDC 34,2 мм по контуру — зазор ~1,8 мм)
XC = [24.0 + PITCH * k for k in range(4)]   # центры колонок; 24 — разъём J1 не заходит на крепёжное отверстие
G635 = 0.635                          # шаг сетки трассировщика: сдвиги узлов кратны ему — отводы ложатся как в
                                      # проверенной разводке прежней платы 170 × 120
DXE, DYE = -20 * G635, -14 * G635     # сдвиг узла платы отладки (гнёзда, IMU, развязка) от прежнего места
DXP = -12 * G635                      # блок питания — левее, из-под платы отладки
DYB = -15 * G635                      # светодиоды и J8 у нижнего края
Y_J5 = 90.6 + DYE                     # ряд гнезда J5 платы отладки (J6 — на 25,4 мм ниже)
W = 170.0 + DXE                       # 157,3: правые контрольные точки колонки 4 (xc + 22,8) + поле
H = Y_J5 + 28.4                       # 110,1: нижнее гнездо + поле до края
YC = 53.0                             # центр ADS1299
Y_CONN = 8.2                          # нижний ряд (нечётные, IN+) разъёма IDC
Y_ESD = 15.5
Y_R, Y_C = 25.0, 28.6                 # ряды 4,99 кОм и 1 нФ
P_RC = 2.0                            # шаг линий в зоне фильтров

F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
board = pcbnew.BOARD()
board.SetCopperLayerCount(4)
_nets = {}


def P(x, y):
    return VECTOR2I(FromMM(x), FromMM(y))


def net(name):
    if name not in _nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        _nets[name] = n
    return _nets[name]


FP = {}            # ref -> footprint


def place_part(p, x, y, rot):
    lib, name = p['fp'].split(':')
    path = PRJ_LIB if lib == 'eeg' else os.path.join(LIB, lib + '.pretty')
    fp = pcbnew.FootprintLoad(path, name)
    assert fp is not None, p['fp']
    fp.SetReference(p['ref'])
    fp.SetValue(p['value'])
    board.Add(fp)
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(rot)
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(VECTOR2I(FromMM(0.6), FromMM(0.6)))
    fp.Reference().SetTextThickness(FromMM(0.1))
    if p['dnp']:
        fp.SetDNP(True)
    for fname, fval in (('MPN', p.get('mpn', '')), ('Примечание', p.get('note', ''))):
        if 'nets' in p and p.get('lib'):
            fld = pcbnew.PCB_FIELD(fp, fp.GetNextFieldOrdinal(), fname)
            fld.SetText(fval)
            fld.SetVisible(False)
            fld.SetLayer(pcbnew.F_Fab)
            fp.Add(fld)
    for pad in fp.Pads():
        n = p['nets'].get(pad.GetNumber())
        if n:
            pad.SetNet(net(n))
    FP[p['ref']] = fp
    return fp


def x_conn(k):
    """X контакта 1 (IN1P) разъёма колонки k (1..4)."""
    return XC[k - 1] - 11.43


def x_rc(k, i):
    """X линии i (0..15: IN1P, IN1N, IN2P, …) в зоне фильтров."""
    return XC[k - 1] - 16.9 + P_RC * i


POS = {}


def column_positions(k):
    xc = XC[k - 1]
    x1 = x_conn(k)
    POS['J%d' % k] = (x1, Y_CONN, 90)
    for a in range(4):
        POS['D%d' % (k * 100 + a + 1)] = (x1 + 5.08 * a + 1.905, Y_ESD, 90)
    POS['D%d' % (k * 100 + 5)] = (x1 + 20.32 + 1.0, Y_ESD, 90)
    for i in range(16):
        ch, isn = i // 2 + 1, i % 2
        b = k * 100 + (ch - 1) * 4
        POS['R%d' % (b + 1 + isn)] = (x_rc(k, i), Y_R, 270)
        POS['C%d' % (b + 1 + isn)] = (x_rc(k, i) + 1.0, Y_C, 270)
    POS['R%d' % (k * 100 + 65)] = (xc + 16.2, 21.0, 270)       # REF 4,99 кОм
    POS['R%d' % (k * 100 + 63)] = (xc + 18.4, 21.0, 90)        # BIAS 100 кОм (вывод 2 сверху)
    POS['U%d' % k] = (xc, YC, 270)
    c = k * 100 + 40
    # левая сторона (выводы 17–32): внутренний столбец 0603, внешний — объёмные
    POS['C%d' % (c + 1)] = (xc - 10.2, YC - 2.0, 180)            # 100n AVDD 19/21/22
    POS['C%d' % (c + 11)] = (xc - 10.2, YC - 0.25, 180)          # 100n VREFP
    POS['C%d' % (c + 16)] = (xc - 10.2, YC + 1.5, 180)           # 1u VCAP4
    POS['C%d' % (c + 13)] = (xc - 10.2, YC + 3.25, 180)          # 1u VCAP2
    POS['C%d' % (c + 2)] = (xc - 13.6, YC - 3.8, 180)           # 1u AVDD
    POS['C%d' % (c + 5)] = (xc - 13.6, YC - 1.9, 180)           # 10u AVDD
    POS['C%d' % (c + 10)] = (xc - 14.3, YC + 0.4, 180)          # 22u VREFP
    POS['C%d' % (c + 12)] = (xc - 14.3, YC + 3.0, 180)          # 100u VCAP1
    # правая сторона (выводы 64–49): внутренний столбец — то, что ведётся дорожкой (AVDD 59, VCAP3),
    # внешний — AVDD/AVDD1 через слой питания
    POS['C%d' % (c + 4)] = (xc + 10.2, YC - 0.8, 0)             # 1u AVDD 59–58
    POS['C%d' % (c + 15)] = (xc + 10.2, YC + 0.75, 0)           # 100n VCAP3
    POS['C%d' % (c + 14)] = (xc + 10.2, YC + 2.4, 0)            # 1u VCAP3
    POS['C%d' % (c + 3)] = (xc + 13.6, YC + 0.75, 0)            # 100n AVDD 56
    POS['C%d' % (c + 6)] = (xc + 13.6, YC + 2.4, 0)             # 100n AVDD1
    POS['C%d' % (c + 7)] = (xc + 13.6, YC - 1.0, 0)             # 1u AVDD1
    POS['C%d' % (c + 8)] = (xc + 10.2, YC + 7.3, 0)              # 100n DVDD
    POS['C%d' % (c + 9)] = (xc + 10.2, YC + 9.0, 0)              # 1u DVDD
    POS['R%d' % (k * 100 + 61)] = (xc + 13.6, YC + 6.0, 0)      # CLKSEL 10k
    POS['R%d' % (k * 100 + 64)] = (xc + 13.6, YC + 7.8, 0)      # DRDY 100k (N2–N4)
    # контрольные точки: AVDD и VREFP — слева у развязки, цифровые и земля — ниже, за аналоговой зоной
    POS['TP%d' % (k * 100 + 1)] = (xc - 18.3, YC - 3.6, 0)
    POS['TP%d' % (k * 100 + 4)] = (xc - 18.3, YC + 1.4, 0)
    for j, i in enumerate((2, 3, 5, 6)):
        POS['TP%d' % (k * 100 + i)] = (xc + 15.6 + 2.6 * j, YC + 10.4, 0)


for _k in range(1, 5):
    column_positions(_k)
xc1 = XC[0]
POS.update({
    # N1: обратная связь bias, связь с BIAS_DRV, общий 1 нФ на SRB1
    'R180': (xc1 + 8.7, YC - 3.08, 270), 'C180': (xc1 + 10.3, YC - 3.08, 270), 'R162': (xc1 + 9.5, YC - 6.4, 90),
    'C181': (xc1 - 10.2, YC - 5.0, 180),
    # генератор такта и DVDD — в середине цифровой полосы
    'Y1': (85.5 + DXP, 70.5, 0), 'C182': (85.5 + DXP, 67.8, 0),           # между колонками 2 и 3
    'R182': (90.2 + DXP, 70.5, 0), 'R183': (90.2 + DXP, 72.4, 0),
})
# ESP32: гнёзда, контакт 1 — у антенны (справа), J5 — верхний ряд
X_ESP1 = W - 1.9
POS['J5'] = (X_ESP1, Y_J5, 270)
POS['J6'] = (X_ESP1, Y_J5 + 25.4, 270)
# питание (полоса y 79–88 левее платы отладки)
PWR = {
    'FB1': (106.0, 84.0, 0), 'C501': (101.0, 86.0, 90), 'C502': (103.4, 86.6, 90),
    'L3': (96.2, 84.0, 0), 'R506': (91.4, 84.0, 0), 'C503': (88.0, 85.4, 90),
    'L1': (84.0, 82.0, 0), 'U5': (84.0, 86.6, 0), 'D1': (79.5, 82.0, 180),
    'R501': (79.5, 85.5, 0), 'R502': (79.5, 87.3, 0), 'C504': (76.6, 85.5, 90),
    'C505': (75.5, 81.0, 90), 'C506': (73.3, 81.0, 90),
    'L2': (69.0, 82.0, 0), 'R503': (65.2, 82.0, 0), 'C507': (62.5, 84.5, 90),
    'U6': (56.0, 82.5, 0), 'R504': (59.2, 86.4, 270), 'C508': (56.4, 86.8, 270),
    'C509': (51.0, 82.0, 90), 'C510': (48.8, 82.0, 90),
    'U7': (40.0, 82.5, 0), 'C511': (40.0, 86.4, 0), 'C512': (36.6, 79.6, 90), 'C513': (34.2, 79.6, 90),
}
POS.update({k: (x + DXP, y, r) for k, (x, y, r) in PWR.items()})
POS.update({'J8': (36.0, 116.5 + DYB, 90), 'R505': (44.0, 116.5 + DYB, 0), 'D2': (47.3, 116.5 + DYB, 0)})
for i, ref in enumerate(['TP501', 'TP502', 'TP503', 'TP504', 'TP505', 'TP506', 'TP507']):
    POS[ref] = (36.0 + DXP + 6.0 * i, 77.0, 0)
# ESP32: цепи у гнёзд
xj = lambda pin: X_ESP1 - 2.54 * (pin - 1)          # noqa: E731  X контакта гнезда
POS.update({
    'C601': (xj(1) - 2.0, Y_J5 - 3.8, 0), 'C602': (xj(2) - 0.4, Y_J5 - 7.4, 90), 'C603': (xj(22) - 4.0, Y_J5 - 4.0, 90),
    'R601': (xj(18), Y_J5 - 5.6, 90), 'R602': (xj(17), Y_J5 - 5.6, 90), 'R603': (xj(19), Y_J5 - 5.6, 90),
    'R604': (xj(16), Y_J5 - 5.6, 90), 'R605': (xj(15), Y_J5 - 5.6, 90), 'R606': (xj(20), Y_J5 - 5.6, 90),
    'R607': (xj(12), Y_J5 - 5.6, 90), 'R608': (xj(6), Y_J5 - 5.6, 90),
    # IMU под отладкой (низкий корпус), подальше от антенны
    'U8': (132.0 + DXE, 103.0 + DYE, 0), 'C604': (135.5 + DXE, 101.3 + DYE, 0), 'C605': (135.5 + DXE, 103.1 + DYE, 0),
    'C606': (135.5 + DXE, 105.0 + DYE, 0), 'R619': (128.4 + DXE, 101.8 + DYE, 90), 'R620': (126.6 + DXE, 101.8 + DYE, 90),
    # светодиоды у нижнего края
    'R623': (51.0, 116.5 + DYB, 0), 'D4': (54.3, 116.5 + DYB, 0), 'R624': (58.0, 116.5 + DYB, 0), 'D5': (61.3, 116.5 + DYB, 0),
    'H1': (3.2, 3.2, 0), 'H2': (W - 3.2, 3.2, 0), 'H3': (3.2, H - 3.2, 0), 'H4': (xj(22) - 6.0, H - 3.2, 0),
    'H5': (W - 6.0, Y_J5 + 12.7, 0),                 # под платой отладки, между гнёздами — жёсткость правого края
})
# подтяжки шины и контрольные точки — в цифровой полосе над гнездом J5
for i, ref in enumerate(['R609', 'R610', 'R611', 'R612', 'R613', 'R614', 'R615', 'R616', 'R617', 'R618', 'R625']):
    POS[ref] = (xj(22) + 3.0 * i, Y_J5 - 12.6, 90)
for i, ref in enumerate(['TP601', 'TP602', 'TP603', 'TP604', 'TP605', 'TP606', 'TP607', 'TP608', 'TP609', 'TP610']):
    POS[ref] = (xj(22) + 0.5 + 5.3 * i, Y_J5 - 9.0, 0)


def build():
    # контур
    r = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_RECTANGLE)
    r.SetStart(P(0, 0)); r.SetEnd(P(W, H)); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(FromMM(0.1))
    board.Add(r)
    parked = []
    px = W + 10
    py = 5.0
    for p in design.parts:
        if p['ref'].startswith('#'):
            continue
        if p['ref'] in POS:
            x, y, rot = POS[p['ref']]
        else:
            x, y, rot = px, py, 0
            py += 4
            if py > H:
                py, px = 5.0, px + 8
            parked.append(p['ref'])
        place_part(p, x, y, rot)
    # знак — подпись solkon на верхней шелкографии, левый нижний угол между крепёжным отверстием и вилкой питания
    # (рисунок мозга eeg:Logo_Brain_35mm снят по просьбе пользователя 27.10.2026; посадка осталась в библиотеке)
    lp = dict(ref='LOGO2', value='Logo_solkon', fp='eeg:Logo_solkon', nets={}, dnp=False)
    place_part(lp, 19.5, H - 5.6, 0)
    return parked


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    parked = build()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'out', 'place_test.kicad_pcb')
    pcbnew.SaveBoard(out, board)
    print('деталей', len(FP), '| не расставлены:', parked)
    # проверка ориентаций
    def pad(ref, n):
        for pd in FP[ref].Pads():
            if pd.GetNumber() == str(n):
                q = pd.GetPosition()
                return round(q.x / 1e6, 2), round(q.y / 1e6, 2)
    print('J1: 1', pad('J1', 1), '2', pad('J1', 2), '3', pad('J1', 3), '17', pad('J1', 17), '18', pad('J1', 18))
    print('U1: 1', pad('U1', 1), '16', pad('U1', 16), '17', pad('U1', 17), '33', pad('U1', 33), '48', pad('U1', 48), '49', pad('U1', 49), '64', pad('U1', 64))
    print('D101: 1', pad('D101', 1), '10', pad('D101', 10), '5', pad('D101', 5), '3', pad('D101', 3))
    print('R101: 1', pad('R101', 1), '2', pad('R101', 2), 'C101: 1', pad('C101', 1), '2', pad('C101', 2))
    print('C141: 1', pad('C141', 1), '2', pad('C141', 2), 'C144: 1', pad('C144', 1))
    print('J5: 1', pad('J5', 1), '22', pad('J5', 22), 'J6: 1', pad('J6', 1))
