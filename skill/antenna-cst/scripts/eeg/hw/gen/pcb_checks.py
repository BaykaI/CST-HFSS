# -*- coding: utf-8 -*-
"""Проверки платы сверх DRC (требования ТЗ к разводке). Плата — после заливки зон (build_pcb.sh).
Запуск: "C:/Program Files/KiCad/10.0/bin/python.exe" -I pcb_checks.py"""
import math
import os
import sys

import pcbnew

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PCB = os.path.normpath(os.path.join(HERE, '..', 'eeg_ads1299.kicad_pcb'))
b = pcbnew.LoadBoard(PCB)
F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
from pcb_place import XC, YC, W, H   # noqa: E402  (геометрия расстановки)
Y_ANALOG = YC + 4.4
res = []


def mm(v):
    return v / 1e6


def ok(name, cond, detail):
    res.append((name, cond, detail))
    print(('ВЫПОЛНЕНО ' if cond else 'НАРУШЕНО  ') + name + ': ' + detail)


tracks = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']


def is_input(n):
    return n.startswith('A') and ('_J' in n or '_IN' in n) and n[1].isdigit()


# 1. сплошная земля In1: один залитый контур, площадь
zs = [z for z in b.Zones() if z.GetLayer() == IN1 and z.GetNetname() == 'GND']
polys = zs[0].GetFilledPolysList(IN1)
area = sum(polys.Outline(i).Area() for i in range(polys.OutlineCount())) / 1e12
holes = sum(polys.HoleCount(i) for i in range(polys.OutlineCount()))
ok('сплошная земля на In1', polys.OutlineCount() == 1,
   'залитых контуров %d, площадь %.0f из %.0f мм², отверстий (антипады переходных) %d' % (polys.OutlineCount(), area, W * H, holes))
# разрыв под аналоговой зоной — ищем большие отверстия (не антипады) в зоне y < Y_ANALOG
big = 0
for i in range(polys.OutlineCount()):
    for h in range(polys.HoleCount(i)):
        hole = polys.Hole(i, h)
        bb = hole.BBox()
        if mm(bb.GetY()) < Y_ANALOG and (mm(bb.GetWidth()) > 1.6 or mm(bb.GetHeight()) > 1.6):
            big += 1
ok('нет разрезов земли под аналоговой зоной', big == 0, 'отверстий крупнее 1,6 мм в In1 выше y=%.1f: %d' % (Y_ANALOG, big))

# 2. на In1 ни одной дорожки
n_in1 = sum(1 for t in tracks if t.GetLayer() == IN1)
ok('на слое земли In1 нет дорожек', n_in1 == 0, 'дорожек на In1: %d' % n_in1)

# 3. цифровые цепи не заходят в аналоговую зону
ANALOG_OK = ('AVDD', 'DVDD', 'GND', 'SRB1', 'BIAS_DRV', 'BIASINV')
bad = []
for t in tracks:
    n = t.GetNetname()
    if n in ANALOG_OK or n.startswith('A'):
        continue
    for q in (t.GetStart(), t.GetEnd()):
        if mm(q.y) < Y_ANALOG - 0.01:
            bad.append((n, round(mm(q.x), 2), round(mm(q.y), 2)))
ok('цифровые цепи вне аналоговой зоны', not bad, 'нарушений %d %s' % (len(bad), bad[:5]))

# 4. на входных цепях нет переходных, все на верхнем слое
iv = [v.GetNetname() for v in vias if is_input(v.GetNetname())]
it = [t.GetNetname() for t in tracks if is_input(t.GetNetname()) and t.GetLayer() != F]
ok('входы без переходных и только на верхнем слое', not iv and not it, 'переходных %d, дорожек не на F %d' % (len(iv), len(it)))
sv = [v for v in vias if v.GetNetname() == 'SRB1']
ok('переходные на SRB1 (опора через всю плату по нижнему слою) ≤ 16', len(sv) <= 16, '%d' % len(sv))

# 5. длины IN+ / IN− каждого канала (дорожки разъём->вывод)
length = {}
for t in tracks:
    n = t.GetNetname()
    if is_input(n):
        length[n] = length.get(n, 0) + mm(t.GetLength())
worst = (0, '')
for k in range(1, 5):
    for ch in range(1, 9):
        lp = length.get('A%d_J%dP' % (k, ch), 0) + length.get('A%d_IN%dP' % (k, ch), 0)
        ln = length.get('A%d_J%dN' % (k, ch), 0) + length.get('A%d_IN%dN' % (k, ch), 0)
        d = abs(lp - ln)
        if d > worst[0]:
            worst = (d, 'N%d кан.%d: IN+ %.1f мм, IN− %.1f мм' % (k, ch, lp, ln))
ok('рассогласование длин IN+/IN− ≤ 5 мм (≤30 пс; на ≤450 Гц не влияет)', worst[0] <= 5.0, 'худшее %.2f мм (%s)' % worst)

# 6. блокировочные конденсаторы ADS1299: расстояние площадки до вывода по меди (оценка — по прямой)
DEC = {24: 'VREFP', 26: 'VCAP4', 28: 'VCAP1', 30: 'VCAP2', 55: 'VCAP3', 19: 'AVDD', 59: 'AVDD', 50: 'DVDD'}
far = []
for k in range(1, 5):
    u = b.FindFootprintByReference('U%d' % k)
    pins = {int(p.GetNumber()): p for p in u.Pads() if p.GetNumber().isdigit()}
    for pin, what in DEC.items():
        pn = pins[pin].GetNetname()
        best = 1e9
        for fp in b.GetFootprints():
            if not fp.GetReference().startswith('C'):
                continue
            for p in fp.Pads():
                if p.GetNetname() == pn:
                    best = min(best, mm((p.GetPosition() - pins[pin].GetPosition()).EuclideanNorm()))
        lim = 8.0 if what == 'VCAP1' else 6.0          # VCAP1 — объёмный 100 мкФ 1206 на узле постоянного напряжения
        if best > lim:
            far.append('U%d.%d %s %.1f мм' % (k, pin, what, best))
ok('развязка: ВЧ ≤ 6 мм, объёмная VCAP1 ≤ 8 мм от выводов ADS1299', not far, ('дальше: ' + ', '.join(far)) if far else 'в пределах')

# 7. прямые углы дорожек
def key(v):
    return (round(mm(v.x), 2), round(mm(v.y), 2))


vk = {key(v.GetPosition()) for v in vias}
pk = {key(p.GetPosition()) for fp in b.GetFootprints() for p in fp.Pads()}
ends = {}
for t in tracks:
    for e in (0, 1):
        ends.setdefault((key(t.GetStart() if e == 0 else t.GetEnd()), t.GetLayer()), []).append((t, e))
right = 0
for (kk, L), lst in ends.items():
    if len(lst) != 2 or kk in vk or kk in pk:
        continue
    (t1, e1), (t2, e2) = lst
    c0 = t1.GetStart() if e1 == 0 else t1.GetEnd()
    a = t1.GetEnd() if e1 == 0 else t1.GetStart()
    bb_ = t2.GetEnd() if e2 == 0 else t2.GetStart()
    d1 = (a.x - c0.x, a.y - c0.y)
    d2 = (bb_.x - c0.x, bb_.y - c0.y)
    L1, L2 = math.hypot(*d1), math.hypot(*d2)
    if L1 and L2 and abs((d1[0] * d2[0] + d1[1] * d2[1]) / (L1 * L2)) < 0.05:
        right += 1
ok('прямых углов дорожек нет (после скоса)', right == 0, 'осталось %d' % right)

# 8. сводка
print('дорожек %d, переходных %d, деталей %d' % (len(tracks), len(vias), len(list(b.GetFootprints()))))
print('ИТОГ: выполнено %d из %d' % (sum(1 for r in res if r[1]), len(res)))
