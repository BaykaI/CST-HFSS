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

