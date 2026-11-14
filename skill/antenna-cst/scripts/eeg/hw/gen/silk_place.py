# -*- coding: utf-8 -*-
"""Шелкография: позиционные обозначения без наездов на площадки, переходные, графику и друг на друга.
Текст 1,0 мм / линия 0,15 мм (норма шелкографии Резонита: высота шрифта 1,0, линия 0,15); контуры корпусов
из библиотек KiCad (0,12 мм) утолщаются до 0,15. Для каждой детали перебираются места вокруг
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
from pcb_place import W, H, XC, Y_R, Y_C   # noqa: E402  (геометрия расстановки)
TH, TT = 1.0, 0.15                       # высота символа и толщина линии, мм (норма Резонита)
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


# контуры корпусов на шелкографии — не тоньше 0,15 мм (заливки знаков не трогать)
n_thick = 0
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        if g.GetLayer() == F_SILK and g.GetClass() == 'PCB_SHAPE' and not g.IsSolidFill() \
                and 0 < g.GetWidth() < FromMM(TT):
            g.SetWidth(FromMM(TT))
            n_thick += 1
# препятствия: площадки верха (с полем маски), переходные, графика шелкографии всех корпусов
obst = []
obst_via = []                            # переходные закрыты маской: подписям контрольных точек можно поверх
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
        obst_via.append((mm(q.x) - 0.32, mm(q.y) - 0.32, mm(q.x) + 0.32, mm(q.y) + 0.32))
for d in b.GetDrawings():                 # кромка платы и прочие рисунки верхней шелкографии
    if d.GetLayer() == F_SILK:
        obst.append(rect_of(d.GetBoundingBox(), 0.05))

# ряды входных фильтров: обозначения скрыть, метки ряда
ROWS = []


def x_rc(k, i):
    return XC[k - 1] - 16.9 + 2.0 * i


for k in range(1, 5):
    for j in range(1, 33):
        for pre in 'RC':
            fp = b.FindFootprintByReference('%s%d' % (pre, k * 100 + j))
            if fp:
                fp.Reference().SetVisible(False)
    # метка ряда: под рядом C (ниже переходных земли конденсаторов), над веером входов: каналы и обозначения
    ROWS.append(('КАНАЛЫ %d-%d   R/C%d-%d' % (8 * k - 7, 8 * k, k * 100 + 1, k * 100 + 32),
                 XC[k - 1] - 9.5, Y_C + 3.35, TH, 'L'))
# этап 2 (каналы 17–32) — по ТЗ зона непаяемых при первой сборке помечается на плате
for k in (3, 4):
    ROWS.append(('ЭТАП 2', XC[k - 1], 39.5, 1.5, 'C'))
# имя платы и светодиоды
ROWS.append(('ЭЭГ/ЭМГ 4xADS1299   ред. B   28.10.2026', 6.0, H - 13.6, TH, 'L'))
_led = [b.FindFootprintByReference(r_) for r_ in ('D2', 'D4', 'D5')]
_lx = [f_.GetPosition().x / 1e6 for f_ in _led]
_ly = min(f_.GetPosition().y / 1e6 for f_ in _led)
for _t, _x in zip(('ПИТАНИЕ', 'СВЯЗЬ', 'ЗАПИСЬ'), _lx):             # над каждым светодиодом — назначение
    ROWS.append((_t, _x, _ly - 2.6, TH, 'C'))
placed = []
for txt, x, y, sz, jst in ROWS:
    t = pcbnew.PCB_TEXT(b)
    t.SetText(txt)
    t.SetLayer(F_SILK)
    t.SetTextSize(VECTOR2I(FromMM(sz), FromMM(sz)))
    t.SetTextThickness(FromMM(TT if sz <= 1.0 else 0.2))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if jst == 'L' else pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetPosition(VECTOR2I(FromMM(x), FromMM(y)))
    b.Add(t)
    r = rect_of(t.GetBoundingBox(), CLR)
    hits = [('площадка/графика', q) for q in obst if r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3]] +            [('переходное', q) for q in obst_via if r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3]]
    if hits:
        print('  надпись задевает: %s -> %s' % (txt, ', '.join('%s (%.1f, %.1f)' % (k_, (q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
                                                         for k_, q in hits[:4])))
    placed.append(r)

# кандидаты мест для обозначения
SH = (0.0, 0.6, -0.6, 1.2, -1.2, 1.8, -1.8)


def candidates(fp, f):
    bb = fp.GetBoundingBox(False)
    l, t, r, btm = rect_of(bb)
    cx, cy = (l + r) / 2, (t + btm) / 2
    out = []
    tp = fp.GetReference().startswith("TP")
    gaps = (GAP, GAP + 0.6, GAP + 1.2, GAP + 1.8) if tp else (GAP, GAP + 0.6)
    shifts = SH + ((2.4, -2.4, 3.0, -3.0) if tp else ())
    for ang, gap in [(a_, g_) for g_ in gaps for a_ in (0, 90)]:
        f.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        f.SetPosition(VECTOR2I(0, 0))
        tb = f.GetBoundingBox()
        tw, th = mm(tb.GetWidth()), mm(tb.GetHeight())
        for s in shifts:
            far = gap > GAP
            out.append((far, ang, cx + s, t - gap - th / 2))            # сверху
            out.append((far, ang, cx + s, btm + gap + th / 2))          # снизу
            out.append((far, ang, r + gap + tw / 2, cy + s))            # справа
            out.append((far, ang, l - gap - tw / 2, cy + s))            # слева
    vert = (bb.GetHeight() > bb.GetWidth() * 1.3)
    out.sort(key=lambda c: (c[0], c[1] != (90 if vert else 0)))   # сначала ближние и вдоль корпуса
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
    r = None
    for over in ((False, True) if ref.startswith('TP') else (False,)):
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
print('контуров утолщено до 0,15: %d; обозначений на шелкографии: %d, скрыто (только на сборочном): %d %s'
      % (n_thick, len(todo) - len(hidden), len(hidden), hidden))
