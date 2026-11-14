# -*- coding: utf-8 -*-
"""
Плата-носитель сигнализации для лодки, ОДНОСЛОЙНАЯ версия (v2).
Вся медь на нижнем слое (B.Cu), детали выводные, пересечения через проволочные перемычки J1..J3.
Нормы под домашнее травление: дорожка 0,6 (силовая 1,0), зазор 0,6, площадка 2,0 / отверстие 0,9.
Запуск: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I make_carrier_1l.py
"""
import os
import pcbnew
from pcbnew import VECTOR2I, FromMM as mm

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "boat_carrier_1l.kicad_pcb")
LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"

W, H = 104.0, 72.0
TRK, PWR = 0.6, 1.0          # ширины дорожек
PAD, DRL = 1.9, 0.9          # площадка / отверстие гребёнок и перемычек
CU = pcbnew.B_Cu             # единственный медный слой
WIRE = pcbnew.F_Cu           # «медь» перемычек = провод сверху (для связности DRC)

board = pcbnew.BOARD()
try:
    board.GetDesignSettings().m_CopperEdgeClearance = mm(0.5)
except Exception:
    pass

# ---------------------------------------------------------------- сети и примитивы
_nets = {}
def net(name):
    if name not in _nets:
        n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); _nets[name] = n
    return _nets[name]

def P(x, y):
    return VECTOR2I(mm(x), mm(y))

def track(points, netname, width=TRK, layer=CU):
    n = net(netname)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2)); t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(n)
        board.Add(t)

def text(s, x, y, layer=pcbnew.F_SilkS, size=1.0, rot=0, thick=0.15, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(thick)); t.SetTextAngleDegrees(rot)
    if mirror:
        t.SetMirrored(True)
    board.Add(t)

def line(x1, y1, x2, y2, layer=pcbnew.F_SilkS, width=0.15):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width)); board.Add(s)

def rect(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, width=0.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width)); board.Add(s)

def place(lib, name, ref, x, y, rot=0, value=""):
    fp = pcbnew.FootprintLoad(os.path.join(LIB, lib + ".pretty"), name)
    assert fp is not None, (lib, name)
    fp.SetReference(ref); fp.SetValue(value or name); board.Add(fp)
    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    # укрупняем площадки под домашнее травление
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            try:
                p.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(PAD), mm(PAD)))
            except Exception:
                p.SetSize(VECTOR2I(mm(PAD), mm(PAD)))
            p.SetDrillSize(VECTOR2I(mm(DRL), mm(DRL)))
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
        pad.SetShape(pcbnew.PADSTACK.ALL_LAYERS, shape)
        pad.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(dia), mm(dia)))
    except Exception:
        pad.SetShape(shape); pad.SetSize(VECTOR2I(mm(dia), mm(dia)))
    pad.SetDrillSize(VECTOR2I(mm(drill), mm(drill)))
    pad.SetLayerSet(pcbnew.PAD.PTHMask()); pad.SetPosition(P(x, y)); fp.Add(pad)
    return pad

def custom_fp(ref, value, x, y):
    fp = pcbnew.FOOTPRINT(board); fp.SetReference(ref); fp.SetValue(value)
    fp.SetPosition(P(x, y)); board.Add(fp); return fp

def axial(ref, value, netA, netB, x1, y1, x2, y2):
    """выводной резистор/конденсатор: две площадки, сам корпус по силуэту на шелкографии"""
    fp = custom_fp(ref, value, (x1 + x2) / 2, (y1 + y2) / 2)
    tht_pad(fp, 1, x1, y1); tht_pad(fp, 2, x2, y2)
    pad_net(fp, 1, netA); pad_net(fp, 2, netB)
    fp.Value().SetVisible(False)
    dx, dy = x2 - x1, y2 - y1
    L = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / L, dy / L
    # корпус: от 1.6 до L-1.6, ширина 2.4
    bx1, by1 = x1 + ux * 1.6, y1 + uy * 1.6
    bx2, by2 = x2 - ux * 1.6, y2 - uy * 1.6
    nx, ny = -uy * 1.2, ux * 1.2
    for (a, b, c, d) in [(bx1 + nx, by1 + ny, bx2 + nx, by2 + ny), (bx1 - nx, by1 - ny, bx2 - nx, by2 - ny),
                         (bx1 + nx, by1 + ny, bx1 - nx, by1 - ny), (bx2 + nx, by2 + ny, bx2 - nx, by2 - ny)]:
        line(a, b, c, d)
    return fp

def jumper(ref, netname, x1, y1, x2, y2):
    """проволочная перемычка: две площадки + провод (F.Cu) + дуга на шелкографии"""
    fp = custom_fp(ref, "перемычка", (x1 + x2) / 2, (y1 + y2) / 2)
    tht_pad(fp, 1, x1, y1); tht_pad(fp, 2, x2, y2)
    pad_net(fp, 1, netname); pad_net(fp, 2, netname)
    fp.Value().SetVisible(False)
    track([(x1, y1), (x2, y2)], netname, 0.6, WIRE)
    line(x1, y1, x2, y2, width=0.4)
    return fp

# ================================================================ РАЗМЕЩЕНИЕ
# --- Wio-E5 mini: верхний ряд y=10 (5V..D9 слева направо), нижний ряд y=33; ряды на 23,0 мм
WX0, WY_TOP, WY_BOT = 17.46, 10.0, 33.0
wio_top = ["5V", "3V3", "DIO", "CLK", "RST", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"]
wio_bot = ["TX2", "RX2", "TX1", "RX1", "D0", "TX", "RX", "A3", "A4", "SDA", "SCL", "GND"]
JW1 = place("Connector_PinSocket_2.54mm", "PinSocket_1x12_P2.54mm_Vertical", "JW1", WX0, WY_TOP, rot=90, value="Wio-E5 верх")
JW2 = place("Connector_PinSocket_2.54mm", "PinSocket_1x12_P2.54mm_Vertical", "JW2", WX0 + 11 * 2.54, WY_BOT, rot=270, value="Wio-E5 низ")
assert abs(padpos(JW1, 12)[0] - (WX0 + 11 * 2.54)) < 0.01
assert abs(padpos(JW2, 12)[0] - WX0) < 0.01
WIO = {nm: (WX0 + i * 2.54, WY_TOP) for i, nm in enumerate(wio_top)}
for i, nm in enumerate(wio_top, 1):
    if nm in ("5V", "3V3", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"):
        pad_net(JW1, i, nm)
pad_net(JW2, 12, "GND")
JW1.Reference().SetPosition(P(12.0, 10.0)); JW2.Reference().SetPosition(P(50.5, 33.0))

# --- модули ADuM1201: левый столбец x=58 (сторона 1), правый x=78.32 (сторона 2), шаг рядов 20,32
# U1 и U3 обычно (VDD, VOA/VIA, VIB/VOB, GND сверху вниз), U2 перевёрнут на 180°.
AX_L, AX_R = 58.0, 78.32
AY0 = [8.0, 22.0, 36.0]
FLIP = [False, True, False]
ADUM = []
def adum_pins(k):
    """имена выводов модуля k сверху вниз: (левый столбец, правый столбец)"""
    l = ["VDD1", "VOA", "VIB", "GND1"]; r = ["VDD2", "VIA", "VOB", "GND2"]
    if FLIP[k - 1]:
        l, r = l[::-1], r[::-1]
    return l, r
PIN = {}   # (k, name) -> (x, y)
for k, y0 in enumerate(AY0, 1):
    fp = custom_fp("U%d" % k, "ADuM1201", AX_L, y0)
    l, r = adum_pins(k)
    for i in range(4):
        tht_pad(fp, l[i], AX_L, y0 + i * 2.54, square=(l[i] == "VDD1"))
        tht_pad(fp, r[i], AX_R, y0 + i * 2.54, square=(r[i] == "VDD2"))
        PIN[(k, l[i])] = (AX_L, y0 + i * 2.54); PIN[(k, r[i])] = (AX_R, y0 + i * 2.54)
    for (x1, y1, x2, y2) in [(AX_L - 1.6, y0 - 1.6, AX_R + 1.6, y0 - 1.6), (AX_L - 1.6, y0 + 9.2, AX_R + 1.6, y0 + 9.2),
                             (AX_L - 1.6, y0 - 1.6, AX_L - 1.6, y0 + 9.2), (AX_R + 1.6, y0 - 1.6, AX_R + 1.6, y0 + 9.2)]:
        line(x1, y1, x2, y2)
    fp.Reference().SetPosition(P(68.0, y0 - 2.9)); fp.Value().SetVisible(False)
    ADUM.append(fp)

# каналы (назначены так, чтобы линии от Wio ложились без пересечений):
#  U1: VIB<-D10 (CS)   -> VOB=CS_I ;  VIA<-INT1_I -> VOA=D9
#  U2: VIB<-SCK        -> VOB=SCL_I;  VIA (не используется, на VDD2) -> VOA=NSS
#  U3: VIB<-MOSI       -> VOB=SDA_I;  VIA<-SDO_I  -> VOA=MISO
chan = {1: ("D10", "CS_I", "INT1_I", "D9"), 2: ("SCK", "SCL_I", "3V3_ISO", "NSS"), 3: ("MOSI", "SDA_I", "SDO_I", "MISO")}
for k, (vib, vob, via_, voa) in chan.items():
    fp = ADUM[k - 1]
    pad_net(fp, "VDD1", "3V3"); pad_net(fp, "GND1", "GND"); pad_net(fp, "VIB", vib); pad_net(fp, "VOA", voa)
    pad_net(fp, "VDD2", "3V3_ISO"); pad_net(fp, "GND2", "GND_ISO"); pad_net(fp, "VOB", vob); pad_net(fp, "VIA", via_)

# --- DC-DC B0505S-1W: 1 +Vin, 2 -Vin, 3 +Vout, 4 -Vout
DCX, DCY = 60.0, 58.0
DC = custom_fp("PS1", "B0505S-1W", DCX, DCY)
for i, nm in enumerate(["5V", "GND", "5V_ISO", "GND_ISO"], 1):
    tht_pad(DC, i, DCX + (i - 1) * 2.54, DCY, dia=1.9, drill=1.0, square=(i == 1)); pad_net(DC, i, nm)
for (x1, y1, x2, y2) in [(57.97, 55.0, 69.65, 55.0), (57.97, 61.0, 69.65, 61.0), (57.97, 55.0, 57.97, 61.0), (69.65, 55.0, 69.65, 61.0)]:
    line(x1, y1, x2, y2)
DC.Reference().SetPosition(P(63.8, 53.4)); DC.Value().SetVisible(False)

# --- LDO: гнездо 1x3 под модуль AMS1117 (порядок сверху вниз GND, OUT, VIN)
LDX, LDY = 88.0, 51.5
JL = place("Connector_PinSocket_2.54mm", "PinSocket_1x03_P2.54mm_Vertical", "JL", LDX, LDY, rot=0, value="LDO 3V3 G/O/I")
pad_net(JL, 1, "GND_ISO"); pad_net(JL, 2, "3V3_ISO"); pad_net(JL, 3, "5V_ISO")
LDO_G, LDO_O, LDO_I = padpos(JL, 1), padpos(JL, 2), padpos(JL, 3)
assert abs(LDO_I[1] - (LDY + 5.08)) < 0.01
JL.Reference().SetPosition(P(LDX, LDY - 2.2))

# --- гнездо модуля LIS3DH (VCC GND SCL SDA SDO CS INT1 INT2 ADC1 ADC2 ADC3), SCL на одной линии с VOB U2
LX, LY0 = 90.0, 19.46
lis_names = ["VCC", "GND", "SCL", "SDA", "SDO", "CS", "INT1", "INT2", "ADC1", "ADC2", "ADC3"]
lis_nets = ["3V3_ISO", "GND_ISO", "SCL_I", "SDA_I", "SDO_I", "CS_I", "INT1_I", None, "ADC1_I", None, None]
JS = place("Connector_PinSocket_2.54mm", "PinSocket_1x11_P2.54mm_Vertical", "JS", LX, LY0, rot=0, value="LIS3DH module")
for i, nn in enumerate(lis_nets, 1):
    if nn:
        pad_net(JS, i, nn)
LIS = {nm: (LX, LY0 + i * 2.54) for i, nm in enumerate(lis_names)}
assert abs(LIS["SCL"][1] - PIN[(2, "VOB")][1]) < 0.01 and abs(LIS["GND"][1] - PIN[(2, "GND2")][1]) < 0.01
JS.Reference().SetPosition(P(LX, LY0 - 4.6))

# --- шлейф: ADC1 -R2(100)- NODE; NODE -R1(1k8)- 3V3_ISO; NODE -C3(100n)- GND_ISO; NODE -> клеммник JX
R2 = axial("R2", "100", "ADC1_I", "NODE", 92.6, 39.4, 92.6, 47.02)
R1 = axial("R1", "1k8", "3V3_ISO", "NODE", 96.0, 39.4, 96.0, 47.02)
C3 = axial("C3", "100n", "NODE", "GND_ISO", 84.0, 47.02, 84.0, 49.56)
JX = place("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", "JX", 78.58, 59.0, rot=180, value="ШЛЕЙФ")
pad_net(JX, 1, "NODE"); pad_net(JX, 2, "GND_ISO")
JX1, JX2 = padpos(JX, 1), padpos(JX, 2)
# --- конденсаторы LDO (выводные, шаг 2,54): C1 10u на входе, C2 22u на выходе
C1 = axial("C1", "10u", "5V_ISO", "GND_ISO", 85.4, 58.0, 85.4, 55.46)
C2 = axial("C2", "22u", "3V3_ISO", "GND_ISO", 90.54, 54.04, 90.54, 51.5)
for _fp in (C1, C2):
    _fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)

# --- крепёж, контур
for (x, y) in [(5, 5), (97, 8), (5, 67), (99, 66)]:
    place("MountingHole", "MountingHole_3.2mm_M3", "H", x, y)
rect(0, 0, W, H)

# ================================================================ ТРАССИРОВКА (всё на B.Cu)
# ---- сторона 1: сигналы от верхнего ряда Wio к левому столбцу ADuM вложенными «Г»
# (источник правее -> полоса выше и вертикаль правее; цели сверху вниз)
routes1 = [
    # имя      полоса   x вертикали   цель
    ("D9",    11.85,   56.0,  PIN[(1, "VOA")]),
    ("D10",   14.0,    54.6,  PIN[(1, "VIB")]),
    ("SCK",   15.5,    53.2,  PIN[(2, "VIB")]),
    ("NSS",   17.0,    51.8,  PIN[(2, "VOA")]),
    ("MISO",  18.5,    50.4,  PIN[(3, "VOA")]),
    ("MOSI",  20.0,    49.0,  PIN[(3, "VIB")]),
    ("GND",   21.5,    47.6,  PIN[(3, "GND1")]),
]
for nm, lane, xv, (tx, ty) in routes1:
    sx, sy = WIO[nm]
    track([(sx, sy), (sx, lane), (xv, lane), (xv, ty), (tx, ty)], nm)
# ---- сторона 1: питание
# 3V3: вверх от гребёнки, по верхней кромке к VDD1 U1, дальше шина x=64 к паре VDD1 U2/U3
track([WIO["3V3"], (20.0, 3.0), (58.0, 3.0), PIN[(1, "VDD1")]], "3V3", PWR)
track([(58.0, 3.0), (64.0, 3.0), (64.0, 33.0), (58.0, 33.0)], "3V3", PWR)
track([PIN[(2, "VDD1")], PIN[(3, "VDD1")]], "3V3", PWR)          # пара VDD1 (29.62..36)
# GND: пара GND1 U1/U2 (15.62..22) соединена, к GND1 U3 через перемычку J1 (над шиной 3V3)
track([PIN[(1, "GND1")], PIN[(2, "GND1")]], "GND", PWR)
track([(58.0, 18.8), (61.0, 18.8)], "GND", PWR)
jumper("J1", "GND", 61.0, 18.8, 61.0, 41.0)
track([(61.0, 41.0), (61.0, 43.62), PIN[(3, "GND1")]], "GND", PWR)
track([(61.0, 43.62), (62.54, 43.62), (DCX + 2.54, DCY)], "GND", PWR)   # -Vin
# 5V: вокруг левого торца Wio и по низу к +Vin
track([WIO["5V"], (14.0, 10.0), (14.0, 50.0), (DCX, 50.0), (DCX, DCY)], "5V", PWR)

# ---- сторона 2: сигналы
# SCL: прямая (VOB U2 и SCL LIS на одной высоте)
track([PIN[(2, "VOB")], LIS["SCL"]], "SCL_I")
# GND: прямая GND2 U2 -> GND LIS
track([PIN[(2, "GND2")], LIS["GND"]], "GND_ISO", PWR)
# INT1: VIA U1 -> вокруг верха LIS -> INT1 справа
p = PIN[(1, "VIA")]
track([p, (84.0, p[1]), (84.0, 4.0), (93.7, 4.0), (93.7, LIS["INT1"][1]), LIS["INT1"]], "INT1_I")
# CS: VOB U1 -> вокруг верха LIS (внутри петли INT1) -> CS справа
p = PIN[(1, "VOB")]
track([p, (85.5, p[1]), (85.5, 5.5), (92.2, 5.5), (92.2, LIS["CS"][1]), LIS["CS"]], "CS_I")
# SDO: VIA U3 -> вверх -> SDO
p = PIN[(3, "VIA")]
track([p, (83.5, p[1])], "SDO_I")
jumper("J4", "SDO_I", 83.5, p[1], 87.3, 36.4)
track([(87.3, 36.4), (87.3, LIS["SDO"][1]), LIS["SDO"]], "SDO_I")
# SDA: VOB U3 -> вверх -> SDA
p = PIN[(3, "VOB")]
track([p, (85.4, p[1]), (85.4, LIS["SDA"][1]), LIS["SDA"]], "SDA_I")
# неиспользуемый вход VIA U2 -> на VDD2 (соседний вывод)
track([PIN[(2, "VIA")], PIN[(2, "VDD2")]], "3V3_ISO")

# ---- сторона 2: питание 3V3_ISO
# шина по правой кромке x=101.5 от выхода LDO вверх, по верху к VDD2 U1
track([LDO_O, (101.5, LDO_O[1]), (101.5, 2.5), (AX_R, 2.5), PIN[(1, "VDD2")]], "3V3_ISO", PWR)
track([PIN[(2, "VDD2")], PIN[(3, "VDD2")]], "3V3_ISO", PWR)     # пара VDD2 U2/U3 (29.62..36)
# J3: пара VDD2 U2/U3 <- верхняя линия (вдоль левого края столбца)
track([(AX_R, 33.0), (76.3, 33.0)], "3V3_ISO", PWR)
track([(AX_R, 4.5), (76.3, 4.5)], "3V3_ISO", PWR)
jumper("J3", "3V3_ISO", 76.3, 33.0, 76.3, 4.5)
# J2: VCC LIS <- шина (через вертикали INT1/CS)
track([LIS["VCC"], (87.2, LIS["VCC"][1]), (87.2, 17.3)], "3V3_ISO", PWR)
track([(97.6, LIS["VCC"][1]), (101.5, LIS["VCC"][1])], "3V3_ISO", PWR)
jumper("J2", "3V3_ISO", 87.2, 17.3, 97.6, LIS["VCC"][1])
# R1 -> шина
track([padpos(R1, 1), (101.5, padpos(R1, 1)[1])], "3V3_ISO")
# C2 на выходе LDO
track([LDO_O, padpos(C2, 1)], "3V3_ISO", PWR)
# ---- 5V_ISO: +Vout -> вниз -> вправо -> вверх к VIN LDO; C1
track([(DCX + 5.08, DCY), (DCX + 5.08, 63.5), (LDX, 63.5), LDO_I], "5V_ISO", PWR)
track([(LDX, 58.0), padpos(C1, 1)], "5V_ISO", PWR)
# ---- GND_ISO явные дорожки (остальное добирает полигон)
track([(DCX + 7.62, DCY), (71.0, DCY)], "GND_ISO", PWR)          # -Vout в полигон
track([padpos(C1, 2), (padpos(C1, 2)[0], LDO_G[1]), LDO_G], "GND_ISO", PWR)
track([padpos(C2, 2), LDO_G], "GND_ISO", PWR)
track([PIN[(3, "GND2")], (74.5, PIN[(3, "GND2")][1]), (74.5, 52.0), (71.0, 52.0)], "GND_ISO", PWR)
# ---- шлейф
track([LIS["ADC1"], (92.6, LIS["ADC1"][1]), padpos(R2, 1)], "ADC1_I")
track([padpos(R1, 2), padpos(R2, 2), padpos(C3, 1), (JX1[0], 47.02), JX1], "NODE")

# ================================================================ ПОЛИГОНЫ ЗЕМЛИ (B.Cu)
def zone(points, netname):
    z = pcbnew.ZONE(board); z.SetLayer(CU); z.SetNet(net(netname))
    z.Outline().NewOutline()
    for (x, y) in points:
        z.Outline().Append(mm(x), mm(y))
    try:
        z.SetLocalClearance(mm(0.8))
    except Exception:
        pass
    z.SetMinThickness(mm(0.8))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.6)); z.SetThermalReliefSpokeWidth(mm(0.8))
    z.SetZoneName(netname); board.Add(z); return z
zone([(1, 1), (63, 1), (63, 50), (61, 50), (61, 71), (1, 71)], "GND")
zone([(72.5, 1), (103, 1), (103, 71), (70, 71), (70, 50), (72.5, 50)], "GND_ISO")

# ================================================================ ШЕЛКОГРАФИЯ
text("WIO-E5 mini  (USB <-  | антенна ->)", 30.0, 6.5, size=1.2)
for i, nm in enumerate(wio_top):
    text(nm, WX0 + i * 2.54, 13.9, size=0.8, rot=90, thick=0.12)
for i, nm in enumerate(wio_bot):
    text(nm, WX0 + (11 - i) * 2.54, 29.0, size=0.8, rot=90, thick=0.12)
for k, y0 in enumerate(AY0, 1):
    l, r = adum_pins(k)
    text(l[0], AX_L - 3.6, y0, size=0.8, thick=0.12)
    text(l[3], AX_L - 3.6, y0 + 7.62, size=0.8, thick=0.12)
    text(r[0], AX_R + 3.6, y0, size=0.8, thick=0.12)
    text(r[3], AX_R + 3.6, y0 + 7.62, size=0.8, thick=0.12)
text("+Vin", DCX, 62.8, size=0.8, thick=0.12); text("-Vin", DCX + 2.54, 62.8, size=0.8, thick=0.12)
text("+Vo", DCX + 5.08, 62.8, size=0.8, thick=0.12); text("-Vo", DCX + 7.62, 62.8, size=0.8, thick=0.12)
text("B0505S-1W", 63.8, 64.8, size=0.8, thick=0.12)
text("G", LDX + 2.2, LDO_G[1], size=0.8, thick=0.12); text("O", LDX + 2.2, LDO_O[1], size=0.8, thick=0.12); text("I", LDX + 2.2, LDO_I[1], size=0.8, thick=0.12)
text("LIS3DH", 95.0, 13.0, size=1.0)
for i, nm in enumerate(lis_names):
    text(nm, LX - 3.4, LY0 + i * 2.54, size=0.8, thick=0.12)
text("ШЛЕЙФ", 78.6, 66.4, size=1.0)
text("R2 100", 92.6, 49.2, size=0.8, thick=0.12); text("R1 1k8", 98.4, 43.2, size=0.8, thick=0.12, rot=90)
text("C3 100n", 81.6, 48.3, size=0.8, thick=0.12, rot=90)
text("C1 10u", 85.4, 61.3, size=0.8, thick=0.12); text("C2 22u", 93.3, 52.8, size=0.8, thick=0.12)
text("J1", 59.3, 30.0, size=0.8, thick=0.12, rot=90); text("J4", 85.0, 36.6, size=0.8, thick=0.12); text("J2", 92.4, 17.9, size=0.8, thick=0.12); text("J3", 74.9, 18.0, size=0.8, thick=0.12, rot=90)
text("ИЗОЛЯЦИЯ", 66.0, 48.4, size=1.1)
line(67.0, 1.5, 67.0, 49.5, width=0.3)
text("Сигнализация лодки v2  однослойная  2026-10", 28.0, 69.5, size=1.0)
text("BOAT v2", 30.0, 60.0, layer=pcbnew.B_Cu, size=2.0, thick=0.4, mirror=True)   # метка в меди, читается со стороны меди

board.SetFileName(OUT)
pcbnew.SaveBoard(OUT, board)
print("saved", OUT)
