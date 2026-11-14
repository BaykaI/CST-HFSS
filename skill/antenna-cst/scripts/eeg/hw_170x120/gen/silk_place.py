# -*- coding: utf-8 -*-
"""Шелкография: позиционные обозначения без наездов на площадки, переходные, графику и друг на друга.
Текст 0,8 мм / линия 0,15 мм (норма шелкографии Резонита 0,15 мм). Для каждой детали перебираются места вокруг
корпуса (сверху, снизу, сбоку, поворот 90°, небольшие сдвиги); первой ставится деталь с наименьшим числом мест.
Не нашлось места — обозначение скрывается (остаётся на сборочном чертеже, слой F.Fab).
Ряды входных фильтров (шаг 2 мм) — без обозначений у каждой детали, с общей меткой ряда.
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I silk_place.py"""
import os
import sys

import pcbnew
from pcbnew import FromMM, VECTOR2I

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PCB = os.path.normpath(os.path.join(HERE, '..', 'eeg_ads1299.kicad_pcb'))
b = pcbnew.LoadBoard(PCB)
W, H = 170.0, 120.0
XC = [25.0, 65.0, 105.0, 145.0]
TH, TT = 0.8, 0.15                       # высота символа и толщина линии, мм
GAP, CLR = 0.2, 0.12                     # отступ от корпуса; зазор до препятствий
F_SILK = pcbnew.F_SilkS


def mm(v):
    return v / 1e6


def rect_of(bb, m=0.0):
    return (mm(bb.GetLeft()) - m, mm(bb.GetTop()) - m, mm(bb.GetRight()) + m, mm(bb.GetBottom()) + m)


def hit(r, lst):
    for q in lst:
        if r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3]:
            return True
    return False


# препятствия: площадки верха (с полем маски), переходные, графика шелкографии всех корпусов
obst = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.F_Mask):
            obst.append(rect_of(p.GetBoundingBox(), 0.1))
    for g in fp.GraphicalItems():
        if g.GetLayer() == F_SILK and g.GetClass() != 'PCB_FIELD' and g.GetClass() != 'PCB_TEXT':
            obst.append(rect_of(g.GetBoundingBox(), 0.05))
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        q = t.GetPosition()
        obst.append((mm(q.x) - 0.32, mm(q.y) - 0.32, mm(q.x) + 0.32, mm(q.y) + 0.32))
for d in b.GetDrawings():                 # кромка платы и прочие рисунки верхней шелкографии
    if d.GetLayer() == F_SILK:
        obst.append(rect_of(d.GetBoundingBox(), 0.05))

# ряды входных фильтров: обозначения скрыть, метки ряда
ROWS = []
Y_R, Y_C = 25.0, 28.6                    # ряды R и C (pcb_place.py)


def x_rc(k, i):
    return XC[k - 1] - 16.9 + 2.0 * i


for k in range(1, 5):
    for j in range(1, 33):
        for pre in 'RC':
            fp = b.FindFootprintByReference('%s%d' % (pre, k * 100 + j))
            if fp:
                fp.Reference().SetVisible(False)
    for pre, yr in (('R', Y_R), ('C', Y_C)):
        x_end = max(mm(f.GetBoundingBox(False).GetRight()) for f in
                    (b.FindFootprintByReference('%s%d' % (pre, k * 100 + j)) for j in range(1, 33)) if f)
        ROWS.append(('%s%d-%s%d' % (pre, k * 100 + 1, pre, k * 100 + 32), x_end + 0.45, yr))
placed = []
for txt, x, y in ROWS:
    t = pcbnew.PCB_TEXT(b)
    t.SetText(txt)
    t.SetLayer(F_SILK)
    t.SetTextSize(VECTOR2I(FromMM(TH), FromMM(TH)))
    t.SetTextThickness(FromMM(TT))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    t.SetPosition(VECTOR2I(FromMM(x), FromMM(y)))
    b.Add(t)
    r = rect_of(t.GetBoundingBox(), CLR)
    if hit(r, obst):
        print('  метка ряда задевает препятствие:', txt)
    placed.append(r)

# кандидаты мест для обозначения
SH = (0.0, 0.6, -0.6, 1.2, -1.2, 1.8, -1.8)


def candidates(fp, f):
    bb = fp.GetBoundingBox(False)
    l, t, r, btm = rect_of(bb)
    cx, cy = (l + r) / 2, (t + btm) / 2
    out = []
    for ang, gap in ((0, GAP), (90, GAP), (0, GAP + 0.6), (90, GAP + 0.6)):
        f.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        f.SetPosition(VECTOR2I(0, 0))
        tb = f.GetBoundingBox()
        tw, th = mm(tb.GetWidth()), mm(tb.GetHeight())
        for s in SH:
            far = gap > GAP
            out.append((far, ang, cx + s, t - gap - th / 2))            # сверху
            out.append((far, ang, cx + s, btm + gap + th / 2))          # снизу
            out.append((far, ang, r + gap + tw / 2, cy + s))            # справа
            out.append((far, ang, l - gap - tw / 2, cy + s))            # слева
    vert = (bb.GetHeight() > bb.GetWidth() * 1.3)
    out.sort(key=lambda c: (c[0], c[1] != (90 if vert else 0)))   # сначала ближние и вдоль корпуса
    return [c[1:] for c in out]


def try_at(f, c):
    ang, x, y = c
    f.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
    f.SetPosition(VECTOR2I(FromMM(x), FromMM(y)))
    r = rect_of(f.GetBoundingBox(), CLR)
    if r[0] < 0.5 or r[1] < 0.5 or r[2] > W - 0.5 or r[3] > H - 0.5:
        return None
    if hit(r, obst) or hit(r, placed):
        return None
    return r


todo = []
for fp in b.GetFootprints():
    f = fp.Reference()
    if not f.IsVisible() or f.GetLayer() != F_SILK:
        continue
    f.SetTextSize(VECTOR2I(FromMM(TH), FromMM(TH)))
    f.SetTextThickness(FromMM(TT))
    f.SetKeepUpright(True)
    cs = candidates(fp, f)
    n_ok = sum(1 for c in cs if try_at(f, c))
    todo.append((n_ok, fp.GetReference(), fp, cs))
todo.sort(key=lambda t: (not t[1].startswith(('TP', 'U', 'J')), t[0], t[1]))   # контрольные точки, микросхемы, разъёмы — первыми
hidden = []
for n_ok, ref, fp, cs in todo:
    f = fp.Reference()
    for c in cs:
        r = try_at(f, c)
        if r:
            placed.append(r)
            break
    else:
        f.SetVisible(False)
        hidden.append(ref)
b.Save(PCB)
print('обозначений на шелкографии: %d, скрыто (только на сборочном): %d %s' % (len(todo) - len(hidden), len(hidden), hidden))
