# -*- coding: utf-8 -*-
"""Диэлектрическая стержневая антенна в круглом волноводе D16 (14,3 ГГц) — подобие примера ABS_ANT (34 ГГц).

Ось антенны +z, срез волновода и торец круглого фланца в плоскости z = 0. Волновод (z < 0) питается
волноводным портом TE11 на z = -Lw, поляризация E || y (как от прямоугольного 16x8, широкая стенка по x).
Симметрия: плоскость x=0 — магнитная, y=0 — электрическая (четверть модели, одна поляризация).

Стержень (ABS): в волноводе — цилиндр D16 длиной Lin (от z=-Lin до 0), на его внутреннем конце
согласующая ступенька радиуса Rtr длиной Ltr; снаружи — цилиндр D16 высотой Lp и конус до радиуса Rt
длиной Lc. Всё как в ABS_ANT, размеры масштабированы по lambda0 (k = 34/14.3)."""
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\rod143")
K = 34.0 / 14.3
BASE = dict(
    Dw=16.0, a=16.0, b=8.0, Lc0=65.0, Lt=28.0, Lr=37.0, tw=1.0,   # круглый регулярный Lc0 от среза, переход Lt (замер 28), прямоугольный 16x8 Lr (с фланцами 4 мм)
    Dout=22.0, Df=36.0, tf=4.0, sq=35.0, tsq=4.0,       # тело перехода, круглый и квадратный фланцы (по фото)
    eps=2.4, tand=0.0055,                     # ABS (как в расчёте примера)
    Lti=0.0, Rti=0.5,                         # вариант B: внутренний конус-клин (Lti > 0 заменяет ступеньку)
    Lin=16.5 * K, Rtr=1.41 * K, Ltr=2.42 * K,  # стержень в волноводе + согласующая ступенька
    Lp=0.5 * K, Lc=28.0 * K, Rt=1.0 * K,      # выступ цилиндра, конус, радиус вершины
    L1=0.0, R1=5.0,                           # короткий конус у фланца (L1 > 0): Dw/2 -> R1, затем Lc: R1 -> Rt
    Ltr2=0.0, Rtr2=6.0,                       # вторая ступенька (Ltr2 > 0) между стержнем и ступенькой Rtr x Ltr
    fmin=13.0, fmax=15.6, nwl=20,
)
FF = (13.9, 14.3, 14.7)
BAND = (13.9, 14.7)


def build(prj, P):
    H = prj.model3d.add_to_history
    V = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=600)
    H("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    for k, v in P.items():
        V('StoreParameter "%s", "%r"' % (k, float(v)))
    V("RebuildOnParametricChange False, False")
    H("material ABS",
      'With Material\n.Reset\n.Name "ABS"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
      '.Epsilon "eps"\n.Mu "1"\n.TanD "tand"\n.TanDFreq "14.3"\n.TanDGiven "True"\n.TanDModel "ConstKappa"\n'
      '.Colour "0.95", "0.93", "0.85"\n.Create\nEnd With')

    def cyl(name, mat, ro, ri, z1, z2):
        H("cyl " + name, 'With Cylinder\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n'
          '.OuterRadius "%s"\n.InnerRadius "%s"\n.Axis "z"\n.Zrange "%s", "%s"\n.Xcenter "0"\n.Ycenter "0"\n'
          '.Segments "0"\n.Create\nEnd With' % (name, mat, ro, ri, z1, z2))

    def brick(name, mat, x, y, z1, z2):
        H("brick " + name, 'With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n'
          '.Xrange "-(%s)", "%s"\n.Yrange "-(%s)", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With'
          % (name, mat, x, x, y, y, z1, z2))

    def cone(name, r1, r2, z1, z2):
        H("cone " + name, 'With Cone\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "ABS"\n'
          '.BottomRadius "%s"\n.TopRadius "%s"\n.Axis "z"\n.Zrange "%s", "%s"\n.Xcenter "0"\n.Ycenter "0"\n'
          '.Segments "0"\n.Create\nEnd With' % (name, r1, r2, z1, z2))

    def loft(name, mat):
        H("pick " + name, 'Pick.PickFaceFromPoint "ant:pr", "0", "0", "-Lc0-Lt"\nPick.PickFaceFromPoint "ant:pc", "0", "0", "-Lc0"')
        H("loft " + name, 'With Loft\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n.Tangency "0.0"\n'
          '.Minimizetwist "true"\n.CreateNew\nEnd With' % (name, mat))

    # Плавный переход прямоугольник a x b (z = -Lt) -> круг Dw (z = 0, срез у круглого фланца), впереди прямой
    # прямоугольный участок Lr с портом TE10 (E || y) на z = -Lt-Lr и заглушкой за ним.
    H("component", 'Component.New "ant"')
    brick("pr", "Vacuum", "a/2", "b/2", "-Lc0-Lt-1", "-Lc0-Lt")
    cyl("pc", "Vacuum", "Dw/2", "0", "-Lc0", "-Lc0+1")
    loft("cav", "Vacuum")
    loft("diel", "ABS")
    H("del helpers", 'Solid.Delete "ant:pr"\nSolid.Delete "ant:pc"')
    cyl("cavc", "Vacuum", "Dw/2", "0", "-Lc0", "0")              # регулярный круглый участок D16 до среза
    cyl("dielc", "ABS", "Dw/2", "0", "-Lc0", "0")
    H("round add", 'Solid.Add "ant:cav", "ant:cavc"\nSolid.Add "ant:diel", "ant:dielc"')
    # металл: тело (круглый участок + переход), круглый фланец у среза, прямоугольный участок, квадратный фланец, заглушка
    cyl("body", "PEC", "Dout/2", "0", "-Lc0-Lt", "-tf")
    cyl("flange", "PEC", "Df/2", "0", "-tf", "0")
    brick("rect", "PEC", "a/2+tw", "b/2+tw", "-Lc0-Lt-Lr", "-Lc0-Lt")
    brick("sqf", "PEC", "sq/2", "sq/2", "-Lc0-Lt-Lr", "-Lc0-Lt-Lr+tsq")
    brick("cap", "PEC", "a/2+tw", "b/2+tw", "-Lc0-Lt-Lr-1", "-Lc0-Lt-Lr")
    brick("rin", "Vacuum", "a/2", "b/2", "-Lc0-Lt-Lr", "-Lc0-Lt")
    H("metal", 'Solid.Add "ant:body", "ant:flange"\nSolid.Add "ant:body", "ant:rect"\nSolid.Add "ant:body", "ant:sqf"\n'
      'Solid.Add "ant:body", "ant:cap"\nSolid.Subtract "ant:body", "ant:cav"\nSolid.Subtract "ant:body", "ant:rin"')
    # стержень внутри перехода: заполнение перехода от z=-Lin до среза + согласующий конец (клин-конус или ступенька)
    cyl("keep", "ABS", "Dw", "0", "-Lin", "0")
    if float(P["Lti"]) > 0.01:
        cone("keep2", "Rti", "Dw", "-Lin-Lti", "-Lin")
        H("keep add", 'Solid.Add "ant:keep", "ant:keep2"')
    elif float(P["Ltr"]) > 0.01 and float(P.get("Ltr2", 0)) > 0.01:     # двухступенчатый трансформатор: Rtr2 x Ltr2, затем Rtr x Ltr
        cyl("keep3", "ABS", "Rtr2", "0", "-Lin-Ltr2", "-Lin")
        cyl("keep2", "ABS", "Rtr", "0", "-Lin-Ltr2-Ltr", "-Lin-Ltr2")
        H("keep add", 'Solid.Add "ant:keep", "ant:keep3"\nSolid.Add "ant:keep", "ant:keep2"')
    elif float(P["Ltr"]) > 0.01:
        cyl("keep2", "ABS", "Rtr", "0", "-Lin-Ltr", "-Lin")
        H("keep add", 'Solid.Add "ant:keep", "ant:keep2"')
    H("rod inner", 'Solid.Intersect "ant:diel", "ant:keep"')
    cyl("rod_p", "ABS", "Dw/2", "0", "0", "Lp")
    if float(P.get("L1", 0)) > 0.01:      # профиль Цукера: короткий конус у фланца Dw/2 -> R1, затем пологий R1 -> Rt
        cone("rod_c1", "Dw/2", "R1", "Lp", "Lp+L1")
        cone("rod_cone", "R1", "Rt", "Lp+L1", "Lp+L1+Lc")
    else:
        cone("rod_cone", "Dw/2", "Rt", "Lp", "Lp+Lc")
    if float(P.get("merge", 0)) > 0:      # выдача: стержень одним телом "rod", металл — "waveguide"
        H("merge rod", 'Solid.Add "ant:diel", "ant:rod_p"\n' +
          ('Solid.Add "ant:diel", "ant:rod_c1"\n' if float(P.get("L1", 0)) > 0.01 else '') +
          'Solid.Add "ant:diel", "ant:rod_cone"\nSolid.Rename "ant:diel", "rod"\nSolid.Rename "ant:body", "waveguide"')
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
      '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n'
      '.PortOnBound "False"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "-a/2", "a/2"\n.Yrange "-b/2", "b/2"\n.Zrange "-Lc0-Lt-Lr", "-Lc0-Lt-Lr"\n.Create\nEnd With')
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n.Ymax "expanded open"\n'
      '.Zmin "expanded open"\n.Zmax "expanded open"\n.Xsymmetry "magnetic"\n.Ysymmetry "electric"\n.Zsymmetry "none"\n'
      '.ApplyInAllDirections "False"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    for f in FF:
        H("ff %g" % f, 'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f))
    H("mesh",
      'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "WavelengthRefinementSameAsNear", "1"\n'
      '.Set "StepsPerBoxNear", "10"\n.Set "StepsPerBoxFar", "1"\n.Set "RatioLimitGeometry", "15"\n'
      '.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With' % (int(P["nwl"]), int(P["nwl"])))
    H("solver",
      'ChangeSolverType "HF Time Domain"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
      '.StimulationPort "1"\n.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
      '.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


def solve(prj, d, timeout=3600):
    t0 = time.time()
    f = d / "solver.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = Solver.Start\n  Dim h As Integer\n  h = FreeFile\n'
        '  Open "%s" For Output As #h\n  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n'
        '  Close #h\nEnd Sub\n' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_s11(path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S1,1"
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


TH = list(range(0, 181, 2))


def farfield(prj, d, tz=1):
    """Реализованное усиление (дБи) в Е-плоскости (phi=90, плоскость yz) и Н-плоскости (phi=0), КПД."""
    fn = d / "ff.txt"
    code = ['  Dim h As Integer, a, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in FF:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % fr, '  FarfieldPlot.Reset',
                 '  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart 1, 0, 0', '  FarfieldPlot.Thetastart 0, 0, %d' % tz,
                 '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear False', '  FarfieldPlot.Plot',
                 '  FarfieldPlot.SetScaleLinear True',
                 '  Print #h, "E %g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr]
        for ph in (0, 90):
            code += ['  FarfieldPlot.Reset', '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear False']
            code += ['  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, ph, fr) for t in TH]
            code += ['  FarfieldPlot.CalculateList ""', '  a = FarfieldPlot.GetList("Spherical abs")',
                     '  Print #h, "P %g %d";' % (fr, ph), '  For i = 0 To UBound(a)', '    Print #h, " " & a(i);', '  Next i',
                     '  Print #h, ""']
    code.append('  Close #h')
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(code) + "\nEnd Sub\n", timeout=1800)
    eff, pat = {}, {}
    for line in open(fn):
        a = line.replace(",", ".").split()
        if a[0] == "E":
            eff[a[1]] = (float(a[2]), float(a[3]))
        elif a[0] == "P":
            pat["%s_%s" % (a[1], a[2])] = [float(x) for x in a[3:]]
    return eff, pat


def sll(g, th0=35.0):
    """Максимум ДН вне главного лепестка (|theta| >= th0, включая «плечи» без провала), дБ от максимума."""
    g = np.array(g)
    return float(g[np.array(TH) >= th0].max() - g[0])


def bw(g):
    """Ширина главного лепестка по -3 дБ (град), по первому пересечению."""
    g = np.array(g) - g[0]
    i = int(np.argmax(g < -3))
    return float(2 * np.interp(-3, [g[i], g[i - 1]], [TH[i], TH[i - 1]])) if i > 0 else 0.0


def metrics(f, s11, eff=None, pat=None):
    g = np.abs(s11)
    v = (1 + g) / (1 - np.minimum(g, 0.9999))
    sel = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
    m = dict(vswr=float(v[sel].max()), vswr_c=float(np.interp(14.3, f, v)))
    # локальные минимумы КСВН в окне ±0,7 ширины полосы: они должны стоять ВНУТРИ полосы (замечание пользователя)
    w = BAND[1] - BAND[0]
    win = (f >= BAND[0] - 0.7 * w) & (f <= BAND[1] + 0.7 * w)
    fw, vw = f[win], v[win]
    mins = [(float(fw[i]), float(vw[i])) for i in range(1, len(vw) - 1) if vw[i] < vw[i - 1] and vw[i] <= vw[i + 1]]
    m["mins"] = mins
    m["mins_out"] = [x for x in mins if not (BAND[0] <= x[0] <= BAND[1])]
    if pat:
        for fr in FF:
            e, h = pat["%g_90" % fr], pat["%g_0" % fr]
            m["G%g" % fr] = e[0]
            m["sllE%g" % fr], m["sllH%g" % fr] = sll(e), sll(h)
            m["bwE%g" % fr], m["bwH%g" % fr] = bw(e), bw(h)
    if eff:
        m["eff"] = eff
    return m


DC_BLOCK = (
    'With Solver\n.UseParallelization "True"\n.MaximumNumberOfThreads "1024"\n.MaximumNumberOfCPUDevices "2"\n'
    '.RemoteCalculation "False"\n.UseDistributedComputing "False"\n.DistributeMatrixCalculation "False"\n'
    '.MPIParallelization "False"\n.AutomaticMPI "False"\n.HardwareAcceleration "False"\nEnd With\n'
    'UseDistributedComputingForParameters "True"\nMaxNumberOfDistributedComputingParameters "64"\n'
    'UseDistributedComputingMemorySetting "False"\nMinDistributedComputingMemoryLimit "0"\n'
    'UseDistributedComputingSharedDirectory "False"')


def solve_dc(prj, path, timeout=2400):
    """Одна точка на кластере CST DC: параметрический перебор из одного варианта (см. память cst-dc-cluster)."""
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


def run_design(de, P, tag, keep=True):
    d = ROOT / "runs" / tag
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    full = dict(BASE)
    full.update(P)
    # конец стержня не глубже начала перехода (порт и прямой участок — пустые)
    tip = full["Lin"] + max((full["Ltr"] + full.get("Ltr2", 0.0)) if full["Lti"] <= 0.01 else 0.0, full["Lti"])
    if tip > full["Lc0"] + full["Lt"]:
        raise ValueError("стержень глубже перехода: %.1f > %.1f" % (tip, full["Lc0"] + full["Lt"]))
    prj = de.new_mws()
    path = d / (tag + ".cst")
    try:
        prj.save(str(path), allow_overwrite=True)
        build(prj, full)
        prj.save()
        st, dt = solve_dc(prj, path) if float(full.get("dc", 0)) > 0 else solve(prj, d)
        prj.save()
        if "ok=True" not in st:
            raise RuntimeError("solver: " + st)
        f, s11 = read_s11(path)
        eff, pat = farfield(prj, d)
        prj.save()
        m = metrics(f, s11, eff, pat)
        m.update(solver=st, t_min=dt / 60, params=full)
        np.savez(d / "res.npz", f=f, s11=s11, th=TH, **{"p" + k.replace(".", "_"): np.array(v) for k, v in pat.items()})
        (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        return m
    finally:
        try:
            prj.close()
        except Exception:
            pass


def start_de():
    import atexit
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de


if __name__ == "__main__":
    import sys
    tag = sys.argv[1] if len(sys.argv) > 1 else "base"
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    de = start_de()
    try:
        m = run_design(de, P, tag)
        print(json.dumps({k: v for k, v in m.items() if k != "params"}, ensure_ascii=False))
    finally:
        de.close()
