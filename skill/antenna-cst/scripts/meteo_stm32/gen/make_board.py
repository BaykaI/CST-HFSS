# -*- coding: utf-8 -*-
"""Метеостанция STM32: разводка двусторонней платы 120 × 92.

Порядок: расстановка (place.py) -> медь силовой части полигонами по путям тока (входные/выходные петли
у выводов, узлы SW минимальные, PGND общий для входных и выходных конденсаторов) -> короткие ручные отводы
у мелких выводов -> переходные GND у площадок -> трассировщик (router.py, сетка 0,5, слои F/B) для остального;
под силовыми узлами нижний слой не трогаем (сплошная земля) -> сшивка земли -> заливки -> скос углов.
Нормы: дорожка/зазор 0,25/0,2 мм, переходные 0,6/0,3.
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I make_board.py
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import pcbnew                                   # noqa: E402
from pcbnew import VECTOR2I, FromMM             # noqa: E402
import place as pl                              # noqa: E402
from place import board, net, P, F, B, W, H, FP  # noqa: E402
from router import Grid, Router, G as GS, gx, gi  # noqa: E402

OUT = os.path.join(pl.ROOT, 'Meteostation_STM32.kicad_pcb')
TRK = 0.25
VIA_D, VIA_DRL = 0.6, 0.3
ZCLR = 0.25                    # зазор заливок

seg_list = []                  # (x1,y1,x2,y2,w,layer,net)
via_list = []                  # (x,y,net)


def track(pts, netname, w=TRK, layer=F):
    n = net(netname)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2)); t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(n)
        board.Add(t)
        seg_list.append((x1, y1, x2, y2, w, layer, netname))


def via(x, y, netname):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(P(x, y)); v.SetWidth(F, FromMM(VIA_D)); v.SetDrill(FromMM(VIA_DRL)); v.SetLayerPair(F, B)
    v.SetNet(net(netname)); board.Add(v)
    via_list.append((x, y, netname))
    return v


def pad(ref, num):
    for pd in FP[ref].Pads():
        if pd.GetNumber() == str(num):
            return pd
    raise KeyError((ref, num))


def pads_of(ref, num):
    return [pd for pd in FP[ref].Pads() if pd.GetNumber() == str(num)]


def pxy(ref, num):
    q = pad(ref, num).GetPosition()
    return q.x / 1e6, q.y / 1e6


def nname(ref, num):
    return pad(ref, num).GetNetname()


# =================================================================== медь силовой части (прямоугольники -> заливки)
POLY = []                      # (цепь, x1, y1, x2, y2, приоритет)


def rect(netname, x1, y1, x2, y2, prio=5):
    POLY.append((netname, min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2), prio))


def lrect(o, netname, x1, y1, x2, y2, prio=5):
    """прямоугольник в локальной системе узла o = (ox, oy, поворот)"""
    a = pl.to_global(*o, x1, y1)
    b = pl.to_global(*o, x2, y2)
    rect(netname, a[0], a[1], b[0], b[1], prio)


def ltrack(o, pts, netname, w=0.25):
    track([pl.to_global(*o, x, y) for x, y in pts], netname, w)


# --- вход: XP13 -> FU1 -> Q1 (защита от переполюсовки) -> SYS_RAW
BATN, FUQ = 'BAT_PROT', nname('FU1', 2)
rect(BATN, 4.6, 5.0, 17.5, 11.4)
rect(FUQ, 24.4, 4.4, 36.5, 10.9)
rect('SYS_RAW', 39.4, 7.3, 47.9, 14.6)            # исток Q1, TVS VD11
rect('SYS_RAW', 39.4, 11.2, 52.0, 14.6)
rect('SYS_RAW', 32.8, 11.25, 43.0, 26.35)          # ствол к DA5 и C50
rect('SYS_RAW', 38.0, 26.0, 43.0, 42.4)            # спуск к понижающим
rect('SYS_RAW', 1.6, 40.6, 43.0, 42.4)             # шина вдоль понижающих

# --- DA5 TPS552852 (локальная система корпуса, поворот 180: силовые выводы смотрят вверх)
o5 = pl.DA5_O
SW1, SW2 = nname('DA5', 6), nname('DA5', 8)
lrect(o5, 'SYS_RAW', -1.125, 0.6, -0.875, 1.65)
lrect(o5, 'SYS_RAW', -12.0, 1.65, -0.875, 2.4)
lrect(o5, 'SYS_RAW', -12.0, 2.4, -1.85, 7.5)
lrect(o5, 'GND', -0.125, 0.6, 0.125, 1.65)
lrect(o5, 'GND', -0.6, 1.65, 0.6, 2.6)
lrect(o5, 'GND', -1.65, 2.6, 1.65, 7.9)
lrect(o5, 'GND', -5.0, 7.9, 8.8, 14.4)            # общий PGND входных/выходных конденсаторов и C50/C58
lrect(o5, '+12V_REP', 0.875, 0.6, 1.125, 1.65)
lrect(o5, '+12V_REP', 0.875, 1.65, 11.1, 2.4)
lrect(o5, '+12V_REP', 1.85, 2.4, 11.1, 7.5)
rect('+12V_REP', 12.3, 13.9, 17.0, 21.6)           # к C58 и FU4
for sgn, nm in ((-1, SW1), (1, SW2)):              # узлы SW: перешеек от вывода, площадка дросселя
    lrect(o5, nm, sgn * 2.8, -11.3, sgn * 1.25, -4.2)
    lrect(o5, nm, sgn * 2.8, -4.2, sgn * 0.375, -3.0)
    lrect(o5, nm, sgn * 0.625, -3.0, sgn * 0.375, -1.3)
ltrack(o5, [(-1.0, 1.0), (-1.0, 2.0)], 'SYS_RAW', 0.25)
ltrack(o5, [(0.0, 1.0), (0.0, 2.2)], 'GND', 0.25)
ltrack(o5, [(1.0, 1.0), (1.0, 2.0)], '+12V_REP', 0.25)
ltrack(o5, [(-0.5, -1.0), (-0.5, -3.5)], SW1, 0.25)
ltrack(o5, [(0.5, -1.0), (0.5, -3.5)], SW2, 0.25)
# BOOT1/BOOT2: от вывода 15/14 вверх к конденсатору
ltrack(o5, [(-1.0, -1.3), (-1.0, -2.0), (-1.25, -2.25)], nname('DA5', 15), 0.25)
ltrack(o5, [(1.0, -1.3), (1.0, -2.0), (1.25, -2.25)], nname('DA5', 14), 0.25)
# выход 12 В после предохранителя: FU4 -> XP14.1, TVS VD20
OUT12 = nname('XP14', 1)
rect(OUT12, 4.6, 24.6, 15.6, 27.4)
rect(OUT12, 12.6, 27.4, 15.8, 29.7)

# --- два TPS62933 (локальная система, поворот 0)
for o, d in ((pl.TPS_A, pl.TPS_PARTS['DA2']), (pl.TPS_C, pl.TPS_PARTS['DA4'])):
    u = d['U']
    vin, sw, vo, bst = nname(u, 3), nname(u, 5), nname(d['L'], 2), nname(u, 6)
    lrect(o, vin, -1.3, 0.1, -0.6, 0.4)
    lrect(o, vin, -4.8, 0.1, -1.3, 2.75)
    lrect(o, vin, -4.8, 2.75, -1.75, 6.1)
    lrect(o, vin, -4.9, -8.4, -4.0, 0.1)           # подвод от шины SYS_RAW
    lrect(o, 'GND', -1.0, 0.65, -0.45, 1.1)
    lrect(o, 'GND', -1.05, 1.1, 0.25, 2.75)
    lrect(o, 'GND', -1.55, 2.95, 3.9, 6.1)
    lrect(o, 'GND', -1.55, 3.6, 18.0, 6.1)
    lrect(o, sw, 0.45, 0.6, 5.88, 2.1)
    lrect(o, vo, 8.7, -3.25, 18.0, 1.6)
    fb, en, ss = nname(u, 8), nname(u, 2), nname(u, 7)
    # BST: вывод 6 -> нижняя... верхняя площадка C_BST; SS: вывод 7 -> C_SS (левее C_BST)
    ltrack(o, [(0.9, 0.25), (1.85, 0.25), (2.25, -0.15)], bst, 0.25)
    ltrack(o, [(0.9, -0.25), (1.4, -0.25), (1.4, -1.1), (1.75, -1.45)], ss, 0.2)
    # перешейки от выводов VIN/GND/SW к полигонам — дорожками (заливка в 0,3 мм может не пройти)
    ltrack(o, [(-0.9, 0.25), (-1.6, 0.25)], vin, 0.25)
    ltrack(o, [(-0.74, 0.75), (-0.74, 1.4)], 'GND', 0.25)
    ltrack(o, [(0.9, 0.75), (1.6, 0.75)], sw, 0.25)
    # FB: вывод 8 вверх в нижнюю площадку RF2, обход слева к нижней площадке RF1; верх RF1 — к выходу
    ltrack(o, [(0.75, -0.75), (0.6, -0.9), (0.6, -1.9)], fb, 0.2)
    ltrack(o, [(0.6, -2.125), (0.1, -2.125), (-0.5, -2.725), (-0.5, -4.575), (0.1, -5.175), (0.6, -5.175)], fb, 0.25)
    ltrack(o, [(0.6, -6.725), (8.9, -6.725), (8.9, -3.0)], vo, 0.25)
    # EN: вывод 2 влево-вверх к RE2 (EN->GND), перемычка к RE1 (SYS->EN); RE1 — к подводу VIN
    ltrack(o, [(-0.9, -0.25), (-1.2, -0.25), (-1.525, -0.575), (-1.525, -3.75)], en, 0.2)
    ltrack(o, [(-3.075, -3.75), (-4.3, -3.75)], vin, 0.3)

# --- +5 В: от выхода DA4 вниз к колодке SIM800L и C14
o = pl.TPS_C
xo = pl.to_global(*o, 18.0, 0)[0]
rect('+5V', xo - 0.6, 46.9, xo + 2.85, 51.77)
rect('+5V', xo + 0.25, 51.77, xo + 2.85, 63.4)
rect('+5V', 43.2, 60.7, xo + 5.4, 63.4)

# --- DA5: мелкие выводы — отводами под 45° на свои ряды сетки 
ESC = {}                       # цепь -> [(ix, iy)] концы ручных отводов — терминалы трассировщика


def snap(x, y):
    return gx(gi(x)), gx(gi(y))


def esc(netname, x, y, layer=F):
    """от точки (x, y) к ближайшему узлу сетки (прямо + 45°), узел — терминал цепи"""
    gx_, gy_ = snap(x, y)
    dx, dy = gx_ - x, gy_ - y
    if abs(dx) > 1e-3 or abs(dy) > 1e-3:
        if abs(dx) >= abs(dy):
            mid = (gx_ - math.copysign(abs(dy), dx), y)
        else:
            mid = (x, gy_ - math.copysign(abs(dx), dy))
        track([(x, y), mid, (gx_, gy_)], netname, 0.2, layer)
    ESC.setdefault(netname, []).append((gi(gx_), gi(gy_), 0 if layer == F else 1))


# справа: EN — вверх на ряд 26,75 к делителю R45/R46; ILIM — прямо в R48; PG — в узел сетки; MODE — переходным GND
track([(29.0, 27.09), (29.3, 27.09), (29.64, 26.75), (33.4, 26.75), (34.42, 26.85)], nname('DA5', 4), 0.2)
track([(29.0, 27.69), (29.4, 27.69), (29.46, 27.75), (31.42, 27.75)], nname('DA5', 3), 0.2)
track([(32.38, 27.75), (33.35, 27.75)], 'GND', 0.25)
via(33.35, 27.75, 'GND')
track([(29.0, 28.19), (29.75, 28.19)], nname('DA5', 2), 0.2)
esc(nname('DA5', 2), 29.75, 28.19)
track([(29.0, 28.79), (29.35, 28.79), (29.6, 29.04), (29.6, 29.6)], 'GND', 0.2)
via(29.6, 29.6, 'GND')
# слева: FB — на ряд 26,62 к R50/R51; COMP — ряд 27,25 к R49 (-> C53) и C54; AGND — к земле C54, переходным;
# VCC — вниз к C57
track([(25.61, 27.09), (25.31, 27.09), (24.84, 26.62), (19.88, 26.62)], nname('DA5', 10), 0.2)
track([(25.61, 27.69), (25.2, 27.69), (24.76, 27.25), (23.19, 27.25)], nname('DA5', 11), 0.2)
track([(22.23, 27.25), (22.23, 28.26)], nname('R49', 2), 0.25)
track([(25.61, 28.19), (24.2, 28.19), (24.2, 29.05)], 'GND', 0.2)
via(24.2, 29.05, 'GND')
track([(25.61, 28.79), (25.3, 28.79), (24.9, 29.19), (24.9, 29.6), (24.3, 30.2), (23.775, 30.2)], nname('DA5', 13), 0.2)

# --- USB-C: ряды A и B (D+/D- в рядах переставлены): D- — по верху между рядами, D+ и CC2 — через нижний слой
ux, uy = pl.USB_X, H - 5.0


def ut(pts, netname, w=0.2, layer=F):
    track([(ux + x, uy + y) for x, y in pts], netname, w, layer)


DP, DM, CC1, CC2, VB = 'USB_DP', 'USB_DM', 'USB_CC1', 'USB_CC2', 'USB_VBUS'
YE = -4.75                      # ряд концов отводов: ряд A разъёма уже лежит на колонках сетки 0,5
ut([(0.25, -3.0), (0.25, -2.75), (0.0, -2.5), (0.0, -1.25), (-0.5, -1.25), (-0.5, -1.7)], DM)
ut([(0.25, -3.4), (0.25, YE)], DM)
ut([(-0.25, -3.4), (-0.25, -6.25)], DP)
ut([(0.5, -1.8), (0.5, -1.0), (0.4, -0.9), (0.4, -0.65)], DP)
via(ux + 0.4, uy - 0.65, DP)
ut([(0.4, -0.65), (-0.25, -1.3), (-0.25, -6.25)], DP, 0.2, B)
via(ux - 0.25, uy - 6.25, DP)
ut([(1.0, -1.8), (1.0, -1.45), (1.2, -1.25), (1.2, -0.95)], CC2)
via(ux + 1.2, uy - 0.95, CC2)
ut([(1.2, -0.95), (2.25, -0.95), (2.25, -5.75)], CC2, 0.2, B)
via(ux + 2.25, uy - 5.75, CC2)
ut([(-0.75, -3.4), (-0.75, YE)], CC1)
for s_ in (-1, 1):
    ut([(s_ * 1.5, -2.2), (s_ * 1.5, -2.3), (s_ * 1.25, -2.9), (s_ * 1.25, -3.0)], VB)
    ut([(s_ * 3.05, -3.2), (s_ * 3.55, -3.2)], 'GND')
    ut([(s_ * 3.0, -2.1), (s_ * 3.05, -3.0)], 'GND')
    ut([(s_ * 3.3, -3.2), (s_ * 3.3, -4.7)], 'GND', 0.25)
    via(ux + s_ * 3.3, uy - 5.0, 'GND')
    ut([(s_ * 3.3, -4.7), (s_ * 3.3, -5.0)], 'GND', 0.25)
    ut([(s_ * 1.25, -3.4), (s_ * 1.25, YE)], VB, 0.3)
for nm_, x_, y_ in ((DM, 0.25, YE), (DP, -0.25, -6.25), (CC2, 2.25, -5.75), (CC1, -0.75, YE), (VB, -1.25, YE), (VB, 1.25, YE)):
    esc(nm_, ux + x_, uy + y_)

# --- STM32: питание слева. VBAT (4) — переходным на нижний слой (между ним и VDD выведен VREF+ 5),
# VREF+ — вверх к C2/C1/R1, VDD (6) — к C6/C5/C3, VSS (7) — переходным и к земляным площадкам конденсаторов
lx = pxy('DD1', 4)[0] - 0.45
track([(lx, 38.75), (72.6, 38.75), (72.3, 38.45)], '+3V3', 0.25)
via(72.3, 38.45, '+3V3')
esc('+3V3', 72.3, 38.45, B)
track([(lx, 39.25), (71.95, 39.25), (71.45, 38.75), (71.45, 38.1)], 'VREF_3V3', 0.25)
track([(71.45, 38.075), (67.7, 38.075)], 'VREF_3V3', 0.25)
track([(lx, 39.75), (67.5, 39.75)], '+3V3', 0.3)
esc('+3V3', 67.5, 39.75)
track([(lx, 40.25), (72.4, 40.25), (71.9, 40.75), (71.9, 41.1)], 'GND', 0.25)
via(71.9, 41.1, 'GND')
track([(71.9, 41.1), (70.9, 41.225), (67.5, 41.225)], 'GND', 0.3)
track([(67.7, 36.5), (67.0, 36.5)], '+3V3', 0.25)
esc('+3V3', 67.0, 36.5)

# --- DA10 (защита SWD): средний вывод GND зажат сигнальными — переходное до трассировки
_g = pxy('DA10', 2)
track([_g, (_g[0] - 1.2, _g[1])], 'GND', 0.25)
via(_g[0] - 1.2, _g[1], 'GND')

# --- +3,3 В: шина от выхода DA2 вниз между узлами, вдоль нижнего края силовой части, переход под +5 В — к МК
o = pl.TPS_A
rect('+3V3', pl.to_global(*o, 17.75, 0)[0], 46.9, 26.35, 51.77)
rect('+3V3', 24.75, 51.77, 26.35, 58.4)
rect('+3V3', 24.75, 57.0, 49.3, 58.4)
rect('+3V3', 53.6, 57.0, 66.0, 58.4)
via(48.7, 57.7, '+3V3')
via(54.2, 57.7, '+3V3')
track([(48.7, 57.7), (54.2, 57.7)], '+3V3', 0.6, B)

# =================================================================== переходные у площадок GND
ALL_PADS = []
for fp in board.GetFootprints():
    for pd in fp.Pads():
        bb = pd.GetBoundingBox()
        ALL_PADS.append((bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6,
                         pd.GetNetname(), pd.IsOnLayer(F), pd.IsOnLayer(B), fp.GetReference()))


def seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def in_poly(x, y, nm=None, m=0.0):
    for (n, x1, y1, x2, y2, pr) in POLY:
        if (nm is None or n == nm) and x1 - m <= x <= x2 + m and y1 - m <= y <= y2 + m:
            return n
    return None


def poly_clear(x, y, nm, r):
    """точка на расстоянии >= r от полигонов других цепей"""
    for (n, x1, y1, x2, y2, pr) in POLY:
        if n != nm and math.hypot(max(x1 - x, 0, x - x2), max(y1 - y, 0, y - y2)) < r:
            return False
    return True


def via_free(x, y, nm):
    if x < 1.0 or y < 1.0 or x > W - 1.0 or y > H - 1.0:
        return False
    for (hx, hy) in pl.HOLES:
        if math.hypot(hx - x, hy - y) < 3.4:
            return False
    for (l, t, r, b, n, onf, onb, ref) in ALL_PADS:
        dd = math.hypot(max(l - x, 0, x - r), max(t - y, 0, y - b))
        if n == nm and dd < 0.05 and not (onf and onb):
            continue
        if dd < 0.3 + (0.22 if n != nm else 0.1):
            return False
    for (x1, y1, x2, y2, w, L, n) in seg_list:
        if n != nm and seg_dist(x, y, x1, y1, x2, y2) < 0.3 + w / 2 + 0.22:
            return False
    for (vx, vy, n) in via_list:
        if math.hypot(vx - x, vy - y) < (0.85 if n != nm else 0.75):
            return False
    if not poly_clear(x, y, nm, 0.3 + ZCLR):
        return False
    return True


def seg_ok(x1, y1, x2, y2, nm, w=0.3):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.1))
    for j in range(n + 1):
        x, y = x1 + (x2 - x1) * j / n, y1 + (y2 - y1) * j / n
        for (l, t, r, b, pn, onf, onb, ref) in ALL_PADS:
            if pn == nm or not onf:
                continue
            if math.hypot(max(l - x, 0, x - r), max(t - y, 0, y - b)) < w / 2 + 0.21:
                return False
        for (sx1, sy1, sx2, sy2, sw, Lr, sn) in seg_list:
            if sn != nm and Lr == F and seg_dist(x, y, sx1, sy1, sx2, sy2) < w / 2 + sw / 2 + 0.21:
                return False
        if not poly_clear(x, y, nm, w / 2 + ZCLR):
            return False
    return True


def dogbone(pd, nm):
    q = pd.GetPosition()
    cx, cy = q.x / 1e6, q.y / 1e6
    bb = pd.GetBoundingBox()
    hx, hy = (bb.GetRight() - bb.GetLeft()) / 2e6, (bb.GetBottom() - bb.GetTop()) / 2e6
    fp = pd.GetParentFootprint()
    fx, fy = fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6
    ax, ay = cx - fx, cy - fy
    dirs = [(0, 1), (0, -1), (1, 0), (-1, 0), (0.707, 0.707), (-0.707, 0.707), (0.707, -0.707), (-0.707, -0.707)]
    if abs(ax) + abs(ay) > 0.05:                     # от корпуса наружу — первыми
        n = math.hypot(ax, ay)
        dirs.sort(key=lambda d: -(d[0] * ax + d[1] * ay) / n)
    for extra in (0.45, 0.75, 1.1, 1.5, 2.0):
        for dx, dy in dirs:
            r = hx * abs(dx) + hy * abs(dy) + extra
            x, y = cx + dx * r, cy + dy * r
            if via_free(x, y, nm) and seg_ok(cx, cy, x, y, nm):
                track([(cx, cy), (x, y)], nm, 0.3)
                via(x, y, nm)
                return True
    return False


# GND в полигонах GND — по нескольку переходных прямо в полигоне; остальные площадки GND — переходным рядом
def stitch_rect(nm, x1, y1, x2, y2, step=1.27):
    n = 0
    yy = y1 + 0.55
    while yy <= y2 - 0.55:
        xx = x1 + 0.55
        while xx <= x2 - 0.55:
            if via_free(xx, yy, nm):
                via(xx, yy, nm)
                n += 1
            xx += step
        yy += step
    return n


# DA5 греется сильнее всех (1–1,3 Вт в корпусе без теплового пятна: тепло уходит через выводы в PGND) —
# в его земляных полигонах переходные гуще (шаг 1,0), вокруг DA5 и L5 — кольцо переходных в сплошную землю низа
DA5_ZONE = (16.5, 12.5, 38.0, 41.0)


def in_box(x, y, b):
    return b[0] <= x <= b[2] and b[1] <= y <= b[3]


n_poly_vias = sum(stitch_rect('GND', x1, y1, x2, y2, 1.0 if in_box((x1 + x2) / 2, (y1 + y2) / 2, DA5_ZONE) else 1.27)
                  for (nm, x1, y1, x2, y2, pr) in POLY if nm == 'GND')
HEAT_KEEP = (17.0, 25.8, 39.5, 33.0)             # мелкие отводы DA5 и выход PG вправо — без переходных
HEAT_EXIT = (33.8, 25.8, 39.5, 41.0)             # выход сигналов из кармана справа от DA5 — нижним слоем под стволом SYS_RAW
n_heat = 0
yy = 12.25
while yy <= 41.5:
    xx = 15.75
    while xx <= 39.5:
        if not in_box(xx, yy, HEAT_KEEP) and not in_box(xx, yy, HEAT_EXIT) and not in_poly(xx, yy, None, 0.3) and via_free(xx, yy, 'GND')                 and not any(n == 'GND' and math.hypot(vx - xx, vy - yy) < 1.4 for (vx, vy, n) in via_list):
            via(xx, yy, 'GND')
            n_heat += 1
        xx += 1.5
    yy += 1.5
print('теплоотвод DA5: переходных у корпуса и дросселя', n_heat)
print('GND: переходных в полигонах %d' % n_poly_vias)

# =================================================================== трассировщик
grid = Grid(W, H, margin=0.9)
jobid = {}


def jid(name):
    if name not in jobid:
        jobid[name] = len(jobid) + 1
    return jobid[name]


POWER_W = {'+3V3': 0.3, '+5V': 0.3, '+3V3_SENS': 0.3, 'AUX_3V3': 0.3, 'AUX_5V': 0.3, 'USB_VBUS': 0.3,
           'SYS_RAW': 0.3, 'BAT_PROT': 0.3, 'Net-(FU5-Pad1)': 0.3}     # ветви питания (токи <= 0,5 А); 0,3 — по сетке 0,5
JOBS = {}                      # имя -> [цепь, площадки, ширина]
PAD_JOB = {}


def pkey(pd):
    return (pd.GetParentFootprint().GetReference(), pd.GetNumber())


def pad_in_own_poly(pd):
    bb = pd.GetBoundingBox()
    x1, y1, x2, y2 = bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6
    for (n, a, b, c, d, pr) in POLY:
        if n == pd.GetNetname() and x1 < c and x2 > a and y1 < d and y2 > b:
            return True
    return False


def touched_by_track(pd):
    """ручная дорожка проходит по этой площадке или другой площадке того же вывода (Г-образные выводы DA5)"""
    fp = pd.GetParentFootprint()
    for q in fp.Pads():
        if q.GetNumber() != pd.GetNumber():
            continue
        bb = q.GetBoundingBox()
        x1, y1, x2, y2 = bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        for (a, b, c, d, w, L, n) in seg_list:
            if n != pd.GetNetname() or L != F:
                continue
            k = max(2, int(math.hypot(c - a, d - b) / 0.05))
            for j in range(k + 1):
                px, py = a + (c - a) * j / k, b + (d - b) * j / k
                if x1 + 0.02 <= px <= x2 - 0.02 and y1 + 0.02 <= py <= y2 - 0.02:
                    return True
    return False


by_net = {}
for fp in board.GetFootprints():
    for pd in fp.Pads():
        nm = pd.GetNetname()
        if not nm or nm == 'GND':
            continue
        by_net.setdefault(nm, []).append(pd)
POLY_NETS = {p[0] for p in POLY}
# цепи, целиком уложенные вручную (полигон + дорожки), — без трассировщика
for nm, pads in by_net.items():
    loose = [pd for pd in pads if not pad_in_own_poly(pd)]
    if nm in POLY_NETS:
        # площадки, к которым ручная дорожка уже подведена от полигона, — тоже соединены
        loose = [pd for pd in loose if not touched_by_track(pd)]
        if not loose:
            continue
        JOBS[nm] = [nm, loose, POWER_W.get(nm, TRK)]
    else:
        # цепь только из ручных дорожек (BST, SS, FB, EN...) — площадки, которых коснулась дорожка, исключаем,
        # если у цепи все площадки соединены дорожками
        if all(touched_by_track(pd) for pd in pads) and any(s[6] == nm for s in seg_list):
            continue
        if len(pads) < 2:
            continue
        JOBS[nm] = [nm, list(pads), POWER_W.get(nm, TRK)]
for nm, nodes in ESC.items():
    if nm == 'GND':
        continue
    pads = [pd for pd in by_net.get(nm, []) if not touched_by_track(pd) and not pad_in_own_poly(pd)]
    JOBS[nm] = [nm, pads, POWER_W.get(nm, TRK)]
for jn, (nm, pads, w) in JOBS.items():
    for pd in pads:
        PAD_JOB[pkey(pd)] = jn
    jid(jn)


def cells_in_rect(x1, y1, x2, y2, shrink=0.05):
    out = []
    for ix in range(int(math.ceil((x1 + shrink - 0.25) / GS)), int(math.floor((x2 - shrink - 0.25) / GS)) + 1):
        for iy in range(int(math.ceil((y1 + shrink - 0.25) / GS)), int(math.floor((y2 - shrink - 0.25) / GS)) + 1):
            out.append((ix, iy))
    return out


# препятствия: площадки
for fp in board.GetFootprints():
    for pd in fp.Pads():
        bb = pd.GetBoundingBox()
        x1, y1, x2, y2 = bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6
        ls = [L for L, lay in ((0, F), (1, B)) if pd.IsOnLayer(lay)]
        if pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH or not ls:
            grid.block_rect(x1, y1, x2, y2, (0, 1), -1, clr=0.5, via_clr=1.0)
            continue
        jn = PAD_JOB.get(pkey(pd)) or (pd.GetNetname() if pd.GetNetname() in JOBS else None)
        grid.block_rect(x1, y1, x2, y2, ls, jid(jn) if jn else -1)
# крепёж
for (hx, hy) in pl.HOLES:
    grid.block_rect(hx - 1.6, hy - 1.6, hx + 1.6, hy + 1.6, (0, 1), -1, clr=1.6, via_clr=1.9)
# полигоны силовой части: свои ячейки — дерево цепи, вокруг — запрет
PRESET = {}
for (nm, x1, y1, x2, y2, pr) in POLY:
    own = jid(nm) if nm in JOBS else -1
    grid.block_rect(x1, y1, x2, y2, (0,), own, clr=ZCLR + 0.13, via_clr=ZCLR + 0.35)
    if nm in JOBS:
        for (ix, iy) in cells_in_rect(x1, y1, x2, y2, shrink=0.15):
            grid.occ[0][grid.idx(ix, iy)] = jid(nm)
            PRESET.setdefault(nm, set()).add((ix, iy, 0))
# уложенные вручную дорожки и переходные
for (x1, y1, x2, y2, w, L, nm) in seg_list:
    li = 0 if L == F else 1
    n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 0.2))
    own = jid(nm) if nm in JOBS else -1
    for j in range(n + 1):
        x, y = x1 + (x2 - x1) * j / n, y1 + (y2 - y1) * j / n
        grid.block_rect(x, y, x, y, (li,), own, clr=w / 2 + 0.33, via_clr=w / 2 + 0.55, fat_clr=w / 2 + 0.55)
for (x, y, nm) in via_list:
    grid.block_rect(x, y, x, y, (0, 1), jid(nm) if nm in JOBS else -1, clr=0.6, via_clr=0.85)
# под силовыми узлами нижний слой — сплошная земля
B_KEEP = [(17.5, 12.5, 33.0, 40.0), (1.0, 42.5, 25.5, 57.0), (26.4, 42.5, 51.0, 57.0)]
for (x1, y1, x2, y2) in B_KEEP:
    for (ix, iy) in cells_in_rect(x1, y1, x2, y2, shrink=0):
        i = grid.idx(ix, iy)
        if grid.occ[1][i] == 0:
            grid.occ[1][i] = -1
        grid.via_ok[i] = False
# под модулем SIM800L — разрешено (детали плоские), под C14/дросселями — как обычно

terms = {}
stubs = []
used_cells = set()
for jn, (nm, pads, w) in JOBS.items():
    tl = []
    for pd in pads:
        bb = pd.GetBoundingBox()
        x1, y1, x2, y2 = bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6
        ls = [L for L, lay in ((0, F), (1, B)) if pd.IsOnLayer(lay)]
        L = None if len(ls) == 2 else ls[0]
        cells = cells_in_rect(x1, y1, x2, y2) if min(x2 - x1, y2 - y1) >= 0.55 else []
        if cells:
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            cells.sort(key=lambda c: (gx(c[0]) - cx) ** 2 + (gx(c[1]) - cy) ** 2)
            tl.append((cells[0][0], cells[0][1], L))
            continue
        px, py = pd.GetPosition().x / 1e6, pd.GetPosition().y / 1e6
        fp = pd.GetParentFootprint()
        fx, fy = fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6
        num = int(pd.GetNumber()) if pd.GetNumber().isdigit() else 0
        big = len(fp.Pads()) >= 16
        found = None
        for lvl in (0, 1, 2, 3):
            ext = (0.3 + 0.5 * lvl) if big else (0.25 + 0.4 * lvl)
            two = len({q.GetNumber() for q in fp.Pads()}) <= 3 and abs(px - fx) + abs(py - fy) > 0.1
            horiz = (abs(px - fx) >= abs(py - fy)) if two else ((x2 - x1) >= (y2 - y1))
            if horiz:
                dx = 1 if px > fx else -1
                ex = px + dx * ((x2 - x1) / 2 + ext)
                ix = gi(ex)
                if (gx(ix) - ex) * dx < 0:
                    ix += dx
                iy = gi(py)
            else:
                dy = 1 if py > fy else -1
                ey = py + dy * ((y2 - y1) / 2 + ext)
                iy = gi(ey)
                if (gx(iy) - ey) * dy < 0:
                    iy += dy
                ix = gi(px)
            o_ = grid.occ[ls[0]][grid.idx(ix, iy)]
            if (ix, iy, ls[0]) not in used_cells and o_ in (0, jid(jn)):
                found = (ix, iy)
                break
        if found is None:
            found = (ix, iy)
        ix, iy = found
        used_cells.add((ix, iy, ls[0]))
        stubs.append((px, py, gx(ix), gx(iy), ls[0], nm, min(w, 0.25)))
        grid.block_rect(min(px, gx(ix)), min(py, gx(iy)), max(px, gx(ix)), max(py, gx(iy)), (ls[0],), jid(jn),
                        clr=0.42, via_clr=0.6)
        tl.append((ix, iy, ls[0]))
    for (ix, iy, L) in ESC.get(nm, []):
        tl.append((ix, iy, L))
    terms[jn] = tl
for jn, (nm, pads, w) in JOBS.items():
    for pd in pads:
        bb = pd.GetBoundingBox()
        ls = [L for L, lay in ((0, F), (1, B)) if pd.IsOnLayer(lay)]
        for (ix, iy) in cells_in_rect(bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6):
            for L in ls:
                grid.occ[L][grid.idx(ix, iy)] = jid(jn)
for (x1, y1, x2, y2, L, nm, w) in stubs:
    ix, iy = gi(x2), gi(y2)
    grid.occ[L][grid.idx(ix, iy)] = jid(nm)
for nm, nodes in ESC.items():
    if nm in JOBS:
        for (ix, iy, L) in nodes:
            grid.occ[L][grid.idx(ix, iy)] = jid(nm)
for nm, cells in PRESET.items():
    for (ix, iy, L) in cells:
        grid.occ[L][grid.idx(ix, iy)] = jid(nm)

rt = Router(grid, via_cost=10, bend_cost=2, wrong_dir=1)
rt.freeze_base()


def route_one(jn, maxexp=1500000):
    tl = terms[jn]
    i_d = jid(jn)
    nm, pads, w = JOBS[jn]
    pre = PRESET.get(jn, set())
    if not pre:
        cx = sum(a for a, b, _ in tl) / len(tl)
        cy = sum(b for a, b, _ in tl) / len(tl)
        tl = sorted(tl, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)
    for ix, iy, L in tl:
        for LL in ((0, 1) if L is None else (L,)):
            i = grid.idx(ix, iy)
            if grid.occ[LL][i] in (0, i_d):
                grid.occ[LL][i] = i_d
    fat = w > 0.45
    return rt.route_net(i_d, tl, width=w, wide=fat, fat=fat, maxexp=maxexp, preset=tuple(pre))


def run(queue_names, limit=1500):
    id2 = {v: k for k, v in jobid.items()}
    qset = set(queue_names)
    queue = list(queue_names)
    failed = []
    ripped = {}
    it = 0
    while queue and it < limit:
        jn = queue.pop(0)
        it += 1
        rt.ripup(jid(jn))
        if route_one(jn):
            continue
        fails = [f for f in rt.fail if f[0] == jid(jn)]
        blk = set()
        for f in fails:
            blk |= rt.blockers(f[1], r=3)
        blk.discard(jid(jn))
        blk = [b for b in blk if id2.get(b) in qset and ripped.get(b, 0) < 8]
        if not blk:
            failed.append(jn)
            continue
        for b in blk:
            rt.ripup(b)
            ripped[b] = ripped.get(b, 0) + 1
        rt.ripup(jid(jn))
        ok = route_one(jn)
        for b in blk:
            if id2[b] not in queue:
                queue.append(id2[b])
        if not ok:
            ripped[jid(jn)] = ripped.get(jid(jn), 0) + 1
            (queue.append(jn) if ripped[jid(jn)] < 8 else failed.append(jn))
    for jn in queue:
        rt.ripup(jid(jn))
        route_one(jn)
    for _ in range(3):
        redo = sorted({id2.get(nd) for nd, t, _ in rt.fail if id2.get(nd) in qset} | set(failed))
        if not redo:
            break
        failed = []
        for jn in redo:
            rt.ripup(jid(jn))
            if not route_one(jn, maxexp=3000000):
                failed.append(jn)
    return failed


t0 = time.time()
DBG = os.environ.get('DBG_JOBS')
FIRST = ['REP_PGOOD', 'BAT_ADC', 'GSM_TX_MCU', 'GSM_RX_MCU', 'GSM_RST_CTL']   # длинные связи силовой части/GSM с МК
order = sorted(JOBS, key=lambda j: (0 if j in FIRST else 1, -JOBS[j][2], len(JOBS[j][1])))
if DBG:
    for jn in DBG.split(','):
        print('DBG', jn, 'id', jid(jn))
        for (ix, iy, L) in terms[jn]:
            nb = [(dx, dy, grid.occ[L if L is not None else 0][grid.idx(ix + dx, iy + dy)]) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
            print('   терм (%.2f, %.2f) L%s' % (gx(ix), gx(iy), L), nb)
        print('   результат', route_one(jn), [(f[1], f[2]) for f in rt.fail if f[0] == jid(jn)])
    sys.exit(0)
fail = run(order)
id2 = {v: k for k, v in jobid.items()}
bad = sorted({id2.get(nd, '?%d' % nd) for nd, t, _ in rt.fail} | set(fail))
print('трассировка %.0f с; заданий %d; не удалось %d: %s' % (time.time() - t0, len(JOBS), len(bad), bad))
for nd, (ix, iy, L), why in rt.fail:
    print('  FAIL', id2.get(nd), why, 'узел (%.2f, %.2f) слой %s' % (gx(ix), gx(iy), 'F' if L == 0 else 'B'))

for (x1, y1, x2, y2, L, nd, w) in rt.tracks:
    track([(x1, y1), (x2, y2)], JOBS[id2[nd]][0], w, F if L == 0 else B)
for (x, y, nd) in rt.vias:
    via(x, y, JOBS[id2[nd]][0])
for (x1, y1, x2, y2, L, nm, w) in stubs:
    if abs(x2 - x1) >= abs(y2 - y1):
        d = abs(y2 - y1)
        mid = (x2 - math.copysign(d, x2 - x1), y1)
    else:
        d = abs(x2 - x1)
        mid = (x1, y2 - math.copysign(d, y2 - y1))
    track([(x1, y1), mid, (x2, y2)], nm, w, F if L == 0 else B)


dog_ok, dog_failed = 0, []
for fp in board.GetFootprints():
    for pd in fp.Pads():
        if pd.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or pd.GetNetname() != 'GND':
            continue
        q = pd.GetPosition()
        if in_poly(q.x / 1e6, q.y / 1e6, 'GND'):
            continue
        if dogbone(pd, 'GND'):
            dog_ok += 1
        else:
            dog_failed.append('%s.%s' % (fp.GetReference(), pd.GetNumber()))
print('GND у площадок: %d, не встало %s' % (dog_ok, dog_failed))


# =================================================================== сшивка земли
def stitch_free(x, y):
    if x < 1.3 or y < 1.3 or x > W - 1.3 or y > H - 1.3:
        return False
    for fp in board.GetFootprints():
        pass
    return via_free(x, y, 'GND') and not in_poly(x, y, None, 0.6)


NO_STITCH = []
for fp in board.GetFootprints():
    bb = fp.GetBoundingBox(False)
    if fp.GetReference().startswith('H'):
        continue
    NO_STITCH.append((bb.GetLeft() / 1e6 - 0.2, bb.GetTop() / 1e6 - 0.2, bb.GetRight() / 1e6 + 0.2, bb.GetBottom() / 1e6 + 0.2))


NO_STITCH.append((93.0, 76.2, 113.0, 85.8))      # под знаком solkon (silk.py ставит его в (103, 81))


def gnd_via_near(x, y, r):
    return any(n == 'GND' and math.hypot(vx - x, vy - y) < r for (vx, vy, n) in via_list)


n_stitch = 0
for step, need in ((5.08, 2.0), (2.54, 4.5)):
    for iy in range(int(H / step) + 1):
        for ix in range(int(W / step) + 1):
            x, y = 2.54 + ix * step, 2.54 + iy * step
            if any(l < x < r and t < y < b for (l, t, r, b) in NO_STITCH):
                continue
            if not gnd_via_near(x, y, need) and stitch_free(x, y):
                via(x, y, 'GND')
                n_stitch += 1
print('сшивающих переходных GND:', n_stitch)


# =================================================================== заливки
def zone(points, netname, layer, prio=0, name='', clearance=ZCLR, full=False):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net(netname))
    z.Outline().NewOutline()
    for (x, y) in points:
        z.Outline().Append(FromMM(x), FromMM(y))
    z.SetLocalClearance(FromMM(clearance))
    z.SetMinThickness(FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if full else pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(FromMM(0.3))
    z.SetThermalReliefSpokeWidth(FromMM(0.5))
    z.SetAssignedPriority(prio)
    z.SetZoneName(name or netname)
    try:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    except Exception:
        pass
    board.Add(z)
    return z


def rpts(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


E = 0.5
MERGED = {}
for (nm, x1, y1, x2, y2, pr) in POLY:
    ps = MERGED.setdefault(nm, pcbnew.SHAPE_POLY_SET())
    ps.NewOutline()
    for (x, y) in rpts(x1, y1, x2, y2):
        ps.Append(FromMM(x), FromMM(y))
for nm, ps in MERGED.items():
    ps.Simplify()
    for k in range(ps.OutlineCount()):
        o_ = ps.Outline(k)
        zone([(o_.CPoint(i).x / 1e6, o_.CPoint(i).y / 1e6) for i in range(o_.PointCount())], nm, F, 5, '%s_p%d' % (nm, k), full=True)
zone(rpts(E, E, W - E, H - E), 'GND', F, 0, 'GND_F')
zone(rpts(E, E, W - E, H - E), 'GND', B, 0, 'GND_B')


# =================================================================== скос прямых углов
def miter_corners(cmax=0.3, cmax_pwr=0.45):
    def key(v):
        return (round(v.x / 1e6, 2), round(v.y / 1e6, 2))
    vias_k = {key(t.GetPosition()) for t in board.GetTracks() if t.GetClass() == 'PCB_VIA'}
    pads_k = {key(pd.GetPosition()) for fp in board.GetFootprints() for pd in fp.Pads()}
    ends = {}
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_TRACK':
            for e in (0, 1):
                ends.setdefault((key(t.GetStart() if e == 0 else t.GetEnd()), t.GetLayer()), []).append((t, e))
    n_done = 0
    for (kk, layer), lst in list(ends.items()):
        if len(lst) != 2 or kk in vias_k or kk in pads_k:
            continue
        (t1, e1), (t2, e2) = lst
        if t1.GetNetCode() != t2.GetNetCode():
            continue
        c0 = t1.GetStart() if e1 == 0 else t1.GetEnd()
        a = t1.GetEnd() if e1 == 0 else t1.GetStart()
        b = t2.GetEnd() if e2 == 0 else t2.GetStart()
        d1 = (a.x - c0.x, a.y - c0.y)
        d2 = (b.x - c0.x, b.y - c0.y)
        L1, L2 = math.hypot(*d1), math.hypot(*d2)
        if L1 < FromMM(0.02) or L2 < FromMM(0.02):
            continue
        if abs((d1[0] * d2[0] + d1[1] * d2[1]) / (L1 * L2)) > 0.05:
            continue
        w = min(t1.GetWidth(), t2.GetWidth())
        nm_ = t1.GetNetname()
        done = None
        for cc in ((cmax_pwr if w >= FromMM(0.4) else cmax), 0.2, 0.13, 0.08):
            c = min(FromMM(cc), 0.45 * L1, 0.45 * L2)
            p1 = VECTOR2I(int(c0.x + d1[0] / L1 * c), int(c0.y + d1[1] / L1 * c))
            p2 = VECTOR2I(int(c0.x + d2[0] / L2 * c), int(c0.y + d2[1] / L2 * c))
            ok = True
            for j in range(5):
                qx = (p1.x + (p2.x - p1.x) * j / 4) / 1e6
                qy = (p1.y + (p2.y - p1.y) * j / 4) / 1e6
                for (l, t, r, b, pn, onf, onb, ref) in ALL_PADS:
                    if pn != nm_ and ((layer == F and onf) or (layer == B and onb)):
                        if math.hypot(max(l - qx, 0, qx - r), max(t - qy, 0, qy - b)) < w / 2e6 + 0.21:
                            ok = False
                for (sx1, sy1, sx2, sy2, sw, Lr, sn) in seg_list:
                    if sn != nm_ and Lr == layer and seg_dist(qx, qy, sx1, sy1, sx2, sy2) < w / 2e6 + sw / 2 + 0.21:
                        ok = False
                for (vx, vy, vn) in via_list:
                    if vn != nm_ and math.hypot(vx - qx, vy - qy) < w / 2e6 + 0.3 + 0.21:
                        ok = False
            if ok:
                done = (p1, p2)
                break
        if not done:
            continue
        p1, p2 = done
        (t1.SetStart if e1 == 0 else t1.SetEnd)(p1)
        (t2.SetStart if e2 == 0 else t2.SetEnd)(p2)
        d = pcbnew.PCB_TRACK(board)
        d.SetStart(p1); d.SetEnd(p2); d.SetWidth(w); d.SetLayer(t1.GetLayer()); d.SetNetCode(t1.GetNetCode())
        board.Add(d)
        n_done += 1
    return n_done


n_m = miter_corners()


def drop_dangling():
    """удалить огрызки дорожек со свободным концом (не на площадке, переходном или другой дорожке)"""
    def key(v):
        return (round(v.x / 1e4), round(v.y / 1e4))
    removed = 0
    while True:
        ends = {}
        trs = [t for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK']
        for t in trs:
            for v in (t.GetStart(), t.GetEnd()):
                ends.setdefault((key(v), t.GetLayer()), []).append(t)
        vias_k = {key(t.GetPosition()) for t in board.GetTracks() if t.GetClass() == 'PCB_VIA'}
        bad = []
        for t in trs:
            for v in (t.GetStart(), t.GetEnd()):
                k = (key(v), t.GetLayer())
                if len(ends[k]) > 1 or key(v) in vias_k:
                    continue
                on_pad = any(pd.IsOnLayer(t.GetLayer()) and pd.GetNetCode() == t.GetNetCode() and pd.HitTest(v)
                             for fp in board.GetFootprints() for pd in fp.Pads())
                on_trk = any(o is not t and o.GetLayer() == t.GetLayer() and o.GetNetCode() == t.GetNetCode() and o.HitTest(v)
                             for o in trs)
                if not on_pad and not on_trk and not (t.GetLayer() == F and in_poly(v.x / 1e6, v.y / 1e6, t.GetNetname())):
                    bad.append(t)
                    break
        if not bad:
            return removed
        for t in bad:
            board.Remove(t)
            removed += 1


n_drop = drop_dangling()
print('удалено висячих отрезков:', n_drop)
for ref in ('XP13', 'XP14'):
    FP[ref].SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
board.SetFileName(OUT)
board.GetDesignSettings().SetAuxOrigin(VECTOR2I(0, FromMM(H)))
pcbnew.SaveBoard(OUT, board)
open(os.path.join(HERE, 'route_log.txt'), 'w', encoding='utf-8').write(
    'заданий %d, не удалось %d: %s\nдорожек %d, переходных %d, скошено углов %d\nGND не встали: %s\n'
    % (len(JOBS), len(bad), bad, len(rt.tracks), len(rt.vias), n_m, dog_failed))
print('скошено углов', n_m, '| сохранено', OUT)
