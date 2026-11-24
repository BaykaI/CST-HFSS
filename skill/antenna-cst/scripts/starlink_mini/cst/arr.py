# -*- coding: utf-8 -*-
"""Полноволновая модель решётки Starlink Mini (вся или фрагмент) из элемента cell.py.

Плата: L5 (PEC-лист) ... L1 (земля со щелями), линии на L2, забор - сплошное кольцо PEC r 4,9-5,1 (в гекса-сетке
переходные 0,2 мм заменены кольцом; в ячейке FD проверяется отдельно), стек над L1 как в ячейке, соты однородным слоем.
Порты: 2 дискретных на элемент (A = 2i+1, B = 2i+2). Возбуждение одновременное (CombineResults): мост 90° и луч.
Решатель: TD (гекса, видеокарта) или FD (тетраэдры, полная матрица S) для сверки на фрагменте.

  arr.py build  tag '{json}'     -> только построить и посчитать ячейки сетки (без решателя)
  arr.py run    tag '{json}'     -> построить и решить
json: elem (путь к json элемента или {}), sel ("all" | радиус выборки, мм), solver ("td"|"fd"), spw (шагов на λ),
      fref, pol ("R"|"L"), th0, ph0 (луч), ff ([частоты ДН]), fmin, fmax, gpu (1)"""
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

ROOT = Path(r"C:\WORK\starlink_mini\cst\arr")
LAT = Path(r"C:\WORK\starlink_mini\lattice.csv")
C0 = 299.792458


def lattice(sel):
    pts = []
    for line in open(LAT, encoding="utf-8").read().splitlines()[1:]:
        n, x, y, k = line.split(",")
        pts.append((float(x), float(y)))
    if sel != "all":
        r = float(sel)
        pts = [p for p in pts if math.hypot(*p) <= r + 1e-6]
    return pts


def vba_arr(name, vals):
    # поэлементное присваивание: длинная строка Array(...) на 473 числа рискует упереться в предел строки VBA
    return "".join("%s(%d) = %.4f\n" % (name, i, v) for i, v in enumerate(vals))


def patch_outline(D, nd, nw, nn, na, step=4.0):
    """Контур диска с nn радиальными прорезями (глубина nd, ширина nw) одним многоугольником, против часовой."""
    R = D / 2
    if nd <= 0 or nn <= 0:
        return [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in np.arange(0, 360, step)]
    hw = math.degrees(math.asin(min(nw / 2 / R, 0.99)))
    pts = []
    for q in range(nn):
        c = na + 360.0 * q / nn
        a0, a1 = c + hw, c + 360.0 / nn - hw
        for a in np.linspace(a0, a1, max(3, int((a1 - a0) / step) + 1)):
            pts.append((R * math.cos(math.radians(a)), R * math.sin(math.radians(a))))
        # прорезь у следующего центра: вниз до R - nd и обратно
        cn = math.radians(c + 360.0 / nn)
        u, v = (math.cos(cn), math.sin(cn)), (-math.sin(cn), math.cos(cn))
        r0 = R - nd
        rr = R * math.cos(math.radians(hw))
        for r, w in ((rr, -nw / 2), (r0, -nw / 2), (r0, nw / 2), (rr, nw / 2)):
            pts.append((u[0] * r + v[0] * w, u[1] * r + v[1] * w))
    return pts


def grid_polys(P, step=4.0, npt=8):
    """Сегменты сетки (разрезанное кольцо) многоугольниками."""
    r1, r2, n = P["D1"] / 2 + P["gr_gp"], P["gr_r2"], int(P["gr_n"])
    out = []
    for q in range(n):
        c0 = P["gr_a0"] + 360.0 * q / n
        d1, d2 = math.degrees(P["gr_g"] / 2 / r1), math.degrees(P["gr_g"] / 2 / r2)
        A = np.linspace(c0 + d2, c0 + 360.0 / n - d2, npt)
        B = np.linspace(c0 + 360.0 / n - d1, c0 + d1, npt)
        out.append([(r2 * math.cos(math.radians(a)), r2 * math.sin(math.radians(a))) for a in A] +
                   [(r1 * math.cos(math.radians(a)), r1 * math.sin(math.radians(a))) for a in B])
    return out


def weights(pts, A, P=None):
    """Комплексные веса портов каждого элемента: идеальный мост 90° и фаза луча на fref.
    2 порта (A, B): RHCP это B = +j·A (щель A вдоль x излучает поле вдоль y; проверено фрагментом a7_best).
    4 порта (раскладка XD): пары (1, 2) и (3, 4) противофазные, RHCP это пара B = sR·j·пара A, знак sR берётся
    из обработки ячейки (post.analyze -> sR) и передаётся в A["sR"]."""
    k0 = 2 * math.pi * A["fref"] / C0
    th, ph = math.radians(A["th0"]), math.radians(A["ph0"])
    four = bool(P) and P.get("lay") == "XD"
    sR = A.get("sR", 1)
    w = []
    for x, y in pts:
        f = -k0 * (x * math.sin(th) * math.cos(ph) + y * math.sin(th) * math.sin(ph))
        if four:
            a = np.exp(1j * f) / 2.0
            b = a * (1j * sR if A["pol"] == "R" else -1j * sR)
            w += [a, -a, b, -b]
        else:
            a = np.exp(1j * f) / math.sqrt(2)
            b = a * (1j if A["pol"] == "R" else -1j)
            w += [a, b]
    return np.array(w)


def build(prj, P, pts, A):
    G = cell.geometry(P)
    t, zL5, zL2 = P["tcu"], P["zL5"], P["zL2"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    m = cell.P_LAT / 2 + A.get("margin", 3.0)
    X0, X1, Y0, Y1 = min(xs) - m, max(xs) + m, min(ys) - m, max(ys) + m
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      cell._mat("Board", P["eps_b"], P["tand_b"], '"0.2","0.5","0.3"') +
      cell._mat("Spacer", P["eps_d"], P["tand_d"], '"0.15","0.15","0.15"') +
      cell._mat("SpBg", P.get("eps_bg", 1.0), P.get("tand_bg", 0.0), '"0.85","0.9","1.0"') +
      cell._mat("Film", P["eps_f"], P["tand_f"], '"0.8","0.85","0.95"') +
      cell._mat("Honey", P["eps_h"], P["tand_h"], '"0.95","0.95","0.85"') +
      cell._mat("Radome", P["eps_r"], P["tand_r"], '"0.9","0.9","0.9"'))
    head = ("Dim XC(%d) As Double, YC(%d) As Double, i As Integer\n" % (len(xs) - 1, len(xs) - 1)
            + vba_arr("XC", xs) + vba_arr("YC", ys))
    # плата, L5, L1
    s = cell._brick("Board", "pcb", "Board", X0, X1, Y0, Y1, zL5, 0)
    s += cell._brick("L5", "metal", "PEC", X0, X1, Y0, Y1, zL5 - t, zL5)
    s += cell._brick("L1", "metal", "PEC", X0, X1, Y0, Y1, -t, 0)
    H("board", s)
    # щели: все в одно тело и одно вычитание
    s = head + "For i = 0 To UBound(XC)\n"
    for j, (x0, x1, y0, y1) in enumerate(G["slots"]):
        s += ('With Brick\n.Reset\n.Name "s" & i & "_%d"\n.Component "cut"\n.Material "PEC"\n'
              '.Xrange XC(i) + (%.4f), XC(i) + (%.4f)\n.Yrange YC(i) + (%.4f), YC(i) + (%.4f)\n'
              '.Zrange %.4f, %.4f\n.Create\nEnd With\n' % (j, x0, x1, y0, y1, -t - 0.01, 0.01))
        s += 'If i > 0 Or %d > 0 Then Solid.Add "cut:s0_0", "cut:s" & i & "_%d"\n' % (j, j)
    s += "Next i\nSolid.Subtract \"metal:L1\", \"cut:s0_0\"\nSolid.Insert \"pcb:Board\", \"metal:L1\"\n"
    H("slots", s)
    # линии и кольца забора: одно тело, одна вставка в плату
    s = head + "For i = 0 To UBound(XC)\n"
    for j, (x0, x1, y0, y1) in enumerate(G["lines"]):
        s += ('With Brick\n.Reset\n.Name "l" & i & "_%d"\n.Component "metal"\n.Material "PEC"\n'
              '.Xrange XC(i) + (%.4f), XC(i) + (%.4f)\n.Yrange YC(i) + (%.4f), YC(i) + (%.4f)\n'
              '.Zrange %.4f, %.4f\n.Create\nEnd With\n' % (j, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), zL2 - t, zL2))
        s += 'If i > 0 Or %d > 0 Then Solid.Add "metal:l0_0", "metal:l" & i & "_%d"\n' % (j, j)
    rv, dv = P["rv"], P["dv"]
    if A.get("fence") == "vias":
        # забор отдельными переходными, как в ячейке (nv шт., угол va)
        va = P.get("va", 180.0 / P["nv"])
        for k in range(int(P["nv"])):
            a = math.radians(va) + 2 * math.pi * k / P["nv"]
            s += ('With Cylinder\n.Reset\n.Name "v" & i & "_%d"\n.Component "metal"\n.Material "PEC"\n.OuterRadius %.4f\n'
                  '.InnerRadius 0\n.Axis "z"\n.Zrange %.4f, %.4f\n.Xcenter XC(i) + (%.4f)\n.Ycenter YC(i) + (%.4f)\n'
                  '.Segments "0"\n.Create\nEnd With\nSolid.Add "metal:l0_0", "metal:v" & i & "_%d"\n'
                  % (k, dv / 2, zL5, -t, rv * math.cos(a), rv * math.sin(a), k))
    else:
        s += ('With Cylinder\n.Reset\n.Name "f" & i\n.Component "metal"\n.Material "PEC"\n.OuterRadius %.4f\n'
              '.InnerRadius %.4f\n.Axis "z"\n.Zrange %.4f, %.4f\n.Xcenter XC(i)\n.Ycenter YC(i)\n.Segments "0"\n'
              '.Create\nEnd With\nSolid.Add "metal:l0_0", "metal:f" & i\n' % (rv + dv / 2, rv - dv / 2, zL5, -t))
    if P.get("cvia", 0) > 0:
        # центральное переходное L1-L5 в каждом элементе (давит моду TM010 резонатора)
        s += ('With Cylinder\n.Reset\n.Name "cv" & i\n.Component "metal"\n.Material "PEC"\n.OuterRadius %.4f\n'
              '.InnerRadius 0\n.Axis "z"\n.Zrange %.4f, %.4f\n.Xcenter XC(i) + (%.4f)\n.Ycenter YC(i) + (%.4f)\n.Segments "0"\n'
              '.Create\nEnd With\nSolid.Add "metal:l0_0", "metal:cv" & i\n'
              % (P["cvia"] / 2, zL5, -t, P.get("cvx", 0.0), P.get("cvy", 0.0)))
    s += 'Next i\nSolid.Insert "pcb:Board", "metal:l0_0"\n'
    H("lines and fences", s)
    # стек
    z = 0.0
    pk = cell.puck_diameter(P)
    if pk > 0:
        # шайбы под нижними накладками вместо сплошной прокладки (как в cell.py): фон SpBg + диск Spacer у каждого элемента
        H("spacer background", cell._brick("SpacerBg", "stack", "SpBg", X0, X1, Y0, Y1, z, z + P["t_d"]))
        sp = head + "For i = 0 To UBound(XC)\n"
        sp += ('With Cylinder\n.Reset\n.Name "pk" & i\n.Component "stack"\n.Material "Spacer"\n.OuterRadius %.4f\n'
               '.InnerRadius 0\n.Axis "z"\n.Zrange %.4f, %.4f\n.Xcenter XC(i)\n.Ycenter YC(i)\n.Segments "0"\n'
               '.Create\nEnd With\nIf i > 0 Then Solid.Add "stack:pk0", "stack:pk" & i\n' % (pk / 2, z, z + P["t_d"]))
        sp += 'Next i\nSolid.Insert "stack:SpacerBg", "stack:pk0"\n'
        H("pucks", sp)
        s = ""
    else:
        s = cell._brick("Spacer", "stack", "Spacer", X0, X1, Y0, Y1, z, z + P["t_d"])
    z += P["t_d"]
    s += cell._brick("Film1", "stack", "Film", X0, X1, Y0, Y1, z, z + P["t_f"])
    z += P["t_f"]
    z1 = z
    s += cell._brick("HC1", "stack", "Honey", X0, X1, Y0, Y1, z, z + P["t_a"])
    z += P["t_a"]
    s += cell._brick("Film2", "stack", "Film", X0, X1, Y0, Y1, z, z + P["t_f"])
    z += P["t_f"]
    z2 = z
    s += cell._brick("HC2", "stack", "Honey", X0, X1, Y0, Y1, z, z + P["t_rs"])
    z += P["t_rs"]
    s += cell._brick("Radome", "stack", "Radome", X0, X1, Y0, Y1, z, z + P["t_r"])
    H("stack", s)
    for nm, D, zp, hc, nd, nw, nn, na in (("p1", P["D1"], z1, "HC1", P["nd1"], P["nw1"], P["nn1"], P["na1"]),
                                          ("p2", P["D2"], z2, "HC2", P["nd2"], P["nw2"], P["nn2"], P["na2"])):
        polys = [patch_outline(D, nd, nw, int(nn), na, step=A.get("pstep", 4.0))]
        if nm == "p1" and P.get("gr", 0) > 0:
            polys += grid_polys(P, npt=int(A.get("gnpt", 8)))
        s = head + "For i = 0 To UBound(XC)\n"
        if A.get("sheet"):
            # листы PEC нулевой толщины (контур + CoverCurve) в плоскости z = zp, без булевых операций
            for j, pl in enumerate(polys):
                s += ('With Polygon3D\n.Reset\n.Version 10\n.Name "c" & i & "_%d"\n.Curve "%s_c"\n' % (j, nm))
                for q in list(pl) + [pl[0]]:
                    s += ".Point XC(i) + (%.4f), YC(i) + (%.4f), %.4f\n" % (q[0], q[1], zp)
                s += ".Create\nEnd With\n"
                s += ('With CoverCurve\n.Reset\n.Name "%s_" & i & "_%d"\n.Component "%s"\n.Material "PEC"\n'
                      '.Curve "%s_c:c" & i & "_%d"\n.DeleteCurve "True"\n.Create\nEnd With\n' % (nm, j, nm, nm, j))
            s += "Next i\n"
            H("patches " + nm, s)
            continue
        for j, pl in enumerate(polys):
            s += ('With Extrude\n.Reset\n.Name "%s_" & i & "_%d"\n.Component "metal"\n.Material "PEC"\n.Mode "Pointlist"\n'
                  '.Height %.4f\n.Twist 0\n.Taper 0\n.Origin 0, 0, %.4f\n.Uvector 1, 0, 0\n.Vvector 0, 1, 0\n'
                  % (nm, j, t, zp))
            s += ".Point XC(i) + (%.4f), YC(i) + (%.4f)\n" % pl[0]
            s += "".join(".LineTo XC(i) + (%.4f), YC(i) + (%.4f)\n" % q for q in pl[1:])
            s += ".Create\nEnd With\n"
            s += 'If i > 0 Or %d > 0 Then Solid.Add "metal:%s_0_0", "metal:%s_" & i & "_%d"\n' % (j, nm, nm, j)
        s += 'Next i\nSolid.Insert "stack:%s", "metal:%s_0_0"\n' % (hc, nm)
        H("patches " + nm, s)
    # порты
    s = head + "For i = 0 To UBound(XC)\n"
    NPE = len(G["ports"])
    for j, (px, py) in enumerate(G["ports"]):
        s += ('With DiscretePort\n.Reset\n.PortNumber CStr(%d * i + %d)\n.Type "SParameter"\n.Label ""\n.Impedance "50"\n'
              '.VoltagePortImpedance "0"\n.Voltage "1"\n.Current "1"\n'
              '.SetP1 "False", XC(i) + (%.4f), YC(i) + (%.4f), %.4f\n.SetP2 "False", XC(i) + (%.4f), YC(i) + (%.4f), %.4f\n'
              '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "False"\n.Radius "0.0"\n'
              '.Wire ""\n.Position "end1"\n.Create\nEnd With\n' % (NPE, j + 1, px, py, zL2, px, py, -t))
    s += "Next i\n"
    H("ports", s)
    H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n'
                    '.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
                    '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "%g", "%g"' % (A["fmin"], A["fmax"]))
    mon = ""
    for f in A.get("ff", []):
        mon += ('With Monitor\n.Reset\n.Name "ff%d"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n'
                '.Create\nEnd With\n' % (int(round(f * 1000)), f))
    if mon:
        H("farfield monitors", mon)
    return dict(z1=z1, z2=z2, ztop=z, box=(X0, X1, Y0, Y1))


def solver_td(prj, P, pts, A):
    H = prj.model3d.add_to_history
    s = A["spw"]
    H("mesh", 'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
              'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
              '.Set "StepsPerWaveNear", "%g"\n.Set "StepsPerWaveFar", "%g"\n.Set "WavelengthRefinementSameAsNear", "1"\n'
              '.Set "StepsPerBoxNear", "%g"\n.Set "StepsPerBoxFar", "1"\n'
              '.Set "RatioLimitGeometry", "%g"\n.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "%g"\nEnd With'
              % (s, s, A.get("spb", 20), A.get("ratio", 20), A.get("eq", 1.5)))
    w = weights(pts, A, P)
    s = ('With CombineResults\n.Reset\n.SetMonitorType "frequency"\n.SetOffsetType "phase"\n.SetReferenceFrequency "%g"\n'
         '.EnableAutomaticLabeling "False"\n.SetLabel "beam"\n.SetNone\n' % A["fref"])
    s += "".join('.SetExcitationValues "port", "%d", 1, "%.6g", "%.4f"\n' % (i + 1, abs(c), math.degrees(np.angle(c)))
                 for i, c in enumerate(w))
    s += '.AddToExcitationList\nEnd With\n'
    s += ('ChangeSolverType "HF Time Domain"\n'
          'With Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.ResetExcitationModes\n'
          '.SParameterPortExcitation "False"\n.StimulationPort "Selected"\n'
          '.SetSimultaneousExcitationOffset "Phaseshift"\n.PhaseRefFrequency "%g"\n'
          '.ActivateExcitation "Simultaneous", "beam", "1", "True"\n'
          '.SteadyStateLimit "%g"\n.MeshAdaption "False"\n.AutoNormImpedance "False"\n.NormingImpedance "50"\n'
          '.CalculateModesOnly "False"\n.SParaSymmetry "False"\n.StoreTDResultsInCache "False"\n'
          '.UseParallelization "True"\n.MaximumNumberOfThreads "1024"\n'
          '.HardwareAcceleration "%s"\n.MaximumNumberOfGPUs "1"\nEnd With'
          % (A["fref"], A.get("ss", -30), "True" if A.get("gpu", 1) else "False"))
    H("solver", s)


def solver_fd(prj, P, A):
    H = prj.model3d.add_to_history
    M = cell.MESH[A.get("mesh", "fd")]
    ad = '.AddSampleInterval "%g", "%g", "1", "Single", "True"\n' % (A["fref"], A["fref"])
    H("mesh and solver",
      'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "StepsPerBoxNear", "%d"\n'
      '.Set "StepsPerBoxFar", "1"\nEnd With\n'
      'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
      '.MinPasses "%d"\n.MaxPasses "%d"\n.MaxDeltaS "%g"\nEnd With\n'
      'ChangeSolverType "HF Frequency Domain"\n'
      'With FDSolver\n.Reset\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "All"\n'
      '.MeshAdaptionTet "True"\n.AutoNormImpedance "False"\n.ResetSampleIntervals "all"\n%s'
      '.AddSampleInterval "", "", "", "Automatic", "False"\nEnd With'
      % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"], ad))


def vread(prj, d, code, name, timeout=3600):
    f = Path(d) / ("_%s.txt" % name)
    prj.schematic.execute_vba_code("Sub Main()\n" + code.replace("@OUT@", str(f)) + "\nEnd Sub\n", timeout=timeout)
    return f.read_text(errors="replace")


def main():
    mode, tag = sys.argv[1], sys.argv[2]
    A = dict(sel="all", solver="td", spw=12, fref=11.7, pol="R", th0=0.0, ph0=0.0, ff=[], fmin=10.0, fmax=15.5, gpu=1)
    A.update(json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})
    P = dict(cell.DEFAULT)
    if A.get("elem"):
        js = json.load(open(A["elem"], encoding="utf-8"))
        P.update(js.get("P", js.get("params", js)))
    pts = lattice(A["sel"])
    d = ROOT / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    log = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)
    log("элементов", len(pts), "портов", len(cell.geometry(dict(cell.DEFAULT, **P))["ports"]) * len(pts))
    de = cell.start_de(clean=False)
    prj = de.new_mws()
    prj_path = d / (tag + ".cst")
    prj.save(str(prj_path), allow_overwrite=True)
    t0 = time.time()
    info = build(prj, P, pts, A)
    log("геометрия построена за %.1f мин" % ((time.time() - t0) / 60))
    vol = cell.check(prj, d)
    (d / "volumes.txt").write_text(vol, encoding="utf-8")
    log("тела:", " | ".join(l.strip() for l in vol.splitlines()))
    if A["solver"] == "td":
        solver_td(prj, P, pts, A)
    else:
        solver_fd(prj, P, A)
    prj.save()
    out = dict(A=A, P=P, n=len(pts), info=info)
    if A["solver"] == "td":
        t0 = time.time()
        txt = vread(prj, d, '  Mesh.Update\n  Dim h As Integer\n  h = FreeFile\n  Open "@OUT@" For Output As #h\n'
                            '  Print #h, Mesh.GetNumberOfMeshCells\n  Close #h', "mesh")
        out["cells"] = int(float(txt.strip()))
        log("ячеек сетки %.2f млн (сетка за %.1f мин)" % (out["cells"] / 1e6, (time.time() - t0) / 60))
    (d / "info.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    if mode == "run":
        t0 = time.time()
        st, dt = (lambda: (vread(prj, d, '  Dim ok As Boolean\n  ok = %s.Start\n  Dim h As Integer\n  h = FreeFile\n'
                                         '  Open "@OUT@" For Output As #h\n  Print #h, "ok=" & ok\n  Close #h'
                                % ("Solver" if A["solver"] == "td" else "FDSolver"), "solver", 6 * 3600), 0))()
        log("решатель:", st.strip(), "%.1f мин" % ((time.time() - t0) / 60))
        prj.save()
    prj.close()


if __name__ == "__main__":
    main()
