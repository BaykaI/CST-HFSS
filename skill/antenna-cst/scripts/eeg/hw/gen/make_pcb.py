# -*- coding: utf-8 -*-
"""Плата ЭЭГ/ЭМГ на 4 × ADS1299, 4 слоя: F — детали, входы, отводы; In1 — сплошная земля; In2 — острова питания
(AVDD под аналоговой зоной, DVDD под цифровой полосой, земля под питанием и ESP32); B — цифра и перемычки, заливка землёй.

Порядок: расстановка (pcb_place) -> входные линии по шаблону (вручную, без переходных) -> заливки земли под ADS1299 ->
переходные к слоям земли/питания у площадок -> трассировщик (router.py, сетка 0,635 мм, слои F/B) для остального,
цифра не заходит в аналоговую зону -> заливки -> скос углов -> сохранение.
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I make_pcb.py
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
import pcb_place as pl                          # noqa: E402
from pcb_place import board, net, P, F, B, IN1, IN2, W, H, XC, YC, FP   # noqa: E402
from router import Grid, Router, G as GS        # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, '..', 'eeg_ads1299.kicad_pcb'))
TRK, NECK, PWR = 0.2, 0.15, 0.4
VIA_D, VIA_DRL = 0.6, 0.3
Y_AV_MAX = YC + 6.0            # граница островов In2: AVDD выше, DVDD ниже
Y_DV_MAX = YC + 10.0           # DVDD — полоса In2 только у выводов 48/50 и их развязки; ниже — земля под цифрой B
Y_ANALOG = YC + 4.4            # цифре выше этой линии нельзя

pl.build()

seg_list = []                  # (x1,y1,x2,y2,w,layer,net) — всё уложенное заранее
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
    v.SetPosition(P(x, y)); v.SetWidth(FromMM(VIA_D)); v.SetDrill(FromMM(VIA_DRL)); v.SetLayerPair(F, B)
    v.SetNet(net(netname)); board.Add(v)
    via_list.append((x, y, netname))
    return v


def pad(ref, num):
    for pd in FP[ref].Pads():
        if pd.GetNumber() == str(num):
            return pd
    raise KeyError((ref, num))


def pxy(ref, num):
    q = pad(ref, num).GetPosition()
    return q.x / 1e6, q.y / 1e6


# =================================================================== входные линии (верхний слой, без переходных)
YE1, YE2 = 42.1, 46.0          # концы первой и второй ступени сведения к выводам


def route_inputs(k):
    xc = XC[k - 1]
    x1 = pl.x_conn(k)
    yL, yU, ye = pl.Y_CONN, pl.Y_CONN - 2.54, pl.Y_ESD
    yr1, yr2 = pl.Y_R - 0.825, pl.Y_R + 0.825
    yc1, yc2 = pl.Y_C - 0.825, pl.Y_C + 0.825
    ypin = YC - 5.662
    for i in range(16):
        ch, isn = i // 2 + 1, i % 2
        nj = 'A%d_J%d%s' % (k, ch, 'N' if isn else 'P')
        ni = 'A%d_IN%d%s' % (k, ch, 'N' if isn else 'P')
        xci = x1 + 1.27 * i
        a, s = i // 4, i % 4
        cA = x1 + 5.08 * a + 1.905
        xe = cA + (-1.0, -0.5, 0.5, 1.0)[s]
        d = abs(xe - xci)
        xr = pl.x_rc(k, i)
        if isn:
            xm = x1 + 2.54 * (ch - 1)
            start = [(xm, yU), (xm + 1.27, yU + 1.27)]
        else:
            start = [(xci, yL)]
        track(start + [(xci, 13.7)], nj)
        track([(xci, 13.7), (xe, 13.7 + d), (xe, ye - 0.385), (xe, ye + 0.385), (xe, 16.3), (xci, 16.3 + d), (xci, 17.2)],
              nj, NECK)
        track([(xci, 17.2), (xci, 17.5), (xr, 17.5 + abs(xr - xci)), (xr, yr1)], nj)
        # после 4,99 кОм: отвод к 1 нФ, конденсатор — переходным на землю, затем сведение к выводу
        track([(xr, yr2), (xr, yc1)], ni)
        track([(xr, yc1), (xr + 1.0, yc1)], ni)
        track([(xr + 1.0, yc2), (xr + 1.0, yc2 + 1.2)], 'GND', 0.3)
        via(xr + 1.0, yc2 + 1.2, 'GND')
        xmid = xc + (i - 7.5) * 0.8
        xpin = xc - 3.75 + 0.5 * i
        s1, s2 = xmid - xr, xpin - xmid
        track([(xr, yc1), (xr, YE1 - abs(s1)), (xmid, YE1), (xmid, YE2 - abs(s2))], ni)
        track([(xmid, YE2 - abs(s2)), (xpin, YE2), (xpin, ypin)], ni, NECK)
    # ESD: земля сборок — переходное над серединой, площадки 8 и 3 соединены
    for a in range(4):
        cA = x1 + 5.08 * a + 1.905
        via(cA, 13.0, 'GND')
        track([(cA, 13.0), (cA, ye - 0.385), (cA, ye + 0.385)], 'GND', NECK)
    # опора (контакт 17) и bias (контакт 18) через пятую сборку к 0805 у правого края колонки
    x9 = x1 + 20.32
    rr = pxy('R%d' % (k * 100 + 65), 1)
    rb = pxy('R%d' % (k * 100 + 63), 2)
    track([(x9, yL), (x9, 13.7)], 'A%d_REF_J' % k)
    track([(x9, 13.7), (x9, ye - 0.385), (x9, ye + 0.385), (x9, 16.3)], 'A%d_REF_J' % k, NECK)
    track([(x9, 16.3), (x9, 17.3), (rr[0], 17.3), rr], 'A%d_REF_J' % k)
    track([(x9, yU), (x9 + 1.27, yU + 1.27), (x9 + 1.27, 9.2), (x9 + 0.5, 9.97), (x9 + 0.5, 13.7)], 'A%d_BIAS_J' % k)
    track([(x9 + 0.5, 13.7), (x9 + 0.5, ye - 0.385), (x9 + 0.5, ye + 0.385), (x9 + 0.5, 16.3)], 'A%d_BIAS_J' % k, NECK)
    track([(x9 + 0.5, 16.3), (x9 + 0.5, 16.6), (rb[0], 16.6), rb], 'A%d_BIAS_J' % k)
    c5 = x9 + 1.0
    via(c5 + 0.5, 13.0, 'GND')
    track([(c5 + 0.5, 13.0), (c5 + 0.5, ye - 0.385)], 'GND', NECK)
    track([(c5, ye - 0.385), (c5 + 1.0, ye - 0.385)], 'GND', NECK)
    for dx in (0.0, 0.5, 1.0):
        track([(c5 + dx, ye - 0.385), (c5 + dx, ye + 0.385)], 'GND', NECK)


for _k in range(1, 5):
    route_inputs(_k)
n_in_tracks = len(seg_list)

# =================================================================== земля под ADS1299 (верх) + переходные в In1
ZONES = []                     # (точки, цепь, слой, приоритет, имя)
for xc in XC:
    r = 5.15
    ZONES.append(([(xc - r, YC - r), (xc + r, YC - r), (xc + r, YC + r), (xc - r, YC + r)], 'GND', F, 3, 'GND_U'))
    for ax in (-2.4, 0, 2.4):
        for ay in (-2.4, 0, 2.4):
            via(xc + ax, YC + ay, 'GND')

# выводы AVDD 56 и AVDD1 54 — переходное прямо у вывода (вверх и вниз от линии VCAP3)
for xc in XC:
    for (yp, yv) in ((0.25, -0.15), (1.25, 1.65)):
        track([(xc + 5.662, YC + yp), (xc + 6.55, YC + yp), (xc + 7.2, YC + yv)], 'AVDD', 0.2)
        via(xc + 7.2, YC + yv, 'AVDD')

# нижние цифровые выводы ADS1299: веер на шаг 1,27 к ряду переходных, дальше — трассировщик
TAP_PINS = (34, 35, 36, 37, 38, 39, 40, 43, 47)
VIA_OWNER = {}                  # (x, y) -> цепь: переходные-терминалы трассировщика
Y_TAPV = YC + 10.6
for k, xc in enumerate(XC, 1):
    for j, pin in enumerate(TAP_PINS):
        nm = pad('U%d' % k, pin).GetNetname()
        xp = xc - 3.75 + 0.5 * (pin - 33)
        xv = xc - 7.0 + 1.27 * j
        y0 = YC + 6.8
        track([(xp, YC + 5.662), (xp, y0), (xv, y0 + abs(xv - xp)), (xv, Y_TAPV)], nm)
        via(xv, Y_TAPV, nm)
        VIA_OWNER[(round(xv, 3), round(Y_TAPV, 3))] = nm
    # DVDD 48 — переходное в остров DVDD
    track([(xc + 3.75, YC + 5.662), (xc + 3.75, YC + 6.8), (xc + 4.6, YC + 7.65)], 'DVDD')
    via(xc + 4.6, YC + 7.65, 'DVDD')
# LT3042: выводы земли 5 и 8 — к центральной площадке, в ней два переходных
ux, uy = FP['U6'].GetPosition().x / 1e6, FP['U6'].GetPosition().y / 1e6
track([(ux - 2.15, uy + 1.0), (ux - 1.3, uy + 1.0), (ux - 0.7, uy + 0.6)], 'GND', 0.25)
track([(ux + 2.15, uy), (ux + 0.6, uy)], 'GND', 0.25)
via(ux - 0.42, uy, 'GND')
via(ux + 0.42, uy, 'GND')
# LT3042: входы 1–3 перемычкой по краю; PGFB (6) петлёй под корпусом ко входу; SET (7) — правее петли вниз к R504/C508
track([(ux - 2.15, uy - 1.0), (ux - 2.875, uy - 1.0), (ux - 2.875, uy), (ux - 2.15, uy)], '+6V4F', 0.2)
track([(ux - 2.15, uy - 0.5), (ux - 2.875, uy - 0.5)], '+6V4F', 0.2)
track([(ux + 2.15, uy + 1.0), (ux + 3.15, uy + 1.0), (ux + 3.15, uy + 2.0), (ux - 3.25, uy + 2.0), (ux - 3.25, uy),
       (ux - 2.875, uy)], '+6V4F', 0.2)
r504, c508 = pxy('R504', 1), pxy('C508', 1)
track([(ux + 2.15, uy + 0.5), (ux + 3.75, uy + 0.5), (ux + 3.75, r504[1] - 0.5), r504], 'SET_A', 0.2)
track([r504, (c508[0] + 0.4, r504[1]), c508], 'SET_A', 0.2)
# IMU: выводы земли 1–3 и 6–7 — перемычками, по переходному
mx, my = FP['U8'].GetPosition().x / 1e6, FP['U8'].GetPosition().y / 1e6
track([(mx - 1.163, my - 0.75), (mx - 1.163, my + 0.25)], 'GND')
track([(mx - 1.163, my - 0.25), (mx - 2.4, my - 0.25)], 'GND')
via(mx - 2.4, my - 0.25, 'GND')
track([(mx, my + 0.912), (mx + 0.5, my + 0.912)], 'GND')
track([(mx + 0.25, my + 0.912), (mx + 0.25, my + 2.2)], 'GND')
via(mx + 0.25, my + 2.2, 'GND')

track([(XC[0] + 5.662, YC - 1.25), (XC[0] + 7.3, YC - 1.25)], 'AVDD', 0.2)
via(XC[0] + 7.3, YC - 1.25, 'AVDD')

# подвод AVDD и DVDD от стабилизаторов к островам In2 — опорные переходные
FEED = {'AVDD': (pxy('U6', 10)[0] - 0.5, Y_AV_MAX - 1.0)}
for nm, (x, y) in FEED.items():
    via(x, y, nm.split('_')[0])

# =================================================================== переходные у площадок (земля, острова питания)
PLANE = {'GND': IN1}
SKIP_DOG_REFS = {'U%d' % k for k in range(1, 5)} | {'D%d' % (k * 100 + a) for k in range(1, 5) for a in range(1, 6)} | {'U6', 'U8'}
INPUT_CAPS = {'C%d' % (k * 100 + j) for k in range(1, 5) for j in range(1, 33)}


def seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


ALL_PADS = []
for fp in board.GetFootprints():
    for pd in fp.Pads():
        bb = pd.GetBoundingBox()
        ALL_PADS.append((bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6,
                         pd.GetNetname(), pd.IsOnLayer(F), pd.IsOnLayer(B), fp.GetReference()))


def via_free(x, y, nm, extra_segs=()):
    if x < 0.9 or y < 0.9 or x > W - 0.9 or y > H - 0.9:
        return False
    if x > W - 7.0 and 86 < y < 120:            # под антенной/краем отладки
        pass
    for (l, t, r, b, n, onf, onb, ref) in ALL_PADS:
        dx = max(l - x, 0, x - r)
        dy = max(t - y, 0, y - b)
        dd = math.hypot(dx, dy)
        if n == nm and dd < 0.05 and not (onf and onb):
            continue                             # своя SMD-площадка — переходное рядом допустимо
        if dd < 0.3 + (0.25 if n != nm else 0.1):
            return False
    for (x1, y1, x2, y2, w, L, n) in list(seg_list) + list(extra_segs):
        if seg_dist(x, y, x1, y1, x2, y2) < 0.3 + w / 2 + (0.2 if n != nm else 0.0):
            if n != nm:
                return False
    for (vx, vy, n) in via_list:
        if math.hypot(vx - x, vy - y) < (0.8 if n != nm else 0.75):
            return False
    return True


def strip_via(xt):
    """свободный узел сетки в полосе DVDD поближе к x = xt — переходное подвода"""
    cand = []
    for iy in range(int((Y_AV_MAX + 1.2) / GS), int((Y_DV_MAX - 0.7) / GS) + 1):
        for ix in range(int((xt - 14) / GS), int((xt + 14) / GS) + 1):
            x, y = ix * GS, iy * GS
            if Y_AV_MAX + 1.2 <= y <= Y_DV_MAX - 0.7:
                cand.append((abs(x - xt) + 0.3 * abs(y - (Y_AV_MAX + Y_DV_MAX) / 2), x, y))
    for _, x, y in sorted(cand):
        if via_free(x, y, 'DVDD') and all(abs(x - xc) > 9.5 for xc in XC):
            via(x, y, 'DVDD')
            return (x, y)
    raise RuntimeError('нет места под переходное DVDD у x=%.1f' % xt)


U7_GROUP = {'U7', 'C512', 'C513', 'TP505'}
dv_out = [pd for fp in board.GetFootprints() for pd in fp.Pads()
          if pd.GetNetname() == 'DVDD' and pd.GetPosition().y / 1e6 > Y_DV_MAX + 1.0
          and fp.GetReference() not in U7_GROUP]
dv_groups = []                                  # потребители вне полосы — группами по близости
for pd in sorted(dv_out, key=lambda p: p.GetPosition().x):
    x = pd.GetPosition().x / 1e6
    if dv_groups and x - dv_groups[-1][-1].GetPosition().x / 1e6 < 12:
        dv_groups[-1].append(pd)
    else:
        dv_groups.append([pd])
DV_FEED = {'DVDD_FEED': strip_via(pxy('U7', 5)[0])}
for gi, grp in enumerate(dv_groups):
    DV_FEED['DVDD_G%d' % gi] = strip_via(sum(p.GetPosition().x for p in grp) / 1e6 / len(grp))


def dogbone(pd, nm, region=None):
    """Переходное рядом с SMD-площадкой + короткая дорожка. region(x,y) — допустимая область (острова In2)."""
    q = pd.GetPosition()
    cx, cy = q.x / 1e6, q.y / 1e6
    bb = pd.GetBoundingBox()
    hx, hy = (bb.GetRight() - bb.GetLeft()) / 2e6, (bb.GetBottom() - bb.GetTop()) / 2e6
    dirs = [(0, 1), (0, -1), (1, 0), (-1, 0), (0.707, 0.707), (-0.707, 0.707), (0.707, -0.707), (-0.707, -0.707)]
    # у ADS1299 — переходное в сторону от корпуса, чтобы не перекрывать отводы выводов
    near = min(XC, key=lambda xc: abs(xc - cx))
    if abs(near - cx) < 16 and abs(YC - cy) < 12:
        ax, ay = cx - near, cy - YC
        n = math.hypot(ax, ay) or 1.0
        dirs.sort(key=lambda d: -(d[0] * ax + d[1] * ay) / n)
        dirs = [d for d in dirs if (d[0] * ax + d[1] * ay) / n > -0.2] + [d for d in dirs if (d[0] * ax + d[1] * ay) / n <= -0.2]
    for extra in (0.45, 0.75, 1.1, 1.5, 2.0, 2.6, 3.2):
        for dx, dy in dirs:
            r = (hx if dx else 0) * abs(dx) + (hy if dy else 0) * abs(dy) + extra
            x, y = cx + dx * r, cy + dy * r
            if region and not region(x, y):
                continue
            stub = [(cx, cy, x, y, 0.3, F, nm)]
            if via_free(x, y, nm, ()) and all(seg_ok(cx, cy, x, y, nm)for _ in [0]):
                track([(cx, cy), (x, y)], nm, 0.3)
                via(x, y, nm)
                return True
    return False


def seg_ok(x1, y1, x2, y2, nm):
    """отрезок дорожки 0,3 не задевает чужие площадки/дорожки."""
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.1))
    for j in range(n + 1):
        x, y = x1 + (x2 - x1) * j / n, y1 + (y2 - y1) * j / n
        for (l, t, r, b, pn, onf, onb, ref) in ALL_PADS:
            if pn == nm or not onf:
                continue
            if math.hypot(max(l - x, 0, x - r), max(t - y, 0, y - b)) < 0.15 + 0.2:
                return False
        for (sx1, sy1, sx2, sy2, w, Lr, sn) in seg_list:
            if sn != nm and Lr == F and seg_dist(x, y, sx1, sy1, sx2, sy2) < 0.15 + w / 2 + 0.2:
                return False
    return True


def in_av(x, y):
    return y < Y_AV_MAX - 0.6


def in_dv(x, y):
    return Y_AV_MAX + 0.6 < y < Y_DV_MAX - 0.5


dog_ok = dog_fail = 0
dog_failed = []
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref in SKIP_DOG_REFS or ref in INPUT_CAPS:
        continue
    for pd in fp.Pads():
        if pd.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or not pd.IsOnLayer(F):
            continue
        nm = pd.GetNetname()
        q = pd.GetPosition()
        y = q.y / 1e6
        if nm == 'GND':
            region = None
        elif nm == 'AVDD' and y < Y_AV_MAX - 1.0:
            region = in_av
        elif nm == 'DVDD' and Y_AV_MAX + 1.0 < y < Y_DV_MAX + 1.0:
            region = in_dv
        else:
            continue
        if dogbone(pd, nm, region):
            dog_ok += 1
        else:
            dog_fail += 1
            dog_failed.append('%s.%s' % (ref, pd.GetNumber()))
print('входных отрезков', n_in_tracks, '| переходных у площадок', dog_ok, 'не встало', dog_fail, dog_failed[:20])

# =================================================================== трассировщик
grid = Grid(W, H, margin=0.9)
jobid = {}


def jid(name):
    if name not in jobid:
        jobid[name] = len(jobid) + 1
    return jobid[name]


# задания: имя -> (цепь KiCad, [площадки], ширина, класс)
JOBS = {}


def job(name, netname, pads, width=TRK, cls='d'):
    JOBS[name] = [netname, list(pads), width, cls]


PAD_JOB = {}                    # (обозначение, номер вывода) -> имя задания


def pkey(pd):
    return (pd.GetParentFootprint().GetReference(), pd.GetNumber())


for k in range(1, 5):
    u = 'U%d' % k
    c = k * 100 + 40
    job('AVDD_L%d' % k, 'AVDD', [pad(u, 19), pad(u, 21), pad(u, 22), pad('C%d' % (c + 1), 1)], 0.25, 'a')
    if k > 1:                   # у N1 рядом обвязка bias — вывод 59 переходным в остров AVDD
        job('AVDD_R%d' % k, 'AVDD', [pad(u, 59), pad('C%d' % (c + 4), 1)], 0.25, 'a')
    job('DVDD_L%d' % k, 'DVDD', [pad(u, 50), pad('C%d' % (c + 8), 1)], 0.25, 'a')
job('AVDD_FEED', 'AVDD', [pad('U6', 9), pad('U6', 10), pad('C509', 1), pad('C510', 1), pad('TP504', 1)], 0.3, 'p')
job('DVDD_FEED', 'DVDD', [pad('U7', 5), pad('C512', 1), pad('C513', 1), pad('TP505', 1)], 0.3, 'p')
for gi, grp in enumerate(dv_groups):
    job('DVDD_G%d' % gi, 'DVDD', grp, 0.3, 'p')
FEED_TERM = {'AVDD_FEED': FEED['AVDD']}
FEED_TERM.update(DV_FEED)
for nm_ in JOBS:
    for pd in JOBS[nm_][1]:
        PAD_JOB[pkey(pd)] = nm_
# остальные цепи — целиком
SCRIPTED = {'GND', 'SET_A'}
for k in range(1, 5):
    for ch in range(1, 9):
        for pn in 'PN':
            SCRIPTED |= {'A%d_J%d%s' % (k, ch, pn), 'A%d_IN%d%s' % (k, ch, pn)}
    SCRIPTED |= {'A%d_REF_J' % k, 'A%d_BIAS_J' % k}
ANALOG = {'SRB1', 'BIAS_DRV', 'BIASINV', 'A1_BIASOUT'}
POWER = {'+5V_DK', '+5V', '+5V_L', '+5V_BST', 'SW_BST', '+6V4', '+6V4_L', '+6V4F', '+3V3'}
by_net = {}
for fp in board.GetFootprints():
    for pd in fp.Pads():
        nm = pd.GetNetname()
        if not nm or nm in SCRIPTED or pkey(pd) in PAD_JOB or nm in ('AVDD', 'DVDD'):
            continue
        if fp.GetReference() in ('U1', 'U2', 'U3', 'U4') and pd.GetNumber() in [str(t) for t in TAP_PINS]:
            continue
        if fp.GetReference() == 'U6' and pd.GetNumber() in ('2', '3', '6'):
            continue
        by_net.setdefault(nm, []).append(pd)
for (vx, vy), nm in VIA_OWNER.items():
    by_net.setdefault(nm, [])
VIA_TERMS = {}
for (vx, vy), nm in VIA_OWNER.items():
    VIA_TERMS.setdefault(nm, []).append((vx, vy))
for nm, pads in by_net.items():
    if len(pads) + len(VIA_TERMS.get(nm, [])) < 2:
        continue
    cls = 'a' if (nm in ANALOG or nm.startswith('A') and ('VREFP' in nm or 'VCAP' in nm or 'CLKSEL' in nm)) else ('p' if nm in POWER else 'd')
    if nm.startswith('IMU'):
        cls = 'p'
    w = 0.3 if nm in POWER else TRK          # 0,3 мм держит зазор 0,15 на сетке 0,635; токи до 0,1 А (SW_BST — импульсы 0,4 А)
    job(nm, nm, pads, w, cls)
    for pd in pads:
        PAD_JOB[pkey(pd)] = nm

# препятствия: площадки
terms = {}
stubs = []


def cells_in_rect(x1, y1, x2, y2, shrink=0.05):
    out = []
    for ix in range(int(math.ceil((x1 + shrink) / GS)), int(math.floor((x2 - shrink) / GS)) + 1):
        for iy in range(int(math.ceil((y1 + shrink) / GS)), int(math.floor((y2 - shrink) / GS)) + 1):
            out.append((ix, iy))
    return out


for fp in board.GetFootprints():
    for pd in fp.Pads():
        bb = pd.GetBoundingBox()
        x1, y1, x2, y2 = bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6
        ls = [L for L, lay in ((0, F), (1, B)) if pd.IsOnLayer(lay)]
        if pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH or not ls:
            grid.block_rect(x1, y1, x2, y2, (0, 1), -1, clr=0.45, via_clr=1.2)
            continue
        jn = PAD_JOB.get(pkey(pd))
        grid.block_rect(x1, y1, x2, y2, ls, jid(jn) if jn else -1)
# препятствия: уложенные дорожки и переходные
for (x1, y1, x2, y2, w, L, nm) in seg_list:
    li = 0 if L == F else 1
    n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 0.2))
    for j in range(n + 1):
        x, y = x1 + (x2 - x1) * j / n, y1 + (y2 - y1) * j / n
        grid.block_rect(x, y, x, y, (li,), -1, clr=w / 2 + 0.3, via_clr=w / 2 + 0.5, fat_clr=w / 2 + 0.5)
for (x, y, nm) in via_list:
    own = -1
    for jn, (fx, fy) in FEED_TERM.items():
        if abs(fx - x) < 1e-6 and abs(fy - y) < 1e-6:
            own = jid(jn)
    if (round(x, 3), round(y, 3)) in VIA_OWNER:
        own = jid(VIA_OWNER[(round(x, 3), round(y, 3))])
    grid.block_rect(x, y, x, y, (0, 1), own, clr=0.6, via_clr=0.8)
# под корпусами ADS1299 на верхнем слое — земля, не трассировать
for xc in XC:
    grid.block_rect(xc - 4.6, YC - 4.6, xc + 4.6, YC + 4.6, (0,), -1, clr=0.1, via_clr=0.1)
# входная зона на верхнем слое — только шаблонные линии
for k in range(1, 5):
    xc = XC[k - 1]
    xa0, xb0 = pl.x_rc(k, 0) - 0.6, pl.x_rc(k, 15) + 1.6
    for iy in range(int(3.0 / GS), int((YC - 5.0) / GS) + 1):
        y = iy * GS
        t = min(1.0, max(0.0, (y - 31.0) / (YE2 - 31.0)))
        xa, xb = xa0 + (xc - 4.5 - xa0) * t, xb0 + (xc + 4.5 - xb0) * t
        for ix in range(int(xa / GS), int(xb / GS) + 1):
            i = grid.idx(ix, iy)
            if grid.occ[0][i] == 0:
                grid.occ[0][i] = -1

# терминалы: ячейка внутри площадки, иначе отвод наружу до узла сетки
used_cells = set()
for jn, (nm, pads, w, cls) in JOBS.items():
    tl = []
    for pd in pads:
        bb = pd.GetBoundingBox()
        x1, y1, x2, y2 = bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6
        ls = [L for L, lay in ((0, F), (1, B)) if pd.IsOnLayer(lay)]
        L = None if len(ls) == 2 else ls[0]
        cells = cells_in_rect(x1, y1, x2, y2) if min(x2 - x1, y2 - y1) >= 0.6 else []
        if cells:
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            cells.sort(key=lambda c: (c[0] * GS - cx) ** 2 + (c[1] * GS - cy) ** 2)
            tl.append((cells[0][0], cells[0][1], L))
            continue
        px, py = pd.GetPosition().x / 1e6, pd.GetPosition().y / 1e6
        fp = pd.GetParentFootprint()
        fx, fy = fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6
        num = int(pd.GetNumber()) if pd.GetNumber().isdigit() else 0
        big = fp.GetReference().startswith('U') and len(fp.Pads()) >= 40
        found = None
        for lvl in (num % 3, (num + 1) % 3, (num + 2) % 3):
            ext = (0.55 + 0.62 * lvl) if big else (0.3 + 0.5 * lvl)
            if (x2 - x1) >= (y2 - y1):
                dx = 1 if px > fx else -1
                ex = px + dx * ((x2 - x1) / 2 + ext)
                ix = int(round(ex / GS))
                if (ix * GS - ex) * dx < 0:
                    ix += dx
                iy = int(round(py / GS))
            else:
                dy = 1 if py > fy else -1
                ey = py + dy * ((y2 - y1) / 2 + ext)
                iy = int(round(ey / GS))
                if (iy * GS - ey) * dy < 0:
                    iy += dy
                ix = int(round(px / GS))
            if (ix, iy, ls[0]) not in used_cells:
                found = (ix, iy)
                break
        ix, iy = found
        used_cells.add((ix, iy, ls[0]))
        stubs.append((px, py, ix * GS, iy * GS, ls[0], nm, min(w, 0.2)))
        grid.block_rect(min(px, ix * GS), min(py, iy * GS), max(px, ix * GS), max(py, iy * GS), (ls[0],), jid(jn),
                        clr=0.42, via_clr=0.6)
        tl.append((ix, iy, ls[0]))
    if jn in FEED_TERM:
        fx, fy = FEED_TERM[jn]
        tl.append((int(round(fx / GS)), int(round(fy / GS)), None))
    for (vx, vy) in VIA_TERMS.get(jn, []):
        ix, iy = int(round(vx / GS)), int(round(vy / GS))
        tl.append((ix, iy, None))
        for L in (0, 1):
            grid.occ[L][grid.idx(ix, iy)] = jid(jn)
    terms[jn] = tl

# узлы внутри собственной площадки и концы отводов — всегда свои (их могли закрыть запреты своей же меди)
for jn, (nm, pads, w, cls) in JOBS.items():
    for pd in pads:
        bb = pd.GetBoundingBox()
        ls = [L for L, lay in ((0, F), (1, B)) if pd.IsOnLayer(lay)]
        for (ix, iy) in cells_in_rect(bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6):
            for L in ls:
                grid.occ[L][grid.idx(ix, iy)] = jid(jn)
for (x1, y1, x2, y2, L, nm, w) in stubs:
    ix, iy = int(round(x2 / GS)), int(round(y2 / GS))
    if via_free(x2, y2, nm) or all(math.hypot(vx - x2, vy - y2) > 0.65 for vx, vy, vn in via_list if vn != nm):
        for jn_, (nm_, pads_, w_, c_) in JOBS.items():
            if nm_ == nm and (ix, iy, L) in [(a, b, (c if c is not None else L)) for a, b, c in terms[jn_]]:
                grid.occ[L][grid.idx(ix, iy)] = jid(jn_)
rt = Router(grid, via_cost=10, bend_cost=2, wrong_dir=1)
rt.freeze_base()


def route_one(jn, maxexp=1500000):
    tl = terms[jn]
    cx = sum(a for a, b, _ in tl) / len(tl)
    cy = sum(b for a, b, _ in tl) / len(tl)
    tl = sorted(tl, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)
    i_d = jid(jn)
    for ix, iy, L in tl:
        for LL in ((0, 1) if L is None else (L,)):
            i = grid.idx(ix, iy)
            if grid.occ[LL][i] in (0, i_d):
                grid.occ[LL][i] = i_d
    return rt.route_net(i_d, tl, width=JOBS[jn][2], wide=False, fat=False, maxexp=maxexp)


def run(queue_names, limit=900):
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
        blk = [b for b in blk if id2.get(b) in qset and ripped.get(b, 0) < 10]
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
            (queue.append(jn) if ripped[jid(jn)] < 10 else failed.append(jn))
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
if DBG:
    for jn in DBG.split(','):
        tl = terms[jn]
        print('DBG', jn, 'терминалы', [(round(a * GS, 2), round(b * GS, 2), L) for a, b, L in tl])
        print('    занятость', [(grid.occ[0][grid.idx(a, b)], grid.occ[1][grid.idx(a, b)]) for a, b, L in tl], 'id', jid(jn))
        ok = route_one(jn)
        print('    результат', ok, [(f[1], f[2]) for f in rt.fail if f[0] == jid(jn)])
    sys.exit(0)
ana = sorted([j for j, v in JOBS.items() if v[3] == 'a'], key=lambda j: len(JOBS[j][1]))
fail_a = run(ana)
# цифре и питанию — закрыть аналоговую зону на обоих слоях
for ix in range(grid.nx):
    for iy in range(grid.ny):
        if iy * GS < Y_ANALOG:
            i = grid.idx(ix, iy)
            for L in (0, 1):
                if grid.occ[L][i] == 0:
                    grid.occ[L][i] = -1
# но подвод AVDD к острову: ячейки вокруг опорного переходного открыть
fxa, fya = FEED['AVDD']
for ix in range(int((fxa - 1.5) / GS), int((fxa + 1.5) / GS) + 1):
    for iy in range(int((fya - 1.2) / GS), int(Y_ANALOG / GS) + 1):
        i = grid.idx(ix, iy)
        for L in (0, 1):
            if grid.occ[L][i] == -1 and rt.base_occ[L][i] == 0:
                grid.occ[L][i] = 0
rt.freeze_base()
pw = sorted([j for j, v in JOBS.items() if v[3] == 'p'], key=lambda j: (0 if j.startswith('IMU') else 1, -JOBS[j][2]))
fail_p = run(pw)
# цифре на нижнем слое — только над землёй In2 (ниже Y_DV_MAX + 0,3 с запасом на полуширину дорожки)
Y_B_DIG = Y_DV_MAX + 0.4
for ix in range(grid.nx):
    for iy in range(grid.ny):
        if iy * GS < Y_B_DIG:
            i = grid.idx(ix, iy)
            if grid.occ[1][i] == 0:
                grid.occ[1][i] = -1
rt.freeze_base()
dg = sorted([j for j, v in JOBS.items() if v[3] == 'd'], key=lambda j: (0 if j.startswith('IMU') else 1, len(JOBS[j][1])))
fail_d = run(dg, limit=1500)
id2 = {v: k for k, v in jobid.items()}
bad = sorted({id2.get(nd, '?%d' % nd) for nd, t, _ in rt.fail} | set(fail_a) | set(fail_p) | set(fail_d))
print('трассировка %.0f с; заданий %d; не удалось %d: %s' % (time.time() - t0, len(JOBS), len(bad), bad))
for nd, (ix, iy, L), why in rt.fail:
    print('  FAIL', id2.get(nd), why, 'узел (%.2f, %.2f) слой %s' % (ix * GS, iy * GS, 'F' if L == 0 else 'B'))

# перенос в плату
for (x1, y1, x2, y2, L, nd, w) in rt.tracks:
    track([(x1, y1), (x2, y2)], JOBS[id2[nd]][0], w, F if L == 0 else B)
for (x, y, nd) in rt.vias:
    via(x, y, JOBS[id2[nd]][0])
for (x1, y1, x2, y2, L, nm, w) in stubs:
    # отвод: прямо вдоль оси площадки, поперечный сдвиг до узла — под 45°
    if abs(x2 - x1) >= abs(y2 - y1):
        d = abs(y2 - y1)
        mid = (x2 - math.copysign(d, x2 - x1), y1)
    else:
        d = abs(x2 - x1)
        mid = (x1, y2 - math.copysign(d, y2 - y1))
    track([(x1, y1), mid, (x2, y2)], nm, w, F if L == 0 else B)
for jn in JOBS:
    for (vx, vy) in VIA_TERMS.get(jn, []):
        gx, gy = round(vx / GS) * GS, round(vy / GS) * GS
        if abs(gx - vx) > 1e-3 or abs(gy - vy) > 1e-3:
            for L in (F, B):
                track([(vx, vy), (gx, gy)], JOBS[jn][0], TRK, L)


# =================================================================== сшивка земли
# переходные GND: правильная сетка 5,08 мм, затем добор в местах, где ближайшее GND-переходное дальше 4 мм
# (островки заливки между дорожками иначе остаются без связи с In1 и выбрасываются).
# Не ставятся: под корпусами и рядом с ними, в полосе DVDD In2, у кромки антенны.
def _bucket(x, y):
    return (int(x // 2.0), int(y // 2.0))


SEG_B, VIA_B = {}, {}
for s_ in seg_list:
    x1, y1, x2, y2 = s_[:4]
    for bx in range(int(min(x1, x2) // 2.0) - 1, int(max(x1, x2) // 2.0) + 2):
        for by in range(int(min(y1, y2) // 2.0) - 1, int(max(y1, y2) // 2.0) + 2):
            SEG_B.setdefault((bx, by), []).append(s_)
for v_ in via_list:
    VIA_B.setdefault(_bucket(v_[0], v_[1]), []).append(v_)
NO_STITCH = []
for fp in board.GetFootprints():
    bb = fp.GetBoundingBox(False)
    NO_STITCH.append((bb.GetLeft() / 1e6 - 0.4, bb.GetTop() / 1e6 - 0.4, bb.GetRight() / 1e6 + 0.4, bb.GetBottom() / 1e6 + 0.4))
NO_STITCH.append((W - 2.5, pl.Y_J5 - 4.6, W, H))                       # кромка у антенны
NO_STITCH.append((0.0, Y_AV_MAX - 0.2, W, Y_DV_MAX + 1.4))             # полоса DVDD
for xc in XC:                                                          # метки рядов фильтров под рядом C (silk_place.py)
    NO_STITCH.append((xc - 10.0, pl.Y_C + 2.4, xc + 13.0, pl.Y_C + 4.9))
for xc in XC[2:]:                                                      # «ЭТАП 2» на веере колонок 3, 4
    NO_STITCH.append((xc - 6.0, 37.6, xc + 6.0, 41.4))
NO_STITCH.append((5.0, H - 14.8, 50.0, H - 12.2))                     # имя платы и редакция
_ly = FP['D2'].GetPosition().y / 1e6                                   # подписи светодиодов над ними
NO_STITCH.append((40.0, _ly - 3.8, 68.0, _ly - 1.4))
NEAR_OFFS = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def stitch_free(x, y):
    if x < 1.3 or y < 1.3 or x > W - 1.3 or y > H - 1.3:
        return False
    for (l, t, r, b) in NO_STITCH:
        if l < x < r and t < y < b:
            return False
    for (l, t, r, b, n, onf, onb, ref) in ALL_PADS:
        if abs((l + r) / 2 - x) < 8 and abs((t + b) / 2 - y) < 8:
            if math.hypot(max(l - x, 0, x - r), max(t - y, 0, y - b)) < 0.3 + 0.3:
                return False
    bx, by = _bucket(x, y)
    for dx, dy in NEAR_OFFS:
        for (x1, y1, x2, y2, w, L, n) in SEG_B.get((bx + dx, by + dy), []):
            if n != 'GND' and seg_dist(x, y, x1, y1, x2, y2) < 0.3 + w / 2 + 0.25:
                return False
        for (vx, vy, n) in VIA_B.get((bx + dx, by + dy), []):
            if math.hypot(vx - x, vy - y) < (0.9 if n != 'GND' else 1.2):
                return False
    return True


def gnd_via_near(x, y, r):
    rb = int(r // 2.0) + 1
    bx, by = _bucket(x, y)
    for dx in range(-rb, rb + 1):
        for dy in range(-rb, rb + 1):
            for (vx, vy, n) in VIA_B.get((bx + dx, by + dy), []):
                if n == 'GND' and math.hypot(vx - x, vy - y) < r:
                    return True
    return False


n_stitch = 0
for step, need in ((5.08, 1.6), (1.27, 4.0)):
    for iy in range(int(H / step) + 1):
        for ix in range(int(W / step) + 1):
            x, y = 2.54 + ix * step, 2.54 + iy * step
            if not gnd_via_near(x, y, need) and stitch_free(x, y):
                via(x, y, 'GND')
                VIA_B.setdefault(_bucket(x, y), []).append((x, y, 'GND'))
                n_stitch += 1
print('сшивающих переходных GND:', n_stitch)


# =================================================================== заливки
def zone(points, netname, layer, prio=0, name='', clearance=0.25, keepout=False):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    if keepout:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowTracks(False)
        z.SetDoNotAllowVias(False)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(pcbnew.LSET.AllCuMask())
    else:
        z.SetNet(net(netname))
    z.Outline().NewOutline()
    for (x, y) in points:
        z.Outline().Append(FromMM(x), FromMM(y))
    if not keepout:
        z.SetLocalClearance(FromMM(clearance))
        z.SetMinThickness(FromMM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)      # сквозные — термобарьеры (пайка), SMD — сплошь
        z.SetThermalReliefGap(FromMM(0.3))
        z.SetThermalReliefSpokeWidth(FromMM(0.4))
        z.SetAssignedPriority(prio)
        z.SetZoneName(name or netname)
        try:
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        except Exception:
            pass
    board.Add(z)
    return z


def rect(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


E = 0.4
zone(rect(E, E, W - E, H - E), 'GND', IN1, 0, 'GND_In1')
E2 = 1.0                       # планы питания In2 — не ближе 1 мм к кромке
zone(rect(E2, E2, W - E2, Y_AV_MAX), 'AVDD', IN2, 1, 'AVDD_In2')
zone(rect(E2, Y_AV_MAX + 0.3, W - E2, Y_DV_MAX), 'DVDD', IN2, 1, 'DVDD_In2')
zone(rect(E, Y_DV_MAX + 0.3, W - E, H - E), 'GND', IN2, 1, 'GND_In2')   # сразу под полосой DVDD: шина нижнего слоя над землёй
# вокруг крепёжных отверстий на In2 — без меди питания и земли (⌀7: шайба, заусенец)
for href in ('H1', 'H2', 'H3', 'H4', 'H5'):
    hp = FP[href].GetPosition()
    hx, hy = hp.x / 1e6, hp.y / 1e6
    kz = pcbnew.ZONE(board)
    kz.SetIsRuleArea(True)
    kz.SetDoNotAllowZoneFills(True)
    kz.SetDoNotAllowTracks(False)
    kz.SetDoNotAllowVias(False)
    kz.SetDoNotAllowPads(False)
    kz.SetDoNotAllowFootprints(False)
    kz.SetLayer(IN2)
    kz.SetZoneName('hole_' + href)
    kz.Outline().NewOutline()
    for i_ in range(32):
        a_ = 2 * math.pi * i_ / 32
        kz.Outline().Append(FromMM(hx + 3.5 * math.cos(a_)), FromMM(hy + 3.5 * math.sin(a_)))
    board.Add(kz)
zone(rect(E, E, W - E, H - E), 'GND', F, 0, 'GND_F')
zone(rect(E, E, W - E, H - E), 'GND', B, 0, 'GND_B')
for pts, nm, L, pr, name in ZONES:
    zone(pts, nm, L, pr, name)
zone(rect(W - 1.2, pl.Y_J5 - 2.6, W + 1, H + 1), '', F, keepout=True)        # кромка у антенны ESP32 — без заливки


# =================================================================== скос прямых углов
def miter_corners(cmax=0.25, cmax_pwr=0.35):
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
        c = min(FromMM(cmax_pwr if w >= FromMM(0.3) else cmax), 0.45 * L1, 0.45 * L2)
        p1 = VECTOR2I(int(c0.x + d1[0] / L1 * c), int(c0.y + d1[1] / L1 * c))
        p2 = VECTOR2I(int(c0.x + d2[0] / L2 * c), int(c0.y + d2[1] / L2 * c))
        nm_ = t1.GetNetname()
        ok = True
        for j in range(5):
            qx = (p1.x + (p2.x - p1.x) * j / 4) / 1e6
            qy = (p1.y + (p2.y - p1.y) * j / 4) / 1e6
            for (l, t, r, b, pn, onf, onb, ref) in ALL_PADS:
                if pn != nm_ and ((layer == F and onf) or (layer == B and onb)):
                    if math.hypot(max(l - qx, 0, qx - r), max(t - qy, 0, qy - b)) < w / 2e6 + 0.16:
                        ok = False
        if not ok:
            continue
        (t1.SetStart if e1 == 0 else t1.SetEnd)(p1)
        (t2.SetStart if e2 == 0 else t2.SetEnd)(p2)
        d = pcbnew.PCB_TRACK(board)
        d.SetStart(p1); d.SetEnd(p2); d.SetWidth(w); d.SetLayer(t1.GetLayer()); d.SetNetCode(t1.GetNetCode())
        board.Add(d)
        n_done += 1
    return n_done


n_m = miter_corners()
for fp in board.GetFootprints():
    if fp.GetAttributes() & pcbnew.FP_THROUGH_HOLE:
        fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
board.SetFileName(OUT)
board.GetDesignSettings().SetAuxOrigin(VECTOR2I(0, FromMM(H)))     # начало координат монтажа — левый нижний угол
pcbnew.SaveBoard(OUT, board)
open(os.path.join(HERE, 'route_log.txt'), 'w', encoding='utf-8').write(
    'заданий %d, не удалось %d: %s\nдорожек %d, переходных %d, скошено углов %d\nне встали переходные: %s\n'
    % (len(JOBS), len(bad), bad, len(rt.tracks), len(rt.vias), n_m, dog_failed))
print('скошено углов', n_m, '| сохранено', OUT)
