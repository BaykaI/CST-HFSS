# -*- coding: utf-8 -*-
"""Gerber RS-274X + Excellon для ВОЗДУШНОГО патча (2 платы FR4 1,5 + воздух на стойках), требования Резонит.
  gerber_air.py <params.json> <outdir> <масштабы патча через запятую, напр. 0.99,1.0,1.01>
Плата А (земля): медь снизу, отверстие под жилу SMA (неметалл., вырез в меди), центр - металлиз. отверстие закоротки.
Плата Б (патч): сверху патч со срезанными углами, снизу диск ёмкостной связи (БЕЗ отверстия) и площадка закоротки,
центр - металлиз. отверстие закоротки. Начало координат - левый нижний угол, вид сверху (со стороны патча)."""
import json
import shutil
import sys
from pathlib import Path

import types

# классы Gbr/drill берём из gerber_gen.py без исполнения его основной части (она строит пакет пакетной версии)
_src = Path(r"C:\WORK\patch24\thick_fr4\gerber_gen.py").read_text(encoding="utf-8")
_src = _src[_src.index("def c(x, y):"):_src.index("def mech_holes():")]
GG = types.SimpleNamespace()
_ns = {"B": 0.0, "C0": 0.0}
exec(_src, _ns)
for _k in ("Gbr", "drill", "g"):
    setattr(GG, _k, _ns[_k])

F = json.load(open(sys.argv[1], encoding="utf-8"))
ROOT = Path(sys.argv[2])
SC = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0.99, 1.0, 1.01]
B = float(F["S"]); C0 = B / 2; EDGE = 0.3
XF, RD = F["xf"], F["rd"]
PIN_HOLE, RO = 1.5, 2.05
SH_HOLE, SH_PAD = 1.1, 2.4          # закоротка: провод D1,0 в металлиз. отверстие D1,1, площадка D2,4
CORNER = B / 2 - 4.0; CORNER_D = 2.7; KEY = (0.0, B / 2 - 4.0); KEY_D = 1.6; CLR = 0.6
_ns["B"], _ns["C0"] = B, C0          # размер платы для контура (используется Gbr.outline)


def c(x, y):
    return C0 + x, C0 + y


def mech():
    h = [c(sx * CORNER, sy * CORNER) + (CORNER_D,) for sx in (-1, 1) for sy in (-1, 1)]
    return h + [c(*KEY) + (KEY_D,)]


HAND = int(F.get("hand", 1))                # +1 правая (RHCP), -1 левая (LHCP): зеркало y -> -y
POLRU = "правая" if HAND > 0 else "левая"


def patch_poly(L, cc):
    pts = [(-L / 2, -L / 2), (L / 2 - cc, -L / 2), (L / 2, -L / 2 + cc), (L / 2, L / 2), (-L / 2 + cc, L / 2), (-L / 2, L / 2 - cc)]
    pts = [(x, HAND * y) for x, y in pts]
    if HAND < 0:
        pts = pts[::-1]                         # сохранить обход против часовой стрелки
    return [c(x, y) for x, y in pts]


def board(name, top=None, bot=None, npth=(), pth=(), note=""):
    d = ROOT / name; d.mkdir(parents=True, exist_ok=True)
    o = GG.Gbr(name, "Profile,NP"); o.outline(); o.save(d / (name + "_Contour.gko"))
    if top:
        g1 = GG.Gbr(name, "Copper,L1,Top"); top(g1); g1.save(d / (name + "_Top.gtl"))
    if bot:
        g2 = GG.Gbr(name, "Copper,L2,Bot"); bot(g2); g2.save(d / (name + "_Bot.gbl"))
    if npth:
        GG.drill(d / (name + "_NPTH.drl"), list(npth), False)
    if pth:
        GG.drill(d / (name + "_PTH.drl"), list(pth), True)
    (d / "README.txt").write_text(note, encoding="utf-8")


if ROOT.exists():
    shutil.rmtree(ROOT)
MH = mech(); fx, fy = c(XF, 0); cx, cy = c(0, 0)
mat = ("Материал FR4 (Tg 135), толщина 1,5 мм, фольга 35 мкм, без паяльной маски, без маркировки,\n"
       "покрытие HASL или иммерсионное золото. Размер %.0f x %.0f мм, контур - файл *_Contour.gko.\n"
       "Файл *_NPTH.drl - неметаллизированные отверстия, *_PTH.drl - металлизированные.\n"
       "Координаты в мм, начало - левый нижний угол платы, вид сверху.\n" % (B, B))


def gnd(gb):
    gb.region([(EDGE, EDGE), (B - EDGE, EDGE), (B - EDGE, B - EDGE), (EDGE, B - EDGE)])
    gb.circle(fx, fy, 2 * RO, pol="C")
    for x, y, d in MH:
        gb.circle(x, y, d + 2 * CLR, pol="C")
    gb.circle(cx, cy, SH_PAD, pol="D")          # площадка закоротки (часть земли)


SH_HOLE_A = 1.2                     # плата А однослойная: отверстие закоротки НЕметаллизированное D1,2 под провод D1,0
board("A_GND", bot=gnd, npth=MH + [(fx, fy, PIN_HOLE), (cx, cy, SH_HOLE_A)],
      note="Плата А - ЗЕМЛЯ, 1 шт. на антенну. ОДНОСЛОЙНАЯ (медь только снизу), БЕЗ металлизации отверстий.\n" + mat +
      "Медь только на нижней стороне (Bot): сплошная земля, вырез D4,1 вокруг отверстия под жилу SMA (неметалл.).\n"
      "В центре - НЕметаллизированное отверстие D1,2 под провод закоротки D1,0: провод проходит сверху и\n"
      "припаивается снизу к меди земли (площадка D2,4 вокруг отверстия). Металлизация не нужна - сверху меди нет.\n"
      "К меди снизу припаивается фланец SMA. Верхняя сторона без меди. Все отверстия платы - в файле *_NPTH.drl.\n")
names = []
for s in SC:
    L, cc = F["Lx"] * s, F["c"] * s
    nm = "B_PATCH_L%.2f" % L; names.append((nm, L, cc, s))
    board(nm, top=lambda gb, L=L, cc=cc: (gb.region(patch_poly(L, cc)), gb.circle(cx, cy, SH_PAD)),
          bot=lambda gb: (gb.circle(fx, fy, 2 * RD), gb.circle(cx, cy, SH_PAD)),
          npth=MH, pth=[(cx, cy, SH_HOLE)],
          note=("Плата Б - ПАТЧ (" + POLRU + " круговая), сторона %.2f мм, срез углов %.2f мм (масштаб %.2f к номиналу).\n" % (L, cc, s)) + mat +
          "Сверху (Top) патч; снизу (Bot) диск ёмкостной связи D%.2f в точке питания - БЕЗ отверстия (к нему снизу\n"
          "припаивается удлинённая жила SMA) и площадка D2,4 закоротки. В центре металлизированное отверстие D1,1.\n" % (2 * RD))
(ROOT / "ЗАКАЗ_README.txt").write_text(
    ("Патч 2,45 ГГц " + ("RHCP" if HAND > 0 else "LHCP") + ", ВОЗДУШНЫЙ: 2 платы FR4 1,5 мм на стойках, %.0f x %.0f мм, высота %.1f мм. Gerber RS-274X + Excellon, мм.\n\n"
     "Состав на одну антенну (снизу вверх): A_GND x1, стойки М2,5 высотой %.1f мм x4, B_PATCH_* x1.\n"
     "Общие отверстия плат: 4 x D%.1f по углам (+-%.1f мм от центра) под стойки М2,5; ключ D%.1f в (0; +%.1f).\n"
     "Отверстие под жилу D%.1f в точке (+%.2f; 0) от центра - только на плате А.\n"
     "Центр под закоротку D1,0: плата А - НЕметаллизированное D%.1f (однослойная), плата Б - металлизированное D%.1f.\n\n"
     "Варианты патча (подгонка под высоту стоек и сборку):\n" % (B, B, F["h"], F["ga"], CORNER_D, CORNER, KEY_D, KEY[1], PIN_HOLE, XF,
                                                                    SH_HOLE_A, SH_HOLE))
    + "".join("  %s: сторона %.2f, срез %.2f (масштаб %.2f)\n" % n for n in names)
    + "\nКлюч заказа (FR4 Tg135, 1,5 мм, фольга 35 мкм, без маски):\n"
    + "  A_GND   - ОДНОСЛОЙНАЯ (медь снизу), БЕЗ металлизации, все отверстия NPTH;\n"
    + "  B_PATCH - 2 слоя, металлизация центрального отверстия (PTH), остальные отверстия NPTH.\n"
    + "ПОВОРОТ ПЛАТЫ ПАТЧА НА 90° МЕНЯЕТ ПОЛЯРИЗАЦИЮ НА %s - собирать строго по ключу.\n" % ("ЛЕВУЮ" if HAND > 0 else "ПРАВУЮ"),
    encoding="utf-8")
print("ok", [n[0] for n in names])
