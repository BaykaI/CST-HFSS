# -*- coding: utf-8 -*-
"""Центральный плакат 1100x1900: гибридная сеть связи."""
import sys, math, random
sys.path.insert(0, r'C:\WORK\shirma')
from lib import *

W, H = 1100, 1900
d = Doc(W, H)
SOFT = '#EAF4FF'
TEAL = '#3DDAB4'
SKY = '#8FD3FF'

# ---------------- фон
bg = d.lingrad([(0, '#020716'), (0.30, '#051333'), (0.47, '#08245C'), (0.58, '#0E469A'), (0.655, '#2C7FD6'),
                (0.674, '#63B4F2')], 0, 0, 0, H, 'userSpaceOnUse')
d.rect(0, 0, W, H, fill=bg)
random.seed(7)
for i in range(260):
    x, y = random.uniform(0, W), random.uniform(0, 860)
    r = random.choice([0.5, 0.6, 0.7, 0.9, 1.2, 1.6])
    d.circle(x, y, r, fill=WHITE, op=round(random.uniform(0.25, 0.95) * (1 - y / 1000), 2))
for (x, y, r) in ((180, 300, 2.4), (980, 250, 2.8), (590, 420, 2.0), (1010, 560, 2.2), (255, 585, 2.0)):
    d.circle(x, y, r * 4, fill=d.radgrad([(0, '#BFE3FF', 0.5), (1, '#BFE3FF', 0)]))
    d.circle(x, y, r, fill=WHITE)


# ---------------- орбиты
def orb(x, top, r):
    return top + r - math.sqrt(r * r - (x - 560) ** 2)


ORB = dict(geo=(338, 2800), meo=(488, 2650), leo=(662, 2500))
for k, (top, r) in ORB.items():
    pts = [(x, orb(x, top, r)) for x in range(236, 1101, 16)]
    d.path(polyline_d(pts), stroke='#7FC4FF', sw=1.1, dash='2 7', op=0.55)


# ---------------- значки
def glow(x, y, r, col='#4FC3FF', a=0.45):
    d.circle(x, y, r, fill=d.radgrad([(0, col, a), (1, col, 0)]))


def sat(x, y, s=1.0, rot=-18, big=False):
    glow(x, y, 85 * s, a=0.33)
    d.add('<g transform="translate(%.2f %.2f) rotate(%.2f) scale(%.3f)">' % (x, y, rot, s))
    for sg in (-1, 1):
        d.line(sg * 14, 0, sg * 24, 0, stroke=SOFT, sw=2.4)
        x0 = 24 if sg > 0 else -72
        d.rect(x0, -15, 48, 30, 2, fill='#1F7FE0', stroke='#BFE3FF', sw=1.2)
        for i in (1, 2, 3):
            d.line(x0 + i * 12, -15, x0 + i * 12, 15, stroke='#BFE3FF', sw=0.8)
        d.line(x0, 0, x0 + 48, 0, stroke='#BFE3FF', sw=0.8)
    d.rect(-14, -19, 28, 38, 4, fill=SOFT)
    d.rect(-9, -13, 18, 9, 1.5, fill='#1F7FE0')
    # антенна вниз
    d.line(0, 19, 0, 28, stroke=SOFT, sw=2.2)
    rr = 17 if big else 12
    d.path('M%.2f 28 Q0 %.2f %.2f 28 Z' % (-rr, 28 + rr * 1.5, rr), fill=SOFT)
    d.circle(0, 28 + rr * 1.05, 2.2, fill=CYAN)
    d.add('</g>')


def haps(x, y, s=1.0):
    glow(x, y, 120 * s, a=0.28)
    d.add('<g transform="translate(%.2f %.2f) scale(%.3f)">' % (x, y, s))
    d.poly([(-70, -4), (-98, -30), (-84, -30), (-52, -12)], fill='#BFE3FF')
    d.poly([(-70, 4), (-98, 30), (-84, 30), (-52, 12)], fill='#BFE3FF')
    d.ellipse(0, 0, 88, 25, fill=d.lingrad([(0, '#FFFFFF'), (1, '#A9D4FA')]))
    d.path('M-52 -19.5 Q0 -31 52 -19.5 Q0 -24 -52 -19.5 Z', fill='#1F7FE0')
    d.path('M-60 -17 Q0 -34 60 -17', stroke='#1F7FE0', sw=3.5)
    d.rect(-16, 24, 32, 11, 3, fill=SOFT)
    d.circle(0, 38, 3, fill=CYAN)
    d.add('</g>')


def plane(x, y, s=1.0, rot=-5):
    glow(x, y, 80 * s, a=0.25)
    d.add('<g transform="translate(%.2f %.2f) rotate(%.2f) scale(%.3f)">' % (x, y, rot, s))
    d.poly([(-56, -5), (-74, -34), (-60, -34), (-36, -9)], fill='#BFE3FF')
    d.path('M-66 0 C-66 -8 -48 -10 -30 -10 L38 -10 C54 -10 66 -5 72 2 C62 9 50 10 38 10 L-42 10 C-56 10 -66 6 -66 0 Z',
           fill=SOFT)
    d.poly([(-4, 3), (-34, 28), (-18, 28), (24, 3)], fill='#BFE3FF')
    d.poly([(-48, 0), (-66, 12), (-56, 12), (-36, 0)], fill='#BFE3FF')
    d.rect(-2, 12, 16, 7, 3, fill='#8FB8E8')
    for i in range(9):
        d.rect(-34 + i * 8, -5.5, 4, 3.6, 1, fill='#1F7FE0')
    d.path('M54 -5 L64 -1 L52 -1 Z', fill='#1F7FE0')
    d.add('</g>')


def drone(x, y, s=1.0):
    glow(x, y, 55 * s, a=0.25)
    d.add('<g transform="translate(%.2f %.2f) scale(%.3f)">' % (x, y, s))
    d.line(-34, -5, 34, -5, stroke=SOFT, sw=3)
    for sg in (-1, 1):
        d.line(sg * 34, -5, sg * 34, -12, stroke=SOFT, sw=2.4)
        d.ellipse(sg * 34, -13, 19, 2.6, fill='#BFE3FF')
        d.line(sg * 10, 6, sg * 17, 17, stroke=SOFT, sw=2.2)
    d.rect(-14, -9, 28, 16, 6, fill=SOFT)
    d.circle(0, 11, 4.5, fill='#1F7FE0', stroke=SOFT, sw=1.4)
    d.add('</g>')


def tower(x, y, h=118):
    d.line(x - 15, y, x - 3, y - h, stroke=SOFT, sw=2.6)
    d.line(x + 15, y, x + 3, y - h, stroke=SOFT, sw=2.6)
    n = 6
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        w0, w1 = 15 - 12 * t0, 15 - 12 * t1
        sg = 1 if i % 2 else -1
        d.line(x - sg * w0, y - h * t0, x + sg * w1, y - h * t1, stroke=SOFT, sw=1.5)
    d.line(x, y - h, x, y - h - 14, stroke=SOFT, sw=2.4)
    for sg in (-1, 1):
        d.rect(x + sg * 7 - 3, y - h - 2, 6, 22, 2, fill=CYAN)
    d.circle(x, y - h - 16, 3, fill=AMBER)
    for sg in (-1, 1):
        waves(d, x + sg * 12, y - h + 8, 12, 3, 9, 0 if sg > 0 else 180, 34, '#9FE0FF', 2.0)


def buildings(x, y):
    bl = [(0, 22, 58), (26, 26, 92), (56, 20, 70), (80, 28, 112), (112, 22, 64)]
    random.seed(3)
    for bx, bw, bh in bl:
        d.rect(x + bx, y - bh, bw, bh, 1.5, fill='#0A2350', stroke='#5FA8EC', sw=1.2)
        for r in range(int(bh // 11) - 1):
            for c in range(int(bw // 8)):
                if random.random() < 0.62:
                    d.rect(x + bx + 3.4 + c * 7.2, y - bh + 6 + r * 11, 3.6, 5.2, 0.6, fill='#9FE0FF',
                           op=random.choice([0.55, 0.8, 1]))


def train(x, y, L=128):
    d.path('M%.2f %.2f h%.2f c16 0 30 8 40 22 l-4 5 H%.2f Z' % (x, y - 27, L - 44, x), fill=SOFT)
    d.path('M%.2f %.2f h%.2f c9 0 17 3 23 9 H%.2f Z' % (x + 4, y - 22, L - 50, x + 4), fill='#1F7FE0')
    d.rect(x, y - 8, L - 6, 3, fill='#1F7FE0')
    for i in range(4):
        d.circle(x + 14 + i * 28, y - 1.5, 3.4, fill='#0A2350', stroke=SOFT, sw=1)
    d.rect(x + 40, y - 31, 14, 4, 1.5, fill=CYAN)


def ship(x, y, s=1.0):
    d.add('<g transform="translate(%.2f %.2f) scale(%.3f)">' % (x, y, s))
    d.path('M-86 -18 H78 L94 -18 L70 10 H-70 Z', fill=SOFT)
    d.rect(-86, -12, 170, 4, fill='#1F7FE0')
    d.rect(-62, -40, 46, 22, 2, fill='#BFE3FF')
    d.rect(-54, -56, 28, 16, 2, fill=SOFT)
    for i in range(4):
        d.rect(-57 + i * 10, -34, 5.5, 6, 1, fill='#1F7FE0')
    for i in range(3):
        d.rect(-6 + i * 24, -32, 20, 14, 1.5, fill=['#1F7FE0', '#5FA8EC', '#1F7FE0'][i])
    d.line(-40, -56, -40, -80, stroke=SOFT, sw=2.2)
    d.path('M-52 -78 Q-40 -64 -28 -78 Z', fill=SOFT)
    d.circle(-40, -84, 2.6, fill=CYAN)
    d.add('</g>')


def platform(x, y, s=1.0):
    d.add('<g transform="translate(%.2f %.2f) scale(%.3f)">' % (x, y, s))
    for lx in (-38, 38):
        d.line(lx, -22, lx, 22, stroke=SOFT, sw=5)
    d.line(-38, 0, 38, -18, stroke='#BFE3FF', sw=1.6)
    d.line(38, 0, -38, -18, stroke='#BFE3FF', sw=1.6)
    d.rect(-56, -34, 112, 13, 2, fill=SOFT)
    d.rect(-46, -54, 34, 20, 2, fill='#BFE3FF')
    d.rect(-40, -49, 22, 6, 1, fill='#1F7FE0')
    # вышка
    d.line(8, -34, 22, -104, stroke=SOFT, sw=2.2)
    d.line(40, -34, 26, -104, stroke=SOFT, sw=2.2)
    for i in range(5):
        t0, t1 = i / 5, (i + 1) / 5
        a0, a1 = 16 - 14 * t0, 16 - 14 * t1
        sg = 1 if i % 2 else -1
        d.line(24 - sg * a0, -34 - 70 * t0, 24 + sg * a1, -34 - 70 * t1, stroke=SOFT, sw=1.3)
    d.circle(24, -108, 3, fill=AMBER)
    d.line(-56, -34, -84, -58, stroke=SOFT, sw=2.2)
    d.add('</g>')


def village(x, y):
    for hx_, w_, h_ in ((x - 34, 30, 20), (x + 2, 38, 25)):
        d.rect(hx_, y - h_, w_, h_, 1, fill='#0A2350', stroke='#9FD0FF', sw=1.2)
        d.poly([(hx_ - 4, y - h_), (hx_ + w_ + 4, y - h_), (hx_ + w_ / 2, y - h_ - 14)], fill=SOFT)
        d.rect(hx_ + 6, y - h_ + 6, 7, 8, 0.8, fill='#9FE0FF')
        d.rect(hx_ + w_ - 12, y - h_ + 6, 6, h_ - 6, 0.8, fill='#5FA8EC')
    d.line(x + 22, y - 32, x + 22, y - 42, stroke=SOFT, sw=1.8)
    d.path('M%.2f %.2f Q%.2f %.2f %.2f %.2f Z' % (x + 13, y - 48, x + 26, y - 34, x + 31, y - 48), fill=SOFT)
    d.circle(x + 22, y - 49, 1.8, fill=CYAN)


def bek(x, y):
    """Безэкипажный катер, нос слева, (x, y) на ватерлинии."""
    for i in range(3):
        d.path('M%.2f %.2f q8 -3 16 0' % (x + 34 + i * 12, y - 2 + i * 2.5), stroke='#9FD6FF', sw=1.3, op=0.8 - i * 0.2)
    d.poly([(x - 34, y - 14), (x + 30, y - 14), (x + 30, y - 1), (x - 22, y - 1)], fill=SOFT)
    d.rect(x - 30, y - 10, 58, 2.6, fill='#1F7FE0')
    d.poly([(x - 8, y - 14), (x - 2, y - 25), (x + 20, y - 25), (x + 20, y - 14)], fill='#BFE3FF')
    d.rect(x + 1, y - 22, 6, 4, 1, fill='#1F7FE0')
    d.rect(x + 10, y - 22, 6, 4, 1, fill='#1F7FE0')
    d.line(x + 12, y - 25, x + 12, y - 38, stroke=SOFT, sw=2)
    d.circle(x + 12, y - 42, 4.5, fill=SOFT)
    d.circle(x + 12, y - 42, 1.8, fill=CYAN)


def buoy(x, y):
    d.poly([(x - 13, y), (x + 13, y), (x + 8, y - 17), (x - 8, y - 17)], fill='#FFC14D')
    d.rect(x - 8, y - 11, 16, 4, fill=SOFT)
    d.line(x, y - 17, x, y - 36, stroke=SOFT, sw=2)
    d.circle(x, y - 39, 3.2, fill=CYAN)
    d.path('M%.2f %.2f q7 -4 14 0 q7 4 14 0' % (x - 21, y + 3), stroke='#9FD6FF', sw=1.4)


def link(x1, y1, x2, y2, kind='radio', p1=0, p2=0):
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    x1, y1, x2, y2 = x1 + ux * p1, y1 + uy * p1, x2 - ux * p2, y2 - uy * p2
    if kind == 'radio':
        d.line(x1, y1, x2, y2, stroke='#4FC3FF', sw=6, op=0.16)
        d.line(x1, y1, x2, y2, stroke='#7FDBFF', sw=2.0)
    elif kind == 'isl':
        d.line(x1, y1, x2, y2, stroke='#E6F3FF', sw=1.8, dash='3 8')
    elif kind == 'backup':
        d.line(x1, y1, x2, y2, stroke=AMBER, sw=8, op=0.18)
        d.line(x1, y1, x2, y2, stroke=AMBER, sw=3.2, dash='12 7')


def linklabel(x1, y1, x2, y2, t, pos=0.5, off=5, size=13.5):
    """Подпись вдоль линии связи. off > 0: над строкой текста, off < 0: под ней."""
    a = math.degrees(math.atan2(y2 - y1, x2 - x1))
    if a > 90:
        a -= 180
    elif a < -90:
        a += 180
    ar = math.radians(a)
    nx, ny = math.sin(ar), -math.cos(ar)
    px, py = x1 + (x2 - x1) * pos + nx * off, y1 + (y2 - y1) * pos + ny * off
    d.text(px, py, t, size, 'i', '#CFE8FF', 'm', rot=a)


def beam(ax, ay, x1, x2, yg, col='#7FDBFF', a=0.30):
    g = d.lingrad([(0, col, a), (1, col, 0.03)], 0, ay, 0, yg, 'userSpaceOnUse')
    d.poly([(ax, ay), (x1, yg), (x2, yg)], fill=g)


def label(x, y, t, size=17, font='sb', fill=WHITE, anchor='m'):
    return d.text(x, y, t, size, font, fill, anchor)


# ---------------- координаты
GND = 1282
GEO = (800, orb(800, *ORB['geo']))
MEO = (455, orb(455, *ORB['meo']))
L1 = (322, orb(322, *ORB['leo']))
L2 = (692, orb(692, *ORB['leo']))
L3 = (985, orb(985, *ORB['leo']))
HAPS = (500, 892)
MEO2 = (985, orb(985, *ORB['meo']))
VIL = (150, GND)
BUOY = (757, GND + 32)
BEK = (878, 1400)
PLN = (735, 1004)
DRN = (648, 1136)
GW = (300, GND - 62)
BS = (545, GND)
SHIP = (858, GND + 34)
PLT = (1008, GND + 20)

# ---------------- лучи покрытия
beam(HAPS[0], HAPS[1] + 34, 385, 705, GND, a=0.26)
beam(L3[0], L3[1] + 40, 770, 1085, GND + 20, a=0.16)

# ---------------- земля и море
sea = d.lingrad([(0, '#1767C2'), (1, '#062A63')], 0, GND + 18, 0, 1410, 'userSpaceOnUse')
d.rect(0, GND + 18, W, 1410 - GND - 18, fill=sea)
for i in range(26):
    random.seed(100 + i)
    wx, wy = random.uniform(745, 1090), random.uniform(GND + 30, 1400)
    if GND + 52 < wy < GND + 84 or (GND + 84 <= wy and wx < 1080):
        continue
    d.path('M%.2f %.2f q7 -4 14 0 q7 4 14 0' % (wx, wy), stroke='#9FD6FF', sw=1.3, op=0.45)
land = d.lingrad([(0, '#0B2F6B'), (1, '#04132F')], 0, GND, 0, 1410, 'userSpaceOnUse')
d.path('M0 %d H712 C735 %d 742 %d 760 1410 H0 Z' % (GND, GND, GND + 60), fill=land)
d.path('M0 %d H712' % GND, stroke='#7FC4FF', sw=1.6, op=0.9)

# ---------------- линии связи (под значками)
link(*GEO, *MEO, 'isl', 95, 70)
link(*MEO, *L1, 'isl', 60, 55)
link(*MEO, *L2, 'isl', 70, 62)
link(*L1, *L2, 'isl', 78, 78)
link(*L2, *L3, 'isl', 78, 78)
link(GEO[0] + 6, GEO[1], SHIP[0] - 34, SHIP[1] - 84, 'radio', 62, 6)
link(GEO[0] + 20, GEO[1], PLT[0] - 60, PLT[1] - 58, 'radio', 66, 6)
link(*MEO, GW[0] + 19, GW[1] - 36, 'radio', 52, 5)
link(L2[0], L2[1], PLN[0] - 8, PLN[1], 'radio', 50, 26)
link(L3[0], L3[1], SHIP[0] - 30, SHIP[1] - 84, 'radio', 50, 8)
link(L3[0], L3[1], PLT[0] + 22, PLT[1] - 108, 'radio', 50, 8)
link(DRN[0], DRN[1], BS[0] + 14, BS[1] - 112, 'radio', 38, 14)
link(PLN[0] - 20, PLN[1] + 6, BS[0] + 14, BS[1] - 122, 'radio', 30, 30)
# дополнительные связи
link(HAPS[0] - 30, HAPS[1] + 30, GW[0] + 19, GW[1] - 36, 'radio', 6, 6)
link(HAPS[0] + 86, HAPS[1] + 6, PLN[0] - 62, PLN[1] - 16, 'radio', 4, 4)
link(BS[0] + 12, BS[1] - 118, 632, GND - 32, 'radio', 10, 2)
link(L1[0], L1[1], VIL[0] + 22, GND - 44, 'radio', 56, 4)
link(BUOY[0], BUOY[1] - 40, SHIP[0] - 80, SHIP[1] - 22, 'radio', 3, 3)
link(SHIP[0] + 72, SHIP[1] - 30, PLT[0] - 54, PLT[1] - 40, 'radio', 0, 0)
link(*GEO, *MEO2, 'isl', 100, 62)
link(*GEO, *L2, 'isl', 100, 62)
link(L3[0], L3[1], BUOY[0], BUOY[1] - 40, 'radio', 52, 4)
link(L3[0], L3[1], BEK[0] + 12, BEK[1] - 47, 'radio', 52, 3)
link(BEK[0] + 12, BEK[1] - 47, SHIP[0] - 37, SHIP[1] - 80, 'radio', 3, 3)
link(VIL[0] + 28, GND - 44, GW[0] - 34, GW[1] + 10, 'radio', 0, 0)
link(*MEO2, *L3, 'isl', 58, 54)
# резервный маршрут: базовая станция, спутник, спутник, шлюз
link(BS[0] + 4, BS[1] - 136, L2[0], L2[1], 'backup', 6, 62)
link(L2[0], L2[1] - 10, L1[0], L1[1] - 10, 'backup', 66, 70)
link(L1[0] - 6, L1[1], GW[0] + 19, GW[1] - 36, 'backup', 58, 5)

# ---------------- ВОЛС
FY = 1320
d.path('M%d %d V%d H%d V%d' % (GW[0], GND, FY, BS[0], GND), stroke=TEAL, sw=8, op=0.18)
d.path('M%d %d V%d H470' % (GW[0], GND, FY), stroke=TEAL, sw=3.4)
d.path('M514 %d H%d V%d' % (FY, BS[0], GND), stroke=TEAL, sw=3.4)
d.line(432, GND, 432, FY, stroke=TEAL, sw=2.2, op=0.0)
bxk = 492
d.circle(bxk, FY, 15, fill='#04132F', stroke=RED, sw=2.4)
d.line(bxk - 8, FY - 8, bxk + 8, FY + 8, stroke=RED, sw=3.6)
d.line(bxk - 8, FY + 8, bxk + 8, FY - 8, stroke=RED, sw=3.6)
for xx in (GW[0], BS[0]):
    d.circle(xx, FY, 5, fill=TEAL)

# ---------------- значки
sat(*GEO, 1.5, -16, big=True)
sat(*MEO, 1.15, 14)
sat(*MEO2, 1.0, -12)
sat(*L1, 0.95, -20)
sat(*L2, 0.95, -6)
sat(*L3, 0.95, 16)
haps(*HAPS, 1.0)
plane(*PLN, 1.0, -6)
drone(*DRN, 0.95)
buildings(372, GND)
village(*VIL)
buoy(*BUOY)
bek(*BEK)
dish(d, GW[0], GW[1], 46, -62, col='#8FB8E8', col2='#D6E9FF', mh=62, rim=SOFT)
tower(BS[0], BS[1])
train(585, GND, 122)
ship(*SHIP, 0.92)
platform(*PLT, 0.92)

# ---------------- подписи объектов
label(GEO[0] + 118, GEO[1] - 42, 'ГСО', 20, 'b', SKY, 'l')
label(MEO[0] + 96, MEO[1] + 46, 'СОО', 20, 'b', SKY, 'l')
label(L3[0] - 64, L3[1] - 46, 'НОО', 20, 'b', SKY, 'm')
label(HAPS[0] - 2, HAPS[1] - 58, 'Стратосферная платформа', 16)
label(HAPS[0] - 2, HAPS[1] - 38, 'HAPS', 16, 'b', SKY)
label(PLN[0] + 28, PLN[1] + 54, 'Самолёт', 17)
label(DRN[0] + 48, DRN[1] + 6, 'БПЛА', 17, anchor='l')
label(GW[0], GND + 72, 'Шлюзовая станция', 15.5)
label(VIL[0] + 2, GND + 72, 'Посёлок', 15.5)
label(BUOY[0], GND + 72, 'Буй', 15.5)
label(BEK[0] + 44, BEK[1] - 14, 'Безэкипажный', 15.5, anchor='l')
label(BEK[0] + 44, BEK[1] + 4, 'катер (БЭК)', 15.5, anchor='l')
label(425, GND + 72, 'Город', 15.5)
label(BS[0] + 28, GND + 72, 'Станция 5G', 15.5)
label(655, GND + 72, 'Поезд', 15.5)
label(SHIP[0] - 12, GND + 72, 'Судно', 15.5)
label(PLT[0] - 14, GND + 72, 'Морская платформа', 15.5)
label(bxk, GND + 72, 'обрыв', 15.5, 'b', '#FF8A80')
# подпись резервного маршрута
label((L1[0] + L2[0]) / 2 + 30, L1[1] - 30, 'резервный маршрут', 17, 'b', '#FFC14D')

# ---------------- подписи линий связи
linklabel(*GEO, *MEO, 'межспутниковая линия', 0.5, 10)
linklabel(*MEO, GW[0] + 19, GW[1] - 36, 'фидерная линия', 0.42, 10)
linklabel(GEO[0] + 20, GEO[1], PLT[0] - 60, PLT[1] - 58, 'канал через ГСО', 0.25, 10)
linklabel(L3[0], L3[1], SHIP[0] - 30, SHIP[1] - 84, 'абонентская линия', 0.3, -20)
linklabel(L2[0], L2[1], PLN[0] - 8, PLN[1], 'связь в полёте', 0.5, 10)
linklabel(HAPS[0] - 30, HAPS[1] + 30, GW[0] + 19, GW[1] - 36, 'транспортный канал', 0.5, -20)
linklabel(L1[0], L1[1], VIL[0] + 22, GND - 44, 'спутниковый интернет', 0.5, -20)
linklabel(PLN[0] - 20, PLN[1] + 6, BS[0] + 14, BS[1] - 122, 'воздух-земля', 0.5, 10)
linklabel(L3[0], L3[1], BUOY[0], BUOY[1] - 40, 'телеметрия', 0.5, 10)
linklabel(VIL[0] + 28, GND - 44, GW[0] - 34, GW[1] + 10, 'РРЛ', 0.5, 10)

# ---------------- шкала ярусов слева
RX = 44
d.line(232, 262, 232, GND, stroke='#7FC4FF', sw=1.2, op=0.6)


def tier(y, name, sub, h, dly):
    d.circle(232, y, 5, fill=CYAN)
    d.text(RX, y + 4, name, 32, 'b', WHITE)
    yy = y + 26
    for s_ in sub:
        d.text(RX, yy, s_, 14, 'r', '#CFE4FA')
        yy += 17
    if h:
        d.text(RX, yy + 6, h, 17.5, 'b', SKY)
    if dly:
        d.text(RX, yy + 27, dly, 14, 'r', '#CFE4FA')


def ms(hkm):
    return hkm / 299792.458 * 1000


tier(orb(236, *ORB['geo']), 'ГСО', ['геостационарная', 'орбита'], '35 786 км', 'задержка ' + fnum(ms(35786), 0) + ' мс')
tier(orb(236, *ORB['meo']), 'СОО', ['средние орбиты'], '8…20 тыс. км',
     'задержка ' + fnum(ms(8000), 0) + '…' + fnum(ms(20000), 0) + ' мс')
tier(orb(236, *ORB['leo']), 'НОО', ['низкие орбиты'], '500…1 500 км',
     'задержка ' + fnum(ms(500), 0) + '…' + fnum(ms(1500), 0) + ' мс')
tier(900, 'ВОЗДУХ', ['стратосфера (HAPS),', 'авиация, БПЛА'], 'до 20 км', 'задержка < 0,1 мс')
tier(1128, 'ЗЕМЛЯ', ['сети 5G, ВОЛС'], None, None)
print('delays', ms(35786), ms(8000), ms(20000), ms(500), ms(1500), ms(20))

# ---------------- заголовок
ts = d.fit('ГИБРИДНАЯ СЕТЬ СВЯЗИ', W - 84, 100, 'b')
d.text(40, 138, 'ГИБРИДНАЯ СЕТЬ СВЯЗИ', ts, 'b', WHITE)
d.rect(43, 162, 190, 5.5, 2.5, fill=CYAN)
sub = 'Космос, стратосфера, земля и море в одной отказоустойчивой системе'
d.text(42, 212, sub, d.fit(sub, W - 90, 27, 'sl'), 'sl', '#D6E9FF')

# ---------------- нижняя панель
PY = 1410
d.rect(0, PY, W, H - PY, fill='#040E26')
d.rect(0, PY, W, 2.2, fill=CYAN, op=0.8)
cw = (W - 80 - 2 * 16) / 3
cards = [('Резервирование', ['При отказе канала трафик сам', 'уходит на резервный маршрут'], 0),
         ('Адаптация', ['Канал выбирается по задержке,', 'скорости и доступности'], 1),
         ('Охват', ['Связь в море, Арктике и тайге,', 'где нет наземных сетей'], 2)]
cy0 = PY + 22
for i, (t, ls, ic) in enumerate(cards):
    x = 40 + i * (cw + 16)
    d.rect(x, cy0, cw, 128, 9, fill='#0A2350', stroke='#2E6FC4', sw=1.3)
    ix, iy = x + 44, cy0 + 46
    d.circle(ix, iy, 28, fill='#123C82', stroke=CYAN, sw=1.6)
    if ic == 0:
        d.path('M%.2f %.2f A15 15 0 1 1 %.2f %.2f' % (ix - 13, iy - 7, ix + 13, iy - 7), stroke=WHITE, sw=3.2)
        d.poly([(ix + 19, iy - 15), (ix + 17, iy - 1), (ix + 6, iy - 9)], fill=WHITE)
        d.path('M%.2f %.2f A15 15 0 0 1 %.2f %.2f' % (ix + 12, iy + 9, ix - 12, iy + 9), stroke=AMBER, sw=3.2)
        d.poly([(ix - 19, iy + 15), (ix - 17, iy + 2), (ix - 6, iy + 10)], fill=AMBER)
    elif ic == 1:
        for j, hh in enumerate((10, 18, 26, 34)):
            d.rect(ix - 17 + j * 9.5, iy + 15 - hh, 6, hh, 1.5, fill=WHITE if j < 3 else CYAN)
    else:
        d.circle(ix, iy, 16, stroke=WHITE, sw=2.6)
        d.ellipse(ix, iy, 7, 16, stroke=WHITE, sw=1.8)
        d.line(ix - 16, iy, ix + 16, iy, stroke=WHITE, sw=1.8)
    d.text(x + 86, cy0 + 42, t, d.fit(t, cw - 100, 25, 'b'), 'b', WHITE)
    yy = cy0 + 68
    for ln in ls:
        d.text(x + 86, yy, ln, d.fit(ln, cw - 98, 15, 'r'), 'r', '#CFE4FA')
        yy += 19.5

# легенда и задержки
ry0 = cy0 + 128 + 16
lw_ = 430
d.rect(40, ry0, lw_, 150, 9, fill='#0A2350', stroke='#2E6FC4', sw=1.3)
d.text(58, ry0 + 30, 'Линии на схеме', 19, 'b', WHITE)
leg = [('radio', 'радиолиния'), ('isl', 'межспутниковая линия'), ('fiber', 'волоконно-оптическая линия'),
       ('backup', 'резервный маршрут')]
for i, (k, t) in enumerate(leg):
    ly = ry0 + 56 + i * 24.5
    if k == 'fiber':
        d.line(60, ly, 126, ly, stroke=TEAL, sw=3.4)
    else:
        link(60, ly, 126, ly, k)
    d.text(142, ly + 5.5, t, 16, 'r', '#E3F0FF')
bx0 = 40 + lw_ + 16
bw_ = W - 40 - bx0
d.rect(bx0, ry0, bw_, 150, 9, fill='#0A2350', stroke='#2E6FC4', sw=1.3)
bbt = d.text(bx0 + 18, ry0 + 30, 'Задержка в одну сторону', 19, 'b', WHITE)
nt = 'спутник в зените, шкала логарифмическая'
d.text(bx0 + bw_ - 16, ry0 + 30, nt, d.fit(nt, bx0 + bw_ - 16 - bbt[2] - 14, 13, 'i'), 'i', '#9FC4EE', 'r')
bars = [('ГСО, 35 786 км', ms(35786)), ('СОО, 8 000 км', ms(8000)), ('НОО, 550 км', ms(550)), ('Стратосфера, 20 км', ms(20))]
lx0 = bx0 + 196
lx1 = bx0 + bw_ - 104
LX = lambda v: lx0 + (math.log10(v) - (-2)) / 5.0 * (lx1 - lx0)
for i, (t, v) in enumerate(bars):
    by = ry0 + 48 + i * 24.5
    d.text(bx0 + 18, by + 12.5, t, 15, 'r', '#E3F0FF')
    d.rect(lx0, by, lx1 - lx0, 15, 3, fill='#123C82')
    g = d.lingrad([(0, '#1F7FE0'), (1, CYAN)], 0, 0, 1, 0)
    d.rect(lx0, by, max(LX(v) - lx0, 4), 15, 3, fill=g)
    for dec in (0.1, 1, 10, 100):
        d.line(LX(dec), by + 1, LX(dec), by + 14, stroke='#040E26', sw=1.1, op=0.75)
    val = (fnum(v, 0) if v >= 10 else fnum(v, 1) if v >= 1 else fnum(v, 2)) + ' мс'
    d.text(lx1 + 10, by + 12.5, val, 16, 'b', WHITE)

footer(d, 1748, 122, dark=True)
for b in d.check():
    print(b)
fn = d.save(r'C:\WORK\shirma\out\Плакат_1_Гибридная_сеть_связи_1100x1900.svg')
render(fn, r'C:\WORK\shirma\out\prev_hybrid.png', W, H, 1.0)
render(fn, r'C:\WORK\shirma\out\prev_hybrid_a.png', W, H, 1.6, (0, 0, 1100, 1000))
render(fn, r'C:\WORK\shirma\out\prev_hybrid_b.png', W, H, 1.6, (0, 850, 1100, 1050))
render(fn, r'C:\WORK\shirma\out\prev_sea.png', W, H, 2.0, (700, 1150, 400, 262))
render(fn, r'C:\WORK\shirma\out\prev_hybrid_c.png', W, H, 2.4, (230, 600, 870, 720))
