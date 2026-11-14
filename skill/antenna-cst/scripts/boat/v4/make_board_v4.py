# -*- coding: utf-8 -*-
"""
Сторож лодки, плата v4: без модулей, два слоя, под заказ в Резоните (базовый класс: 0,2/0,2, via 0,3/0,7).
LoRa-E5 (STM32WLE5JC) + 3×ADuM1201 SOIC-8 + LIS3DHTR + развязанный DC-DC B0305S + MCP1700 ×2,
защита шлейфа, зуммер TMB12A03, Li-ion 1S, SWD 2×5 1,27 + 1×5 2,54, UART, запасная гребёнка.
Запуск: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I make_board_v4.py
"""
import os, sys
import pcbnew
from pcbnew import VECTOR2I, FromMM as mm

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "boat_v4.kicad_pcb")
LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"

W, H = 72.0, 46.0
TRK, PWR, RF = 0.25, 0.5, 1.2
VIA_D, VIA_DRL = 0.7, 0.35
F, B = pcbnew.F_Cu, pcbnew.B_Cu
XB = 40.0            # середина барьера развязки

board = pcbnew.BOARD()
_nets = {}
def net(name):
    if name not in _nets:
        n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); _nets[name] = n
    return _nets[name]

def P(x, y):
    return VECTOR2I(mm(x), mm(y))

def track(points, netname, width=TRK, layer=F):
    n = net(netname)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        if (x1, y1) == (x2, y2):
            continue
        t = pcbnew.PCB_TRACK(board); t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2))
        t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(n); board.Add(t)

def via(x, y, netname, d=VIA_D, drl=VIA_DRL):
    v = pcbnew.PCB_VIA(board); v.SetPosition(P(x, y)); v.SetWidth(mm(d)); v.SetDrill(mm(drl))
    v.SetLayerPair(F, B); v.SetNet(net(netname)); board.Add(v); return v

MITER_SKIP = set()      # (x, y) углов, которые не скашивать (округление до 0,01)
def miter_corners(cmax=0.8, cmax_pwr=1.0, log=None):
    """Прямые углы дорожек -> два поворота по 45°: во всех точках, где сходятся ровно две ортогональные дорожки
    одного слоя и одной цепи, нет переходного отверстия и нет центра контактной площадки, оба отрезка укорачиваются
    на c и соединяются диагональю. c = min(cmax, L1/2, L2/2)."""
    import math
    def key(v):
        return (round(v.x / 1e6, 2), round(v.y / 1e6, 2))
    vias = {key(t.GetPosition()) for t in board.GetTracks() if t.GetClass() == "PCB_VIA"}
    pads = set()
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            pads.add(key(pd.GetPosition()))
    segs = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    ends = {}
    for t in segs:
        for e in (0, 1):
            ends.setdefault(key(t.GetStart() if e == 0 else t.GetEnd()), []).append((t, e))
    n_done = 0
    for k, lst in list(ends.items()):
        if len(lst) != 2 or k in vias or k in pads or k in MITER_SKIP:
            continue
        (t1, e1), (t2, e2) = lst
        if t1.GetLayer() != t2.GetLayer() or t1.GetNetCode() != t2.GetNetCode():
            continue
        def far(t, e):
            return t.GetEnd() if e == 0 else t.GetStart()
        c0 = t1.GetStart() if e1 == 0 else t1.GetEnd()
        a, b = far(t1, e1), far(t2, e2)
        d1 = (a.x - c0.x, a.y - c0.y); d2 = (b.x - c0.x, b.y - c0.y)
        L1, L2 = math.hypot(*d1), math.hypot(*d2)
        if L1 < 1 or L2 < 1:
            continue
        cosang = (d1[0] * d2[0] + d1[1] * d2[1]) / (L1 * L2)
        if abs(cosang) > 0.05:                      # не прямой угол - оставить
            continue
        w = min(t1.GetWidth(), t2.GetWidth())
        c = min(mm(cmax_pwr if w >= mm(0.45) else cmax), L1 / 2, L2 / 2)
        p1 = VECTOR2I(int(c0.x + d1[0] / L1 * c), int(c0.y + d1[1] / L1 * c))
        p2 = VECTOR2I(int(c0.x + d2[0] / L2 * c), int(c0.y + d2[1] / L2 * c))
        if e1 == 0:
            t1.SetStart(p1)
        else:
            t1.SetEnd(p1)
        if e2 == 0:
            t2.SetStart(p2)
        else:
            t2.SetEnd(p2)
        d = pcbnew.PCB_TRACK(board); d.SetStart(p1); d.SetEnd(p2); d.SetWidth(w); d.SetLayer(t1.GetLayer())
        d.SetNetCode(t1.GetNetCode()); board.Add(d); n_done += 1
    if log is not None:
        log.write("miter corners: %d\n" % n_done)
    return n_done

def text(s, x, y, layer=pcbnew.F_SilkS, size=1.0, rot=0, thick=0.15, mirror=False):
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(thick)); t.SetTextAngleDegrees(rot)
    if mirror:
        t.SetMirrored(True)
    board.Add(t)

def line(x1, y1, x2, y2, layer=pcbnew.F_SilkS, width=0.15):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width)); board.Add(s)

def circle(x, y, r, layer=pcbnew.F_SilkS, width=0.15):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetStart(P(x, y)); s.SetEnd(P(x + r, y)); s.SetLayer(layer); s.SetWidth(mm(width)); board.Add(s)

def rect_outline(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, width=0.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(width)); board.Add(s)

def box(x1, y1, x2, y2, lw=0.15, layer=pcbnew.F_SilkS):
    for a, b, c, d in [(x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)]:
        line(a, b, c, d, layer=layer, width=lw)

def place(lib, name, ref, x, y, rot=0, value="", nets=None):
    fp = pcbnew.FootprintLoad(os.path.join(LIB, lib + ".pretty"), name)
    assert fp is not None, (lib, name)
    fp.SetReference(ref); fp.SetValue(value or name); board.Add(fp)
    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(VECTOR2I(mm(0.8), mm(0.8))); fp.Reference().SetTextThickness(mm(0.12))
    if nets:
        for num, nn in nets.items():
            pad_net(fp, num, nn)
    return fp

def pad_net(fp, num, netname):
    for p in fp.Pads():
        if p.GetNumber() == str(num):
            p.SetNet(net(netname))

def padpos(fp, num):
    for p in fp.Pads():
        if p.GetNumber() == str(num):
            return p.GetPosition().x / 1e6, p.GetPosition().y / 1e6

def custom_fp(ref, value, x, y):
    fp = pcbnew.FOOTPRINT(board); fp.SetReference(ref); fp.SetValue(value); fp.SetPosition(P(x, y)); board.Add(fp)
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(VECTOR2I(mm(0.8), mm(0.8))); fp.Reference().SetTextThickness(mm(0.12))
    return fp

def tht_pad(fp, num, x, y, dia=1.7, drill=0.9, square=False, netname=None):
    pad = pcbnew.PAD(fp); pad.SetNumber(str(num)); pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    shape = pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_CIRCLE
    pad.SetShape(pcbnew.PADSTACK.ALL_LAYERS, shape); pad.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(dia), mm(dia)))
    pad.SetDrillSize(VECTOR2I(mm(drill), mm(drill))); pad.SetLayerSet(pcbnew.PAD.PTHMask())
    pad.SetPosition(P(x, y)); fp.Add(pad)
    if netname:
        pad.SetNet(net(netname))
    return pad

def smd_pad(fp, num, x, y, w, h, netname=None, layer=F):
    pad = pcbnew.PAD(fp); pad.SetNumber(str(num)); pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    pad.SetShape(pcbnew.PADSTACK.ALL_LAYERS, pcbnew.PAD_SHAPE_RECT); pad.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(w), mm(h)))
    if layer == F:
        pad.SetLayerSet(pcbnew.PAD.SMDMask())
    else:
        ls = pcbnew.LSET()
        for l in (pcbnew.B_Cu, pcbnew.B_Mask, pcbnew.B_Paste):
            ls.AddLayer(l)
        pad.SetLayerSet(ls)
    pad.SetPosition(P(x, y)); fp.Add(pad)
    if netname:
        pad.SetNet(net(netname))
    return pad

def npth(x, y, d=3.2):
    fp = custom_fp("H", "отв", x, y); fp.Reference().SetVisible(False)
    pad = pcbnew.PAD(fp); pad.SetNumber(""); pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    pad.SetShape(pcbnew.PADSTACK.ALL_LAYERS, pcbnew.PAD_SHAPE_CIRCLE); pad.SetSize(pcbnew.PADSTACK.ALL_LAYERS, VECTOR2I(mm(d), mm(d)))
    pad.SetDrillSize(VECTOR2I(mm(d), mm(d))); pad.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); pad.SetPosition(P(x, y)); fp.Add(pad)
    circle(x, y, d / 2 + 0.4)

def header(ref, x0, y0, names, pitch=2.54, horizontal=True, value="гребёнка"):
    fp = custom_fp(ref, value, x0, y0)
    pos = {}
    for i, nm in enumerate(names, 1):
        x, y = (x0 + (i - 1) * pitch, y0) if horizontal else (x0, y0 + (i - 1) * pitch)
        tht_pad(fp, i, x, y, 1.7, 1.0, square=(i == 1), netname=nm if nm else None)
        pos[i] = (x, y)
    n = len(names)
    if horizontal:
        box(x0 - 1.27, y0 - 1.27, x0 + (n - 1) * pitch + 1.27, y0 + 1.27)
    else:
        box(x0 - 1.27, y0 - 1.27, x0 + 1.27, y0 + (n - 1) * pitch + 1.27)
    return fp, pos

def r0603(ref, x, y, netA, netB, rot=0, value="R"):
    fp = place("Resistor_SMD", "R_0603_1608Metric", ref, x, y, rot, value, {1: netA, 2: netB}); return fp
def c0603(ref, x, y, netA, netB, rot=0, value="C"):
    fp = place("Capacitor_SMD", "C_0603_1608Metric", ref, x, y, rot, value, {1: netA, 2: netB}); return fp
def c0805(ref, x, y, netA, netB, rot=0, value="C"):
    fp = place("Capacitor_SMD", "C_0805_2012Metric", ref, x, y, rot, value, {1: netA, 2: netB}); return fp
def sot23(ref, x, y, n1, n2, n3, rot=0, value=""):
    fp = place("Package_TO_SOT_SMD", "SOT-23", ref, x, y, rot, value, {1: n1, 2: n2, 3: n3}); return fp

# ================================================================ КОНТУР, ОТВЕРСТИЯ
rect_outline(0, 0, W, H)
for hx, hy in [(3.5, 4.0), (3.5, 42.5), (68.5, 3.5), (68.5, 42.5)]:
    npth(hx, hy)

# ================================================================ МОДУЛЬ LoRa-E5 (U1), ред. 5: повёрнут так, что SPI-выводы смотрят на изоляторы,
# SWD/VCC — на верхнюю гребёнку и LDO, RF — вниз к SMA на середине левого торца.
MX, MY = 14.75, 16.0
U1 = custom_fp("U1", "LoRa-E5 (STM32WLE5JC)", MX, MY)
MOD = {}
def modpad(num, dx, dy, w, h, netname):
    """dx, dy — родные координаты модуля (RF слева); поворот на 90° против часовой: (dx,dy) -> (dy,-dx)."""
    x, y = MX + dy, MY - dx
    smd_pad(U1, num, x, y, h, w, netname); MOD[num] = (x, y)
# родная левая колонка (15..21) -> нижний ряд слева направо: RF, GND, NRST, PA3=UART_RX, PA2=UART_TX, PB10=ISO_EN, PA9=BUZ
for i, (num, nn) in enumerate([(15, "RF"), (16, "GND"), (17, "NRST"), (18, "UART_RX"), (19, "UART_TX"), (20, "ISO_EN"), (21, "BUZ")]):
    modpad(num, -6.0, -3.75 + 1.25 * i, 2.0, 0.9, nn)
# родный нижний ряд (22..28) -> правая колонка снизу вверх: GND, PA0=INT1, PB13=SCK, PB9=CS, PB14=MISO, PA10=MOSI, PB0 (не трогать)
for i, (num, nn) in enumerate([(22, "GND"), (23, "INT1"), (24, "SCK"), (25, "CS"), (26, "MISO"), (27, "MOSI"), (28, None)]):
    modpad(num, -3.75 + 1.25 * i, 6.0, 0.9, 2.0, nn)
# родная правая колонка (1..7) -> верхний ряд справа налево: VCC, GND, PA13, PA14, PB15(своб.), PA15=VBAT_SENSE, PB4(своб.)
for i, (num, nn) in enumerate([(1, "3V3"), (2, "GND"), (3, "SWDIO"), (4, "SWCLK"), (5, None), (6, "VBAT_SENSE"), (7, None)]):
    modpad(num, 6.0, 3.75 - 1.25 * i, 2.0, 0.9, nn)
# родный верхний ряд (8..14) -> левая колонка сверху вниз: PB3, PB7=LED, PB6, PB5, PC1, PC0, GND
for i, (num, nn) in enumerate([(8, None), (9, "LED"), (10, None), (11, None), (12, None), (13, None), (14, "GND")]):
    modpad(num, 3.75 - 1.25 * i, -6.0, 0.9, 2.0, nn)
box(MX - 6, MY - 6, MX + 6, MY + 6, lw=0.2)
text("LoRa-E5", MX, MY - 1.0, size=1.2); text("STM32WLE5JC", MX, MY + 1.2, size=0.8, thick=0.12)
text("1", MX + 3.75, MY - 7.7, size=0.7, thick=0.12)
m = MOD
for num, (vx, vy) in {2: (17.25, 8.4), 14: (8.4, 21.3), 16: (12.25, 23.9), 22: (21.9, 21.2)}.items():
    track([m[num], (vx, vy)], "GND", TRK); via(vx, vy, "GND")

# ================================================================ АНТЕННА (SMA с торца, середина короткой стороны)
# типовой SMA-KE под плату 1,6 мм (фланец 6,45, четыре лапки 1 мм длиной 4 мм по углам, центры на +-2,72): своя посадка
J1 = custom_fp("J1", "SMA-KE 1,6", 2.2, 23.0)
J1.Reference().SetVisible(False)
smd_pad(J1, 1, 2.4, 23.0, 4.0, 1.2, "RF")
for dy in (-2.72, 2.72):
    smd_pad(J1, 2, 2.4, 23.0 + dy, 4.0, 1.5, "GND")
    smd_pad(J1, 2, 2.4, 23.0 + dy, 4.0, 1.5, "GND", layer=B)
    via(5.1, 23.0 + dy, "GND")
    track([(2.4, 23.0 + dy), (5.1, 23.0 + dy)], "GND", PWR); track([(2.4, 23.0 + dy), (5.1, 23.0 + dy)], "GND", PWR, B)
track([(2.4, 23.0), (m[15][0], 23.0), (m[15][0], 22.4)], "RF", RF)

# ================================================================ ГРЕБЁНКА SWD (J3) над модулем, контрольные точки UART внизу
HY = 1.6
J3, J3P = header("J3", 12.26, HY, ["GND", "SWCLK", "SWDIO", "3V3", "NRST"], value="SWD 1x5")
track([(m[4][0], m[4][1] - 1.0), J3P[2]], "SWCLK")
track([(m[3][0], m[3][1] - 1.0), (m[3][0], 4.9), (J3P[3][0], 3.61), J3P[3]], "SWDIO")
TPS = custom_fp("TP1", "UART", 15.0, 27.0)
TPS.Reference().SetVisible(False)
for n, (x, y, nn) in enumerate([(14.75, 25.8, "UART_RX"), (16.0, 27.4, "UART_TX"), (14.3, 29.2, "GND")], 1):
    smd_pad(TPS, n, x, y, 1.2, 1.2, nn)
track([(m[18][0], m[18][1] + 1.0), (14.75, 25.8)], "UART_RX")
track([(m[19][0], m[19][1] + 1.0), (16.0, 27.4)], "UART_TX")

# ================================================================ КНОПКА СБРОСА (под выводом NRST; площадки 1 — верхний ряд, 2 — нижний), СВЕТОДИОД слева
SW1 = place("Button_Switch_SMD", "SW_Push_1P1T_NO_CK_KMR2", "SW1", 10.5, 28.5, 0, "RESET", {1: "NRST", 2: "GND"})
SW1.Reference().SetVisible(False)
SWL, SWR = (8.45, 27.7), (12.55, 27.7)
track([(m[17][0], m[17][1] + 1.0), (m[17][0], 26.75), SWR], "NRST")
track([SWR, SWL], "NRST")
# перемычка NRST к гребёнке по B под корпусом модуля (не под ВЧ-дорожкой): via на вертикали x=13,5
track([(m[17][0], 25.0), (11.7, 25.0), (11.5, 25.2)], "NRST"); via(11.5, 25.2, "NRST")
track([(11.5, 25.2), (11.5, 4.6), (J3P[5][0], 4.6), J3P[5]], "NRST", layer=B)
R6 = r0603("R6", 6.2, 13.5, "LED_A", "LED", 0, "1k")            # 1 -> светодиод, 2 -> PB7
D2 = place("LED_SMD", "LED_0603_1608Metric", "D2", 3.2, 13.5, 0, "LED", {1: "GND", 2: "LED_A"})
track([(m[9][0] - 1.0, m[9][1]), padpos(R6, 2)], "LED")
track([padpos(R6, 1), padpos(D2, 2)], "LED_A")

# ================================================================ ПИТАНИЕ (верхняя полоса): батарея -> защита от переполюсовки -> LDO 3,3 В -> VCC
# SOT-23 rot 0: pad1 верх-лево, pad2 низ-лево, pad3 право; rot 270: pad1 верх-право, pad2 верх-лево, pad3 низ
J5 = place("Connector_JST", "JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", "J5", 31.2, 5.0, 90, "BAT 1S", {1: "VBAT_IN", 2: "GND"})
Q1 = sot23("Q1", 26.7, 5.4, "GND", "VBAT", "VBAT_IN", 0, "SI2301")            # 1 G (верх), 2 S (низ), 3 D (право)
C1 = c0805("C1", 23.6, 5.3, "GND", "VBAT", 90, "10u")
if padpos(C1, 1)[1] > padpos(C1, 2)[1]:
    C1.SetOrientationDegrees(270)                                             # pad1 (GND) сверху, pad2 (VBAT) снизу
U5 = sot23("U5", 20.4, 5.2, "GND", "3V3", "VBAT", 270, "MCP1700-3.3")        # 1 GND (верх-право), 2 VOUT (верх-лево), 3 VIN (низ)
C3 = c0603("C3", 21.3, 9.6, "3V3", "GND", 0, "1u")
track([padpos(J5, 1), (padpos(Q1, 3)[0] + abs(padpos(J5, 1)[1] - padpos(Q1, 3)[1]), padpos(J5, 1)[1]), padpos(Q1, 3)], "VBAT_IN", PWR)
track([padpos(Q1, 1), (padpos(Q1, 1)[0], 3.3)], "GND", TRK); via(padpos(Q1, 1)[0], 3.3, "GND")
track([padpos(Q1, 2), padpos(C1, 2)], "VBAT", PWR)
track([padpos(C1, 2), padpos(U5, 3)], "VBAT", PWR)
track([padpos(C1, 1), (padpos(C1, 1)[0], 3.3)], "GND", TRK); via(padpos(C1, 1)[0], 3.3, "GND")
track([padpos(U5, 1), (padpos(U5, 1)[0], 3.2)], "GND", TRK); via(padpos(U5, 1)[0], 3.2, "GND")
track([padpos(U5, 2), (padpos(U5, 2)[0], 2.6), J3P[4]], "3V3", PWR)
track([padpos(U5, 2), (18.7, padpos(U5, 2)[1] + 0.95), (18.7, 8.2), (m[1][0], 8.6), (m[1][0], 9.0)], "3V3", PWR)
track([(m[1][0] + 0.45, padpos(C3, 1)[1]), padpos(C3, 1)], "3V3", TRK)
track([padpos(C3, 2), (padpos(C3, 2)[0] + 0.9, padpos(C3, 2)[1])], "GND", TRK); via(padpos(C3, 2)[0] + 0.9, padpos(C3, 2)[1], "GND")
TX3 = 37.3                     # магистраль 3V3 по B вдоль края полигона: изоляторы, ключ Q2, зуммер
Y3TOP = 8.5 - 3.325            # вход в магистраль — переходное отвода конденсатора U2 (5,175)
track([padpos(C3, 1), (padpos(C3, 1)[0], 8.6), (21.2, 7.9), (34.6, 7.9), (34.6, 5.6), (35.0, Y3TOP), (35.6, Y3TOP)], "3V3", TRK)
track([(TX3, Y3TOP), (TX3, 44.2)], "3V3", TRK, B)
# делитель батареи у вывода PA15: VBAT приходит коротким переходом по B под линиями SWD (y=7,6)
track([padpos(U5, 3), (padpos(U5, 3)[0], 6.9), (19.9, 7.6), (19.6, 7.6)], "VBAT", TRK); via(19.6, 7.6, "VBAT")
track([(19.6, 7.6), (13.5, 7.6), (13.1, 7.2)], "VBAT", TRK, B); via(13.1, 7.2, "VBAT")
R1 = r0603("R1", 11.0, 7.2, "VBAT", "VBAT_SENSE", 180, "1M")                   # pad1 (VBAT) справа
R2 = r0603("R2", 7.9, 7.2, "VBAT_SENSE", "GND", 180, "1M")                     # pad1 (VBS) справа
C4 = c0603("C4", 9.7, 4.8, "VBAT_SENSE", "GND", 0, "100n")
track([(13.1, 7.2), padpos(R1, 1)], "VBAT", TRK)
track([padpos(R1, 2), padpos(R2, 1)], "VBAT_SENSE", TRK)
track([padpos(R2, 2), (6.1, 7.2)], "GND", TRK); via(6.1, 7.2, "GND")
track([padpos(R2, 1), (padpos(R2, 1)[0], 6.2), (padpos(C4, 1)[0], 5.9), padpos(C4, 1)], "VBAT_SENSE", TRK)
track([padpos(C4, 2), (padpos(C4, 2)[0], 3.6)], "GND", TRK); via(padpos(C4, 2)[0], 3.6, "GND")
track([padpos(R1, 2), (padpos(R1, 2)[0], 8.1), (m[6][0], 8.1), (m[6][0], m[6][1] - 1.0)], "VBAT_SENSE", TRK)

# ================================================================ ЗУММЕР TMB12A03 (внизу, выводы горизонтально) + ключ Q4
BZX, BZY = 26.5, 36.5
BZ = custom_fp("BZ1", "TMB12A03", BZX, BZY)
tht_pad(BZ, 1, BZX + 3.8, BZY, 1.7, 1.0, square=True, netname="3V3")
tht_pad(BZ, 2, BZX - 3.8, BZY, 1.7, 1.0, netname="BUZ_C")
circle(BZX, BZY, 6.0, width=0.2); text("+", BZX + 3.8, BZY - 1.9, size=0.9)
R5 = r0603("R5", 19.3, 25.8, "BUZ", "BUZ_B", 90, "1k")
if padpos(R5, 1)[1] > padpos(R5, 2)[1]:
    R5.SetOrientationDegrees(270)                                             # pad1 (BUZ) сверху
Q4 = sot23("Q4", 19.8, 29.5, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")          # 1 B (верх-лево), 2 E (низ-лево), 3 C (право)
track([(m[21][0], m[21][1] + 1.0), (m[21][0], 24.2), padpos(R5, 1)], "BUZ")
track([padpos(R5, 2), (padpos(R5, 2)[0], 28.1), padpos(Q4, 1)], "BUZ_B")
track([padpos(Q4, 2), (padpos(Q4, 2)[0] - 0.4, 31.4)], "GND", TRK); via(padpos(Q4, 2)[0] - 0.4, 31.4, "GND")
track([padpos(Q4, 3), (21.5, padpos(Q4, 3)[1] + 0.76), (21.5, 35.3), (BZX - 3.8, BZY)], "BUZ_C")
via(TX3, 33.6, "3V3"); track([(TX3, 33.6), (33.2, 33.6), (BZX + 3.8, BZY)], "3V3", PWR)

# ================================================================ РАЗВЯЗАННОЕ ПИТАНИЕ: ключ Q2, DC-DC B0305S, LDO стороны 2
Q2 = sot23("Q2", 34.0, 43.0, "ISO_EN", "3V3", "3V3_SW", 90, "SI2301")         # rot 90: 1 G (низ-лево), 2 S (низ-право), 3 D (верх)
PS = custom_fp("PS1", "B0305S-1WR3", XB, 36.0)
DCP = {}
for i, nn in enumerate(["GND", "3V3_SW", "GND_ISO", "5V_ISO"]):
    x = XB - 3.81 + 2.54 * i
    tht_pad(PS, i + 1, x, 36.0, 1.5, 0.8, square=(i == 0), netname=nn); DCP[nn] = (x, 36.0)
box(XB - 5.8, 33.0, XB + 5.8, 39.0, lw=0.2); text("B0305S", XB, 31.9, size=0.9); text("1", XB - 5.0, 37.6, size=0.7, thick=0.12)
C5 = c0805("C5", 37.46, 40.6, "GND", "3V3_SW", 0, "4u7")
C6 = c0805("C6", 42.54, 40.6, "GND_ISO", "5V_ISO", 0, "4u7")
U6 = sot23("U6", 47.0, 36.0, "GND_ISO", "3V3_ISO", "5V_ISO", 180, "MCP1700-3.3")
C7 = c0603("C7", 46.0, 39.3, "5V_ISO", "GND_ISO", 0, "1u")
C8 = c0603("C8", 50.0, 36.0, "3V3_ISO", "GND_ISO", 90, "1u")
if padpos(C8, 1)[1] > padpos(C8, 2)[1]:
    C8.SetOrientationDegrees(270)
# ISO_EN: PB10 (нижний ряд) -> вниз по x=17,25 -> вдоль нижней кромки -> вверх к затвору Q2
track([(m[20][0], m[20][1] + 1.0), (m[20][0], 43.2), (18.65, 44.6), (padpos(Q2, 1)[0], 44.6), padpos(Q2, 1)], "ISO_EN")
via(TX3, 44.2, "3V3"); track([(TX3, 44.2), (padpos(Q2, 2)[0] + 0.26, 44.2), padpos(Q2, 2)], "3V3", TRK)
track([padpos(Q2, 3), (35.1, 42.4), (37.9, 42.4), (padpos(C5, 2)[0], 41.9), padpos(C5, 2)], "3V3_SW", PWR)
track([padpos(C5, 2), (DCP["3V3_SW"][0], padpos(C5, 2)[1] - 1.05), DCP["3V3_SW"]], "3V3_SW", PWR)
track([padpos(C5, 1), (DCP["GND"][0], padpos(C5, 1)[1] - 2.9), DCP["GND"]], "GND", PWR)

# ================================================================ ИЗОЛЯТОРЫ ADuM1201: 1 VDD1 2 VOA 3 VIB 4 GND1 | 5 GND2 6 VOB 7 VIA 8 VDD2
ADUM_ROWS = {"U2": 8.5, "U3": 16.8, "U4": 25.1}
ADUM_NETS = {
    "U2": {1: "3V3", 2: None, 3: "MOSI", 4: "GND", 5: "GND_ISO", 6: "SDA_I", 7: "GND_ISO", 8: "3V3_ISO"},
    "U3": {1: "3V3", 2: "MISO", 3: "CS", 4: "GND", 5: "GND_ISO", 6: "CS_I", 7: "SDO_I", 8: "3V3_ISO"},
    "U4": {1: "3V3", 2: "INT1", 3: "SCK", 4: "GND", 5: "GND_ISO", 6: "SCL_I", 7: "INT1_I", 8: "3V3_ISO"},
}
ADUM, AP, CAPS1, CAPS2 = {}, {}, {}, {}
for i, (ref, y) in enumerate(ADUM_ROWS.items()):
    ADUM[ref] = place("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", ref, XB, y, 0, "ADuM1201", {k: v for k, v in ADUM_NETS[ref].items() if v})
    AP[ref] = {n: padpos(ADUM[ref], n) for n in range(1, 9)}
    CAPS1[ref] = c0603("C1%d" % (i + 1), 35.6, y - 4.1, "GND", "3V3", 90, "100n")
    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.7, y - 4.1, "GND_ISO", "3V3_ISO", 90, "100n")
    for cc in (CAPS1[ref], CAPS2[ref]):
        if padpos(cc, 1)[1] > padpos(cc, 2)[1]:
            cc.SetOrientationDegrees(270)
for ref, vy in [("U2", 11.2), ("U3", 19.4), ("U4", 27.8)]:
    track([AP[ref][5], (42.3, AP[ref][5][1] + 0.5), (42.3, vy)], "GND_ISO", TRK); via(42.3, vy, "GND_ISO")
track([AP["U4"][4], (36.5, AP["U4"][4][1]), (36.5, 28.4)], "GND", TRK); via(36.5, 28.4, "GND")
track([AP["U2"][4], (35.6, AP["U2"][4][1]), padpos(CAPS1["U3"], 1)], "GND", TRK)
track([AP["U3"][4], (35.6, AP["U3"][4][1]), padpos(CAPS1["U4"], 1)], "GND", TRK)
for ref, (vx, vy) in {"U2": (43.7, 2.6), "U3": (43.0, 11.3), "U4": (42.6, 20.4)}.items():
    track([padpos(CAPS2[ref], 1), (vx, padpos(CAPS2[ref], 1)[1]), (vx, vy)], "GND_ISO", TRK); via(vx, vy, "GND_ISO")
XI = AP["U2"][6][0] + 0.9    # выход с правых площадок изоляторов (43,38)
track([AP["U2"][7], (XI + 0.2, AP["U2"][7][1]), (43.9, AP["U2"][7][1] - 0.3)], "GND_ISO", TRK)   # неиспользуемый вход VIA -> GND2
via(43.9, AP["U2"][7][1] - 0.3, "GND_ISO")
for ref, y in ADUM_ROWS.items():
    yv = y - 3.325
    via(TX3, yv, "3V3")
    track([(TX3, yv), (padpos(CAPS1[ref], 2)[0], yv), padpos(CAPS1[ref], 2)], "3V3", TRK)
    track([padpos(CAPS1[ref], 2), (AP[ref][1][0] - 0.9, AP[ref][1][1]), AP[ref][1]], "3V3", TRK)

# ================================================================ ВЕЕР SPI: правая колонка модуля -> изоляторы, всё сверху; одна перемычка SCK по B
XR = m[27][0] + 1.0          # правая кромка площадок правой колонки (21,75)
XA = AP["U2"][3][0] - 0.9    # подход к площадкам изоляторов слева (36,6)
def fan(num, ref, pin, xturn):
    y0, y1 = m[num][1], AP[ref][pin][1]
    d = abs(y1 - y0)
    track([(XR, y0), (xturn, y0), (xturn + d, y1), (XA, y1), AP[ref][pin]], ADUM_NETS[ref][pin])
fan(27, "U2", 3, 26.0)       # MOSI   (вверх)
fan(26, "U3", 2, 27.5)       # MISO   (вниз, диагональ y = x - 12,75)
fan(25, "U3", 3, 27.6)       # CS     (вниз, y = x - 11,6)
fan(23, "U4", 2, 24.2)       # INT1   (вниз, y = x - 5,7)
# SCK: у модуля выше INT1, у изолятора ниже — пересечение через короткую перемычку по B
track([(XR, m[24][1]), (23.0, m[24][1])], "SCK"); via(23.0, m[24][1], "SCK")
track([(23.0, m[24][1]), (23.0, 20.2)], "SCK", layer=B); via(23.0, 20.2, "SCK")
track([(23.0, 20.2), (23.0 + (AP["U4"][3][1] - 20.2), AP["U4"][3][1]), (XA, AP["U4"][3][1]), AP["U4"][3]], "SCK")

# ================================================================ ДАТЧИК LIS3DHTR (LGA-16) и его обвязка
LX, LY = 50.0, 15.0
U7 = place("Package_LGA", "LGA-16_3x3mm_P0.5mm", "U7", LX, LY, 0, "LIS3DHTR",
           {1: "3V3_ISO", 4: "SCL_I", 5: "GND_ISO", 6: "SDA_I", 7: "SDO_I", 8: "CS_I", 10: "GND_ISO", 11: "INT1_I", 12: "GND_ISO", 14: "3V3_ISO", 16: "ADC_N"})
LP = {n: padpos(U7, n) for n in range(1, 17)}
C9 = c0603("C9", 47.4, 11.4, "GND_ISO", "3V3_ISO", 90, "100n")
if padpos(C9, 1)[1] > padpos(C9, 2)[1]:
    C9.SetOrientationDegrees(270)                                             # pad1 (GND) сверху, pad2 (3V3_ISO) снизу
C10 = c0603("C10", 51.8, 11.0, "3V3_ISO", "GND_ISO", 0, "1u")
# земли датчика
track([LP[5], (LP[5][0], LP[5][1] + 0.45), (48.3, 16.72), (47.9, 16.72)], "GND_ISO", TRK); via(47.9, 16.72, "GND_ISO")
track([LP[10], (51.9, LP[10][1]), (52.3, 15.65), (52.3, 16.3)], "GND_ISO", TRK); via(52.3, 16.3, "GND_ISO")
track([LP[12], (52.0, LP[12][1]), (52.0, 13.5)], "GND_ISO", TRK); via(52.0, 13.5, "GND_ISO")
track([padpos(C9, 1), (padpos(C9, 1)[0], 9.7)], "GND_ISO", TRK); via(padpos(C9, 1)[0], 9.7, "GND_ISO")
track([padpos(C10, 2), (53.4, padpos(C10, 2)[1] - 0.4)], "GND_ISO", TRK); via(53.4, padpos(C10, 2)[1] - 0.4, "GND_ISO")

# ================================================================ ЗАЩИТА ШЛЕЙФА (узел ADC_N на шине x=57,8)
NX = 57.8
R7 = r0603("R7", NX, 6.3, "3V3_ISO", "ADC_N", 90, "330k")
if padpos(R7, 1)[1] > padpos(R7, 2)[1]:
    R7.SetOrientationDegrees(270)                                             # pad1 (3V3_ISO) сверху
C18 = c0603("C18", 59.4, 9.6, "ADC_N", "GND_ISO", 0, "100n")
D4 = sot23("D4", 59.8, 13.2, "GND_ISO", "3V3_ISO", "ADC_N", 180, "BAT54S")    # rot 180: 1 низ-право, 2 верх-право, 3 лево (общий -> шина)
Z1 = sot23("Z1", 63.5, 9.0, "GND_ISO", None, "3V3_ISO", 0, "BZX84C3V6")      # 1 верх-лево, 3 право
RA = place("Resistor_SMD", "R_2512_6332Metric", "RA", 62.0, 20.6, 0, "47k 1W", {1: "ADC_N", 2: "N_MID"})
RB = place("Resistor_SMD", "R_2512_6332Metric", "RB", 62.0, 26.1, 0, "47k 1W", {1: "JX1", 2: "N_MID"})
D3 = place("Diode_SMD", "D_SMB", "D3", 62.0, 30.6, 0, "SMBJ33CA", {1: "JX1", 2: "GND_ISO"})
JX = place("Connector_JST", "JST_XH_S2B-XH-A_1x02_P2.50mm_Horizontal", "JX", 59.0, 36.0, 0, "ШЛЕЙФ JST XH", {1: "JX1", 2: "GND_ISO"})

# ================================================================ ТРАССИРОВКА, сторона 2
VI = 55.0
track([DCP["5V_ISO"], (DCP["5V_ISO"][0], 40.6), padpos(C6, 2)], "5V_ISO", PWR)
track([DCP["GND_ISO"], (DCP["GND_ISO"][0], 40.6), padpos(C6, 1)], "GND_ISO", PWR)
track([padpos(C6, 1), (42.6, 40.6), (42.6, 39.0)], "GND_ISO", TRK); via(42.6, 39.0, "GND_ISO")
track([DCP["5V_ISO"], padpos(U6, 3)], "5V_ISO", PWR)
track([padpos(U6, 3), (padpos(U6, 3)[0], 38.5), (padpos(C7, 1)[0], 38.5), padpos(C7, 1)], "5V_ISO", TRK)
track([padpos(U6, 2), (padpos(C8, 1)[0], padpos(U6, 2)[1]), padpos(C8, 1)], "3V3_ISO", PWR)
track([padpos(U6, 2), (49.0, padpos(U6, 2)[1]), (49.0, 34.2)], "3V3_ISO", PWR); via(49.0, 34.2, "3V3_ISO")
track([(49.0, 34.2), (VI, 34.2), (VI, 5.4), (45.0, 5.4)], "3V3_ISO", PWR, B)
track([(45.0, 5.4), (44.6, 5.4), (44.6, 21.5)], "3V3_ISO", TRK, B)
for ref, y in ADUM_ROWS.items():
    yv = 21.5 if ref == "U4" else y - 3.325
    via(44.6, yv, "3V3_ISO")
    track([(44.6, yv), (padpos(CAPS2[ref], 2)[0], yv), padpos(CAPS2[ref], 2)], "3V3_ISO", TRK)
    track([padpos(CAPS2[ref], 2), (AP[ref][8][0] + 0.9, AP[ref][8][1]), AP[ref][8]], "3V3_ISO", TRK)
# питание датчика: вывод 14 и C10 от шины через переходное (54,2; 12,2); вывод 1 и C9 — переходом под SDA от B-вертикали 44,6
via(54.2, 12.2, "3V3_ISO"); track([(VI, 12.2), (54.2, 12.2)], "3V3_ISO", TRK, B)
track([(54.2, 12.2), (LP[14][0], 12.2), (LP[14][0], LP[14][1] - 0.2)], "3V3_ISO", TRK)
track([(padpos(C10, 1)[0], 12.2), padpos(C10, 1)], "3V3_ISO", TRK)
track([(44.6, 13.2), (47.4, 13.2)], "3V3_ISO", TRK, B); via(47.4, 13.2, "3V3_ISO")
track([padpos(C9, 2), (47.4, 13.2), (47.4, 13.6), (48.05, LP[1][1]), LP[1]], "3V3_ISO", TRK)
# защита: 3V3_ISO к R7, D4, Z1 от шины по B
track([(VI, 5.4), (56.8, 5.4), (NX, 4.4)], "3V3_ISO", TRK, B); via(NX, 4.4, "3V3_ISO"); track([(NX, 4.4), padpos(R7, 1)], "3V3_ISO", TRK)
via(61.5, 11.4, "3V3_ISO"); track([(VI, 11.4), (61.5, 11.4)], "3V3_ISO", TRK, B); track([(61.5, 11.4), (61.5, padpos(D4, 2)[1] - 0.4), padpos(D4, 2)], "3V3_ISO", TRK)
via(63.5, 7.0, "3V3_ISO"); track([(VI, 7.0), (63.5, 7.0)], "3V3_ISO", TRK, B); track([(63.5, 7.0), (padpos(Z1, 3)[0], 7.94), padpos(Z1, 3)], "3V3_ISO", TRK)
# узел ADC_N
track([padpos(R7, 2), (NX, 19.8), (58.6, 20.6), padpos(RA, 1)], "ADC_N", TRK)
track([padpos(C18, 1), (NX, padpos(C18, 1)[1])], "ADC_N", TRK)
track([padpos(D4, 3), (NX, padpos(D4, 3)[1])], "ADC_N", TRK)
track([LP[16], (LP[16][0], 12.75), (48.7, 12.2), (48.7, 9.4), (49.3, 8.8), (57.0, 8.8), (NX, 8.0)], "ADC_N", TRK)
track([padpos(C18, 2), (padpos(C18, 2)[0] + 0.8, padpos(C18, 2)[1])], "GND_ISO", TRK); via(padpos(C18, 2)[0] + 0.8, padpos(C18, 2)[1], "GND_ISO")
track([padpos(D4, 1), (61.5, padpos(D4, 1)[1] + 0.85)], "GND_ISO", TRK); via(61.5, padpos(D4, 1)[1] + 0.85, "GND_ISO")
track([padpos(Z1, 1), (61.8, 8.6)], "GND_ISO", TRK); via(61.8, 8.6, "GND_ISO")
track([padpos(RA, 2), (padpos(RA, 2)[0], padpos(RB, 2)[1]), padpos(RB, 2)], "N_MID", TRK)
track([padpos(RB, 1), (padpos(RB, 1)[0], padpos(D3, 1)[1]), padpos(D3, 1)], "JX1", PWR)
track([padpos(D3, 1), (padpos(D3, 1)[0], 33.4), (padpos(JX, 1)[0], 33.4), padpos(JX, 1)], "JX1", PWR)
# сигналы датчика: SDA/SDO/CS подходят к нижним выводам снизу тремя параллельными трассами (17,5/18,0/18,5)
track([(XI, AP["U2"][6][1]), (45.0, AP["U2"][6][1]), (46.2, AP["U2"][6][1] + 1.2), (46.2, 17.1), (46.6, 17.5), (LP[6][0] - 0.45, 17.5), (LP[6][0], 17.05), LP[6]], "SDA_I", TRK)
track([(XI, AP["U3"][7][1]), (44.5, AP["U3"][7][1]), (44.5 + (18.0 - AP["U3"][7][1]), 18.0), (LP[7][0] - 0.45, 18.0), (LP[7][0], 17.55), LP[7]], "SDO_I", TRK)
track([(XI, AP["U3"][6][1]), (44.3, AP["U3"][6][1]), (44.3 + (18.5 - AP["U3"][6][1]), 18.5), (LP[8][0] - 0.45, 18.5), (LP[8][0], 18.05), LP[8]], "CS_I", TRK)
# SCL: от U4 вверх к левому выводу 4 коротким переходом по B (x=46,9)
track([(XI, AP["U4"][6][1]), (46.9, AP["U4"][6][1])], "SCL_I", TRK); via(46.9, AP["U4"][6][1], "SCL_I")
track([(46.9, AP["U4"][6][1]), (46.9, 15.4)], "SCL_I", TRK, B); via(46.9, 15.4, "SCL_I")
track([(46.9, 15.4), (47.25, LP[4][1]), LP[4]], "SCL_I", TRK)
# INT1: от U4 вправо под датчиком и вверх к выводу 11 справа
track([(XI, AP["U4"][7][1]), (52.2, AP["U4"][7][1]), (53.0, AP["U4"][7][1] - 0.8), (53.0, 15.55), (52.2, LP[11][1]), LP[11]], "INT1_I", TRK)

# сшивающие переходные земли
for gx, gy in [(1.0, 1.0), (1.0, 9.0), (2.0, 29.5), (1.0, 36.0), (6.0, 33.5), (16.0, 36.0), (10.0, 41.0), (12.0, 44.6), (24.0, 45.3), (30.0, 45.3),
               (24.0, 11.5), (31.0, 20.0), (33.0, 12.8), (35.0, 2.0), (26.0, 30.0), (10.0, 34.0), (30.0, 3.0)]:
    via(gx, gy, "GND")
for gx, gy in [(66.0, 12.0), (66.0, 30.0), (45.0, 44.0), (60.0, 4.0), (47.0, 28.0), (52.0, 30.0), (70.0, 20.0), (56.0, 44.6), (68.0, 36.0), (56.3, 17.5), (53.0, 7.0), (45.5, 22.5)]:
    via(gx, gy, "GND_ISO")
# ================================================================ ПОЛИГОНЫ ЗЕМЛИ (оба слоя, две области)
def zone(points, netname, layer, prio=0):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(net(netname)); z.Outline().NewOutline()
    for (x, y) in points:
        z.Outline().Append(mm(x), mm(y))
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.4)); z.SetZoneName(netname + ("_F" if layer == F else "_B"))
    z.SetAssignedPriority(prio)
    try:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    except Exception:
        pass
    board.Add(z)
S1 = [(0.5, 0.5), (XB - 2.5, 0.5), (XB - 2.5, H - 0.5), (0.5, H - 0.5)]
S2 = [(XB + 1.9, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (XB + 1.9, H - 0.5)]
for L in (F, B):
    zone(S1, "GND", L); zone(S2, "GND_ISO", L)
for fp in board.GetFootprints():
    fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)
PS.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)

# ================================================================ ШЕЛКОГРАФИЯ
text("BOAT GUARD v4", 9.0, 36.0, size=1.1); text("PM-Alarmer 2026-10", 9.0, 38.0, size=0.7, thick=0.12)
for i, nm in enumerate(["GND", "CLK", "DIO", "3V3", "RST"]):
    text(nm, J3P[i + 1][0], HY + 1.9, size=0.5, thick=0.1)
text("BAT+", 29.0, 5.6, size=0.5, thick=0.1); text("1S", 33.4, 4.0, size=0.5, thick=0.1)
text("RESET", 10.5, 31.4, size=0.7, thick=0.12)
text("RX", 13.0, 25.6, size=0.5, thick=0.1); text("TX", 17.4, 27.4, size=0.5, thick=0.1); text("GND", 12.7, 29.2, size=0.5, thick=0.1)
text("ШЛЕЙФ", 60.2, 44.2, size=0.8, thick=0.12); text("1", 59.0, 33.1, size=0.6, thick=0.1); text("GND", 62.3, 33.1, size=0.5, thick=0.1)
text("ИЗОЛЯЦИЯ", XB, 44.8, size=0.7, thick=0.12)
for ya, yb in [(1.0, 3.6), (27.0, 31.0)]:
    line(XB, ya, XB, yb, width=0.25)
text("LIS3DH", 50.0, 21.8, size=0.7, thick=0.12)
text("ANT", 5.0, 30.0, size=0.6, thick=0.1)
text("v4", 66.0, 8.0, layer=pcbnew.B_Cu, size=1.5, thick=0.3, mirror=True)

n_miter = miter_corners()
open(os.path.join(HERE, "miter_log.txt"), "w").write("miter corners: %d\n" % n_miter)
board.SetFileName(OUT)
pcbnew.SaveBoard(OUT, board)
print("saved", OUT)
