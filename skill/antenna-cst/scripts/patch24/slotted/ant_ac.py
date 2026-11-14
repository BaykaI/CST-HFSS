# -*- coding: utf-8 -*-
"""Вариант "slotted-AC": патч с апертурной связью через крестообразную щель в земле (неравные плечи),
питание одной микрополосковой линией снизу, SMA торцевого монтажа на краю платы.

Почему не штырь: у штыря длиной h ~ 8-10 мм вертикальный ток даёт излучение типа монополя (гармоника n = 0,
E_theta), которое на theta = 45° добавляет в ЛКП 0,12-0,2 от уровня ПКП в зените (разбор harm.py, прогоны e2/e3) -
этого одного хватает, чтобы провалить эллиптичность 0,7 в конусе. Щель в земле - горизонтальный магнитный ток, n = 0
не излучает.

Стек (z вверх, излучение в +z), земля и линия - двусторонняя плата FR4 tf:
  z = -tf-tc..-tf     микрополосковая линия шириной wms вдоль x: от края платы x = -Gx/2 до x = ls (шлейф за центром);
  z = -tf..0          FR4 платы земли Gx x Gy;
  z = 0..tc           медь земли с крестообразной щелью: плечи a1 (вдоль оси, повёрнутой на rot) и a2 (перпендикулярно),
                      ширина wa; крест под центром патча, линия проходит под центром креста;
  z = tc..ha          воздух;
  z = ha..ha+tp       плата патча FR4 Wsub x Wsub, медь патча сверху (ptop = 1) или снизу (ptop = 0);
                      патч квадратный Lp, повёрнут на rot вместе со щелью; в патче может быть свой неравный крест
                      (sx вдоль первой оси, sy - вдоль второй, ширина ws; sx = sy = 0 - без выреза).
Коаксиал SMA (жила 1,27, PTFE 4,1) по оси x от порта (граница Xmin, "open") до края платы; жила лежит на линии 2 мм,
фланец (PEC) на торце платы соединён с медью земли.

ЛКП: rot -> -rot (зеркало относительно оси x, вдоль которой идёт линия), остальное без изменений."""
import shutil

import ant
from ant import brick, cyl, mesh_vba, SOLVER

P0 = dict(
    Gx=100.0, Gy=100.0,                   # плата земли
    tf=0.8, tc=0.035, wms=1.5, ls=17.0,   # FR4 линии, медь, ширина 50-омной линии, шлейф за центром щели
    a1=34.0, a2=30.0, wa=2.0,             # плечи крестообразной щели в земле и её ширина
    ha=8.0, tp=1.6, Wsub=80.0, ptop=1.0,  # воздух, плата патча, её размер, медь сверху/снизу
    Lp=40.0, sx=0.0, sy=0.0, ws=2.0,      # патч и его собственный крест (0 - нет)
    s1=10.0, s2=4.0,                      # прорези от краёв патча (вариант patch_slot="slits")
    rot=45.0,                             # поворот патча и щели относительно линии (оси x), град
    ri=0.635, ro=2.05, tsh=0.5, Lcx=25.0, # коаксиал
    epsfr4=4.4, tdfr4=0.02,
    f_min=1.9, f_max=3.0,
)


def rotate(name, ang="rot"):
    return ('With Transform\n.Reset\n.Name "%s"\n.Origin "Free"\n.Center "0", "0", "0"\n.Angle "0", "0", "%s"\n'
            '.MultipleObjects "False"\n.GroupObjects "False"\n.Repetitions "1"\n.MultipleSelection "False"\n'
            '.Transform "Shape", "Rotate"\nEnd With\n' % (name, ang))


def xcyl(name, comp, mat, r_out, r_in, x1, x2, yc, zc):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%s"\n'
            '.InnerRadius "%s"\n.Axis "x"\n.Xrange "%s", "%s"\n.Ycenter "%s"\n.Zcenter "%s"\n.Segments "0"\n'
            '.Create\nEnd With\n' % (name, comp, mat, r_out, r_in, x1, x2, yc, zc))


def build(c, P, patch_slot=True):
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
    # плата земли: FR4 + медь земли с крестообразной щелью
    H("ground board", brick("GSub", "GND", "FR4", "-Gx/2", "Gx/2", "-Gy/2", "Gy/2", "-tf", "0") +
      brick("Gnd", "GND", "PEC", "-Gx/2", "Gx/2", "-Gy/2", "Gy/2", "0", "tc") +
      brick("Ap1", "GND", "PEC", "-a1/2", "a1/2", "-wa/2", "wa/2", "0", "tc") +
      brick("Ap2", "GND", "PEC", "-wa/2", "wa/2", "-a2/2", "a2/2", "0", "tc") +
      'Solid.Add "GND:Ap1", "GND:Ap2"\n' + rotate("GND:Ap1") + 'Solid.Subtract "GND:Gnd", "GND:Ap1"\n')
    # микрополосковая линия снизу
    H("feed line", brick("Line", "FEED", "PEC", "-Gx/2", "ls", "-wms/2", "wms/2", "-tf-tc", "-tf"))
    # SMA торцевого монтажа: жила лежит под линией, фланец на торце платы
    zc = "(-tf-tc-ri)"
    H("sma", xcyl("Diel", "COAX", "PTFE", "ro", "ri", "-Gx/2-Lcx", "-Gx/2", "0", zc) +
      xcyl("Shield", "COAX", "PEC", "ro+tsh", "ro", "-Gx/2-Lcx", "-Gx/2-1", "0", zc) +
      xcyl("Pin", "COAX", "PEC", "ri", "0", "-Gx/2-Lcx", "-Gx/2+2", "0", zc) +
      brick("Flange", "COAX", "PEC", "-Gx/2-1", "-Gx/2", "-5", "5", "%s-4.5" % zc, "tc+1.5") +
      xcyl("FlHole", "COAX", "PEC", "ro", "0", "-Gx/2-1", "-Gx/2", "0", zc) +
      'Solid.Subtract "COAX:Flange", "COAX:FlHole"\n')
    # плата патча и патч
    zp = "(ha+tp*ptop)"
    H("patch board", brick("Sub", "PCB", "FR4", "-Wsub/2", "Wsub/2", "-Wsub/2", "Wsub/2", "ha", "ha+tp"))
    pt = brick("Patch", "PCB", "PEC", "-Lp/2", "Lp/2", "-Lp/2", "Lp/2", "%s-tc*(1-ptop)" % zp, "%s+tc*ptop" % zp)
    if patch_slot == "slits":
        # прорези от середин краёв: вдоль x на краях x=±Lp/2 длиной s1, вдоль y на краях y=±Lp/2 длиной s2
        zz = ("%s-tc*(1-ptop)" % zp, "%s+tc*ptop" % zp)
        pt += brick("S1a", "PCB", "PEC", "Lp/2-s1", "Lp/2", "-ws/2", "ws/2", *zz)
        pt += brick("S1b", "PCB", "PEC", "-Lp/2", "-Lp/2+s1", "-ws/2", "ws/2", *zz)
        pt += brick("S2a", "PCB", "PEC", "-ws/2", "ws/2", "Lp/2-s2", "Lp/2", *zz)
        pt += brick("S2b", "PCB", "PEC", "-ws/2", "ws/2", "-Lp/2", "-Lp/2+s2", *zz)
        for n in ("S1a", "S1b", "S2a", "S2b"):
            pt += 'Solid.Subtract "PCB:Patch", "PCB:%s"\n' % n
    elif patch_slot:
        pt += (brick("SlotX", "PCB", "PEC", "-sx/2", "sx/2", "-ws/2", "ws/2", "%s-tc*(1-ptop)" % zp, "%s+tc*ptop" % zp) +
               brick("SlotY", "PCB", "PEC", "-ws/2", "ws/2", "-sy/2", "sy/2", "%s-tc*(1-ptop)" % zp, "%s+tc*ptop" % zp) +
               'Solid.Add "PCB:SlotX", "PCB:SlotY"\nSolid.Subtract "PCB:Patch", "PCB:SlotX"\n')
    pt += rotate("PCB:Patch")
    H("patch", pt)
    H("boundaries", 'With Boundary\n.Xmin "open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n'
                    '.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n.Xsymmetry "none"\n'
                    '.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "sma"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
              '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "xmin"\n'
              '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
              '.Xrange "-Gx/2-Lcx", "-Gx/2-Lcx"\n.Yrange "-ro-tsh", "ro+tsh"\n'
              '.Zrange "%s-ro-tsh", "%s+ro+tsh"\n.Create\nEnd With' % (zc, zc))
    H("frequency", 'Solver.FrequencyRange "f_min", "f_max"')
    mon = ""
    for f in ant.FREQS:
        mon += ('With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.Frequency "%g"\n.Create\nEnd With\n' % (f, f))
    H("monitors", mon)
    H("mesh", mesh_vba(20))
    c.V('  ChangeSolverType "HF Time Domain"\n' + mesh_vba(20) + SOLVER)
    c.prj.save()
