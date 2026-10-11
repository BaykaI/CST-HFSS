# -*- coding: utf-8 -*-
"""Патч 2,4 ГГц с круговой поляризацией на толстом FR4 (ветка thick_fr4).

Библиотека: построение параметрической модели в CST (всё через add_to_history),
расчёт во временной области (TD, гекса-сетка), выгрузка S11, диаграмм и метрик.

Конструкция:
  - земля: медь 35 мкм G x G (нижний слой нижней платы), под ней SMA-коаксиал
    (жила 1,27, PTFE 4,1, eps 2,1) длиной Lcx до волноводного порта на границе Zmin "open";
  - сплошной пакет склеенных плат FR4 толщиной h (eps 4,4, tg 0,02) размером G x G;
  - сверху медный квадратный патч Lx x Ly с двумя срезанными углами (катет c);
    при hand=+1 срезаны углы (+x,-y) и (-x,+y) -> правая круговая (RHCP) при
    питании на оси x; hand=-1 зеркалит y -> левая (LHCP);
  - один коаксиальный штырь на оси x в точке (xf, 0), припаян к патчу.

Соглашения: e^{+jwt}; E_R = (Eth + j Eph)/sqrt2, E_L = (Eth - j Eph)/sqrt2;
эллиптичность r = (|E_R|-|E_L|)/(|E_R|+|E_L|) (>0 - правая).
"""
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\patch24\thick_fr4")

# ----------------------------------------------------------------- параметры
# Полный набор параметров модели: каждый расчёт получает ВСЕ значения
# (иначе значения протекают между вариантами - см. грабли CST).
DEFAULT = dict(
    h=6.4,        # толщина пакета FR4, мм (главный рычаг полосы)
    G=80.0,       # сторона квадратной земли, мм
    S=80.0,       # сторона пакета FR4 (S <= G; меньше G - плата короче земли), мм
    rp=0.635,     # радиус штыря внутри FR4 (можно тоньше жилы SMA)
    rd=0.0,       # радиус ёмкостного диска на внутреннем слое (0 - нет, штырь припаян к патчу)
    td=1.6,       # толщина FR4 между диском и патчем
    Lx=27.0,      # сторона патча по x (ось питания), мм
    Ly=27.0,      # сторона патча по y, мм
    c=5.0,        # катет срезанного угла, мм (разнос двух мод)
    xf=6.0,       # смещение штыря от центра по x, мм
    hand=1,       # +1 правая (RHCP), -1 левая (LHCP): зеркало y -> -y
    eps=4.4,      # FR4
    tand=0.02,
    tcu=0.035,    # медь патча
    tgnd=0.035,   # медь земли
    ri=0.635,     # радиус жилы SMA
    ro=2.05,      # радиус PTFE SMA
    tsh=0.5,      # толщина оплётки в модели
    Lcx=12.0,     # длина коаксиала под землёй до порта
    fmin=2.0,     # полоса расчёта, ГГц
    fmax=2.9,
    hw=0.0,       # высота металлического бортика по краю земли (0 - нет)
    tw=1.0,       # толщина бортика (снаружи края земли)
    wdir=1.0,     # +1 бортик вверх (к патчу), -1 юбка вниз
    ga=0.0,       # воздушный зазор в пакете (0 - сплошной FR4), h - полная высота
    hb=1.6,       # FR4 под воздушным зазором
    rsh=0.0,      # радиус центральной закоротки патч-земля (0 - нет)
    stk=0.0,      # 1 - двухэтажный: питаемый патч Ld/cd на нижней плате (z=hb), верхний Lx/c пассивный
    Ld=28.5, cd=4.0,
    npar=0.0,     # 1 - 4 пассивные полоски вокруг патча (последовательный поворот)
    Lsp=30.0, wsp=4.0, gsp=1.5, osp=0.0,   # длина, ширина, зазор до патча, сдвиг вдоль стороны
    circ=0.0,     # 1 - круглый (эллиптический) патч диаметром Lx вместо квадрата
    ce=0.05,      # разница осей эллипса (доля), задаёт круговую поляризацию круглого патча
    fl=0.0,       # сторона квадратного фланца SMA под землёй (0 - нет)
    flt=1.6,      # толщина фланца
)
# сетка (не параметры модели, а настройки): число шагов на длину волны и на габарит
MESH_COARSE = dict(nwl=20, nbox=20, ratio=20)
MESH_FINE = dict(nwl=34, nbox=34, ratio=30)

FF_FREQS = [2.38, 2.40, 2.425, 2.45, 2.475, 2.50, 2.52]   # мониторы дальнего поля, ГГц
BAND = (2.40, 2.50)
CHECK_FREQS = [2.40, 2.425, 2.45, 2.475, 2.50]
# зонды дальнего поля (широкополосные): (theta, phi)
PROBES = [(0, 0), (45, 0), (45, 45), (45, 90), (45, 135), (45, 180), (45, 225), (45, 270), (45, 315)]


def ff_name(f):
    return "ff%d" % int(round(f * 1000))


# ------------------------------------------------------------ построение
def build(prj, P, mesh=MESH_COARSE, probes=True, ff_freqs=FF_FREQS):
    """Строит модель в открытом проекте prj. Вся геометрия и настройки сетки -
    в History List (переживают перестроение)."""
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v)) if not isinstance(v, str) else v)
             for k, v in P.items()]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.2","0.6","0.2"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n'
      '.TanD "0.0002"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.9","0.9","0.9"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    # земля с отверстием под коаксиал
    H("ground",
      'With Brick\n.Reset\n.Name "Gnd"\n.Component "ant"\n.Material "Cu"\n'
      '.Xrange "-G/2", "G/2"\n.Yrange "-G/2", "G/2"\n.Zrange "-tgnd", "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "GHole"\n.Component "ant"\n.Material "Cu"\n'
      '.OuterRadius "ro"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-tgnd", "0"\n'
      '.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:Gnd", "ant:GHole"')
    # пакет FR4
    H("substrate",
      'With Brick\n.Reset\n.Name "Sub"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange "-S/2", "S/2"\n.Yrange "-S/2", "S/2"\n.Zrange "0", "h"\n.Create\nEnd With')
    if float(P.get("ga", 0)) > 0:      # воздушный слой ga над нижней платой hb (стойки)
        H("air gap",
          'With Brick\n.Reset\n.Name "Gap"\n.Component "ant"\n.Material "FR4"\n'
          '.Xrange "-S/2", "S/2"\n.Yrange "-S/2", "S/2"\n.Zrange "hb", "hb+ga"\n.Create\nEnd With\n'
          'Solid.Subtract "ant:Sub", "ant:Gap"')
    # патч со срезанными углами; y умножается на hand (зеркало для LHCP)
    pts = [("-Lx/2", "-Ly/2"), ("Lx/2-c", "-Ly/2"), ("Lx/2", "-Ly/2+c"), ("Lx/2", "Ly/2"),
           ("-Lx/2+c", "Ly/2"), ("-Lx/2", "Ly/2-c")]
    if float(P.get("circ", 0)) > 0:
        # круглый патч диаметром Lx, сплющенный в эллипс: большая ось по диагонали (+x,+y), малая по (+x,-y)
        # (как срез углов (+x,-y)/(-x,+y) у квадрата); ce - относительная разница осей
        a, b = "(Lx/2*(1+ce/2))", "(Lx/2*(1-ce/2))"
        pts = []
        for k in range(48):
            t = 2 * np.pi * k / 48
            u, v = np.cos(t) / np.sqrt(2), np.sin(t) / np.sqrt(2)
            pts.append(("%s*(%.6f)+%s*(%.6f)" % (a, u, b, v), "%s*(%.6f)-%s*(%.6f)" % (a, u, b, v)))
    s = ('With Extrude\n.Reset\n.Name "Patch"\n.Component "ant"\n.Material "Cu"\n'
         '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
         '.Origin "0", "0", "h"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n')
    s += '.Point "%s", "hand*(%s)"\n' % pts[0]
    for x, y in pts[1:]:
        s += '.LineTo "%s", "hand*(%s)"\n' % (x, y)
    s += '.Create\nEnd With'
    H("patch", s)
    if float(P.get("npar", 0)) > 0:
        # 4 пассивные полоски вокруг патча, последовательно повёрнутые на 90° (Wu et al., AWPL 2015):
        # полоска у каждой стороны, зазор gsp, длина Lsp вдоль стороны, ширина wsp, сдвиг вдоль стороны osp
        r0, r1 = "(Lx/2+gsp)", "(Lx/2+gsp+wsp)"
        t0, t1 = "(osp-Lsp/2)", "(osp+Lsp/2)"
        rects = [((r0, t0), (r1, t0), (r1, t1), (r0, t1)),
                 (("-" + t1, r0), ("-" + t0, r0), ("-" + t0, r1), ("-" + t1, r1)),
                 (("-" + r1, "-" + t1), ("-" + r0, "-" + t1), ("-" + r0, "-" + t0), ("-" + r1, "-" + t0)),
                 ((t0, "-" + r1), (t1, "-" + r1), (t1, "-" + r0), (t0, "-" + r0))]
        s = ""
        for k, rc in enumerate(rects):
            s += ('With Extrude\n.Reset\n.Name "Par%d"\n.Component "ant"\n.Material "Cu"\n'
                  '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
                  '.Origin "0", "0", "h"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n' % k)
            s += '.Point "%s", "hand*(%s)"\n' % rc[0]
            for x, y in rc[1:]:
                s += '.LineTo "%s", "hand*(%s)"\n' % (x, y)
            s += '.Create\nEnd With\n'
        H("parasitic strips", s)
    # коаксиальный ввод SMA: PTFE, оплётка, жила до патча
    # rd > 0: штырь кончается диском радиуса rd на внутреннем слое z = h - td
    # (ёмкостная связь с патчем через верхнюю плату толщиной td)
    stk = float(P.get("stk", 0)) > 0
    disc = float(P.get("rd", 0)) > 0 and not stk
    ztop = "hb" if stk else ("h-td" if disc else "h")
    if stk:
        # двухэтажный патч: питаемый патч Ld со срезом cd на верхней стороне нижней платы (z = hb),
        # штырь SMA припаян к нему в (xf, yf); верхний патч Lx/c - пассивный
        dp = [("-Ld/2", "-Ld/2"), ("Ld/2-cd", "-Ld/2"), ("Ld/2", "-Ld/2+cd"), ("Ld/2", "Ld/2"),
              ("-Ld/2+cd", "Ld/2"), ("-Ld/2", "Ld/2-cd")]
        s = ('With Extrude\n.Reset\n.Name "Driven"\n.Component "ant"\n.Material "Cu"\n'
             '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
             '.Origin "0", "0", "hb"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n')
        s += '.Point "%s", "hand*(%s)"\n' % dp[0]
        for x, y in dp[1:]:
            s += '.LineTo "%s", "hand*(%s)"\n' % (x, y)
        s += '.Create\nEnd With'
        H("driven patch", s)
    H("coax",
      'With Cylinder\n.Reset\n.Name "PTFE"\n.Component "ant"\n.Material "PTFE"\n'
      '.OuterRadius "ro"\n.InnerRadius "ri"\n.Axis "z"\n.Zrange "-Lcx", "0"\n'
      '.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Shield"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "ro+tsh"\n.InnerRadius "ro"\n.Axis "z"\n.Zrange "-Lcx", "-tgnd"\n'
      '.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Pin"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "ri"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-Lcx", "0"\n'
      '.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Pin2"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "rp"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "0", "%s"\n'
      '.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Insert "ant:Sub", "ant:Pin2"' % ztop)
    if disc:
        H("feed disc",
          'With Cylinder\n.Reset\n.Name "Disc"\n.Component "ant"\n.Material "Cu"\n'
          '.OuterRadius "rd"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "h-td", "h-td+tcu"\n'
          '.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Insert "ant:Sub", "ant:Disc"')
    if float(P.get("rsh", 0)) > 0:    # закоротка патч-земля в центре патча (нуль поля основных мод)
        H("center short",
          'With Cylinder\n.Reset\n.Name "Short"\n.Component "ant"\n.Material "PEC"\n'
          '.OuterRadius "rsh"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "0", "h"\n'
          '.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Insert "ant:Sub", "ant:Short"')
    if float(P.get("fl", 0)) > 0:
        H("sma flange",
          'With Brick\n.Reset\n.Name "Flange"\n.Component "ant"\n.Material "Cu"\n'
          '.Xrange "xf-fl/2", "xf+fl/2"\n.Yrange "-fl/2", "fl/2"\n.Zrange "-tgnd-flt", "-tgnd"\n.Create\nEnd With\n'
          'With Cylinder\n.Reset\n.Name "FlHole"\n.Component "ant"\n.Material "Cu"\n'
          '.OuterRadius "ro"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-tgnd-flt", "-tgnd"\n'
          '.Xcenter "xf"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Subtract "ant:Flange", "ant:FlHole"')
    if float(P.get("hw", 0)) > 0:
        z = '"-tgnd", "hw"' if float(P.get("wdir", 1)) > 0 else '"-hw", "0"'
        H("rim",
          'With Brick\n.Reset\n.Name "RimO"\n.Component "ant"\n.Material "Cu"\n'
          '.Xrange "-G/2-tw", "G/2+tw"\n.Yrange "-G/2-tw", "G/2+tw"\n.Zrange %s\n.Create\nEnd With\n'
          'With Brick\n.Reset\n.Name "RimI"\n.Component "ant"\n.Material "Cu"\n'
          '.Xrange "-G/2", "G/2"\n.Yrange "-G/2", "G/2"\n.Zrange %s\n.Create\nEnd With\n'
          'Solid.Subtract "ant:RimO", "ant:RimI"' % (z, z))
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port",
      'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
      '.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "xf-(ro+tsh)", "xf+(ro+tsh)"\n.Yrange "-(ro+tsh)", "ro+tsh"\n'
      '.Zrange "-Lcx", "-Lcx"\n.Create\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    mon = ""
    for f in ff_freqs:
        mon += ('With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n'
                '.Create\nEnd With\n' % (ff_name(f), f))
    H("farfield monitors", mon)
    if probes:
        pr = ""
        for th, ph in PROBES:
            pr += ('With Probe\n.Reset\n.AutoLabel 1\n.Field "efarfield"\n'
                   '.SetCoordinateSystemType "Spherical"\n.SetPosition1 "%g"\n.SetPosition2 "%g"\n'
                   '.SetPosition3 "100000"\n.Orientation "All"\n.Origin "zero"\n.Create\nEnd With\n'
                   % (th, ph))
        H("farfield probes", pr)
    H("mesh",
      'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
      '.Set "WavelengthRefinementSameAsNear", "1"\n'
      '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
      '.Set "RatioLimitGeometry", "%d"\n.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\n'
      'End With' % (mesh["nwl"], mesh["nwl"], mesh["nbox"], mesh["ratio"]))
    H("solver",
      'ChangeSolverType "HF Time Domain"\n'
      'With Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.StimulationPort "1"\n'
      '.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.CalculateModesOnly "False"\n'
      '.SParaSymmetry "False"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\n'
      'End With')


def solve(prj, logf=None, timeout=5400):
    t0 = time.time()
    f = ROOT / ("_solver_%d.txt" % os.getpid())
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = Solver.Start\n'
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n  Close #h\nEnd Sub\n' % f,
        timeout=timeout)
    txt = f.read_text(errors="replace").strip()
    return txt, time.time() - t0


# ------------------------------------------------------------ выгрузка
def grid_points():
    """Сетка для метрик: theta 0..90 шаг 5, phi 0..355 шаг 5; сечения для ширины ДН:
    phi = 0/45/90/135 и +180, theta 0..90 шаг 1."""
    pts = [(t, p) for t in range(0, 91, 5) for p in range(0, 360, 5)]
    ng = len(pts)
    for p in (0, 45, 90, 135, 180, 225, 270, 315):
        pts += [(t, p) for t in range(0, 91, 1)]
    return pts, ng


def export_ff(prj, workdir, freqs=FF_FREQS, pts=None):
    """Комплексные E_theta/E_phi (режим efield) + круговые компоненты CST +
    калибровка по реализованному усилению в зените + КПД."""
    if pts is None:
        pts, _ = grid_points()
    workdir = Path(workdir)
    out = {}
    for f in freqs:
        addpts = "\n".join('  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g'
                           % (t, p, f) for t, p in pts)
        fn = workdir / ("ff_%s.txt" % ff_name(f))
        cf = workdir / ("cal_%s.txt" % ff_name(f))
        code = ('  SelectTreeItem "Farfields\\%s [1]"\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plot\n'
                '%s\n'
                '  FarfieldPlot.CalculateList ""\n'
                '  Dim a, b, c, e, l, r, q, i As Long, h As Integer\n'
                '  a = FarfieldPlot.GetList("Spherical linear theta re")\n'
                '  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
                '  c = FarfieldPlot.GetList("Spherical linear phi re")\n'
                '  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
                '  l = FarfieldPlot.GetList("Spherical circular left abs")\n'
                '  r = FarfieldPlot.GetList("Spherical circular right abs")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i) & " " & l(i) & " " & r(i)\n  Next i\n  Close #h\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n'
                '  Dim g As Double, ar As Double\n'
                '  g = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  Print #h, "grz=" & g\n'
                '  Print #h, "rad=" & FarfieldPlot.GetRadiationEfficiency\n'
                '  Print #h, "tot=" & FarfieldPlot.GetTotalEfficiency\n'
                '  Close #h' % (ff_name(f), addpts, fn, cf))
        prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=1800)
        arr = np.array([[float(x.replace(",", ".")) for x in line.split()] for line in open(fn)])
        cal = {}
        for line in open(cf):
            k, v = line.strip().split("=")
            cal[k] = float(v.replace(",", "."))
        out[f] = dict(Et=arr[:, 0] + 1j * arr[:, 1], Ep=arr[:, 2] + 1j * arr[:, 3],
                      cstL=arr[:, 4], cstR=arr[:, 5], **cal)
    return out


def read_1d(prj_path):
    """S11 (комплекс) и спектры зондов дальнего поля из результатов."""
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    items = m3.get_tree_items()

    def get(tp):
        it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
        return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])

    f, s11 = get("1D Results\\S-Parameters\\S1,1")
    res = dict(f=f, s11=s11)
    prb = {}
    for tp in items:
        if tp.startswith("1D Results\\Probes") and "arfield" in tp and "Probe Signals" not in tp:
            try:
                x, y = get(tp)
                prb[tp] = (x, y)
            except Exception:
                pass
    res["probes"] = prb
    zl = [tp for tp in items if "Line Impedance" in tp or "Port Impedance" in tp]
    for tp in zl:
        try:
            x, y = get(tp)
            res.setdefault("zline", {})[tp] = float(np.real(y[len(y) // 2]))
        except Exception:
            pass
    res["tree"] = [tp for tp in items if tp.startswith("1D Results")]
    return res


# ------------------------------------------------------------ метрики
def circ(Et, Ep):
    ER = (Et + 1j * Ep) / np.sqrt(2)
    EL = (Et - 1j * Ep) / np.sqrt(2)
    return ER, EL


def ellip(Et, Ep):
    ER, EL = circ(Et, Ep)
    a, b = np.abs(ER), np.abs(EL)
    return (a - b) / (a + b + 1e-30)


def hpbw_cut(th_full, g):
    """Ширина по уровню -3 дБ (от максимума сечения) по сечению theta -90..90."""
    gd = 10 * np.log10(np.maximum(g, 1e-12))
    im = int(np.argmax(gd))
    lvl = gd[im] - 3.0
    # влево
    left = th_full[0]
    for i in range(im, 0, -1):
        if gd[i - 1] < lvl:
            t1, t2, g1, g2 = th_full[i - 1], th_full[i], gd[i - 1], gd[i]
            left = t1 + (lvl - g1) * (t2 - t1) / (g2 - g1)
            break
    right = th_full[-1]
    for i in range(im, len(gd) - 1):
        if gd[i + 1] < lvl:
            t1, t2, g1, g2 = th_full[i], th_full[i + 1], gd[i], gd[i + 1]
            right = t1 + (lvl - g1) * (t2 - t1) / (g2 - g1)
            break
    return float(right - left), float(th_full[im])


def metrics(res, ff, pts, ng, band=BAND, check=CHECK_FREQS):
    f, s11 = res["f"], res["s11"]
    m = {}
    g = np.abs(s11)
    vswr = (1 + g) / (1 - g)
    sel = (f >= band[0] - 1e-9) & (f <= band[1] + 1e-9)
    m["vswr_max"] = float(vswr[sel].max())
    m["vswr_at"] = {("%.3f" % fc): float(np.interp(fc, f, vswr)) for fc in check}
    # полоса КСВН <= 1.4 вокруг центра
    ok = vswr <= 1.4
    m["f_vswr_min"] = float(f[np.argmin(vswr)])
    th = np.array([t for t, _ in pts], float)
    ph = np.array([p for _, p in pts], float)
    cone = (np.arange(len(pts)) < ng) & (th <= 45.001)
    m["ell_min_cone"] = {}
    m["ell_broadside"] = {}
    m["worst_dir"] = {}
    m["hpbw"] = {}
    m["grhcp_bs_dbi"] = {}
    m["eff_tot"] = {}
    m["cst_check_bs"] = {}
    for fr, d in ff.items():
        Et, Ep = d["Et"], d["Ep"]
        r = ellip(Et, Ep)
        rc = np.where(cone, r, np.inf)
        k = int(np.argmin(rc))
        m["ell_min_cone"]["%.3f" % fr] = float(rc[k])
        m["worst_dir"]["%.3f" % fr] = (float(th[k]), float(ph[k]))
        k0 = 0
        m["ell_broadside"]["%.3f" % fr] = float(r[k0])
        ER, EL = circ(Et, Ep)
        e2 = np.abs(Et) ** 2 + np.abs(Ep) ** 2
        cal = d["grz"] / e2[k0]
        GR = cal * np.abs(ER) ** 2
        m["grhcp_bs_dbi"]["%.3f" % fr] = float(10 * np.log10(GR[k0]))
        m["eff_tot"]["%.3f" % fr] = d.get("tot")
        # сверка с круговыми компонентами CST в зените: какая из CST (left/right) совпадает с нашей E_R
        m["cst_check_bs"]["%.3f" % fr] = dict(ER=float(abs(ER[k0])), EL=float(abs(EL[k0])),
                                             cstR=float(d["cstR"][k0]), cstL=float(d["cstL"][k0]))
        bw = {}
        for p0 in (0, 45, 90, 135):
            i1 = [i for i in range(ng, len(pts)) if pts[i][1] == p0]
            i2 = [i for i in range(ng, len(pts)) if pts[i][1] == p0 + 180]
            tfull = np.concatenate([-th[i2][::-1], th[i1][1:]])
            gfull = np.concatenate([GR[i2][::-1], GR[i1][1:]])
            bw[p0] = hpbw_cut(tfull, gfull)[0]
        m["hpbw"]["%.3f" % fr] = bw
    chk = [("%.3f" % c) for c in check if ("%.3f" % c) in m["ell_min_cone"]]
    m["ell_min"] = float(min(m["ell_min_cone"][c] for c in chk))
    m["ell_bs_min"] = float(min(m["ell_broadside"][c] for c in chk))
    return m


def probe_curves(res):
    """Широкополосная эллиптичность по зондам: {(theta,phi): (f, r)}."""
    import re
    groups = {}
    for tp, (x, y) in res.get("probes", {}).items():
        mm = re.search(r"\(\s*([-\d.eE+]+)\s+([-\d.eE+]+)\s+([-\d.eE+]+)\s*\)\s*\((\w+)\)", tp)
        if not mm:
            continue
        key = (float(mm.group(1)), float(mm.group(2)))
        groups.setdefault(key, {})[mm.group(4).lower()] = (x, y)
    out = {}
    for key, d in groups.items():
        if "theta" in d and "phi" in d:
            x = d["theta"][0]
            out[key] = (x, ellip(d["theta"][1], d["phi"][1]))
    return out


# ------------------------------------------------------------ один вариант целиком
def run_design(de, P, tag, mesh=MESH_COARSE, probes=True, ff_freqs=FF_FREQS, keep=True, log=print):
    """Новая модель с нуля -> расчёт -> выгрузка -> метрики. Возвращает dict."""
    d = ROOT / "runs" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    prj_path = d / (tag + ".cst")
    full = dict(DEFAULT)
    full.update(P)
    prj = de.new_mws()
    try:
        prj.save(str(prj_path), allow_overwrite=True)
        build(prj, full, mesh=mesh, probes=probes, ff_freqs=ff_freqs)
        prj.save()
        st, dt = solve(prj)
        log("  %s: решатель %s за %.1f мин" % (tag, st, dt / 60))
        prj.save()
        res = read_1d(prj_path)
        pts, ng = grid_points()
        ff = export_ff(prj, d, freqs=ff_freqs, pts=pts)
        m = metrics(res, ff, pts, ng)
        m["solver"] = st
        m["t_min"] = dt / 60
        m["params"] = full
        m["mesh"] = mesh
        m["zline"] = res.get("zline")
        pc = probe_curves(res)
        np.savez(d / "data.npz", f=res["f"], s11=res["s11"],
                 theta=np.array([t for t, _ in pts]), phi=np.array([p for _, p in pts]), ng=ng,
                 ff_freqs=np.array(list(ff.keys())),
                 Et=np.array([ff[k]["Et"] for k in ff]), Ep=np.array([ff[k]["Ep"] for k in ff]),
                 cstL=np.array([ff[k]["cstL"] for k in ff]), cstR=np.array([ff[k]["cstR"] for k in ff]),
                 grz=np.array([ff[k]["grz"] for k in ff]), tot=np.array([ff[k].get("tot", np.nan) for k in ff]),
                 **{"probe_%g_%g_f" % k: v[0] for k, v in pc.items()},
                 **{"probe_%g_%g_r" % k: v[1] for k, v in pc.items()})
        m["probe_keys"] = [list(k) for k in pc.keys()]
        m["tree"] = res["tree"]
        (d / "metrics.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
        return m
    finally:
        try:
            prj.save()
        except Exception:
            pass
        try:
            prj.close()
        except Exception:
            pass
        if not keep:
            shutil.rmtree(d / tag, ignore_errors=True)


def start_de():
    import atexit
    import cst.interface as ci
    import os
    if not os.environ.get("PATCH_KEEP_LOK"):     # параллельный запуск: чужие .lok своей папки не трогать
        for lok in ROOT.rglob("*.lok"):
            try:
                lok.unlink()
            except Exception:
                pass
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    pid = de.pid()
    (ROOT / "_my_cst_pid.txt").write_text(str(pid))
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de


def summary_line(tag, m):
    e = m["ell_min_cone"]
    b = m["ell_broadside"]
    return ("%s: VSWR<=%.3f (fmin %.3f) | ell_bs %s | ell_cone %s | HPBW@2.45 %s | G_R %s | eff %s" % (
        tag, m["vswr_max"], m["f_vswr_min"],
        " ".join("%.2f" % b[k] for k in sorted(b)),
        " ".join("%.2f" % e[k] for k in sorted(e)),
        m["hpbw"].get("2.450"),
        " ".join("%.1f" % v for k, v in sorted(m["grhcp_bs_dbi"].items())),
        " ".join("%.2f" % (v or 0) for k, v in sorted(m["eff_tot"].items()))))
