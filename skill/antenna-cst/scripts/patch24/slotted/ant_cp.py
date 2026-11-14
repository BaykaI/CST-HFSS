# -*- coding: utf-8 -*-
"""Вариант "slotted-CP" (center post): патч с прорезями на краях, питание экранированным коаксиальным стояком в центре.

Зачем: у обычного штыря длиной ~8-10 мм вертикальный ток излучает как монополь (азимутальная гармоника n = 0,
чистая E_theta), что на theta = 45° даёт паразитную ЛКП 0,12-0,2 от ПКП в зените (прогоны e2/e3, harm.py) - одного
этого хватает, чтобы провалить эллиптичность 0,7 в конусе. Здесь вертикальный путь тока целиком внутри коаксиала:
  - коаксиал SMA (жила 1,27, PTFE 4,1) идёт от порта снизу сквозь землю вверх до патча в его ЦЕНТРЕ, оплётка
    припаяна к земле и к патчу (центр патча - нуль напряжения мод TM10/TM01, ток по наружной стороне стояка мал);
  - патч - на НИЖНЕЙ стороне платы FR4 (к воздушному зазору), жила проходит сквозь отверстие в патче и плату
    на верхний слой;
  - на верхнем слое - 50-омная микрополосковая линия (земля линии - сам патч) от центра по диагонали phif до
    переходного отверстия на расстоянии dv, которое замыкает линию на патч: мода возбуждается между точкой dv
    и центром - как штырём в точке dv, но без вертикального тока снаружи.
КП: две пары прорезей от середин краёв к центру (инверсно-симметрично): вдоль x на краях x = ±L/2 длиной s1
(режут ток моды TM01 - понижают её), вдоль y на краях y = ±L/2 длиной s2 (понижают TM10). s1 > s2 при
phif = 45° - ПКП. ЛКП: s1 <-> s2 (или phif -> -45).

Стек (z вверх): земля PEC Gx x Gy, z = -tg..0; воздух 0..ha-tc; патч ha-tc..ha; FR4 ha..ha+tp; линия сверху."""
import shutil

import ant
from ant import brick, cyl, mesh_vba, SOLVER

P0 = dict(
    Gx=100.0, Gy=100.0, tg=1.0,           # металлическая земля
    ri=0.635, ro=2.05, tsh=0.5, Lcx=20.0, # коаксиал SMA; Lcx - длина под землёй до порта
    ha=9.0, tp=1.6, tc=0.035, Wsub=80.0,  # высота патча (низ платы), толщина FR4, медь, размер платы
    L=44.0,                               # квадратный патч
    s1=10.0, s2=4.0, ws=2.0,              # прорези: вдоль x (на краях x=±L/2), вдоль y (на краях y=±L/2), ширина
    dv=10.0, phif=45.0, wl=3.0, rv=0.4,   # переход линии на патч: расстояние от центра, угол, ширина линии, радиус
    epsfr4=4.4, tdfr4=0.02,
    f_min=1.9, f_max=3.0,
)


def build(c, P):
    pp = c.prj_path
    for p in (pp, pp.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    c.prj = c.de.new_mws()
    c.prj.save(str(pp), allow_overwrite=True)
    c.V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()))
    H = c.prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials", 'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "epsfr4"\n.Mue "1"\n'
                   '.TanD "tdfr4"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
                   '.Colour "0.2","0.6","0.2"\n.Create\nEnd With\n'
                   'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n'
                   '.TanD "0.0002"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
                   '.Colour "0.9","0.9","0.9"\n.Create\nEnd With')
    c0 = dict(xc="0", yc="0")
    # земля с отверстием под оплётку
    H("ground", brick("Gnd", "GND", "PEC", "-Gx/2", "Gx/2", "-Gy/2", "Gy/2", "-tg", "0") +
      cyl("Hole", "GND", "PEC", "ro+tsh", "0", "-tg", "0", **c0) + 'Solid.Subtract "GND:Gnd", "GND:Hole"\n')
    # коаксиальный стояк от порта до патча; жила - до верхнего слоя
    H("coax", cyl("Diel", "COAX", "PTFE", "ro", "ri", "-tg-Lcx", "ha-tc", **c0) +
      cyl("Shield", "COAX", "PEC", "ro+tsh", "ro", "-tg-Lcx", "ha-tc", **c0) +
      cyl("Pin", "COAX", "PEC", "ri", "0", "-tg-Lcx", "ha+tp", **c0))
    # плата FR4 с отверстиями под жилу и переход
    xv, yv = "dv*cos(phif*pi/180)", "dv*sin(phif*pi/180)"
    H("board", brick("Sub", "PCB", "FR4", "-Wsub/2", "Wsub/2", "-Wsub/2", "Wsub/2", "ha", "ha+tp") +
      cyl("PinHole", "PCB", "FR4", "ri", "0", "ha", "ha+tp", **c0) + 'Solid.Subtract "PCB:Sub", "PCB:PinHole"\n' +
      cyl("ViaHole", "PCB", "FR4", "rv", "0", "ha", "ha+tp", xc=xv, yc=yv) + 'Solid.Subtract "PCB:Sub", "PCB:ViaHole"\n')
    # патч снизу платы: квадрат с прорезями от середин краёв и отверстием под жилу
    zz = ("ha-tc", "ha")
    pt = brick("Patch", "PCB", "PEC", "-L/2", "L/2", "-L/2", "L/2", *zz)
    pt += brick("S1a", "PCB", "PEC", "L/2-s1", "L/2", "-ws/2", "ws/2", *zz)
    pt += brick("S1b", "PCB", "PEC", "-L/2", "-L/2+s1", "-ws/2", "ws/2", *zz)
    pt += brick("S2a", "PCB", "PEC", "-ws/2", "ws/2", "L/2-s2", "L/2", *zz)
    pt += brick("S2b", "PCB", "PEC", "-ws/2", "ws/2", "-L/2", "-L/2+s2", *zz)
    pt += cyl("PHole", "PCB", "PEC", "ro", "0", *zz, **c0)
    for n in ("S1a", "S1b", "S2a", "S2b", "PHole"):
        pt += 'Solid.Subtract "PCB:Patch", "PCB:%s"\n' % n
    H("patch", pt)
    # линия на верхнем слое и переход на патч
    ln = brick("Line", "PCB", "PEC", "-wl/2", "dv", "-wl/2", "wl/2", "ha+tp", "ha+tp+tc")
    ln += ('With Transform\n.Reset\n.Name "PCB:Line"\n.Origin "Free"\n.Center "0", "0", "0"\n'
           '.Angle "0", "0", "phif"\n.MultipleObjects "False"\n.GroupObjects "False"\n.Repetitions "1"\n'
           '.MultipleSelection "False"\n.Transform "Shape", "Rotate"\nEnd With\n')
    ln += 'With Cylinder\n.Reset\n.Name "LineEnd"\n.Component "PCB"\n.Material "PEC"\n.OuterRadius "wl/2"\n' \
          '.InnerRadius "0"\n.Axis "z"\n.Zrange "ha+tp", "ha+tp+tc"\n.Xcenter "%s"\n.Ycenter "%s"\n' \
          '.Segments "0"\n.Create\nEnd With\nSolid.Add "PCB:Line", "PCB:LineEnd"\n' % (xv, yv)
    ln += cyl("Via", "PCB", "PEC", "rv", "0", "ha", "ha+tp", xc=xv, yc=yv)
    H("line", ln)
    H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n'
                    '.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n.Xsymmetry "none"\n'
                    '.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
              '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n'
              '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
              '.Xrange "-ro-tsh", "ro+tsh"\n.Yrange "-ro-tsh", "ro+tsh"\n'
              '.Zrange "-tg-Lcx", "-tg-Lcx"\n.Create\nEnd With')
    H("frequency", 'Solver.FrequencyRange "f_min", "f_max"')
    mon = ""
    for f in ant.FREQS:
        mon += ('With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.Frequency "%g"\n.Create\nEnd With\n' % (f, f))
    H("monitors", mon)
    H("mesh", mesh_vba(20))
    c.V('  ChangeSolverType "HF Time Domain"\n' + mesh_vba(20) + SOLVER)
    c.prj.save()
