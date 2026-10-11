# -*- coding: utf-8 -*-
"""Компактная двухдиапазонная антенна 880-960 / 1710-1880 МГц (NB-IoT B8/B3, GSM 900/1800).
Двухветвевой печатный монополь со связанным питанием на вертикальной плате FR4 1,0 мм,
вставленной в прорезь печатной земли G x G (FR4 1,5 мм, медь сверху). SMA снизу через центр.
Плата в плоскости x-z (толщина по y), земля z = 0.

Медь излучателя:
  - полоска питания w_f x L_f (на жиле SMA) в пазу ножки, зазор связи g_f;
  - ножка-трапеция Wb -> Wt высотой H_s (со щелью под полоску);
  - короткая ветвь (верхняя полоса): полоска w_h от верха ножки высотой L_h, по оси x = x_h;
  - длинная ветвь (нижняя полоса): левая стойка w_l до z_top, перекладина по верху шириной w_l,
    правая стойка вниз на L_d.
"""
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\gsm80")

DEFAULT = dict(
    G=100.0, t_gb=1.5,          # земля G x G на плате FR4 1,5 (медь сверху)
    t_sub=1.0, eps=4.5, tand=0.022, t_cu=0.035,
    h_gap=1.5,                  # медь излучателя начинается над землёй
    w_f=5.0, L_f=18.0, g_f=0.5,  # связанное питание
    Wb=20.0, Wt=44.0, H_s=24.0,  # ножка
    x_h=8.0, w_h=5.0, L_h=26.0,  # короткая ветвь
    w_l=5.0, z_top=76.0, L_d=40.0,  # длинная ветвь
    r_i=0.635, r_o=2.05, t_sh=0.5, L_cx=12.0,  # SMA / коаксиал
    fmin=0.6, fmax=2.6,
    fl=12.7, flt=1.6, sma=0.0, ys_s=2.0, Ls_s=9.0, zc_s=3.175, tab_w=5.0, tab_h=3.0,  # SMA на основании, крепёжные площадки
)
BANDS = ((0.880, 0.960), (1.710, 1.880))
MESH = dict(nwl=22, nbox=20, ratio=20)


def build(prj, P, mesh=MESH):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items()]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "1.5"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.85","0.80","0.35"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n'
      '.TanD "0.0002"\n.TanDFreq "1.5"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    sma = float(P.get("sma", 0)) > 0
    if sma:
        # земля без отверстия: SMA лежит на основании
        H("ground",
          'With Brick\n.Reset\n.Name "Gnd"\n.Component "ant"\n.Material "Cu"\n'
          '.Xrange "-G/2", "G/2"\n.Yrange "-G/2", "G/2"\n.Zrange "-t_cu", "0"\n.Create\nEnd With\n'
          'With Brick\n.Reset\n.Name "GBoard"\n.Component "ant"\n.Material "FR4"\n'
          '.Xrange "-G/2", "G/2"\n.Yrange "-G/2", "G/2"\n.Zrange "-t_cu-t_gb", "-t_cu"\n.Create\nEnd With')
    # земля: медь сверху платы-основания, отверстие под фторопласт SMA
    if not sma:
      H("ground",
      'With Brick\n.Reset\n.Name "Gnd"\n.Component "ant"\n.Material "Cu"\n'
      '.Xrange "-G/2", "G/2"\n.Yrange "-G/2", "G/2"\n.Zrange "-t_cu", "0"\n.Create\nEnd With\n'
      'With Brick\n.Reset\n.Name "GBoard"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange "-G/2", "G/2"\n.Yrange "-G/2", "G/2"\n.Zrange "-t_cu-t_gb", "-t_cu"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "GH"\n.Component "ant"\n.Material "Cu"\n'
      '.OuterRadius "r_o"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-t_cu-t_gb", "0"\n'
      '.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:Gnd", "ant:GH"\n'
      'With Cylinder\n.Reset\n.Name "GH2"\n.Component "ant"\n.Material "FR4"\n'
      '.OuterRadius "r_o"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-t_cu-t_gb", "-t_cu"\n'
      '.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:GBoard", "ant:GH2"')
    # плата излучателя (FR4) - по y от t_cu/2
    H("board",
      'With Brick\n.Reset\n.Name "Board"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange "-(Wt/2+2)", "Wt/2+2"\n.Yrange "t_cu/2", "t_cu/2+t_sub"\n'
      '.Zrange "0", "z_top+2"\n.Create\nEnd With')

    def brick(name, x1, x2, z1, z2):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n'
                '.Xrange "%s", "%s"\n.Yrange "-t_cu/2", "t_cu/2"\n'
                '.Zrange "%s", "%s"\n.Create\nEnd With' % (name, x1, x2, z1, z2))

    zs = "(h_gap+H_s)"
    direct = float(P.get("direct", 0)) > 0
    if direct:
        # прямое питание: ножка без щели, жила SMA касается нижней кромки ножки
        H("stem",
          'With Extrude\n.Reset\n.Name "Rad"\n.Component "ant"\n.Material "Cu"\n'
          '.Mode "Pointlist"\n.Height "t_cu"\n.Twist "0"\n.Taper "0"\n'
          '.Origin "0", "t_cu/2", "0"\n.Uvector "1", "0", "0"\n.Vvector "0", "0", "1"\n'
          '.Point "-Wb/2", "h_gap"\n.LineTo "Wb/2", "h_gap"\n.LineTo "Wt/2", "%s"\n.LineTo "-Wt/2", "%s"\n'
          '.Create\nEnd With' % (zs, zs))
    # ножка со щелью под полоску питания
    if not direct:
      H("stem",
      'With Extrude\n.Reset\n.Name "Rad"\n.Component "ant"\n.Material "Cu"\n'
      '.Mode "Pointlist"\n.Height "t_cu"\n.Twist "0"\n.Taper "0"\n'
      '.Origin "0", "t_cu/2", "0"\n.Uvector "1", "0", "0"\n.Vvector "0", "0", "1"\n'
      '.Point "-Wb/2", "h_gap"\n'
      '.LineTo "-(w_f/2+g_f)", "h_gap"\n'
      '.LineTo "-(w_f/2+g_f)", "h_gap+L_f+g_f"\n'
      '.LineTo "w_f/2+g_f", "h_gap+L_f+g_f"\n'
      '.LineTo "w_f/2+g_f", "h_gap"\n'
      '.LineTo "Wb/2", "h_gap"\n'
      '.LineTo "Wt/2", "%s"\n'
      '.LineTo "-Wt/2", "%s"\n'
      '.Create\nEnd With' % (zs, zs))
    H("branches", "\n".join([
        brick("HB", "x_h-w_h/2", "x_h+w_h/2", zs + "-0.1", zs + "+L_h"),
        brick("LL", "-Wt/2", "-Wt/2+w_l", zs + "-0.1", "z_top"),
        brick("LT", "-Wt/2", "Wt/2", "z_top-w_l", "z_top"),
        brick("LR", "Wt/2-w_l", "Wt/2", "z_top-L_d", "z_top")]))
    H("unite", 'Solid.Add "ant:Rad", "ant:HB"\nSolid.Add "ant:Rad", "ant:LL"\n'
               'Solid.Add "ant:Rad", "ant:LT"\nSolid.Add "ant:Rad", "ant:LR"')
    if not direct:
        H("feed strip", brick("Feed", "-w_f/2", "w_f/2", "h_gap", "h_gap+L_f"))
    if sma:
        # SMA-розетка лежит на земле (корпус 6,35 x 6,35 x Ls_s, ось вдоль y на высоте zc_s),
        # штырь горизонтально до меди ножки; крепёжные площадки излучателя припаяны к земле
        H("sma on ground",
          'With Brick\n.Reset\n.Name "Body"\n.Component "ant"\n.Material "PEC"\n'
          '.Xrange "-3.175", "3.175"\n.Yrange "-(ys_s+Ls_s)", "-ys_s"\n.Zrange "0", "6.35"\n.Create\nEnd With\n'
          'With Cylinder\n.Reset\n.Name "BH"\n.Component "ant"\n.Material "PEC"\n'
          '.OuterRadius "r_o"\n.InnerRadius "0"\n.Axis "y"\n.Yrange "-(ys_s+Ls_s)", "-ys_s"\n'
          '.Xcenter "0"\n.Zcenter "zc_s"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Subtract "ant:Body", "ant:BH"\n'
          'With Cylinder\n.Reset\n.Name "PTFE"\n.Component "ant"\n.Material "PTFE"\n'
          '.OuterRadius "r_o"\n.InnerRadius "r_i"\n.Axis "y"\n.Yrange "-(ys_s+Ls_s)", "-ys_s"\n'
          '.Xcenter "0"\n.Zcenter "zc_s"\n.Segments "0"\n.Create\nEnd With\n'
          'With Cylinder\n.Reset\n.Name "Pin"\n.Component "ant"\n.Material "PEC"\n'
          '.OuterRadius "r_i"\n.InnerRadius "0"\n.Axis "y"\n.Yrange "-(ys_s+Ls_s)", "-t_cu/2"\n'
          '.Xcenter "0"\n.Zcenter "zc_s"\n.Segments "0"\n.Create\nEnd With')
        H("boundaries",
          'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
          '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
          '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
        # сосредоточенный порт 50 Ом на торце SMA: от кромки отверстия корпуса к штырю
        H("port",
          'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "sma"\n'
          '.Impedance "50"\n.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
          '.SetP1 "False", "0", "-ys_s", "zc_s-r_o"\n.SetP2 "False", "0", "-ys_s", "zc_s-r_i"\n'
          '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
          '.Wire ""\n.Position "end1"\n.Create\nEnd With')
    # крепёжные площадки излучателя (не связаны с медью антенны), припаяны к земле
    H("mount pads", "\n".join([
        brick("TabL", "-(Wt/2+2)", "-(Wt/2+2)+tab_w", "0", "tab_h"),
        brick("TabR", "(Wt/2+2)-tab_w", "Wt/2+2", "0", "tab_h")]))
    if not sma and float(P.get("fl", 0)) > 0:
        # фланец SMA-розетки под платой основания
        H("sma flange",
          'With Brick\n.Reset\n.Name "Flange"\n.Component "ant"\n.Material "PEC"\n'
          '.Xrange "-fl/2", "fl/2"\n.Yrange "-fl/2", "fl/2"\n.Zrange "-t_cu-t_gb-flt", "-t_cu-t_gb"\n.Create\nEnd With\n'
          'With Cylinder\n.Reset\n.Name "FlH"\n.Component "ant"\n.Material "PEC"\n'
          '.OuterRadius "r_o+t_sh"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-t_cu-t_gb-flt", "-t_cu-t_gb"\n'
          '.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
          'Solid.Subtract "ant:Flange", "ant:FlH"')
    # SMA: фторопласт и оплётка под землёй, жила до полоски питания
    if not sma:
      H("coax", (
      'With Cylinder\n.Reset\n.Name "PTFE"\n.Component "ant"\n.Material "PTFE"\n'
      '.OuterRadius "r_o"\n.InnerRadius "r_i"\n.Axis "z"\n.Zrange "-Lcx_t", "0"\n'
      '.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Shield"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "r_o+t_sh"\n.InnerRadius "r_o"\n.Axis "z"\n.Zrange "-Lcx_t", "-t_cu"\n'
      '.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Pin"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "r_i"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-Lcx_t", "%s"\n'
      '.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Insert "ant:Board", "ant:Pin"' % ("h_gap" if direct else "h_gap+1")).replace("Lcx_t", "(L_cx+t_gb)"))
    if not sma:
      H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
      H("port",
      'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
      '.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "-(r_o+t_sh)", "r_o+t_sh"\n.Yrange "-(r_o+t_sh)", "r_o+t_sh"\n'
      '.Zrange "-(L_cx+t_gb)", "-(L_cx+t_gb)"\n.Create\nEnd With')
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


def solve(prj, timeout=3600):
    t0 = time.time()
    f = ROOT / ("_solver_%d.txt" % os.getpid())
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = Solver.Start\n'
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n  Close #h\nEnd Sub\n' % f,
        timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_s11(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S1,1"
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


def metrics(f, s11):
    g = np.abs(s11)
    v = (1 + g) / (1 - np.minimum(g, 0.9999))
    out = {}
    for i, (a, b) in enumerate(BANDS):
        sel = (f >= a - 1e-9) & (f <= b + 1e-9)
        out["vswr%d" % (i + 1)] = float(v[sel].max())
        out["fmin%d" % (i + 1)] = float(f[(f > a - 0.3) & (f < b + 0.3)][np.argmin(v[(f > a - 0.3) & (f < b + 0.3)])])
    return out


def run_design(de, P, tag, keep=True, log=print):
    d = ROOT / "runs" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    full = dict(DEFAULT)
    full.update(P)
    prj = de.new_mws()
    path = d / (tag + ".cst")
    try:
        prj.save(str(path), allow_overwrite=True)
        build(prj, full)
        prj.save()
        st, dt = solve(prj)
        prj.save()
        if "ok=True" not in st:
            raise RuntimeError("solver: " + st)
        f, s11 = read_s11(path)
        m = metrics(f, s11)
        m.update(solver=st, t_min=dt / 60, params=full)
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
