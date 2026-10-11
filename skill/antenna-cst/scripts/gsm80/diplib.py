# -*- coding: utf-8 -*-
"""Печатный двухдиапазонный диполь на одной плате (по схеме заказчика), 880-960 / 1710-1880 МГц.
Плата FR4 в плоскости x-y (длина по x), медь сверху z = 0..t_cu, FR4 z = -t_sub..0.
  x = 0 .. Lg    - земля (кабель паяется к торцу x = 0), копланарная щель под центральной полосой;
  вибраторы 3/4 - полосы земляной стороны вдоль краёв платы: x = Lg .. Lg+L18g, ширина wa;
  центральная полоса w_c от x = 0 до площадки LC-контура x = x_t (сигнальное плечо 1800);
  LC-контур     - параллельные L и C между площадками x_t и x_t+d_t;
  за контуром   - полоса 900 шириной w9 до правого конца, от него согнутые вибраторы 1/2
                  назад вдоль краёв на длину L9f, ширина wa.
Питание - сосредоточенный порт 50 Ом через копланарный зазор у торца x = 0."""
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\gsm80\dip")
ROOT.mkdir(exist_ok=True)

DEFAULT = dict(
    Lb=100.0, Wb=40.0, t_sub=1.0, t_cu=0.035, eps=4.5, tand=0.022,
    w_c=1.8, g=0.5,                 # центральная полоса и копланарный зазор (~50 Ом на FR4 1,0)
    Lg=30.0,                        # длина земли
    wa=4.0, L18g=22.0,              # вибраторы 3/4 (земляная сторона 1800)
    x_t=52.0, d_t=1.5, pad=1.5,     # LC-контур: положение, зазор между площадками, размер площадки
    Lt=6.8, Ct=1.2,                 # номиналы L (нГн) и C (пФ)
    w9=6.0, L9f=36.0,               # полоса 900 и согнутые вибраторы 1/2
    ptrap=0.0, nf=6.0, f_w=0.4, f_s=0.3, f_l=3.0, nm=6.0, m_w=0.4, m_a=6.0, m_g=0.5,  # печатный LC
    fmin=0.6, fmax=2.6,
)
BANDS = ((0.880, 0.960), (1.710, 1.880))
MESH = dict(nwl=24, nbox=20, ratio=30)


def build(prj, P, mesh=MESH):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items()]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "1.5"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.85","0.80","0.35"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    H("board", 'With Brick\n.Reset\n.Name "Board"\n.Component "ant"\n.Material "FR4"\n'
               '.Xrange "0", "Lb"\n.Yrange "-Wb/2", "Wb/2"\n.Zrange "-t_sub", "0"\n.Create\nEnd With')

    def cu(name, x1, x2, y1, y2):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "0", "t_cu"\n.Create\nEnd With'
                % (name, x1, x2, y1, y2))

    s2 = "(w_c/2+g)"
    H("ground", "\n".join([
        cu("GndT", "0", "Lg", s2, "Wb/2"),
        cu("GndB", "0", "Lg", "-Wb/2", "-" + s2),
        cu("A3", "Lg", "Lg+L18g", "Wb/2-wa", "Wb/2"),
        cu("A4", "Lg", "Lg+L18g", "-Wb/2", "-(Wb/2-wa)"),
        'Solid.Add "ant:GndT", "ant:A3"', 'Solid.Add "ant:GndB", "ant:A4"']))
    # центральная полоса до площадки контура; вторая площадка и полоса 900 с согнутыми вибраторами
    H("signal", "\n".join([
        cu("Line", "0", "x_t", "-w_c/2", "w_c/2"),
        cu("PadA", "x_t-pad", "x_t", "-pad", "pad"),
        cu("PadB", "x_t+d_t", "x_t+d_t+pad", "-pad", "pad"),
        cu("S9", "x_t+d_t+pad", "Lb", "-w9/2", "w9/2"),
        cu("E9", "Lb-wa", "Lb", "-Wb/2", "Wb/2"),
        cu("F1", "Lb-L9f", "Lb", "Wb/2-wa", "Wb/2"),
        cu("F2", "Lb-L9f", "Lb", "-Wb/2", "-(Wb/2-wa)"),
        'Solid.Add "ant:Line", "ant:PadA"',
        'Solid.Add "ant:PadB", "ant:S9"', 'Solid.Add "ant:PadB", "ant:E9"',
        'Solid.Add "ant:PadB", "ant:F1"', 'Solid.Add "ant:PadB", "ant:F2"']))
    if float(P.get("ptrap", 0)) == 2:
        # как на схеме заказчика: меандр в разрыве центральной полосы (L), ёмкость - на соседние полосы земли
        ns = int(P.get("nm", 6))
        xt, mw, ma, dtt = float(P["x_t"]), float(P["m_w"]), float(P["m_a"]), float(P["d_t"])
        pitch = (dtt - mw) / (ns - 1)
        parts, adds = [], []
        for k in range(ns):
            xk = xt + k * pitch
            parts.append(cu("MS%d" % k, "%g" % xk, "%g" % (xk + mw), "%g" % (-ma / 2), "%g" % (ma / 2)))
            adds.append('Solid.Add "ant:Line", "ant:MS%d"' % k)
            if k < ns - 1:
                yc = ma / 2 - mw if k % 2 == 0 else -ma / 2
                parts.append(cu("MC%d" % k, "%g" % xk, "%g" % (xk + pitch + mw), "%g" % yc, "%g" % (yc + mw)))
                adds.append('Solid.Add "ant:Line", "ant:MC%d"' % k)
        H("inline meander", "\n".join(parts + adds))
    if float(P.get("ptrap", 0)) == 1:
        # ПЕЧАТНЫЙ LC-контур: встречно-штыревой C в разрыве полосы + меандр L в обход (над разрывом)
        nf, ns = int(P.get("nf", 6)), int(P.get("nm", 6))
        fw, fs, fl = float(P["f_w"]), float(P["f_s"]), float(P["f_l"])
        ph = nf * (fw + fs) / 2.0                      # полувысота площадок = высота гребёнки
        xt, px, mw, ma, mg = float(P["x_t"]), float(P["pad"]), float(P["m_w"]), float(P["m_a"]), float(P["m_g"])
        dt = fl + fs
        xa0, xb0 = xt, xt + dt                        # края площадок A (PadA, слева) и B (PadB, справа)
        parts, adds = [], []
        for i in range(nf):
            y1 = -ph + fs / 2 + i * (fw + fs)
            if i % 2 == 0:
                parts.append(cu("CF%d" % i, "%g" % xa0, "%g" % (xa0 + fl), "%g" % y1, "%g" % (y1 + fw)))
                adds.append('Solid.Add "ant:Line", "ant:CF%d"' % i)
            else:
                parts.append(cu("CF%d" % i, "%g" % (xb0 - fl), "%g" % xb0, "%g" % y1, "%g" % (y1 + fw)))
                adds.append('Solid.Add "ant:PadB", "ant:CF%d"' % i)
        xs, xe = xa0 - px, xb0 + px - mw
        pitch = (xe - xs) / (ns - 1)
        y0 = ph + mg
        for k in range(ns):
            xk = xs + k * pitch
            yb = ph if k in (0, ns - 1) else y0
            parts.append(cu("MS%d" % k, "%g" % xk, "%g" % (xk + mw), "%g" % yb, "%g" % (y0 + ma)))
            adds.append('Solid.Add "ant:Line", "ant:MS%d"' % k)
            if k < ns - 1:
                yc = y0 + ma - mw if k % 2 == 0 else y0
                parts.append(cu("MC%d" % k, "%g" % xk, "%g" % (xk + pitch + mw), "%g" % yc, "%g" % (yc + mw)))
                adds.append('Solid.Add "ant:Line", "ant:MC%d"' % k)
        H("printed trap", "\n".join(parts + adds))
    # LC-контур: параллельные L и C между площадками (две SMD 0603)
    for nm, lval, cval, yy in ((() if float(P.get("ptrap", 0)) > 0 else
                                (("Ltrap", "Lt", "0", "0.6"), ("Ctrap", "0", "Ct", "-0.6")))):
        H("lumped " + nm,
          'With LumpedElement\n.Reset\n.SetName "%s"\n.SetType "RLCSerial"\n.SetR "0"\n.SetL "%s*1e-9"\n.SetC "%s*1e-12"\n'
          '.SetGs "0"\n.SetI0 "1e-14"\n.SetT "300"\n.SetMonitor "False"\n.SetRadius "0.0"\n'
          '.SetP1 "False", "x_t", "%s", "t_cu"\n.SetP2 "False", "x_t+d_t", "%s", "t_cu"\n'
          '.SetInvert "False"\n.Wire ""\n.Position "end1"\n.Create\nEnd With' % (nm, lval, cval, yy, yy))
    # порт: от земли к центральной полосе через зазор у торца
    H("port",
      'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "feed"\n'
      '.Impedance "50"\n.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
      '.SetP1 "False", "0", "w_c/2+g", "t_cu"\n.SetP2 "False", "0", "w_c/2", "t_cu"\n'
      '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
      '.Wire ""\n.Position "end1"\n.Create\nEnd With')
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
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
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
      '.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


COPY = dict(
    Lb=100.0, Wb=14.3, t_sub=1.0, t_cu=0.035, eps=4.5, tand=0.022,
    w_c=0.4,                      # центральная линия (тонкая, до вибраторов)
    yi1=2.1, yi2=3.6, x_r=11.5,   # внутренние полосы земли у кабеля (|y| от yi1 до yi2), до x_r, затем подъём к краю
    we=0.9, Lge=50.0,              # краевые полосы земли (ширина we) до x = Lge
    xb3=24.75, wb3=5.25, gb3=0.5,   # перемычки-вибраторы 3/4: x от xb3 шириной wb3, до центральной линии остаётся gb3
    x_t=32.0, d_t=21.5, nm=9.0, m_w=1.2, m_a=10.0,   # меандр LC: начало, длина, число штрихов, дорожка, размах
    w9=4.8, L9f=32.0, wf=1.0,     # полоса 900, согнутые вибраторы 1/2 (длина, ширина)
    rounded=1.0, nl=7.0, ws=2.0, L_tip=10.6, xcl=10.15, rcl=1.9,        # прорезь, круглый вырез вокруг её конца
    by2=3.8, rlob=4.6,                                                   # земляные тела: полоса до |y|=by2 + лепесток радиуса rlob
    iy1=1.45, iy2=2.42, xe0=11.75, w_c2=0.9,                              # внутренние полосы, начало краевых, линия после вибраторов
    fmin=0.6, fmax=2.6,
)


def build_copy(prj, P, mesh=MESH):
    """Топология точно по схеме заказчика (одна плата, своя земля)."""
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items()]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "1.5"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.85","0.80","0.35"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    H("board", 'With Brick\n.Reset\n.Name "Board"\n.Component "ant"\n.Material "FR4"\n'
               '.Xrange "0", "Lb"\n.Yrange "-Wb/2", "Wb/2"\n.Zrange "-t_sub", "0"\n.Create\nEnd With')

    def cu(name, x1, x2, y1, y2):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "0", "t_cu"\n.Create\nEnd With'
                % (name, x1, x2, y1, y2))

    if float(P.get("rounded", 0)) > 0:
        build_round(H, P, cu)
        finish(H, mesh)
        if float(P.get("trap2p", 0)) > 0:
            H("solver 2p", 'With Solver\n.StimulationPort "All"\nEnd With')
        return
    g = []
    for s, nm in ((1, "T"), (-1, "B")):
        yy = lambda a, b: ("%s" % a, "%s" % b) if s > 0 else ("-(%s)" % b, "-(%s)" % a)
        g += [cu("GI" + nm, "0", "x_r", *yy("yi1", "yi2")),                       # внутренняя полоса у кабеля
              cu("GR" + nm, "x_r-we", "x_r", *yy("yi1", "Wb/2")),                  # подъём к краю
              cu("GE" + nm, "x_r-we", "Lge", *yy("Wb/2-we", "Wb/2")),             # краевая полоса
              cu("V3" + nm, "xb3", "xb3+wb3", *yy("w_c/2+gb3", "Wb/2")),          # перемычка-вибратор 3/4
              cu("F9" + nm, "Lb-L9f", "Lb", *yy("Wb/2-wf", "Wb/2")),              # согнутый вибратор 1/2
              cu("E9" + nm, "Lb-wf", "Lb", *yy("w9/2", "Wb/2"))]                  # соединение на торце
    g += ['Solid.Add "ant:GI%s", "ant:%s%s"' % (n, p, n) for n in "TB" for p in ("GR", "GE", "V3")]
    g += ['Solid.Add "ant:F9%s", "ant:E9%s"' % (n, n) for n in "TB"]
    H("ground and arms", "\n".join(g))
    # центральная линия, меандр LC, полоса 900
    ns = int(P["nm"])
    xt, mw, ma, dtt = float(P["x_t"]), float(P["m_w"]), float(P["m_a"]), float(P["d_t"])
    pitch = (dtt - mw) / (ns - 1)
    s = [cu("Line", "0", "x_t", "-w_c/2", "w_c/2"), cu("S9", "x_t+d_t", "Lb", "-w9/2", "w9/2")]
    adds = []
    for k in range(ns):
        xk = xt + k * pitch
        s.append(cu("MS%d" % k, "%g" % xk, "%g" % (xk + mw), "%g" % (-ma / 2), "%g" % (ma / 2)))
        adds.append('Solid.Add "ant:Line", "ant:MS%d"' % k)
        if k < ns - 1:
            yc = ma / 2 - mw if k % 2 == 0 else -ma / 2
            s.append(cu("MC%d" % k, "%g" % xk, "%g" % (xk + pitch + mw), "%g" % yc, "%g" % (yc + mw)))
            adds.append('Solid.Add "ant:Line", "ant:MC%d"' % k)
    adds += ['Solid.Add "ant:Line", "ant:S9"', 'Solid.Add "ant:Line", "ant:F9T"', 'Solid.Add "ant:Line", "ant:F9B"']
    H("signal", "\n".join(s + adds))
    # кабель к торцу: оплётка на внутреннюю полосу земли, жила на центральную линию
    H("port",
      'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "feed"\n'
      '.Impedance "50"\n.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
      '.SetP1 "False", "0", "yi1", "t_cu"\n.SetP2 "False", "0", "w_c/2", "t_cu"\n'
      '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
      '.Wire ""\n.Position "end1"\n.Create\nEnd With')
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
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
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
      '.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


def poly(name, pts):
    """Медный многоугольник (числовые точки) в плоскости платы, толщина t_cu."""
    s = ('With Extrude\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n.Mode "Pointlist"\n'
         '.Height "t_cu"\n.Twist "0"\n.Taper "0"\n.Origin "0", "0", "0"\n'
         '.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n' % name)
    s += '.Point "%.4f", "%.4f"\n' % pts[0]
    for x, y in pts[1:]:
        s += '.LineTo "%.4f", "%.4f"\n' % (x, y)
    return s + '.Create\nEnd With'


def half_ring(name, cx, cy, rc, w, up, n=16):
    a = np.linspace(0, np.pi, n) if up else np.linspace(np.pi, 2 * np.pi, n)
    ro, ri = rc + w / 2, rc - w / 2
    pts = [(cx + ro * np.cos(t), cy + ro * np.sin(t)) for t in a] + [(cx + ri * np.cos(t), cy + ri * np.sin(t)) for t in a[::-1]]
    return poly(name, pts)


def arc_ring(name, cx, cy, rc, w, a0, a1, n=12):
    """Дуга-дорожка ширины w по окружности радиуса rc от угла a0 до a1."""
    a = np.linspace(a0, a1, n)
    ro, ri = rc + w / 2, rc - w / 2
    return poly(name, [(cx + ro * np.cos(t), cy + ro * np.sin(t)) for t in a] + [(cx + ri * np.cos(t), cy + ri * np.sin(t)) for t in a[::-1]])


def rrect(name, x1, x2, y1, y2, r, n=6):
    """Прямоугольник со скруглёнными углами (радиус r)."""
    pts = []
    for cx, cy, a0 in ((x2 - r, y1 + r, -np.pi / 2), (x2 - r, y2 - r, 0), (x1 + r, y2 - r, np.pi / 2), (x1 + r, y1 + r, np.pi)):
        for t in np.linspace(a0, a0 + np.pi / 2, n):
            pts.append((cx + r * np.cos(t), cy + r * np.sin(t)))
    return poly(name, pts)


def fillet_poly(name, V, n=8):
    """Многоугольник по вершинам (x, y, r): угол с r>0 скругляется дугой радиуса r."""
    pts, N = [], len(V)
    for i, (bx, by, r) in enumerate(V):
        B = np.array([bx, by])
        if r <= 0:
            pts.append((bx, by)); continue
        A, C = np.array(V[i - 1][:2]), np.array(V[(i + 1) % N][:2])
        u, v = (A - B) / np.linalg.norm(A - B), (C - B) / np.linalg.norm(C - B)
        th = np.arccos(np.clip(u @ v, -1, 1))
        t = r / np.tan(th / 2)
        bis = (u + v) / np.linalg.norm(u + v)
        O = B + bis * r / np.sin(th / 2)
        T1, T2 = B + u * t, B + v * t
        a1, a2 = np.arctan2(*(T1 - O)[::-1]), np.arctan2(*(T2 - O)[::-1])
        da = (a2 - a1 + np.pi) % (2 * np.pi) - np.pi
        for a in a1 + da * np.linspace(0, 1, n):
            pts.append((O[0] + r * np.cos(a), O[1] + r * np.sin(a)))
    return poly(name, pts)


def build_round(H, P, cu):
    """Копия схемы 1:1: прорезь под кабель, земляные тела с круглым вырезом вокруг конца прорези,
    внутренние полосы вдоль линии -> вибраторы 3/4 -> краевые полосы; меандр с полукруглыми перегибами."""
    f = lambda k: float(P[k])
    # прорезь под кабель в плате со скруглённым концом
    H("cable slot",
      'With Brick\n.Reset\n.Name "SlotB"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange "0", "L_tip-ws/2"\n.Yrange "-ws/2", "ws/2"\n.Zrange "-t_sub", "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "SlotC"\n.Component "ant"\n.Material "FR4"\n'
      '.OuterRadius "ws/2"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-t_sub", "0"\n'
      '.Xcenter "L_tip-ws/2"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:Board", "ant:SlotB"\nSolid.Subtract "ant:Board", "ant:SlotC"')
    g = []
    for sg, nm in ((1, "T"), (-1, "B")):
        yy = lambda a, b: (a, b) if sg > 0 else ("-(%s)" % b, "-(%s)" % a)
        yn = lambda a, b: (a, b) if sg > 0 else (-b, -a)
        c, R, rc, w2, i1, i2, b2 = f("xcl"), f("rlob"), f("rcl"), f("ws") / 2, f("iy1"), f("iy2"), f("by2")
        xs = c + np.sqrt(R ** 2 - i2 ** 2)
        ta, tb = np.arctan2(w2, -np.sqrt(rc ** 2 - w2 ** 2)), np.arctan2(i1, np.sqrt(rc ** 2 - i1 ** 2))
        pa, pb = np.arcsin(i2 / R), np.pi - np.arcsin(b2 / R)
        pts = [(0, w2)] + [(c + rc * np.cos(t), rc * np.sin(t)) for t in np.linspace(ta, tb, 24)]
        pts += [(xs + 0.3, i1), (xs + 0.3, i2)] + [(c + R * np.cos(t), R * np.sin(t)) for t in np.linspace(pa, pb, 40)]
        pts += [(0, b2)]
        V = [(x, y, 0) for x, y in pts]
        g += [fillet_poly("Body" + nm, [(x, sg * y, r) for x, y, r in V]),                     # земляное тело: полоса + круглый лепесток вокруг выреза
              cu("IS" + nm, "%g" % (xs - 0.3), "xb3+0.1", *yy("iy1", "iy2")),                         # внутренняя полоса
              cu("V3" + nm, "xb3", "xb3+wb3", *yy("iy1", "Wc/2")),                            # вибратор 3/4 (до края узкого ядра)
              cu("GE" + nm, "xe0", "Lge", *yy("Wc/2-we", "Wc/2")),                            # краевая полоса ядра
              cu("F9" + nm, "Lb-L9f", "Lb", *yy("Wb/2-wf", "Wb/2")),                          # согнутый вибратор 1/2
              cu("E9" + nm, "Lb-wf", "Lb", *yy("w9/2", "Wb/2"))]
        if float(P.get("one9", 0)) > 0 and sg < 0:      # one9: конец плеча 900 загнут только вверх (Z-диполь) — нижние куски внутри S9
            g[-2:] = [cu("F9B", "Lb-wf", "Lb", "-(w9/2)", "-(w9/2-0.2)"), cu("E9B", "Lb-wf", "Lb", "-(w9/2)", "-(w9/2-0.2)")]
        g += ['Solid.Add "ant:Body%s", "ant:%s%s"' % (nm, q, nm) for q in ("IS", "V3", "GE")]
        g += ['Solid.Add "ant:F9%s", "ant:E9%s"' % (nm, nm)]
        if float(P.get("Lgh", 0)) > 0 and not (float(P.get("oneG", 0)) > 0 and sg > 0):  # oneG: земля у разъёма только вниз (Z-диполь)
            g += [cu("GH" + nm, "0", "Lgh", *yy("by2-0.5", "Wgh/2")), 'Solid.Add "ant:Body%s", "ant:GH%s"' % (nm, nm)]
            if float(P.get("Lgb", 0)) > 0 and sg < 0:   # продолжение холодного плеча вдоль нижнего края («S»)
                g += [cu("GB", "0", "Lgb", "-(Wgh/2)", "-(Wgh/2-wgb)"), 'Solid.Add "ant:BodyB", "ant:GB"']
    H("ground and arms", "\n".join(g))
    # кабель в прорези: оплётка (заполняет прорезь до выреза) соединяет оба земляных тела; жила до начала линии
    H("cable",
      'With Brick\n.Reset\n.Name "Braid"\n.Component "ant"\n.Material "PEC"\n'
      '.Xrange "0", "xcl-rcl"\n.Yrange "-ws/2", "ws/2"\n.Zrange "-t_sub", "t_cu"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Core"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "0.45"\n.InnerRadius "0"\n.Axis "x"\n.Xrange "xcl-rcl+0.3", "L_tip+0.2"\n'
      '.Ycenter "0"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With')
    if float(P.get("Lcab", 0)) > 0:                    # кабель снаружи платы: оплётка как продолжение «холодного» плеча
        H("cable out",
          'With Cylinder\n.Reset\n.Name "CableOut"\n.Component "ant"\n.Material "PEC"\n'
          '.OuterRadius "ws/2"\n.InnerRadius "0"\n.Axis "x"\n.Xrange "-Lcab", "0.5"\n'
          '.Ycenter "0"\n.Zcenter "-t_sub/2"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Add "ant:Braid", "ant:CableOut"')
    if float(P.get("trap2p", 0)) > 0:                  # пробка L||C на 0402 в разрыве полосы: порт 2 (номиналы — в обработке)
        H("signal",
          "\n".join([cu("Line", "L_tip-0.1", "xb3+wb3", "-w_c/2", "w_c/2"),
                     cu("Line2", "xb3+wb3", "x_t", "-wl2/2", "wl2/2"),                     # к пробке
                     cu("Line3", "x_t+gt", "x9", "-wl2/2", "wl2/2"),                       # от пробки до широкой полосы
                     cu("S9", "x9", "Lb", "-w9/2", "w9/2"),
                     'Solid.Add "ant:Line", "ant:Line2"', 'Solid.Add "ant:Line3", "ant:S9"',
                     'Solid.Add "ant:Line3", "ant:F9T"', 'Solid.Add "ant:Line3", "ant:F9B"']))
        H("port1", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "feed"\n'
                   '.Impedance "50"\n.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
                   '.SetP1 "False", "xcl-rcl", "0", "0"\n.SetP2 "False", "xcl-rcl+0.3", "0", "0"\n'
                   '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
                   '.Wire ""\n.Position "end1"\n.Create\nEnd With')
        H("port2", 'With DiscretePort\n.Reset\n.PortNumber "2"\n.Type "SParameter"\n.Label "trap"\n'
                   '.Impedance "50"\n.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
                   '.SetP1 "False", "x_t", "0", "t_cu"\n.SetP2 "False", "x_t+gt", "0", "t_cu"\n'
                   '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
                   '.Wire ""\n.Position "end1"\n.Create\nEnd With')
        return
    # центральная линия (тонкая до вибраторов, шире после), меандр, полоса 900
    nl, mw, ma, xt, dtt = int(f("nl")), f("m_w"), f("m_a"), f("x_t"), f("d_t")
    rc = (dtt - mw) / (2 * (nl - 1))
    A = ma / 2 - rc - mw / 2
    xs = [xt + mw / 2 + 2 * rc * k for k in range(nl)]
    s = [cu("Line", "L_tip-0.1", "xb3+wb3", "-w_c/2", "w_c/2"),
         cu("Line2", "xb3+wb3", "%g" % (xs[0] - rc), "%g" % (-mw / 2), "%g" % (mw / 2)),   # ширина = дорожке меандра
         arc_ring("MQ", xs[0] - rc, rc, rc, mw, -np.pi / 2, 0.0),                           # плавный поворот в первый штрих
         cu("S9", "%g" % (xs[-1] - mw / 2), "Lb", "-w9/2", "w9/2")]
    adds = ['Solid.Add "ant:Line", "ant:Line2"', 'Solid.Add "ant:Line", "ant:MQ"']
    for k, xk in enumerate(xs):
        y1, y2 = (rc, A) if k == 0 else ((-A, 0.0) if k == nl - 1 else (-A, A))
        s.append(cu("ML%d" % k, "%g" % (xk - mw / 2), "%g" % (xk + mw / 2), "%g" % y1, "%g" % y2))
        adds.append('Solid.Add "ant:Line", "ant:ML%d"' % k)
        if k < nl - 1:
            up = (k % 2 == 0)
            s.append(half_ring("MA%d" % k, xk + rc, A if up else -A, rc, mw, up))
            adds.append('Solid.Add "ant:Line", "ant:MA%d"' % k)
    adds += ['Solid.Add "ant:Line", "ant:S9"', 'Solid.Add "ant:Line", "ant:F9T"', 'Solid.Add "ant:Line", "ant:F9B"']
    H("signal", "\n".join(s + adds))
    if float(P.get("mslot", 0)) > 0:                   # фрезерованные пазы в FR4 между штрихами меандра (меньше потерь и паразитной ёмкости)
        dl = f("mslot"); cut = []
        for k in range(nl - 1):
            x1, x2 = xs[k] + mw / 2 + dl, xs[k + 1] - mw / 2 - dl
            if x2 - x1 >= 0.8:
                cut.append('With Brick\n.Reset\n.Name "MSL%d"\n.Component "ant"\n.Material "FR4"\n'
                           '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "-t_sub", "0"\n.Create\nEnd With\n'
                           'Solid.Subtract "ant:Board", "ant:MSL%d"' % (k, x1, x2, -A, A, k))
        if cut:
            H("meander slots", "\n".join(cut))
    if float(P.get("b3L", 0)) > 0:                     # ветка B3 на нижнем слое, переход через отверстие с линии питания
        H("b3 branch",
          'With Cylinder\n.Reset\n.Name "ViaTop"\n.Component "ant"\n.Material "Cu"\n.OuterRadius "vpad"\n.InnerRadius "0"\n'
          '.Axis "z"\n.Zrange "0", "t_cu"\n.Xcenter "xv"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Add "ant:Line", "ant:ViaTop"\n'
          'With Cylinder\n.Reset\n.Name "Via"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "0.3"\n.InnerRadius "0"\n'
          '.Axis "z"\n.Zrange "-t_sub-t_cu", "t_cu"\n.Xcenter "xv"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
          'With Cylinder\n.Reset\n.Name "ViaBot"\n.Component "ant"\n.Material "Cu"\n.OuterRadius "vpad"\n.InnerRadius "0"\n'
          '.Axis "z"\n.Zrange "-t_sub-t_cu", "-t_sub"\n.Xcenter "xv"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
          'With Brick\n.Reset\n.Name "B3a"\n.Component "ant"\n.Material "Cu"\n'
          '.Xrange "xv-b3w/2", "xv+b3w/2"\n.Yrange "-b3L", "0"\n.Zrange "-t_sub-t_cu", "-t_sub"\n.Create\nEnd With\n'
          'Solid.Add "ant:ViaBot", "ant:B3a"' +
          ('\nWith Brick\n.Reset\n.Name "B3b"\n.Component "ant"\n.Material "Cu"\n'
           '.Xrange "xv-b3w/2", "xv+b3h"\n.Yrange "-b3L", "-b3L+b3w"\n.Zrange "-t_sub-t_cu", "-t_sub"\n.Create\nEnd With\n'
           'Solid.Add "ant:ViaBot", "ant:B3b"' if float(P.get("b3h", 0)) > 0 else ""))
    # порт на торце кабеля: от оплётки к жиле
    H("port",
      'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "feed"\n'
      '.Impedance "50"\n.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
      '.SetP1 "False", "xcl-rcl", "0", "0"\n.SetP2 "False", "xcl-rcl+0.3", "0", "0"\n'
      '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
      '.Wire ""\n.Position "end1"\n.Create\nEnd With')


def finish(H, mesh):
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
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
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
      '.StoreTDResultsInCache "False"\n.FullDeembedding "False"\n' +
      ('.NumberOfPulseWidths "%d"\n' % mesh["npw"] if mesh.get("npw") else '') +   # длительность расчёта (добротные структуры)
      'End With')


def solve(prj, timeout=3600):
    t0 = time.time()
    f = ROOT / ("_solver_%d.txt" % os.getpid())
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = Solver.Start\n'
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n  Close #h\nEnd Sub\n' % f,
        timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


DC_BLOCK = '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.MaximumNumberOfCPUDevices "2"
.RemoteCalculation "False"
.UseDistributedComputing "False"
.MaxNumberOfDistributedComputingPorts "64"
.DistributeMatrixCalculation "False"
.MPIParallelization "False"
.AutomaticMPI "False"
.HardwareAcceleration "False"
End With
UseDistributedComputingForParameters "True"
MaxNumberOfDistributedComputingParameters "64"
UseDistributedComputingMemorySetting "False"
MinDistributedComputingMemoryLimit "0"
UseDistributedComputingSharedDirectory "False"'''


def solve_dc(prj, path, timeout=2400):
    """Одна точка на кластере CST DC: параметрический перебор из одного варианта с распределением по узлам
    (несколько вариантов в одном переборе кластер теряет — см. память cst-dc-cluster)."""
    t0 = time.time()
    prj.model3d.add_to_history("distributed computing", DC_BLOCK)
    V = lambda c, t=600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
    V('  StoreParameter "ci", "1"\n  RebuildOnParametricChange False, False')
    prj.save()
    V('  With ParameterSweep\n    .SetSimulationType "Transient"\n    .UseDistributedComputing "True"\n'
      '    .DeleteAllSequences\n    .AddSequence "S"\n    .AddParameter_ArbitraryPoints "S", "ci", "1"\n  End With')
    V("  ParameterSweep.Start", timeout)
    prj.save()
    try:
        read_s11(path)
        return "ok=True dc", time.time() - t0
    except Exception as e:
        return "ok=False dc: нет результата (%s)" % repr(e)[:80], time.time() - t0


def read_s11(prj_path, ij="1,1"):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S" + ij
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


def metrics(f, s11):
    g = np.abs(s11)
    v = (1 + g) / (1 - np.minimum(g, 0.9999))
    out = {}
    for i, (a, b) in enumerate(BANDS):
        sel = (f >= a - 1e-9) & (f <= b + 1e-9)
        ge = np.interp([a, b], f, g)                    # края полосы могут не лежать на сетке частот
        ve = (1 + ge) / (1 - np.minimum(ge, 0.9999))
        out["vswr%d" % (i + 1)] = float(max(v[sel].max(), ve.max()))
        w = (f > a - 0.3) & (f < b + 0.3)
        out["fmin%d" % (i + 1)] = float(f[w][np.argmin(v[w])])
    return out


# ---------------- печатный рукавный диполь B8+B3 (2 слоя FR4, только медь), плата Lb x Wb ----------------
SLEEVE = dict(
    sleeve=1.0, Lb=125.0, Wb=60.0, t_sub=1.0, t_cu=0.035, eps=4.5, tand=0.022, ec=0.3,   # ec - отступ меди от края
    xf=60.0, g=2.0,                     # конец холодного плеча (точка питания) и зазор
    wcen=8.0, ws=3.0, Lsl=54.0,          # центральная полоса (земля линии), щели-дроссели: ширина, длина от края x=0
    tp=3.0, hp=3.0,                     # площадка питания горячего плеча: длина по x, полуширина
    L3=30.0, w3=5.0, s3=2.0,            # полоска B3: длина, ширина, зазор до пластины
    xn=8.0, wn=1.0, tn0=1.0, yn=26.0,   # шейка к пластине: отступ пластины от зазора, ширина, сдвиг, высота подъёма
    wm=1.9, vr=0.3,                     # микрополоска на нижнем слое и переходное отверстие
    Lcab=0.0, rcab=1.5,                 # кабель от SMA вдоль -x (проверка независимости от кабеля)
    sma=1.0, Lsma=8.0,                  # модель торцевого разъёма SMA с коаксиальным портом (0 - дискретный порт у края)
    ffmon=1.0,                          # мониторы дальнего поля -> КПД в полосах
    ehs=1.0, ecs=1.0, ehb=1.0, ecb=10.0,  # ширины прорезей/мостиков концевой нагрузки (используются при ehd/ecd > 0)
    fmin=0.6, fmax=2.4,
)
FF_SLEEVE = [0.88, 0.92, 0.96, 1.71, 1.795, 1.88]


def build_sleeve(prj, P, mesh=MESH):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items() if isinstance(v, (int, float))]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "1.5"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.85","0.80","0.35"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    H("board", 'With Brick\n.Reset\n.Name "Board"\n.Component "ant"\n.Material "FR4"\n'
               '.Xrange "0", "Lb"\n.Yrange "-Wb/2", "Wb/2"\n.Zrange "-t_sub", "0"\n.Create\nEnd With')

    def top(name, x1, x2, y1, y2):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "0", "t_cu"\n.Create\nEnd With' % (name, x1, x2, y1, y2))

    def bot(name, x1, x2, y1, y2):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "-t_sub-t_cu", "-t_sub"\n.Create\nEnd With' % (name, x1, x2, y1, y2))

    W2 = "(Wb/2-ec)"
    # раздельная ширина меди холодного плеча / пластины горячего плеча (0 — по ширине платы)
    W2c = "(Wcold/2-ec)" if float(P.get("Wcold", 0)) > 0 else W2
    W2h = "(Whot/2-ec)" if float(P.get("Whot", 0)) > 0 else W2
    # холодное плечо: центральная полоса + рукава, щели открыты к x=0, замкнуты перемычкой Lsl..xf
    c = [top("Cold", "0", "xf", "-wcen/2", "wcen/2"),
         top("SlvT", "0", "xf", "wcen/2+ws", W2c), top("SlvB", "0", "xf", "-" + W2c, "-(wcen/2+ws)"),
         top("Brg", "Lsl", "xf", "-" + W2c, W2c),
         'Solid.Add "ant:Cold", "ant:SlvT"', 'Solid.Add "ant:Cold", "ant:SlvB"', 'Solid.Add "ant:Cold", "ant:Brg"']
    if float(P.get("Lsn", 0)) > 0:
        # ступенчатые щели-дроссели: у открытого конца (x=0) щель сужена до wsn на длине Lsn (ёмкостная нагрузка стаба —
        # резонанс рукавов ниже при той же длине Lsl)
        c += [top("SlnT", "0", "Lsn", "wcen/2+wsn", "wcen/2+ws"), top("SlnB", "0", "Lsn", "-(wcen/2+ws)", "-(wcen/2+wsn)"),
              'Solid.Add "ant:Cold", "ant:SlnT"', 'Solid.Add "ant:Cold", "ant:SlnB"']
    if float(P.get("ecd", 0)) > 0:
        # концевая нагрузка холодного плеча: прорези от краёв на расстоянии ecd от торца SMA, центральный мостик ecb
        # (под ним проходит микрополоска — земля линии не разрывается)
        c += [top("EcT", "ecd", "ecd+ecs", "ecb/2", W2c + "+1"), top("EcB", "ecd", "ecd+ecs", "-" + W2c + "-1", "-ecb/2"),
              'Solid.Subtract "ant:Cold", "ant:EcT"', 'Solid.Subtract "ant:Cold", "ant:EcB"']
        if float(P.get("ecl", 0)) > 0:
            # Г-продолжение прорезей вдоль +x у мостика: щель-резонатор (открыта на краю платы) для второго резонанса B8
            c += [top("EcLT", "ecd", "ecd+ecs+ecl", "ecb/2", "ecb/2+ecs"), top("EcLB", "ecd", "ecd+ecs+ecl", "-ecb/2-ecs", "-ecb/2"),
                  'Solid.Subtract "ant:Cold", "ant:EcLT"', 'Solid.Subtract "ant:Cold", "ant:EcLB"']
    H("cold arm", "\n".join(c))
    # горячее плечо: площадка, полоска B3, пластина с вырезом под полоску, шейка (две Г-полоски вверх/вниз)
    x0 = "(xf+g)"
    h = [top("Pad", x0, x0 + "+tp", "-hp", "hp"),
         top("B3", x0, x0 + "+L3", "-w3/2", "w3/2"),
         top("Plate", x0 + "+xn", "Lb-ec", "-" + W2h, W2h),
         top("Cut", x0 + "+xn", x0 + "+L3+s3", "-(w3/2+s3)", "w3/2+s3"),
         'Solid.Subtract "ant:Plate", "ant:Cut"',
         top("NkT1", x0 + "+tn0", x0 + "+tn0+wn", "hp-0.5", "yn"), top("NkT2", x0 + "+tn0", x0 + "+xn+0.2", "yn-wn", "yn"),
         top("NkB1", x0 + "+tn0", x0 + "+tn0+wn", "-yn", "-(hp-0.5)"), top("NkB2", x0 + "+tn0", x0 + "+xn+0.2", "-yn", "-(yn-wn)"),
         'Solid.Add "ant:Pad", "ant:B3"', 'Solid.Add "ant:Pad", "ant:Plate"',
         'Solid.Add "ant:Pad", "ant:NkT1"', 'Solid.Add "ant:Pad", "ant:NkT2"', 'Solid.Add "ant:Pad", "ant:NkB1"', 'Solid.Add "ant:Pad", "ant:NkB2"']
    if float(P.get("ehd", 0)) > 0:
        # концевая нагрузка горячего плеча: пара поперечных прорезей от краёв на расстоянии ehd от дальнего конца,
        # мостик шириной ehb по центру — индуктивность между пластиной и концевой «шапкой»
        h += [top("EhT", "Lb-ec-ehd-ehs", "Lb-ec-ehd", "ehb/2", W2h + "+1"), top("EhB", "Lb-ec-ehd-ehs", "Lb-ec-ehd", "-" + W2h + "-1", "-ehb/2"),
              'Solid.Subtract "ant:Pad", "ant:EhT"', 'Solid.Subtract "ant:Pad", "ant:EhB"']
        if float(P.get("ehl", 0)) > 0:
            # Г-продолжение прорезей горячего плеча вдоль -x на расстоянии ehy от оси (щель-резонатор в пластине)
            h += [top("EhLT", "Lb-ec-ehd-ehs-ehl", "Lb-ec-ehd", "ehy", "ehy+ehs"), top("EhLB", "Lb-ec-ehd-ehs-ehl", "Lb-ec-ehd", "-ehy-ehs", "-ehy"),
                  'Solid.Subtract "ant:Pad", "ant:EhLT"', 'Solid.Subtract "ant:Pad", "ant:EhLB"']
    if float(P.get("skg", 0)) > 0:
        # «юбки» пластины у краёв платы: сужают зазор между плечами до skg при |y| > sky (ёмкостная нагрузка щели между плечами)
        h += [top("SkT", "xf+skg", x0 + "+xn+0.1", "sky", W2h), top("SkB", "xf+skg", x0 + "+xn+0.1", "-" + W2h, "-sky"),
              'Solid.Add "ant:Pad", "ant:SkT"', 'Solid.Add "ant:Pad", "ant:SkB"']
    if float(P.get("shw", 0)) > 0:
        # замыкающие полоски по краям платы: соединяют пластину горячего плеча с холодным (петлевая/свёрнутая структура —
        # параллельная индуктивность к ёмкостному зазору, второй резонанс); касаются холодного плеча по грани x=xf
        h += [top("ShT", "xf", x0 + "+xn+0.1", W2h + "-shw", W2h), top("ShB", "xf", x0 + "+xn+0.1", "-" + W2h, "-" + W2h + "+shw"),
              'Solid.Add "ant:Pad", "ant:ShT"', 'Solid.Add "ant:Pad", "ant:ShB"']
    H("hot arm", "\n".join(h))
    if float(P.get("pbL", 0)) > 0:
        # пассивные полоски на НИЖНЕМ слое под пластиной горячего плеча (симметрично по y): начало в x=xf-pbs под холодным
        # плечом, при pbs>0 замкнуты на него переходом (короткозамкнутый связанный резонатор для второго резонанса B8)
        pb = [bot("PbT", "xf-pbs", "xf-pbs+pbL", "pby-pbw/2", "pby+pbw/2"), bot("PbB", "xf-pbs", "xf-pbs+pbL", "-pby-pbw/2", "-pby+pbw/2")]
        if float(P.get("pbs", 0)) > 0:
            pb += ['With Cylinder\n.Reset\n.Name "PbV%s"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "vr"\n.InnerRadius "0"\n'
                   '.Axis "z"\n.Zrange "-t_sub-t_cu", "t_cu"\n.Xcenter "xf-pbs+vr+0.2"\n.Ycenter "%spby"\n.Segments "0"\n.Create\nEnd With'
                   % (n, sg) for n, sg in (("T", ""), ("B", "-"))]
        H("parasitic bottom strips", "\n".join(pb))
    # питание: микрополоска по нижнему слою под центральной полосой, переход на площадку горячего плеча
    secs = [(kL, kw) for kL, kw in (("Ltr", "wtr"), ("Ltr2", "wtr2"), ("Ltr3", "wtr3"), ("Ltr4", "wtr4"), ("Ltr5", "wtr5"), ("Ltr6", "wtr6")) if float(P.get(kL, 0)) > 0]
    if secs:                           # ступенчатая микрополоска: участки от перехода к SMA (1-й у перехода), дальше линия wm
        parts, end, start = [], x0 + "+tp/2+vr", x0 + "+tp/2"
        for i, (kL, kw) in enumerate(secs):
            start = start + "-" + kL
            parts.append(bot("LineT%d" % i if i else "LineT", start, end, "-%s/2" % kw, "%s/2" % kw))
            end = start
        line = (bot("Line", "0", end, "-wm/2", "wm/2") + "\n" + "\n".join(parts) +
                "".join('\nSolid.Add "ant:Line", "ant:%s"' % ("LineT%d" % i if i else "LineT") for i in range(len(secs))))
    else:
        line = bot("Line", "0", x0 + "+tp/2+vr", "-wm/2", "wm/2")
    H("feed",
      line + "\n" +
      'With Cylinder\n.Reset\n.Name "Via"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "vr"\n.InnerRadius "0"\n'
      '.Axis "z"\n.Zrange "-t_sub-t_cu", "t_cu"\n.Xcenter "' + x0 + '+tp/2"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With')
    if float(P.get("sbl", 0)) > 0:
        # шунтирующий короткозамкнутый шлейф на нижнем слое (параллельная L): от линии в точке x=stx поперёк в +y на sbl,
        # на конце переход на холодное плечо (верхний слой) — только над сплошной землёй холодного плеча
        Lx = float(P.get("sbx", 0)) > 0                  # Г-образный шлейф: второе колено вдоль -x на длину sbx
        H("shunt stub", bot("Stub", "stx-stw/2", "stx+stw/2", "0", "sbl+stw/2" if Lx else "sbl+0.45") + "\n" +
          ((bot("Stub2", "stx-stw/2-sbx", "stx+stw/2", "sbl-stw/2", "sbl+stw/2") + '\nSolid.Add "ant:Stub", "ant:Stub2"\n') if Lx else "") +
          'With Cylinder\n.Reset\n.Name "StubV"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "vr"\n.InnerRadius "0"\n'
          '.Axis "z"\n.Zrange "-t_sub-t_cu", "t_cu"\n.Xcenter "' + ("stx-sbx" if Lx else "stx") + '"\n.Ycenter "sbl"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Add "ant:Line", "ant:Stub"')
    if float(P.get("Lcab", 0)) > 0:
        H("cable", 'With Cylinder\n.Reset\n.Name "Cable"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "rcab"\n'
                   '.InnerRadius "0"\n.Axis "x"\n.Xrange "-Lcab", "-1"\n.Ycenter "0"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With\n'
                   'With Brick\n.Reset\n.Name "CabBrg"\n.Component "ant"\n.Material "PEC"\n'
                   '.Xrange "-1.5", "0.5"\n.Yrange "-rcab", "rcab"\n.Zrange "0", "rcab"\n.Create\nEnd With\n'
                   'Solid.Add "ant:Cable", "ant:CabBrg"')
    if float(P.get("sma", 0)) > 0:
        # торцевой разъём SMA: корпус-коаксиал вдоль -x, жила на микрополоске снизу, ножки на земле сверху + снизу (через отверстия)
        zp = "(-t_sub-t_cu-0.635)"
        H("PTFE", 'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n.Colour "0.9","0.9","0.9"\n.Create\nEnd With')
        H("sma",
          'With Cylinder\n.Reset\n.Name "SmaBody"\n.Component "sma"\n.Material "PEC"\n.OuterRadius "3.2"\n.InnerRadius "2.05"\n'
          '.Axis "x"\n.Xrange "-Lsma", "-0.5"\n.Ycenter "0"\n.Zcenter "' + zp + '"\n.Segments "0"\n.Create\nEnd With\n'
          'With Cylinder\n.Reset\n.Name "SmaDiel"\n.Component "sma"\n.Material "PTFE"\n.OuterRadius "2.05"\n.InnerRadius "0.635"\n'
          '.Axis "x"\n.Xrange "-Lsma", "-0.5"\n.Ycenter "0"\n.Zcenter "' + zp + '"\n.Segments "0"\n.Create\nEnd With\n'
          'With Cylinder\n.Reset\n.Name "SmaPin"\n.Component "sma"\n.Material "PEC"\n.OuterRadius "0.635"\n.InnerRadius "0"\n'
          '.Axis "x"\n.Xrange "-Lsma", "3"\n.Ycenter "0"\n.Zcenter "' + zp + '"\n.Segments "0"\n.Create\nEnd With\n'
          'With Brick\n.Reset\n.Name "SmaLegT"\n.Component "sma"\n.Material "PEC"\n.Xrange "-0.5", "3"\n.Yrange "-2.5", "2.5"\n'
          '.Zrange "t_cu", "t_cu+0.5"\n.Create\nEnd With\n'
          'With Brick\n.Reset\n.Name "SmaRiser"\n.Component "sma"\n.Material "PEC"\n.Xrange "-1.0", "-0.5"\n.Yrange "-2.5", "2.5"\n'
          '.Zrange "t_cu", "' + zp + '+3.2"\n.Create\nEnd With\n'
          'Solid.Add "sma:SmaBody", "sma:SmaLegT"\nSolid.Add "sma:SmaBody", "sma:SmaRiser"\n' +
          "".join('With Brick\n.Reset\n.Name "SmaLegB%d"\n.Component "sma"\n.Material "PEC"\n.Xrange "-0.5", "3"\n'
                  '.Yrange "%s", "%s"\n.Zrange "-t_sub-t_cu-0.4", "-t_sub-t_cu"\n.Create\nEnd With\n'
                  'With Cylinder\n.Reset\n.Name "SmaVia%d"\n.Component "sma"\n.Material "PEC"\n.OuterRadius "0.3"\n.InnerRadius "0"\n'
                  '.Axis "z"\n.Zrange "-t_sub-t_cu", "t_cu"\n.Xcenter "1.5"\n.Ycenter "%s"\n.Segments "0"\n.Create\nEnd With\n'
                  'Solid.Add "sma:SmaBody", "sma:SmaLegB%d"\nSolid.Add "sma:SmaBody", "sma:SmaVia%d"\n'
                  % (k, y1, y2, k, yc, k, k) for k, (y1, y2, yc) in enumerate((("2.6", "4.2", "3.4"), ("-4.2", "-2.6", "-3.4")))))
        if float(P.get("wgport", 0)) > 0:
            # волноводный порт на торце коаксиала (проверка паразитики дискретного порта)
            H("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "SMA"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
                      '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "xmin"\n'
                      '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-Lsma", "-Lsma"\n.Yrange "-3.2", "3.2"\n'
                      '.Zrange "' + zp + '-3.2", "' + zp + '+3.2"\n.XrangeAdd "0.0", "0.0"\n.YrangeAdd "0.0", "0.0"\n'
                      '.ZrangeAdd "0.0", "0.0"\n.SingleEnded "False"\n.WaveguideMonitor "False"\n.Create\nEnd With')
        else:
            H("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "SMA"\n.Impedance "50"\n'
                      '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
                      '.SetP1 "False", "-Lsma+0.5", "0", "' + zp + '+0.635"\n.SetP2 "False", "-Lsma+0.5", "0", "' + zp + '+2.05"\n'
                      '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
                      '.Wire ""\n.Position "end1"\n.Create\nEnd With')
    else:
        H("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "SMA"\n.Impedance "50"\n'
                  '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
                  '.SetP1 "False", "0", "0", "-t_sub"\n.SetP2 "False", "0", "0", "0"\n'
                  '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
                  '.Wire ""\n.Position "end1"\n.Create\nEnd With')
    if float(P.get("mgy", 0)) > 0:
        # фрезеровка FR4 в зазоре между плечами: x от xf+mx0 шириной mxw, от |y| = mgy до края платы
        # (по центру остаётся перемычка 2*mgy под линией питания)
        H("mill", "\n".join('With Brick\n.Reset\n.Name "Mill%s"\n.Component "ant"\n.Material "Vacuum"\n'
                            '.Xrange "xf+mx0", "xf+mx0+mxw"\n.Yrange "%s", "%s"\n.Zrange "-t_sub", "0"\n.Create\nEnd With\n'
                            'Solid.Subtract "ant:Board", "ant:Mill%s"' % (n, y1, y2, n)
                            for n, y1, y2 in (("T", "mgy", "Wb/2+1"), ("B", "-Wb/2-1", "-mgy"))))
    if float(P.get("ffmon", 0)) > 0:
        H("farfield monitors", "\n".join(
            'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%g"\n'
            '.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (fr, fr) for fr in FF_SLEEVE))
    finish(H, mesh)
    if float(P.get("wgport", 0)) > 0:                    # волноводный порт: граница xmin без запаса — порт на торце коаксиала
        H("port boundary", 'With Boundary\n.Xmin "open"\nEnd With')


def sleeve_eff(prj, workdir):
    """Излучательный и полный КПД по мониторам дальнего поля."""
    fn = Path(workdir) / "eff.txt"
    code = ['  Dim h As Integer', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in FF_SLEEVE:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % fr, '  FarfieldPlot.Reset', '  FarfieldPlot.SetScaleLinear True',
                 '  FarfieldPlot.Plot',
                 '  Print #h, "%g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr]
    code.append('  Close #h')
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(code) + "\nEnd Sub\n", timeout=1800)
    out = {}
    for line in open(fn):
        a = line.split()
        out["%.3f" % float(a[0])] = (float(a[1].replace(",", ".")), float(a[2].replace(",", ".")))
    return out


# ДН при вертикальной установке: ось x платы — вверх (SMA внизу). Угол места el от горизонта, азимут az вокруг x.
EL_FF = [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]
AZ_FF = list(range(0, 360, 30))


def _ff_dirs():
    out = []
    for el in EL_FF:
        for az in AZ_FF:
            e, a = np.radians(el), np.radians(az)
            d = (np.sin(e), np.cos(e) * np.cos(a), np.cos(e) * np.sin(a))
            out.append((float(np.degrees(np.arccos(np.clip(d[2], -1, 1)))), float(np.degrees(np.arctan2(d[1], d[0])) % 360)))
    return out


def sleeve_ff(prj, workdir):
    """КПД (излучательный/полный) и ДН по углу места, усреднённая по азимуту (реализованное усиление, линейно).
    Наклон = G(+20°)/G(-20°) в дБ: > 0 — луч вверх (от разъёма), < 0 — вниз, к разъёму."""
    fn = Path(workdir) / "ff.txt"
    pts = "\n".join('  FarfieldPlot.AddListEvaluationPoint %.4f, %.4f, 0, "spherical", "frequency", FRQ' % d for d in _ff_dirs())
    code = ['  Dim h As Integer, a, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in FF_SLEEVE:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % fr, '  FarfieldPlot.Reset',
                 '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear True', '  FarfieldPlot.Plot',
                 '  Print #h, "E %g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr,
                 pts.replace("FRQ", "%g" % fr), '  FarfieldPlot.CalculateList ""', '  a = FarfieldPlot.GetList("Spherical abs")',
                 '  For i = 0 To UBound(a)', '    Print #h, a(i)', '  Next i']
    code.append('  Close #h')
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(code) + "\nEnd Sub\n", timeout=1800)
    eff, pat, tilt = {}, {}, {}
    lines = [ln.strip() for ln in open(fn) if ln.strip()]
    n = len(EL_FF) * len(AZ_FF); i = 0
    i20, im20 = EL_FF.index(20), EL_FF.index(-20)
    while i < len(lines):
        a = lines[i].split(); k = "%.3f" % float(a[1])
        eff[k] = (float(a[2].replace(",", ".")), float(a[3].replace(",", ".")))
        G = np.array([float(v.replace(",", ".")) for v in lines[i + 1:i + 1 + n]]).reshape(len(EL_FF), len(AZ_FF))
        gm = G.mean(axis=1)
        pat[k] = [round(float(10 * np.log10(max(v, 1e-6))), 3) for v in gm]
        tilt[k] = round(float(10 * np.log10(gm[i20] / gm[im20])), 3)
        i += 1 + n
    return eff, pat, tilt


def run_design(de, P, tag, keep=True, dc=False):
    d = ROOT / "runs" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    cp = float(P.get("cp", 0)) > 0
    sl = float(P.get("sleeve", 0)) > 0
    full = dict(SLEEVE if sl else (COPY if cp else DEFAULT))
    full.update(P)
    full.setdefault("Wc", full["Wb"])                # ширина узкого ядра (земля, №3/№4); по умолчанию = ширине платы
    if float(full.get("ptrap", 0)) == 1:          # площадки печатного контура = высота гребёнки, зазор = палец + щель
        full["pad"] = int(full["nf"]) * (full["f_w"] + full["f_s"]) / 2.0
        full["d_t"] = full["f_l"] + full["f_s"]
    prj = de.new_mws()
    path = d / (tag + ".cst")
    try:
        prj.save(str(path), allow_overwrite=True)
        msh = dict(MESH, nwl=int(full.get("mesh_nwl", MESH["nwl"])), nbox=int(full.get("mesh_nbox", MESH["nbox"])), npw=int(full.get("npw", 0)))
        (build_sleeve if sl else (build_copy if cp else build))(prj, full, msh)
        prj.save()
        st, dt = solve_dc(prj, path) if dc else solve(prj)
        prj.save()
        if "ok=True" not in st:
            raise RuntimeError("solver: " + st)
        f, s11 = read_s11(path)
        m = metrics(f, s11)
        m.update(solver=st, t_min=dt / 60, params=full)
        if sl and float(full.get("ffmon", 0)) > 0:
            try:
                m["eff"], m["pat"], m["tilt"] = sleeve_ff(prj, d)
                m["el"] = EL_FF
            except Exception as e:
                m["eff_err"] = repr(e)[:200]
        if float(full.get("trap2p", 0)) > 0:            # двухпорт: полная S-матрица для подстановки пробки
            S = np.zeros((len(f), 2, 2), complex)
            for i in range(2):
                for j in range(2):
                    S[:, i, j] = read_s11(path, "%d,%d" % (i + 1, j + 1))[1]
            np.savez(d / "s11.npz", f=f, s11=s11, S=S)
        else:
            np.savez(d / "s11.npz", f=f, s11=s11)
        (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        return m
    finally:
        try:
            prj.close()
        except Exception:
            pass
        if not keep:
            shutil.rmtree(d / tag, ignore_errors=True)


def start_de():
    import atexit
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de
