# -*- coding: utf-8 -*-
"""Шелкография: позиционные обозначения без наездов на площадки, графику и друг на друга (текст 1,0 / линия 0,15),
подписи назначения разъёмов, уголки зоны модуля SIM800L, название платы, знак solkon.
Для каждой детали перебираются места вокруг корпуса; не нашлось — обозначение скрывается (остаётся на F.Fab).
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I silk.py"""
import os
import sys

import pcbnew
from pcbnew import FromMM, VECTOR2I

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.normpath(os.path.join(HERE, '..', 'Meteostation_STM32.kicad_pcb'))
b = pcbnew.LoadBoard(PCB)
W, H = 120.0, 92.0
SIM_ZONE = (3.0, 57.0, 46.6, 88.6)
TH, TT = 1.0, 0.15
GAP, CLR = 0.2, 0.12
FS = pcbnew.F_SilkS


def mm(v):
    return v / 1e6


def rect_of(bb, m=0.0):
    return (mm(bb.GetLeft()) - m, mm(bb.GetTop()) - m, mm(bb.GetRight()) + m, mm(bb.GetBottom()) + m)


def hit(r, lst):
    return any(r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3] for q in lst)


# знак solkon
LOGO_AT = (103.0, 81.0)
logo = pcbnew.FootprintLoad(os.path.normpath(os.path.join(HERE, '..', 'meteo.pretty')), 'Logo_solkon')
logo.SetReference('LOGO1')
logo.Reference().SetVisible(False)
logo.Value().SetVisible(False)
logo.SetAttributes(logo.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
b.Add(logo)
logo.SetPosition(VECTOR2I(FromMM(LOGO_AT[0]), FromMM(LOGO_AT[1])))

n_thick = 0
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        if g.GetLayer() == FS and g.GetClass() == 'PCB_SHAPE' and not g.IsSolidFill() and 0 < g.GetWidth() < FromMM(TT):
            g.SetWidth(FromMM(TT))
            n_thick += 1
obst, obst_via = [], []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.F_Mask):
            obst.append(rect_of(p.GetBoundingBox(), 0.1))
    for g in fp.GraphicalItems():
        if g.GetLayer() == FS and g.GetClass() not in ('PCB_FIELD', 'PCB_TEXT'):
            obst.append(rect_of(g.GetBoundingBox(), 0.05))
    if fp.GetReference().startswith('H'):
        obst.append(rect_of(fp.GetBoundingBox(False), 0.3))
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        q = t.GetPosition()
        obst_via.append((mm(q.x) - 0.32, mm(q.y) - 0.32, mm(q.x) + 0.32, mm(q.y) + 0.32))
placed = []


def add_text(txt, cands, sz=TH):
    """надпись в первое свободное из мест cands = [(x, y, угол, 'L'|'C')]; поверх закрытых маской переходных можно"""
    t = pcbnew.PCB_TEXT(b)
    t.SetText(txt)
    t.SetLayer(FS)
    t.SetTextSize(VECTOR2I(FromMM(sz), FromMM(sz)))
    t.SetTextThickness(FromMM(TT if sz <= 1.0 else 0.2))
    for (x, y, ang, j) in cands:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if j == 'L' else pcbnew.GR_TEXT_H_ALIGN_CENTER)
        t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        t.SetPosition(VECTOR2I(FromMM(x), FromMM(y)))
        r = rect_of(t.GetBoundingBox(), CLR)
        if r[0] < 0.5 or r[1] < 0.5 or r[2] > W - 0.5 or r[3] > H - 0.5:
            continue
        if hit(r, obst) or hit(r, placed):
            continue
        b.Add(t)
        placed.append(r)
        return True
    print('  не встала надпись:', txt)
    return False


def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(VECTOR2I(FromMM(x1), FromMM(y1)))
    s.SetEnd(VECTOR2I(FromMM(x2), FromMM(y2)))
    s.SetLayer(FS)
    s.SetWidth(FromMM(TT))
    r = rect_of(s.GetBoundingBox(), 0.1)
    if hit(r, obst):
        return False
    b.Add(s)
    placed.append(r)
    return True


def pos(ref):
    p = b.FindFootprintByReference(ref).GetPosition()
    return mm(p.x), mm(p.y)


placed.append(rect_of(logo.GetBoundingBox(False), 0.2))

# --- назначение разъёмов и органов
add_text('АКБ  1+ 2-', [(1.6, 19.6, 0, 'L'), (1.6, 20.2, 0, 'L'), (1.6, 20.8, 0, 'L')])
add_text('ВЫХ 12 В 2 А  1+ 2-', [(1.6, 35.4, 0, 'L'), (1.6, 36.0, 0, 'L')])
for ref, txt in (('XP3', 'BH1750'), ('XP4', 'AHT20+BMP280'), ('XP5', 'I2C'), ('XP7', '1-Wire')):
    x, y = pos(ref)
    xc = x + (2.5 if ref == 'XP7' else 3.75)
    add_text(txt, [(xc + dx, yy, 0, 'C') for yy in (10.7, 10.8, 10.9, 11.0) for dx in (0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5)])
for ref, txt in (('XP8', 'GPIO 1-4'), ('XP6', 'UART 3,3 В'), ('XP9', '3,3 В'), ('XP11', '5 В')):
    x, y = pos(ref)
    n = len(b.FindFootprintByReference(ref).Pads())
    yc = y + 1.25 * (n - 1)
    add_text(txt, [(111.9, yc, 90, 'C'), (111.4, yc, 90, 'C'), (104.6, yc, 90, 'C'), (104.0, yc, 90, 'C'), (103.4, yc, 90, 'C')])
x, y = pos('XP1')
add_text('SWD', [(x, y - 4.6, 0, 'C'), (x, y + 4.6, 0, 'C'), (x + 5.4, y, 90, 'C'), (x - 5.4, y, 90, 'C')])
x, y = pos('XP2')
add_text('BOOT0', [(x + 1.27, y + 2.6, 0, 'C'), (x + 1.27, y - 2.6, 0, 'C'), (x - 2.6, y, 0, 'C')])
x, y = pos('SB1')
add_text('СБРОС', [(x, y + 4.2, 0, 'C'), (x, y - 4.2, 0, 'C')])
x, y = pos('HL1')
add_text('РАБОТА', [(x + dx, y + dy, 0, 'C') for dy in (-1.6, 1.6, -2.2, 2.2) for dx in (0, -1.0, 1.0, -2.0, 2.0)] + [(x + 4.6, y, 0, 'C')])
x, y = pos('XS1')
add_text('USB', [(x - 7.4, y + 1.0, 0, 'C'), (x + 7.4, y + 1.0, 0, 'C'), (x - 7.4, y + 3.0, 0, 'C')])
x, y = pos('A2')
# колодка модуля: подпись зоны модуля ниже, обозначение A2 у колодки
x1, y1, x2, y2 = SIM_ZONE
for (cx, cy, dx, dy) in ((x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)):
    seg(cx, cy, cx + dx * 3.0, cy)
    seg(cx, cy, cx, cy + dy * 3.0)
add_text('МОДУЛЬ SIM800L V2.0 НАД ПЛАТОЙ', [(24.8, 87.4, 0, 'C'), (24.8, 86.4, 0, 'C'), (24.8, 58.4, 0, 'C'), (24.8, 59.2, 0, 'C')])
for _txt, _dy in (('МЕТЕОСТАНЦИЯ STM32', 0.0), ('ред. A7   28.10.2026', 2.0)):
    add_text(_txt, [(59.0 + dx, 28.0 + _dy + dy, 0, 'C') for dy in (0, 1, -1, 2, -2, 3) for dx in (0, 1, -1, 2, -2)], 1.5 if _dy == 0 else TH)

# --- позиционные обозначения
SH = (0.0, 0.6, -0.6, 1.2, -1.2, 1.8, -1.8)


def candidates(fp, f):
    bb = fp.GetBoundingBox(False)
    l, t, r, btm = rect_of(bb)
    cx, cy = (l + r) / 2, (t + btm) / 2
    out = []
    for gap in (GAP, GAP + 0.6, GAP + 1.2):
        for ang in (0, 90):
            f.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
            f.SetPosition(VECTOR2I(0, 0))
            tb = f.GetBoundingBox()
            tw, th = mm(tb.GetWidth()), mm(tb.GetHeight())
            for s in SH:
                far = gap > GAP
                out.append((far, ang, cx + s, t - gap - th / 2))
                out.append((far, ang, cx + s, btm + gap + th / 2))
                out.append((far, ang, r + gap + tw / 2, cy + s))
                out.append((far, ang, l - gap - tw / 2, cy + s))
    vert = bb.GetHeight() > bb.GetWidth() * 1.3
    out.sort(key=lambda c: (c[0], c[1] != (90 if vert else 0)))
    return [c[1:] for c in out]


def try_at(f, c, over_vias=False):
    ang, x, y = c
    f.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
    f.SetPosition(VECTOR2I(FromMM(x), FromMM(y)))
    r = rect_of(f.GetBoundingBox(), CLR)
    if r[0] < 0.5 or r[1] < 0.5 or r[2] > W - 0.5 or r[3] > H - 0.5:
        return None
    if hit(r, obst) or hit(r, placed) or (not over_vias and hit(r, obst_via)):
        return None
    return r


todo = []
for fp in b.GetFootprints():
    f = fp.Reference()
    if not f.IsVisible() or f.GetLayer() != FS:
        continue
    f.SetTextSize(VECTOR2I(FromMM(TH), FromMM(TH)))
    f.SetTextThickness(FromMM(TT))
    f.SetKeepUpright(True)
    cs = candidates(fp, f)
    todo.append((sum(1 for c in cs if try_at(f, c)), fp.GetReference(), fp, cs))
todo.sort(key=lambda t: (not t[1].startswith(('DD', 'DA', 'XP', 'XS', 'A', 'L', 'FU', 'Q')), t[0], t[1]))
hidden = []
for n_ok, ref, fp, cs in todo:
    f = fp.Reference()
    r = None
    for over in (False, True):
        for c in cs:
            r = try_at(f, c, over)
            if r:
                break
        if r:
            break
    if r:
        placed.append(r)
    else:
        f.SetVisible(False)
        hidden.append(ref)
b.Save(PCB)
print('контуров утолщено: %d; обозначений: %d, скрыто: %d %s' % (n_thick, len(todo) - len(hidden), len(hidden), hidden))
