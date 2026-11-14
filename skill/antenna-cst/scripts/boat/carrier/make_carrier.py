# -*- coding: utf-8 -*-
"""
Плата-носитель сигнализации для лодки (Wio-E5 mini + 3×ADuM1201 + B0505S-1W + LDO + модуль LIS3DH).
Генерируется скриптом под pcbnew (KiCad 10): запускать питоном из комплекта KiCad.
Все размеры в мм, ось Y вниз. Сторона 1 (слева, x < 62) — не развязана, питается от Wio.
Сторона 2 (справа, x > 70) — развязана, питается от B0505S через LDO.
"""
import sys, os
import pcbnew
from pcbnew import VECTOR2I, FromMM as mm

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "boat_carrier.kicad_pcb")
LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"

W, H = 104.0, 72.0               # габариты платы
TRACK, PWR = 0.25, 0.5           # ширина сигнальных и силовых дорожек
VIA_D, VIA_DR = 0.8, 0.4

board = pcbnew.BOARD()
ds = board.GetDesignSettings()
try:
    ds.m_CopperEdgeClearance = mm(0.3)
except Exception:
    pass

# ---------------------------------------------------------------- сети
_nets = {}
def net(name):
    if name not in _nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        _nets[name] = n
    return _nets[name]

for n in ("GND", "5V", "3V3", "SCK", "MOSI", "MISO", "NSS", "D10", "D9",
          "GND_ISO", "5V_ISO", "3V3_ISO", "SCL_I", "SDA_I", "SDO_I", "CS_I", "INT1_I", "INT2_I", "NODE", "ADC1_I"):
    net(n)

# ---------------------------------------------------------------- примитивы
def P(x, y):
    return VECTOR2I(mm(x), mm(y))

def track(points, layer, netname, width=TRACK):
    n = net(netname)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2))
        t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(n)
        board.Add(t)

def via(x, y, netname):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(P(x, y))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    try:
        v.SetWidth(pcbnew.PADSTACK.ALL_LAYERS, mm(VIA_D))
    except Exception:
        v.SetWidth(mm(VIA_D))
    v.SetDrill(mm(VIA_DR))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetNet(net(netname))
    board.Add(v)

def text(s, x, y, layer=pcbnew.F_SilkS, size=1.0, rot=0, thick=0.15, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(thick))
    t.SetTextAngleDegrees(rot)
    if mirror:
        t.SetMirrored(True)
    board.Add(t)

def line(x1, y1, x2, y2, layer=pcbnew.F_SilkS, width=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width))
    board.Add(s)

def rect(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width))
    board.Add(s)

def place(lib, name, ref, x, y, rot=0, value=""):
    fp = pcbnew.FootprintLoad(os.path.join(LIB, lib + ".pretty"), name)
    assert fp is not None, (lib, name)
    fp.SetReference(ref); fp.SetValue(value or name)
    board.Add(fp)
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(rot)
    return fp

def pad_net(fp, num, netname):
    for p in fp.Pads():
        if p.GetNumber() == str(num):
            p.SetNet(net(netname))

def tht_pad(fp, num, x, y, dia=1.7, drill=1.0, square=False):
    pad = pcbnew.PAD(fp)
    pad.SetNumber(str(num))
    pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    shape = pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_CIRCLE
    try:
        pad.SetShape(pcbnew.PADSTACK.ALL_LAYERS, shape)
    except Exception:
        pad.SetShape(shape)
    try:
        pad.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(dia), mm(dia)))
    except Exception:
        pad.SetSize(VECTOR2I(mm(dia), mm(dia)))
    pad.SetDrillSize(VECTOR2I(mm(drill), mm(drill)))
    pad.SetLayerSet(pcbnew.PAD.PTHMask())
    pad.SetPosition(P(x, y))
    fp.Add(pad)
    return pad

def custom_fp(ref, value, x, y):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref); fp.SetValue(value)
    fp.SetPosition(P(x, y))
    board.Add(fp)
    return fp

# ---------------------------------------------------------------- Wio-E5 mini
# Ряды гнёзд на расстоянии 23,0 мм (по Eagle-файлу Seeed: крайние отверстия y = ±11,5).
WX0, WY_TOP, WY_BOT = 20.0, 10.0, 33.0
wio_top = ["5V", "3V3", "DIO", "CLK", "RST", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"]
wio_bot = ["TX2", "RX2", "TX1", "RX1", "D0", "TX", "RX", "A3", "A4", "SDA", "SCL", "GND"]  # от антенны к USB
JW1 = place("Connector_PinSocket_2.54mm", "PinSocket_1x12_P2.54mm_Vertical", "JW1", WX0, WY_TOP, rot=90, value="Wio-E5 верх")
JW2 = place("Connector_PinSocket_2.54mm", "PinSocket_1x12_P2.54mm_Vertical", "JW2", WX0 + 11 * 2.54, WY_BOT, rot=270, value="Wio-E5 низ")
# проверка ориентации: pad1 JW1 должен быть в (20,10), pad12 в (47.94,10); pad1 JW2 в (47.94,33)
def padpos(fp, num):
    for p in fp.Pads():
        if p.GetNumber() == str(num):
            return p.GetPosition().x / 1e6, p.GetPosition().y / 1e6
assert abs(padpos(JW1, 12)[0] - 47.94) < 0.01 and abs(padpos(JW1, 12)[1] - 10.0) < 0.01, padpos(JW1, 12)
assert abs(padpos(JW2, 12)[0] - 20.0) < 0.01 and abs(padpos(JW2, 12)[1] - 33.0) < 0.01, padpos(JW2, 12)
for i, nm in enumerate(wio_top, 1):
    if nm in ("5V", "3V3", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"):
        pad_net(JW1, i, nm)
pad_net(JW2, 12, "GND")
JW1.Reference().SetPosition(P(14.5, 10.0)); JW2.Reference().SetPosition(P(53.5, 33.0))
WIO = {nm: (WX0 + i * 2.54, WY_TOP) for i, nm in enumerate(wio_top)}

# ---------------------------------------------------------------- модули ADuM1201 (3 шт.)
# Левый столбец (сторона 1): VDD1, VOA, VIB, GND1. Правый (сторона 2): VDD2, VIA, VOB, GND2.
# Шаг между рядами модуля 20,32 мм (измерено).
AX_L = 58.0
AX_R = [78.32]   # шаг рядов модуля ADuM1201 = 20,32 мм (измерено 14.10.2026)
AY0 = [8.0, 22.0, 36.0]
ADUM = []
for k, y0 in enumerate(AY0, 1):
    fp = custom_fp("U%d" % k, "ADuM1201 module", AX_L, y0)
    names_l = ["VDD1", "VOA", "VIB", "GND1"]
    names_r = ["VDD2", "VIA", "VOB", "GND2"]
    for i, nm in enumerate(names_l):
        tht_pad(fp, nm, AX_L, y0 + i * 2.54, square=(i == 0))
    for xr in AX_R:
        for i, nm in enumerate(names_r):
            tht_pad(fp, nm, xr, y0 + i * 2.54, square=(i == 0))
    # контур модуля (ориентировочно) на F.Fab
    for (x1, y1, x2, y2) in [(AX_L - 1.5, y0 - 1.5, AX_R[-1] + 1.5, y0 - 1.5), (AX_L - 1.5, y0 + 9.1, AX_R[-1] + 1.5, y0 + 9.1),
                             (AX_L - 1.5, y0 - 1.5, AX_L - 1.5, y0 + 9.1), (AX_R[-1] + 1.5, y0 - 1.5, AX_R[-1] + 1.5, y0 + 9.1)]:
        line(x1, y1, x2, y2, layer=pcbnew.F_Fab, width=0.1)
    ADUM.append(fp)
AD = lambda k, nm: (AX_L if nm in ("VDD1", "VOA", "VIB", "GND1") else AX_R, AY0[k - 1] + ["VDD1", "VOA", "VIB", "GND1", "VDD2", "VIA", "VOB", "GND2"].index(nm) % 4 * 2.54)

# назначение каналов
#  U1: VIB<-SCK  -> VOB=SCL_I ;  VIA<-INT1_I -> VOA=D10
#  U2: VIB<-NSS  -> VOB=CS_I  ;  VIA<-INT2_I -> VOA=D9
#  U3: VIB<-MOSI -> VOB=SDA_I ;  VIA<-SDO_I  -> VOA=MISO
chan = {1: ("SCK", "SCL_I", "INT1_I", "D10"), 2: ("NSS", "CS_I", "INT2_I", "D9"), 3: ("MOSI", "SDA_I", "SDO_I", "MISO")}
for k, (vib, vob, via_, voa) in chan.items():
    fp = ADUM[k - 1]
    pad_net(fp, "VDD1", "3V3"); pad_net(fp, "GND1", "GND"); pad_net(fp, "VIB", vib); pad_net(fp, "VOA", voa)
    pad_net(fp, "VDD2", "3V3_ISO"); pad_net(fp, "GND2", "GND_ISO"); pad_net(fp, "VOB", vob); pad_net(fp, "VIA", via_)

for y0 in AY0:
    track([(AX_L, y0 + 7.62), (AX_L - 2.0, y0 + 7.62)], pcbnew.B_Cu, "GND", PWR)
    track([(AX_R[-1], y0 + 7.62), (AX_R[0], y0 + 7.62), (AX_R[0] - 1.3, y0 + 7.62)], pcbnew.B_Cu, "GND_ISO", PWR)

# ---------------------------------------------------------------- DC-DC B0505S-1W (SIP-4: 1 +Vin, 2 -Vin, 3 +Vout, 4 -Vout)
DCX, DCY = 60.0, 58.0
DC = custom_fp("PS1", "B0505S-1W", DCX, DCY)
for i, nm in enumerate(["5V", "GND", "5V_ISO", "GND_ISO"], 1):
    tht_pad(DC, i, DCX + (i - 1) * 2.54, DCY, dia=1.8, drill=1.0, square=(i == 1))
    pad_net(DC, i, nm)
for (x1, y1, x2, y2) in [(57.97, 55.0, 69.65, 55.0), (57.97, 61.0, 69.65, 61.0), (57.97, 55.0, 57.97, 61.0), (69.65, 55.0, 69.65, 61.0)]:
    line(x1, y1, x2, y2, layer=pcbnew.F_SilkS, width=0.15)

# ---------------------------------------------------------------- LDO
LDO = place("Package_TO_SOT_SMD", "SOT-223-3_TabPin2", "U4", 80.0, 55.0, rot=0, value="AMS1117-3.3")
pad_net(LDO, 1, "GND_ISO"); pad_net(LDO, 2, "3V3_ISO"); pad_net(LDO, 3, "5V_ISO")
JL = place("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", "JL", 87.0, 51.46, rot=0, value="LDO G/O/I")
pad_net(JL, 1, "GND_ISO"); pad_net(JL, 2, "3V3_ISO"); pad_net(JL, 3, "5V_ISO")
CIN = place("Capacitor_SMD", "C_0805_2012Metric", "C1", 74.0, 60.5, rot=0, value="10u")
pad_net(CIN, 1, "GND_ISO"); pad_net(CIN, 2, "5V_ISO")
COUT = place("Capacitor_SMD", "C_0805_2012Metric", "C2", 74.2, 51.0, rot=90, value="22u")
pad_net(COUT, 1, "GND_ISO"); pad_net(COUT, 2, "3V3_ISO")

# ---------------------------------------------------------------- модуль LIS3DH (1x11: VCC GND SCL SDA SDO CS INT1 INT2 ADC1 ADC2 ADC3)
LX, LY0 = 86.0, 8.0
lis_names = ["VCC", "GND", "SCL", "SDA", "SDO", "CS", "INT1", "INT2", "ADC1", "ADC2", "ADC3"]
lis_nets = ["3V3_ISO", "GND_ISO", "SCL_I", "SDA_I", "SDO_I", "CS_I", "INT1_I", "INT2_I", "ADC1_I", None, None]
JS = place("Connector_PinSocket_2.54mm", "PinSocket_1x11_P2.54mm_Vertical", "JS", LX, LY0, rot=0, value="LIS3DH module")
assert abs(padpos(JS, 11)[1] - (LY0 + 25.4)) < 0.01, padpos(JS, 11)
for i, nn in enumerate(lis_nets, 1):
    if nn:
        pad_net(JS, i, nn)
LIS = {nm: (LX, LY0 + i * 2.54) for i, nm in enumerate(lis_names)}
# земля гнезда LIS: явная дорожка в зону (между падами зона не пролезает)
track([LIS["GND"], (88.5, LIS["GND"][1]), (88.5, 45.0), (80.0, 45.0)], pcbnew.B_Cu, "GND_ISO", PWR)
track([(99.5, 10.0), (99.5, 45.0), (88.5, 45.0)], pcbnew.B_Cu, "GND_ISO", PWR)

# ---------------------------------------------------------------- шлейф: ADC1 -R2(100)- NODE; NODE -R1(1k8)- 3V3_ISO; NODE -C3(100n)- GND; NODE -> клеммник
R2 = place("Resistor_SMD", "R_0805_2012Metric", "R2", 93.0, 31.5, rot=90, value="100")
pad_net(R2, 1, "ADC1_I"); pad_net(R2, 2, "NODE")
R1 = place("Resistor_SMD", "R_0805_2012Metric", "R1", 94.0, 36.0, rot=0, value="1k8")
pad_net(R1, 1, "NODE"); pad_net(R1, 2, "3V3_ISO")
C3 = place("Capacitor_SMD", "C_0805_2012Metric", "C3", 94.0, 40.0, rot=0, value="100n")
pad_net(C3, 1, "NODE"); pad_net(C3, 2, "GND_ISO")
JLOOP = place("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", "JX", 93.0, 65.5, rot=0, value="ШЛЕЙФ")
pad_net(JLOOP, 1, "NODE"); pad_net(JLOOP, 2, "GND_ISO")
# положение падов R/C (после поворота): R2 pad1 сверху (90,30.59), pad2 снизу (90,32.41)
r2p1, r2p2 = padpos(R2, 1), padpos(R2, 2)
if r2p1[1] > r2p2[1]:
    r2p1, r2p2 = r2p2, r2p1
    pad_net(R2, 2, "ADC1_I"); pad_net(R2, 1, "NODE")
r1p1, r1p2 = padpos(R1, 1), padpos(R1, 2)
c3p1, c3p2 = padpos(C3, 1), padpos(C3, 2)
cinp1, cinp2 = padpos(CIN, 1), padpos(CIN, 2)
coutp1, coutp2 = padpos(COUT, 1), padpos(COUT, 2)
if coutp1[1] < coutp2[1]:   # pad1 (GND) должен быть сверху
    pass
else:
    coutp1, coutp2 = coutp2, coutp1
    pad_net(COUT, 2, "GND_ISO"); pad_net(COUT, 1, "3V3_ISO")
if cinp1[0] > cinp2[0]:     # pad1 (GND) слева
    cinp1, cinp2 = cinp2, cinp1
    pad_net(CIN, 2, "GND_ISO"); pad_net(CIN, 1, "5V_ISO")
ldo1, ldo2, ldo3 = padpos(LDO, 1), padpos(LDO, 2), padpos(LDO, 3)
jl1, jl2, jl3 = padpos(JL, 1), padpos(JL, 2), padpos(JL, 3)
jx1, jx2 = padpos(JLOOP, 1), padpos(JLOOP, 2)

# ---------------------------------------------------------------- крепёж и контур
for (x, y) in [(5, 5), (99, 5), (5, 67), (99, 52)]:
    place("MountingHole", "MountingHole_3.2mm_M3", "H", x, y)
rect(0, 0, W, H)

# ================================================================ ТРАССИРОВКА
F, B = pcbnew.F_Cu, pcbnew.B_Cu
# --- сторона 1, питание (B.Cu)
track([WIO["5V"], (18.5, 11.5), (18.5, 36.0), (53.0, 36.0), (53.0, 54.0), (DCX, 54.0), (DCX, DCY)], B, "5V", PWR)
track([WIO["3V3"], (22.54, 2.5), (59.5, 2.5), (59.5, AY0[2])], B, "3V3", PWR)
for y0 in AY0:
    track([(59.5, y0), (AX_L, y0)], B, "3V3", PWR)
track([(DCX + 2.54, DCY), (DCX + 2.54, 62.0), (60.0, 62.0)], B, "GND", PWR)      # -Vin -> зона GND
track([WIO["GND"], (32.7, 21.5), (46.67, 21.5), (46.67, 35.0)], B, "GND", TRACK)   # сшивка зоны под Wio
# --- сторона 1, сигналы (F.Cu): дорожки под Wio между рядами, затем вправо к ADuM
# D10 -> U1 VOA (10.54): полоса 12.5, вертикаль 55
track([WIO["D10"], (45.4, 12.5), (55.0, 12.5), (55.0, 10.54), (AX_L, 10.54)], F, "D10")
# SCK -> U1 VIB (13.08): полоса 14, вертикаль 56.5
track([WIO["SCK"], (42.86, 14.0), (56.5, 14.0), (56.5, 13.08), (AX_L, 13.08)], F, "SCK")
# NSS -> U2 VIB (27.08): полоса 15.5, вертикаль 53.5
track([WIO["NSS"], (40.32, 15.5), (53.5, 15.5), (53.5, 27.08), (AX_L, 27.08)], F, "NSS")
# MISO -> U3 VOA (38.54): полоса 17, вертикаль 52
track([WIO["MISO"], (37.78, 17.0), (52.0, 17.0), (52.0, 38.54), (AX_L, 38.54)], F, "MISO")
# MOSI -> U3 VIB (41.08): полоса 18.5, вертикаль 50.5
track([WIO["MOSI"], (35.24, 18.5), (50.5, 18.5), (50.5, 41.08), (AX_L, 41.08)], F, "MOSI")
# D9 -> U2 VOA (24.54): по B.Cu
track([WIO["D9"], (49.5, 11.56), (49.5, 24.54), (AX_L, 24.54)], B, "D9")

# --- сторона 2, питание
# 3V3_ISO: ствол B.Cu x=73.5 от y=8 до 55, стойки к VDD2 (ряд y0) и к VCC LIS, затем к R1
track([(73.5, AY0[0]), (73.5, 55.0)], B, "3V3_ISO", PWR)
for y0 in AY0:
    via(73.5, y0, "3V3_ISO")
    track([(73.5, y0), (AX_R[-1], y0)], F, "3V3_ISO", PWR)
track([(AX_R[-1], AY0[0]), (LIS["VCC"][0], AY0[0]), (97.0, AY0[0]), (97.0, 36.0), r1p2], F, "3V3_ISO", PWR)
via(73.5, 55.0, "3V3_ISO")
track([(73.5, 55.0), ldo2], F, "3V3_ISO", PWR)
track([coutp2, (coutp2[0], 55.0)], F, "3V3_ISO", PWR)
via(coutp1[0] + 1.0, 48.4, "GND_ISO")
track([coutp1, (coutp1[0], 49.4), (coutp1[0] + 1.0, 48.4)], F, "GND_ISO")
track([ldo2, (83.15, ldo2[1])], F, "3V3_ISO", PWR)   # ножка 2 и язычок SOT-223
track([jl2, (83.3, jl2[1])], F, "3V3_ISO", PWR)                 # JL OUT -> язычок SOT-223
# 5V_ISO: +Vout -> вниз -> вправо по B.Cu -> via -> вверх к ножке 3 LDO, C1, JL IN
track([(DCX + 2 * 2.54, DCY), (DCX + 2 * 2.54, 63.5), (ldo3[0], 63.5)], B, "5V_ISO", PWR)
via(ldo3[0], 63.5, "5V_ISO")
track([(ldo3[0], 63.5), ldo3], F, "5V_ISO", PWR)
track([cinp2, (ldo3[0], cinp2[1])], F, "5V_ISO", PWR)
via(cinp1[0] - 1.3, cinp1[1], "GND_ISO")
track([cinp1, (cinp1[0] - 1.3, cinp1[1])], F, "GND_ISO")
track([jl3, (jl3[0], 59.2), (ldo3[0], 59.2)], F, "5V_ISO", PWR)
# -Vout -> зона GND_ISO
track([(DCX + 3 * 2.54, DCY), (DCX + 3 * 2.54, 62.0), (71.5, 62.0)], B, "GND_ISO", PWR)
# ножка 1 LDO (GND) -> зона
via(ldo1[0], 50.8, "GND_ISO")
track([ldo1, (ldo1[0], 50.8)], F, "GND_ISO")

# --- сторона 2, сигналы: от правых падов ADuM (объединить три варианта ряда) к гнезду LIS
def join_row(k, nm):
    y = AY0[k - 1] + ["VDD2", "VIA", "VOB", "GND2"].index(nm) * 2.54
    return y
# U1 VOB (13.08) -> SCL (13.08): прямая
y = join_row(1, "VOB"); track([(AX_R[0], y), LIS["SCL"]], F, "SCL_I")
# U1 VIA (10.54) <- INT1 (23.24): F до 82.4, B вниз, F к паду
y = join_row(1, "VIA"); track([(AX_R[0], y), (82.4, y)], F, "INT1_I"); via(82.4, y, "INT1_I")
track([(82.4, y), (82.4, LIS["INT1"][1])], B, "INT1_I", 0.2); via(82.4, LIS["INT1"][1], "INT1_I")
track([(82.4, LIS["INT1"][1]), LIS["INT1"]], F, "INT1_I")
# U2 VOB (27.08) -> CS (20.70): F до 84.4, B вверх, F к паду
y = join_row(2, "VOB"); track([(AX_R[0], y), (83.93, y)], F, "CS_I"); via(83.93, y, "CS_I")
track([(83.93, y), (83.93, LIS["CS"][1])], B, "CS_I", 0.2); via(83.93, LIS["CS"][1], "CS_I")
track([(83.93, LIS["CS"][1]), LIS["CS"]], F, "CS_I")
# U2 VIA (24.54) <- INT2 (25.78): F с изломом
y = join_row(2, "VIA"); track([(AX_R[0], y), (84.5, y), (85.74, LIS["INT2"][1]), LIS["INT2"]], F, "INT2_I")
# U3 VOB (41.08) -> SDA (15.62): F до 83.4, B вверх, F к паду
y = join_row(3, "VOB"); track([(AX_R[0], y), (83.17, y)], F, "SDA_I"); via(83.17, y, "SDA_I")
track([(83.17, y), (83.17, LIS["SDA"][1])], B, "SDA_I", 0.2); via(83.17, LIS["SDA"][1], "SDA_I")
track([(83.17, LIS["SDA"][1]), LIS["SDA"]], F, "SDA_I")
# U3 VIA (38.54) <- SDO (18.16): F до 85.4, B вверх до 17.0, F наискосок к паду
y = join_row(3, "VIA"); track([(AX_R[0], y), (84.7, y)], F, "SDO_I"); via(84.7, y, "SDO_I")
track([(84.7, y), (84.7, 17.0)], B, "SDO_I", 0.2); via(84.7, 17.0, "SDO_I")
track([(84.7, 17.0), LIS["SDO"]], F, "SDO_I")
# шлейф
track([LIS["ADC1"], (r2p1[0], LIS["ADC1"][1]), r2p1], F, "ADC1_I")
track([r2p2, (r2p2[0], jx1[1]), jx1], F, "NODE")
track([(r2p2[0], r1p1[1]), r1p1], F, "NODE")
track([(r2p2[0], c3p1[1]), c3p1], F, "NODE")
via(c3p2[0] + 1.5, c3p2[1], "GND_ISO")
track([c3p2, (c3p2[0] + 1.5, c3p2[1])], F, "GND_ISO")

# ================================================================ ЗОНЫ ЗЕМЛИ (B.Cu)
def zone(points, netname, layer=pcbnew.B_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(net(netname))
    z.Outline().NewOutline()
    for (x, y) in points:
        z.Outline().Append(mm(x), mm(y))
    try:
        z.SetLocalClearance(mm(0.3))
    except Exception:
        pass
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.4))
    z.SetZoneName(netname)
    board.Add(z)
    return z
zone([(1, 1), (61.5, 1), (61.5, 71), (1, 71)], "GND")
zone([(74, 1), (103, 1), (103, 71), (70, 71), (70, 46), (74, 46)], "GND_ISO")

# ================================================================ ШЕЛКОГРАФИЯ
text("WIO-E5 mini  (USB <-  | антенна ->)", 30.0, 6.5, size=1.2)
for i, nm in enumerate(wio_top):
    text(nm, WX0 + i * 2.54, 13.8, size=0.8, rot=90, thick=0.12)
for i, nm in enumerate(wio_bot):
    text(nm, WX0 + (11 - i) * 2.54, 29.0, size=0.8, rot=90, thick=0.12)
for k, y0 in enumerate(AY0, 1):
    ADUM[k - 1].Reference().SetPosition(P(AX_R[0], y0 - 1.7))
    ADUM[k - 1].Value().SetVisible(False)
    text("VDD1", AX_L - 3.6, y0, size=0.8, thick=0.12)
    text("GND1", AX_L - 3.6, y0 + 7.62, size=0.8, thick=0.12)
DC.Reference().SetPosition(P(63.8, 53.5)); DC.Value().SetVisible(False)
text("B0505S-1W", 63.8, 64.6, size=0.8, thick=0.12)
text("+Vin", DCX, 62.6, size=0.8, thick=0.12); text("-Vin", DCX + 2.54, 62.6, size=0.8, thick=0.12)
text("+Vo", DCX + 5.08, 62.6, size=0.8, thick=0.12); text("-Vo", DCX + 7.62, 62.6, size=0.8, thick=0.12)
text("U4 LDO 3V3", 80.0, 47.8, size=0.9)
text("G", jl1[0] + 1.8, jl1[1], size=0.8, thick=0.12); text("O", jl2[0] + 1.8, jl2[1], size=0.8, thick=0.12); text("I", jl3[0] + 1.8, jl3[1], size=0.8, thick=0.12)
text("JS LIS3DH", 86.0, 3.3, size=1.0)
for i, nm in enumerate(lis_names):
    text(nm, LX + 3.0, LY0 + i * 2.54, size=0.8, thick=0.1)
text("ШЛЕЙФ", 93.5, 57.3, size=1.0)
text("R2 100", 95.3, 30.8, size=0.8, thick=0.12, rot=90)
text("R1 1k8", 97.4, 38.3, size=0.8, thick=0.12); text("C3 100n", 94.0, 41.7, size=0.8, thick=0.12)
text("ИЗОЛЯЦИЯ", 67.4, 30.0, size=1.2, rot=90)
line(65.0, 1.5, 65.0, 50.0, width=0.3)
line(63.8, 66.0, 63.8, 70.5, width=0.3)
text("Сигнализация лодки v1  2026-10", 30.0, 69.5, size=1.0)
text("сторона 1: от Wio", 30.0, 38.0, size=0.9); text("сторона 2: развязана", 88.0, 46.5, size=0.9)

# ================================================================ заливка и сохранение
# заливка зон делается kicad-cli pcb drc --refill-zones --save-board (ZONE_FILLER без GUI падает)
board.SetFileName(OUT)
pcbnew.SaveBoard(OUT, board)
print("saved", OUT)
