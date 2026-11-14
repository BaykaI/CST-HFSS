# -*- coding: utf-8 -*-
"""
Печатный корпус для платы Boat Guard v4 (72×46 мм) с отсеком под аккумулятор 18650 под платой.
Две детали: основание (стенки, стойки, отсек батареи, окна под SMA и клеммник) и крышка (винты М3 в стойки, окна под зуммер и светодиод).
Запуск: python make_case_v4.py  → out_v4/case_base.step/.stl, case_lid.step/.stl
Система координат корпуса: X вдоль длинной стороны платы, Y вдоль короткой, Z вверх; плата лежит компонентами вверх.
Координаты платы (x_p, y_p) из KiCad (y вниз) переводятся: X = x_p + WALL + GAP, Y = (H_PCB - y_p) + WALL + GAP.
"""
import os
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out_v4")
os.makedirs(OUT, exist_ok=True)

# ---- плата
W_PCB, H_PCB, T_PCB = 72.0, 46.0, 1.6
HOLES = [(3.5, 4.0), (3.5, 42.5), (68.5, 3.5), (68.5, 42.5)]   # KiCad, мм
SMA_Y = 23.0                     # ось SMA по y платы, на левом торце (x=0)
JX_X1, JX_X2 = 59.0, 61.5        # JST XH угловой, вилка входит через нижнюю (по плате) стенку
LED_XY = (3.2, 13.5)
BZ_XY = (26.5, 36.5)
SW_XY = (10.5, 28.5)

# ---- корпус
WALL = 2.0
GAP = 1.0                        # зазор плата–стенка
FLOOR = 2.0
BAT_D, BAT_L = 19.0, 66.0        # 18650 с запасом (держатель без крышки ~ 20 мм высоты)
BAT_H = 21.0                     # высота отсека под платой
STAND_H = BAT_H                  # верх стоек = низ платы
COMP_H = 15.0                    # зазор над платой (клеммник 13,8 над платой, зуммер 9,5)
LID_T = 2.0
IN_W, IN_H = W_PCB + 2 * GAP, H_PCB + 2 * GAP
OUT_W, OUT_H = IN_W + 2 * WALL, IN_H + 2 * WALL
IN_Z = STAND_H + T_PCB + COMP_H
OUT_Z = FLOOR + IN_Z
R_CORNER = 3.0

def P(xp, yp):
    """координаты KiCad → координаты корпуса (центр корпуса в начале координат)"""
    return (xp + GAP + WALL - OUT_W / 2, (H_PCB - yp) + GAP + WALL - OUT_H / 2)

# ================================================================ ОСНОВАНИЕ
base = (cq.Workplane("XY").box(OUT_W, OUT_H, OUT_Z, centered=(True, True, False))
        .edges("|Z").fillet(R_CORNER))
cavity = (cq.Workplane("XY").workplane(offset=FLOOR).box(IN_W, IN_H, IN_Z + 1, centered=(True, True, False))
          .edges("|Z").fillet(R_CORNER - WALL))
base = base.cut(cavity)

# стойки под плату с отверстием под винт М3 (самонарезающий в пластик, Ø2,5)
for (hx, hy) in HOLES:
    cx, cy = P(hx, hy)
    post = cq.Workplane("XY").workplane(offset=FLOOR).center(cx, cy).circle(3.2).extrude(STAND_H)
    base = base.union(post)
    hole = cq.Workplane("XY").workplane(offset=FLOOR + STAND_H - 8.0).center(cx, cy).circle(1.25).extrude(8.5)
    base = base.cut(hole)

# ложе батареи: два полукруглых упора вдоль X у дна, батарея лежит вдоль длинной стороны
for sx in (-1, 1):
    cradle = (cq.Workplane("YZ").workplane(offset=sx * (BAT_L / 2 + 1.0))
              .center(0, FLOOR + BAT_D / 2 - 0.5).rect(BAT_D + 4, BAT_D - 1).extrude(2.0 * sx, both=False))
    cut = (cq.Workplane("YZ").workplane(offset=sx * (BAT_L / 2 + 1.0) - (1 if sx < 0 else 0))
           .center(0, FLOOR + BAT_D / 2).circle(BAT_D / 2).extrude(3.0))
    base = base.union(cradle).cut(cut)

# окно под SMA на левой стенке: отверстие Ø6,5 на высоте оси разъёма (ось на 1,6 мм выше низа платы ≈ центр фланца)
sma_x = -OUT_W / 2
sma_y = P(0, SMA_Y)[1]
sma_z = FLOOR + STAND_H + T_PCB / 2
sma_cut = cq.Workplane("YZ").workplane(offset=sma_x - 1).center(sma_y, sma_z).circle(3.3).extrude(WALL + 2)
base = base.cut(sma_cut)
# паз вниз от отверстия, чтобы плату с припаянным SMA можно было опустить сверху
sma_slot = (cq.Workplane("YZ").workplane(offset=sma_x - 1).center(sma_y, sma_z + 10).rect(6.6, 20).extrude(WALL + 2))
base = base.cut(sma_slot)

# окно под клеммник на нижней (по плате) стенке: ввод проводов снизу, окно 14×9 над платой
jx_cx = (P(JX_X1, 0)[0] + P(JX_X2, 0)[0]) / 2
jx_y = -OUT_H / 2
jx_cut = (cq.Workplane("XZ").workplane(offset=-(jx_y - 1)).center(jx_cx, FLOOR + STAND_H + T_PCB + 5.5)
          .rect(12.0, 10.0).extrude(-(WALL + 2)))
base = base.cut(jx_cut)

# окно под SWD/UART сверху не нужно: крышка съёмная. Отверстие под кабель батареи не нужно: батарея внутри.
# прорезь под ремешок/стяжку на дне (2 шт.) для крепления на корпус лодки
for sx in (-20, 20):
    strap = cq.Workplane("XY").center(sx, 0).rect(4.0, OUT_H + 2).extrude(FLOOR + 0.1)
    strap_cut = cq.Workplane("XY").center(sx, 0).rect(4.0, OUT_H - 2 * WALL - 6).extrude(FLOOR + 0.1)
    base = base.cut(strap.cut(strap_cut))

# ================================================================ КРЫШКА
lid = (cq.Workplane("XY").box(OUT_W, OUT_H, LID_T, centered=(True, True, False))
       .edges("|Z").fillet(R_CORNER))
# бортик, входящий внутрь корпуса
lip = (cq.Workplane("XY").workplane(offset=-2.0).box(IN_W - 0.4, IN_H - 0.4, 2.0, centered=(True, True, False))
       .edges("|Z").fillet(max(R_CORNER - WALL - 0.2, 0.5)))
lip_in = (cq.Workplane("XY").workplane(offset=-2.1).box(IN_W - 0.4 - 2 * 1.5, IN_H - 0.4 - 2 * 1.5, 2.2, centered=(True, True, False))
          .edges("|Z").fillet(0.5))
lid = lid.union(lip.cut(lip_in))
# отверстия под винты М3 в стойки (сквозные с потаем)
for (hx, hy) in HOLES:
    cx, cy = P(hx, hy)
    lid = lid.cut(cq.Workplane("XY").workplane(offset=-2.5).center(cx, cy).circle(1.7).extrude(LID_T + 3))
    lid = lid.cut(cq.Workplane("XY").workplane(offset=LID_T - 1.0).center(cx, cy).circle(3.0).extrude(1.5))
# решётка над зуммером
bx, by = P(*BZ_XY)
for i in range(-2, 3):
    for j in range(-2, 3):
        if i * i + j * j <= 5:
            lid = lid.cut(cq.Workplane("XY").workplane(offset=-0.5).center(bx + i * 2.2, by + j * 2.2).circle(0.8).extrude(LID_T + 1))
# световод светодиода: отверстие Ø2
lx, ly = P(*LED_XY)
lid = lid.cut(cq.Workplane("XY").workplane(offset=-0.5).center(lx, ly).circle(1.0).extrude(LID_T + 1))
# отверстие под толкатель кнопки RESET: Ø3
sx_, sy_ = P(*SW_XY)
lid = lid.cut(cq.Workplane("XY").workplane(offset=-0.5).center(sx_, sy_).circle(1.5).extrude(LID_T + 1))

# ================================================================ ВЫВОД
cq.exporters.export(base, os.path.join(OUT, "case_base.step"))
cq.exporters.export(base, os.path.join(OUT, "case_base.stl"), tolerance=0.05, angularTolerance=0.2)
cq.exporters.export(lid, os.path.join(OUT, "case_lid.step"))
cq.exporters.export(lid, os.path.join(OUT, "case_lid.stl"), tolerance=0.05, angularTolerance=0.2)
# сборка для просмотра: крышка над корпусом
asm = base.union(lid.translate((0, 0, OUT_Z + 0.0)))
cq.exporters.export(asm, os.path.join(OUT, "case_assembly.step"))
cq.exporters.export(base, os.path.join(OUT, "case_base_iso.svg"), opt={"projectionDir": (1, -1, 1), "width": 900, "height": 600, "showHidden": False})
cq.exporters.export(lid.rotate((0, 0, 0), (1, 0, 0), 180), os.path.join(OUT, "case_lid_iso.svg"), opt={"projectionDir": (1, -1, 1), "width": 900, "height": 600, "showHidden": False})
print("korpus: %.1f x %.1f x %.1f mm (naruzhnye), kryshka %.1f mm" % (OUT_W, OUT_H, OUT_Z, LID_T))
print("stoyki h=%.1f, otsek batarei h=%.1f, zazor nad platoy %.1f" % (STAND_H, BAT_H, COMP_H))
