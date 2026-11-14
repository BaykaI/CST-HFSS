# -*- coding: utf-8 -*-
"""
Плата-носитель сигнализации для лодки, v3 (однослойная, под фрезеровку).
Отличия от v2: Wio-E5 стоит вертикально у левого края (антенна вниз за край, USB вверх за край),
гнездо LDO под порядок GND-VIN-VOUT, выгрузка меди в зеркале (MIRROR=1) для фрезеровки без ручного зеркалирования.
Запуск: python KiCad make_carrier_v3.py [mirror]
"""
import os, sys
import pcbnew
from pcbnew import VECTOR2I, FromMM as mm

MIRROR = len(sys.argv) > 1 and sys.argv[1] == "mirror"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "boat_carrier_v3_mill_mirror.kicad_pcb" if MIRROR else "boat_carrier_v3.kicad_pcb")
LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"

W, H = 104.0, 72.0
TRK, PWR = 0.6, 1.0
PAD, DRL = 1.9, 0.9
CU, WIRE = pcbnew.B_Cu, pcbnew.F_Cu
LDO_ROWS = 21.4     # модуль AMS1117 с 4 выводами: пара VIN/GND на одном торце, VOUT/GND на другом; между парами 21,4 (22 по наружи штырей)

board = pcbnew.BOARD()
_nets = {}
def net(name):
    if name not in _nets:
        n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); _nets[name] = n
    return _nets[name]

def mx(x):
    return W - x if MIRROR else x
def P(x, y):
    return VECTOR2I(mm(mx(x)), mm(y))

def track(points, netname, width=TRK, layer=CU):
    n = net(netname)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        t = pcbnew.PCB_TRACK(board); t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2))
        t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(n); board.Add(t)

def text(s, x, y, layer=pcbnew.F_SilkS, size=1.0, rot=0, thick=0.15, mirror=False):
    if MIRROR and layer != pcbnew.B_Cu:
        return
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(thick)); t.SetTextAngleDegrees(rot)
    if mirror:
        t.SetMirrored(True)
    board.Add(t)

def line(x1, y1, x2, y2, layer=pcbnew.F_SilkS, width=0.15):
    if MIRROR:
        return
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width)); board.Add(s)

def rect_outline(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, width=0.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width)); board.Add(s)

def box(x1, y1, x2, y2, lw=0.15):
    for a, b, c, d in [(x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)]:
        line(a, b, c, d, width=lw)

def place(lib, name, ref, x, y, rot=0, value=""):
    fp = pcbnew.FootprintLoad(os.path.join(LIB, lib + ".pretty"), name)
    assert fp is not None, (lib, name)
    fp.SetReference(ref); fp.SetValue(value or name); board.Add(fp)
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees((-rot) % 360 if MIRROR else rot)
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            try:
                p.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(PAD), mm(PAD)))
            except Exception:
                p.SetSize(VECTOR2I(mm(PAD), mm(PAD)))
            p.SetDrillSize(VECTOR2I(mm(DRL), mm(DRL)))
    if MIRROR:
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    return fp

def pad_net(fp, num, netname):
    for p in fp.Pads():
        if p.GetNumber() == str(num):
            p.SetNet(net(netname))

def padpos(fp, num):
    for p in fp.Pads():
        if p.GetNumber() == str(num):
            return p.GetPosition().x / 1e6, p.GetPosition().y / 1e6

def tht_pad(fp, num, x, y, dia=PAD, drill=DRL, square=False):
    pad = pcbnew.PAD(fp); pad.SetNumber(str(num)); pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    shape = pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_CIRCLE
    try:
        pad.SetShape(pcbnew.PADSTACK.ALL_LAYERS, shape); pad.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(dia), mm(dia)))
    except Exception:
        pad.SetShape(shape); pad.SetSize(VECTOR2I(mm(dia), mm(dia)))
    pad.SetDrillSize(VECTOR2I(mm(drill), mm(drill))); pad.SetLayerSet(pcbnew.PAD.PTHMask())
    pad.SetPosition(P(x, y)); fp.Add(pad); return pad

def custom_fp(ref, value, x, y):
    fp = pcbnew.FOOTPRINT(board); fp.SetReference(ref); fp.SetValue(value); fp.SetPosition(P(x, y)); board.Add(fp)
    if MIRROR:
        fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    return fp

def axial(ref, value, netA, netB, x1, y1, x2, y2):
    fp = custom_fp(ref, value, (x1 + x2) / 2, (y1 + y2) / 2)
    tht_pad(fp, 1, x1, y1); tht_pad(fp, 2, x2, y2); pad_net(fp, 1, netA); pad_net(fp, 2, netB)
    if x1 == x2:
        box(x1 - 1.2, min(y1, y2) + 1.6, x1 + 1.2, max(y1, y2) - 1.6)
    else:
        box(min(x1, x2) + 1.6, y1 - 1.2, max(x1, x2) - 1.6, y1 + 1.2)
    return fp

def jumper(ref, netname, x1, y1, x2, y2):
    fp = custom_fp(ref, "перемычка", (x1 + x2) / 2, (y1 + y2) / 2)
    tht_pad(fp, 1, x1, y1); tht_pad(fp, 2, x2, y2); pad_net(fp, 1, netname); pad_net(fp, 2, netname)
    track([(x1, y1), (x2, y2)], netname, 0.6, WIRE)
    line(x1, y1, x2, y2, width=0.4)
    fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)
    return fp

# ================================================================ РАЗМЕЩЕНИЕ
# --- Wio-E5 mini вертикально: ряд C (TX2..GND) слева x=9, ряд A (5V..D9) справа x=32; USB вверх, антенна вниз
WXC, WXA, WY1 = 9.0, 26.78, 41.2        # ряды штырей Wio на 17,78 мм (измерено: 18 по наружи)            # WY1 — верхний вывод рядов (5V у ряда A, GND у ряда C)
wio_A = ["5V", "3V3", "DIO", "CLK", "RST", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"]   # сверху вниз
wio_C = ["GND", "SCL", "SDA", "A4", "A3", "RX", "TX", "D0", "RX1", "TX1", "RX2", "TX2"]       # сверху вниз
JWA = place("Connector_PinSocket_2.54mm", "PinSocket_1x12_P2.54mm_Vertical", "JWA", WXA, WY1, rot=0, value="Wio ряд 5V..D9")
JWC = place("Connector_PinSocket_2.54mm", "PinSocket_1x12_P2.54mm_Vertical", "JWC", WXC, WY1, rot=0, value="Wio ряд GND..TX2")
WIO = {nm: (WXA, WY1 + i * 2.54) for i, nm in enumerate(wio_A)}
for i, nm in enumerate(wio_A, 1):
    if nm in ("5V", "3V3", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"):
        pad_net(JWA, i, nm)
pad_net(JWC, 1, "GND")
WIO_CGND = (WXC, WY1)
JWA.Reference().SetPosition(P(WXA + 3.0, WY1 - 2.6)); JWC.Reference().SetPosition(P(WXC - 3.0, WY1 - 2.6))

# --- ADuM1201: левый столбец x=45.5, правый x=65.82; U1 и U3 перевёрнуты, U2 обычный
AXL, AXR = 45.5, 65.82
A0, MP = 30.0, 14.0
AY0 = [A0, A0 + MP, A0 + 2 * MP]
FLIP = [True, False, True]
PIN = {}
ADUM = []
def adum_pins(k):
    l = ["VDD1", "VOA", "VIB", "GND1"]; r = ["VDD2", "VIA", "VOB", "GND2"]
    if FLIP[k - 1]:
        l, r = l[::-1], r[::-1]
    return l, r
for k, y0 in enumerate(AY0, 1):
    fp = custom_fp("U%d" % k, "ADuM1201", AXL, y0)
    l, r = adum_pins(k)
    for i in range(4):
        tht_pad(fp, l[i], AXL, y0 + i * 2.54, square=(l[i] == "VDD1"))
        tht_pad(fp, r[i], AXR, y0 + i * 2.54, square=(r[i] == "VDD2"))
        PIN[(k, l[i])] = (AXL, y0 + i * 2.54); PIN[(k, r[i])] = (AXR, y0 + i * 2.54)
    box(AXL - 1.6, y0 - 1.6, AXR + 1.6, y0 + 9.2)
    fp.Reference().SetPosition(P(55.7, y0 + 3.0))
    ADUM.append(fp)
# каналы: U1 VIB<-MOSI VOB->SDA ; VOA->MISO VIA<-SDO | U2 VIB<-SCK VOB->SCL ; VOA->NSS (не исп.) VIA=VDD2 | U3 VIB<-D10(CS) VOB->CS ; VOA->D9(INT) VIA<-INT1
chan = {1: ("MOSI", "SDA_I", "SDO_I", "MISO"), 2: ("SCK", "SCL_I", "3V3_ISO", "NSS"), 3: ("D10", "CS_I", "INT1_I", "D9")}
for k, (vib, vob, via_, voa) in chan.items():
    fp = ADUM[k - 1]
    pad_net(fp, "VDD1", "3V3"); pad_net(fp, "GND1", "GND"); pad_net(fp, "VIB", vib); pad_net(fp, "VOA", voa)
    pad_net(fp, "VDD2", "3V3_ISO"); pad_net(fp, "GND2", "GND_ISO"); pad_net(fp, "VOB", vob); pad_net(fp, "VIA", via_)

# --- DC-DC B0505S-1W сверху на барьере: 1 GND(-Vin), 2 +Vin, 3 0V(-Vo), 4 +Vo (вывод 1 у точки на корпусе)
DCX, DCY = 48.0, 8.0
DC_ORDER = ["GND", "5V", "GND_ISO", "5V_ISO"]
DC = custom_fp("PS1", "B0505S-1W", DCX, DCY)
for i, nm in enumerate(DC_ORDER, 1):
    tht_pad(DC, i, DCX + (i - 1) * 2.54, DCY, dia=1.9, drill=1.0, square=(i == 1)); pad_net(DC, i, nm)
DCP = {nm: (DCX + i * 2.54, DCY) for i, nm in enumerate(DC_ORDER)}
box(DCX - 2.0, 5.0, DCX + 9.68, 11.0)
DC.Reference().SetPosition(P(DCX + 3.8, 19.4))

# --- LDO: модуль AMS1117 лежит вдоль верхней кромки; пара входа (VIN сверху, GND снизу) слева, пара выхода (VOUT, GND) справа
LDX, LDY = 71.0, 4.4
JLI = place("Connector_PinSocket_2.54mm", "PinSocket_1x02_P2.54mm_Vertical", "JLI", LDX, LDY, rot=0, value="LDO вход VIN GND")
JLO = place("Connector_PinSocket_2.54mm", "PinSocket_1x02_P2.54mm_Vertical", "JLO", LDX + LDO_ROWS, LDY, rot=0, value="LDO выход VOUT GND")
assert abs(padpos(JLI, 2)[1] - (LDY + 2.54)) < 0.01, padpos(JLI, 2)
pad_net(JLI, 1, "5V_ISO"); pad_net(JLI, 2, "GND_ISO"); pad_net(JLO, 1, "3V3_ISO"); pad_net(JLO, 2, "GND_ISO")
LDO = {"VIN": (LDX, LDY), "GND": (LDX, LDY + 2.54), "VOUT": (LDX + LDO_ROWS, LDY), "GND2": (LDX + LDO_ROWS, LDY + 2.54)}
JLI.Reference().SetPosition(P(LDX - 3.0, LDY + 5.0)); JLO.Reference().SetPosition(P(LDX + LDO_ROWS + 3.0, LDY + 5.0))
box(LDX - 1.8, LDY - 3.1, LDX + LDO_ROWS + 1.8, LDY + 2.54 + 3.1)

# --- модуль LIS3DH: гнездо 1x11, SDA/SDO на одной высоте с VOB/VIA U1
LX = 77.5
lis_names = ["VCC", "GND", "SCL", "SDA", "SDO", "CS", "INT1", "INT2", "ADC1", "ADC2", "ADC3"]
LY0 = PIN[(1, "VOB")][1] - 3 * 2.54
JS = place("Connector_PinSocket_2.54mm", "PinSocket_1x11_P2.54mm_Vertical", "JS", LX, LY0, rot=0, value="LIS3DH module")
LIS = {nm: (LX, LY0 + i * 2.54) for i, nm in enumerate(lis_names)}
for i, nn in enumerate(["3V3_ISO", "GND_ISO", "SCL_I", "SDA_I", "SDO_I", "CS_I", "INT1_I", None, "ADC1_I", None, None], 1):
    if nn:
        pad_net(JS, i, nn)
JS.Reference().SetPosition(P(LX, LY0 - 2.4))
assert abs(LIS["SDA"][1] - PIN[(1, "VOB")][1]) < 0.01 and abs(LIS["SDO"][1] - PIN[(1, "VIA")][1]) < 0.01

# --- шлейф: ADC1 -R2- NODE; NODE -R1- 3V3_ISO; NODE -C3- GND_ISO; NODE -> JX
JX = place("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", "JX", 92.5, 62.0, rot=(180 if MIRROR else 0), value="ШЛЕЙФ")
pad_net(JX, 1, "ADC1_I"); pad_net(JX, 2, "GND_ISO")
def dpos(fp, num):
    x, y = padpos(fp, num)
    return (W - x if MIRROR else x, y)
JX1, JX2 = dpos(JX, 1), dpos(JX, 2)
assert abs(JX2[0] - 97.58) < 0.01, JX2
JX.Reference().SetPosition(P(88.0, 57.0))

# --- крепёж, контур
rect_outline(0, 0, W, H)

# ================================================================ ТРАССИРОВКА (B.Cu)
# ---- сторона 1: ряд A Wio -> левый столбец ADuM, вложенные «Г» (нижняя линия поворачивает правее)
routes1 = [
    ("GND",  35.5, PIN[(1, "GND1")]),
    ("MOSI", 36.8, PIN[(1, "VIB")]),
    ("MISO", 38.1, PIN[(1, "VOA")]),
    ("NSS",  39.4, PIN[(2, "VOA")]),
    ("SCK",  40.7, PIN[(2, "VIB")]),
    ("D10",  42.0, PIN[(3, "VIB")]),
    ("D9",   43.3, PIN[(3, "VOA")]),
]
for nm, xv, (tx, ty) in routes1:
    sx, sy = WIO[nm]
    track([(sx, sy), (xv, sy), (xv, ty), (tx, ty)], nm, TRK)
BUS1 = 50.4
track([WIO["3V3"], (28.7, WIO["3V3"][1]), (28.7, 20.0), (BUS1, 20.0)], "3V3", TRK)
track([(BUS1, 20.0), (BUS1, PIN[(3, "VDD1")][1]), PIN[(3, "VDD1")]], "3V3", PWR)
track([(BUS1, 41.0), (AXL, 41.0)], "3V3", PWR)
track([PIN[(1, "VDD1")], PIN[(2, "VDD1")]], "3V3", PWR)
track([PIN[(2, "GND1")], PIN[(3, "GND1")]], "GND", PWR)
track([PIN[(1, "GND1")], (48.0, PIN[(1, "GND1")][1])], "GND", PWR)
track([(AXL, 55.0), (48.0, 55.0)], "GND", PWR)
jumper("J1", "GND", 48.0, PIN[(1, "GND1")][1], 48.0, 55.0)
track([WIO["5V"], (24.0, 38.4), (24.0, 10.5), (DCP["5V"][0], 10.5), DCP["5V"]], "5V", PWR)
track([WIO_CGND, (WXC, 3.2), (DCP["GND"][0], 3.2), DCP["GND"]], "GND", PWR)
track([WIO["GND"], (11.5, WIO["GND"][1]), (11.5, 38.5), (WXC, 38.5), WIO_CGND], "GND", PWR)   # связь земель рядов A и C под Wio

# ---- сторона 2: сигналы
track([PIN[(1, "VOB")], LIS["SDA"]], "SDA_I")
track([PIN[(1, "VIA")], LIS["SDO"]], "SDO_I")
p = PIN[(2, "VOB")]
track([p, (70.6, p[1]), (70.6, 37.2)], "SCL_I")
jumper("J4", "SCL_I", 70.6, 37.2, 70.6, 30.4)
track([(70.6, 30.4), (70.6, LIS["SCL"][1]), LIS["SCL"]], "SCL_I")
track([PIN[(2, "VIA")], PIN[(2, "VDD2")]], "3V3_ISO")
p = PIN[(3, "VOB")]
track([p, (73.2, p[1]), (73.2, LIS["CS"][1]), LIS["CS"]], "CS_I")
p = PIN[(3, "VIA")]
track([p, (74.6, p[1]), (74.6, LIS["INT1"][1]), LIS["INT1"]], "INT1_I")
# ---- сторона 2: питание
BUS2 = 100.5
track([LDO["VOUT"], (BUS2, LDO["VOUT"][1]), (BUS2, 66.8), (AXR, 66.8), PIN[(3, "VDD2")]], "3V3_ISO", PWR)
track([(BUS2, 22.0), (68.0, 22.0), (68.0, 25.0)], "3V3_ISO", PWR)
jumper("J3", "3V3_ISO", 68.0, 25.0, 68.0, 41.0)
track([(68.0, 41.0), (AXR, 41.0)], "3V3_ISO", PWR)
track([PIN[(1, "VDD2")], PIN[(2, "VDD2")]], "3V3_ISO", PWR)
track([(BUS2, LIS["VCC"][1]), LIS["VCC"]], "3V3_ISO", PWR)
GB = 63.5
track([DCP["GND_ISO"], (DCP["GND_ISO"][0], 12.0), (GB, 12.0), (GB, 55.0), (AXR, 55.0)], "GND_ISO", PWR)
track([JX2, (JX2[0], LIS["GND"][1]), LIS["GND"]], "GND_ISO", PWR)
track([(GB, PIN[(1, "GND2")][1]), PIN[(1, "GND2")]], "GND_ISO", PWR)
track([PIN[(2, "GND2")], PIN[(3, "GND2")]], "GND_ISO", PWR)
track([LIS["GND"], (GB, LIS["GND"][1])], "GND_ISO", PWR)
track([LDO["GND2"], (LDO["GND2"][0], 9.5), (GB, 9.5), (GB, 12.0)], "GND_ISO", PWR)
track([LDO["GND"], (LDO["GND"][0], 9.5)], "GND_ISO", PWR)
track([DCP["5V_ISO"], (DCP["5V_ISO"][0], LDO["VIN"][1]), LDO["VIN"]], "5V_ISO", PWR)
# ---- шлейф
track([LIS["ADC1"], (JX1[0], LIS["ADC1"][1]), JX1], "ADC1_I")

# все земли разведены явными дорожками — полигоны без термобарьеров (проще фрезеровать)
for _fp in board.GetFootprints():
    _fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)

# ================================================================ ПОЛИГОНЫ ЗЕМЛИ
def zone(points, netname):
    z = pcbnew.ZONE(board); z.SetLayer(CU); z.SetNet(net(netname)); z.Outline().NewOutline()
    for (x, y) in points:
        z.Outline().Append(mm(mx(x)), mm(y))
    try:
        z.SetLocalClearance(mm(0.8))
    except Exception:
        pass
    z.SetMinThickness(mm(0.8)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.6)); z.SetThermalReliefSpokeWidth(mm(0.8)); z.SetZoneName(netname)
    try:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    except Exception:
        pass
    board.Add(z)
zone([(1, 1), (51.0, 1), (51.0, 71), (1, 71)], "GND")
zone([(62.0, 1), (103, 1), (103, 71), (62.0, 71)], "GND_ISO")

# ================================================================ ШЕЛКОГРАФИЯ (только в прямом варианте)
box(WXC, 25.0, WXA, 71.3)
text("Wio-E5 mini", 20.5, 30.0, size=1.0); text("USB вверх, антенна вниз", 20.5, 33.0, size=0.8, thick=0.12)
for i, nm in enumerate(wio_A):
    text(nm, WXA + 2.8, WY1 + i * 2.54, size=0.8, thick=0.12)
for i, nm in enumerate(wio_C):
    text(nm, WXC - 2.8, WY1 + i * 2.54, size=0.8, thick=0.12)
for k, y0 in enumerate(AY0, 1):
    l, r = adum_pins(k)
    text(l[0], AXL - 3.4, y0, size=0.8, thick=0.12); text(l[3], AXL - 3.4, y0 + 7.62, size=0.8, thick=0.12)
    text(r[0], AXR + 3.4, y0, size=0.8, thick=0.12); text(r[3], AXR + 3.4, y0 + 7.62, size=0.8, thick=0.12)
    if FLIP[k - 1]:
        text("перевёрнут", 55.7, y0 + 6.0, size=0.8, thick=0.12)
for i, nm in enumerate(["GND", "+Vin", "0V", "+Vo"]):
    text(nm, DCX + i * 2.54, 13.2 + (1.6 if i % 2 else 0), size=0.6, thick=0.1)
text("B0505S-1W  (1 у точки)", DCX + 3.8, 16.6, size=0.8, thick=0.12)
text("VIN", LDX - 3.4, LDY, size=0.7, thick=0.12); text("GND", LDX - 3.4, LDY + 2.54, size=0.7, thick=0.12)
text("VOUT", LDX + LDO_ROWS + 3.8, LDY, size=0.7, thick=0.12); text("GND", LDX + LDO_ROWS + 3.4, LDY + 2.54, size=0.7, thick=0.12)
text("LDO AMS1117: VIN и VOUT к кромке, GND внутрь", LDX + LDO_ROWS / 2, LDY + 6.4, size=0.7, thick=0.12)
for i, nm in enumerate(lis_names):
    text(nm, LX - 3.4, LY0 + i * 2.54, size=0.8, thick=0.12)
text("LIS3DH", LX + 6.0, LY0 - 2.6, size=1.0)
text("ШЛЕЙФ", 95.0, 69.0, size=0.9); text("1 ADC1", 92.5, 66.0, size=0.6, thick=0.1); text("2 GND", 97.58, 66.0, size=0.6, thick=0.1)
text("J1", 48.0, 42.5, size=0.8, thick=0.12, rot=90); text("J3", 68.0, 33.0, size=0.8, thick=0.12, rot=90); text("J4", 72.4, 33.8, size=0.8, thick=0.12, rot=90)
text("ИЗОЛЯЦИЯ", 57.0, 70.0, size=1.1)
for ya, yb in [(14.0, 28.4), (39.2, 42.4), (53.2, 56.4), (67.2, 69.0)]:
    line(57.0, ya, 57.0, yb, width=0.3)
text("Сигнализация лодки v3  2026-10", 25.0, 15.0, size=1.0)
text("BOAT v3", 17.9, 63.0, layer=pcbnew.B_Cu, size=2.0, thick=0.4, mirror=not MIRROR)

board.SetFileName(OUT)
pcbnew.SaveBoard(OUT, board)
print("saved", OUT)
