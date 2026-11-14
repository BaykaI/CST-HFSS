# -*- coding: utf-8 -*-
"""Вариант "slotted-stack": короткий штырь питает нижний патч с неравным крестообразным вырезом (КП),
над ним на воздушном зазоре - верхний пассивный патч (тоже может иметь крест sx2/sy2).

Зачем: у одиночного патча на толстом воздухе штырь длиной h излучает как монополь (n = 0), паразитная ЛКП на
theta = 45° ~0,015-0,02 на мм высоты штыря (прогоны e2/e3). Здесь штырь доходит только до нижнего патча
(h1 = ha + tp ~ 3 мм), верхний патч не имеет гальванической связи с землёй - его полный заряд нулевой и
вертикального тока проводимости нет. Две связанные резонансные системы расширяют полосу.

Нижний ярус - модель ant.build(direct=True): земля PEC, воздух ha, FR4 tp, нижний патч L x Wp сверху с крестом sx/sy,
штырь в (xf, yf). Верхний ярус: плата FR4 tp2 размером Wsub2 на высоте h2 (низ платы), патч L2 на НИЖНЕЙ стороне.
ЛКП: sx <-> sy (и sx2 <-> sy2)."""
import ant
from ant import brick

P0 = dict(ant.P0)
P0.update(dict(ha=1.5, tp=1.6, Wsub=60.0, L=40.0, Wp=40.0, sx=16.0, sy=8.0, xf=5.0, yf=5.0,
               h2=10.0, tp2=1.6, Wsub2=80.0, L2=46.0, sx2=0.0, sy2=0.0))


def build(c, P, upper_slot=False):
    ant.build(c, P, direct=True)
    H = c.prj.model3d.add_to_history
    H("upper board", brick("Sub2", "UP", "FR4", "-Wsub2/2", "Wsub2/2", "-Wsub2/2", "Wsub2/2", "h2", "h2+tp2"))
    up = brick("Patch2", "UP", "PEC", "-L2/2", "L2/2", "-L2/2", "L2/2", "h2-tc", "h2")
    if upper_slot:
        up += (brick("SlotX2", "UP", "PEC", "-sx2/2", "sx2/2", "-ws/2", "ws/2", "h2-tc", "h2") +
               brick("SlotY2", "UP", "PEC", "-ws/2", "ws/2", "-sy2/2", "sy2/2", "h2-tc", "h2") +
               'Solid.Add "UP:SlotX2", "UP:SlotY2"\nSolid.Subtract "UP:Patch2", "UP:SlotX2"\n')
    H("upper patch", up)
    c.prj.save()
