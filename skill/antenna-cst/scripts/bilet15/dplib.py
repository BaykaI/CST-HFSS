# -*- coding: utf-8 -*-
"""Билет 15: печатная двухъярусная патч-антенна L-диапазона (прототип Abd Elrazzak, Alsharekh 2008).

Система координат: земля в плоскости z = 0 (медь под ней), ось питания y (линия входит с края y = -By/2).
Слои снизу вверх:
  0 .. h1          нижняя подложка eps1 (керамика 25 в прототипе);
  z = h1           нижний (питаемый) патч Wx1 x Ly1 и печатный фидер (feed="ms");
  h1 .. h1+h2      верхняя подложка eps2 (или воздух, если air2=1 и плата верхнего патча tb2);
  z = h1+h2        верхний пассивный патч Wx2 x Ly2.
Варианты питания:
  feed="ms": полоска w от края платы до кромки патча (со вставкой ins, зазор gi) и, если lt>0,
             четвертьволновым отрезком wt длиной lt перед входом в патч;
  feed="ap": питание через щель: под землёй плата epsf толщиной hf, линия w по y до шлейфа Lst за центром щели,
             щель в земле Ls (по x) x Ws (по y), расположенная под центром патча (ys - сдвиг щели).
Расчёт - частотная область на тетраэдрах (резонаторы с высокой добротностью во временной области
затухают долго). Волноводный порт на торце платы (граница Ymin = open).
"""
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\bilet15")

DEFAULT = dict(
    feed="ms",
    Bx=18.0, By=32.0,          # плата и земля, мм (x поперёк фидера, y вдоль)
    eps1=25.0, tand1=0.0005, h1=0.794,
    eps2=25.0, tand2=0.0005, h2=1.323,
    air2=0.0, tb2=0.8, epsb=3.38, tandb=0.0027,   # air2=1: между патчами воздух, верхний патч на плате tb2 (RO4003C)
    air1=0.0, tb1=0.8,                            # air1=1: под нижним патчем воздух, патч на плате tb1 (снизу печать)
    Wx1=12.45, Ly1=16.0,       # нижний патч
    Wx2=12.45, Ly2=16.0,       # верхний патч
    yp=0.0,                    # центр патчей по y
    yu=0.0,                    # сдвиг верхнего патча по y относительно нижнего
    w=2.49,                    # ширина фидера
    w1=1.85, l1=0.0, w2=1.85, l2=0.0, w3=1.85, l3=0.0, lsp=0.0,   # согласующая цепь (до трёх ступеней), отступ от патча
    one=0.0,                   # 1 - оба патча на одной двусторонней плате толщиной h2 (нижний снизу, верхний сверху)
    tab=0.0, wtab=24.0,        # язычок платы питания под разъём (длина, ширина); порт на его торце
    ins=0.0, gi=0.5,           # вставка фидера в патч и зазор вставки
    wt=0.0, lt=0.0,            # четвертьволновый трансформатор перед патчем (lt=0 - нет)
    epsf=3.38, tandf=0.0027, hf=0.813,           # плата питания (feed="ap")
    Ls=30.0, Ws=1.5, Lst=10.0, ys=0.0,           # щель и шлейф
    tcu=0.035,
    fmin=1.0, fmax=2.2,
)
MESH = dict(
    fd=dict(cpw=6, cpb=10, minp=3, maxp=12, dS=0.01, adapt=[1.5]),
    fdfine=dict(cpw=8, cpb=14, minp=4, maxp=16, dS=0.005, adapt=[1.365, 1.5, 1.635]),
    td=dict(td=1, nwl=20, nbox=20, ratio=20),
    tdfine=dict(td=1, nwl=32, nbox=30, ratio=30),
    tdx=dict(td=1, nwl=60, nbox=60, ratio=60),
    tdm1=dict(td=1, nwl=40, nbox=40, ratio=40),
    tdm2=dict(td=1, nwl=24, nbox=24, ratio=60),
    tdm3=dict(td=1, nwl=32, nbox=50, ratio=50),
    tdm4=dict(td=1, nwl=32, nbox=80, ratio=80),
    tdm5=dict(td=1, nwl=40, nbox=100, ratio=100),
    fdx=dict(cpw=10, cpb=18, minp=6, maxp=25, dS=0.002, adapt=[1.365, 1.5, 1.635]),
)


def ff_name(f):
    return "ff%d" % int(round(f * 1000))


def _brick(name, comp, mat, xr, yr, zr):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n'
            % ((name, comp, mat) + tuple(xr) + tuple(yr) + tuple(zr)))


def _mat(name, eps, tand, col):
    return ('With Material\n.Reset\n.Name "%s"\n.Type "Normal"\n.Epsilon "%s"\n.Mue "1"\n'
            '.TanD "%s"\n.TanDFreq "1.5"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
            '.Colour %s\n.Transparency "50"\n.Create\nEnd With\n' % (name, eps, tand, col))


def build(prj, P, ff_freqs, mesh):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items() if not isinstance(v, str)]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      _mat("D1", "eps1", "tand1", '"0.85","0.75","0.55"') + _mat("D2", "eps2", "tand2", '"0.75","0.85","0.55"') +
      _mat("DB", "epsb", "tandb", '"0.3","0.6","0.3"') + _mat("DF", "epsf", "tandf", '"0.3","0.5","0.3"') +
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    bx, by = ("-Bx/2", "Bx/2"), ("-By/2", "By/2")
    ap = P["feed"] == "ap"
    # земля (со щелью при питании через щель)
    s = _brick("Gnd", "ant", "Cu", bx, by, ("-tcu", "0"))
    if ap:
        s += _brick("Slot", "ant", "Cu", ("-Ls/2", "Ls/2"), ("yp+ys-Ws/2", "yp+ys+Ws/2"), ("-tcu", "0"))
        s += 'Solid.Subtract "ant:Gnd", "ant:Slot"\n'
    if ap and float(P.get("tab", 0)) > 0:
        s += _brick("GndT", "ant", "Cu", ("-wtab/2", "wtab/2"), ("-By/2-tab", "-By/2"), ("-tcu", "0"))
        s += 'Solid.Add "ant:Gnd", "ant:GndT"\n'
    H("ground", s)
    # нижний слой: сплошной диэлектрик или воздух + плата патча tb1 (патч снизу платы? нет - сверху, плата под ним)
    one = float(P.get("one", 0)) > 0
    if one:
        H("patch board", _brick("Sub1", "ant", "DB", bx, by, ("h1", "h1+h2")))
    elif float(P["air1"]) > 0:
        H("lower board", _brick("Sub1", "ant", "DB", bx, by, ("h1-tb1", "h1")))
    else:
        H("lower substrate", _brick("Sub1", "ant", "D1", bx, by, ("0", "h1")))
    # верхний слой
    single = float(P.get("solo", 0)) > 0      # однослойный патч (параметр solo; "single" зарезервирован в VBA): верхней платы и пассивного патча нет
    if one or single:
        pass
    elif float(P["air2"]) > 0:
        H("upper board", _brick("Sub2", "ant", "DB", bx, by, ("h1+h2-tb2", "h1+h2")))
    else:
        H("upper substrate", _brick("Sub2", "ant", "D2", bx, by, ("h1", "h1+h2")))
    # нижний патч
    z1 = ("h1-tcu", "h1") if one else ("h1", "h1+tcu")
    s = _brick("Patch1", "ant", "Cu", ("-Wx1/2", "Wx1/2"), ("yp-Ly1/2", "yp+Ly1/2"), z1)
    if not ap:
        if float(P["ins"]) > 0:
            s += _brick("Notch", "ant", "Cu", ("-w/2-gi", "w/2+gi"), ("yp-Ly1/2", "yp-Ly1/2+ins"), z1)
            s += 'Solid.Subtract "ant:Patch1", "ant:Notch"\n'
        ye = "yp-Ly1/2+ins"            # точка входа линии в патч
        if float(P.get("l1", 0)) + float(P.get("l2", 0)) > 0:
            # согласующая цепь на линии перед патчем: линия w, секция 2 (w2, l2), секция 1 (w1, l1), далее wt/lt и вставка
            yP = "yp-Ly1/2-lt-lsp"           # lsp - отрезок линии w между цепью и краем патча
            if float(P.get("l3", 0)) > 0:      # третья ступень (w3, l3) между линией и секцией 2
                s += _brick("Line", "ant", "Cu", ("-w/2", "w/2"), ("-By/2", yP + "-l1-l2-l3"), z1)
                s += _brick("Sec3", "ant", "Cu", ("-w3/2", "w3/2"), (yP + "-l1-l2-l3", yP + "-l1-l2"), z1)
                s += 'Solid.Add "ant:Line", "ant:Sec3"\n'
            else:
                s += _brick("Line", "ant", "Cu", ("-w/2", "w/2"), ("-By/2", yP + "-l1-l2"), z1)
            s += _brick("Sec2", "ant", "Cu", ("-w2/2", "w2/2"), (yP + "-l1-l2", yP + "-l1"), z1)
            s += _brick("Sec1", "ant", "Cu", ("-w1/2", "w1/2"), (yP + "-l1", yP), z1)
            s += _brick("Trans", "ant", "Cu", ("-wt/2", "wt/2") if float(P["lt"]) > 0 else ("-w/2", "w/2"), (yP, ye), z1)
            s += 'Solid.Add "ant:Line", "ant:Sec2"\nSolid.Add "ant:Line", "ant:Sec1"\nSolid.Add "ant:Line", "ant:Trans"\n'
        elif float(P["lt"]) > 0:
            s += _brick("Line", "ant", "Cu", ("-w/2", "w/2"), ("-By/2", "yp-Ly1/2-lt"), z1)
            s += _brick("Trans", "ant", "Cu", ("-wt/2", "wt/2"), ("yp-Ly1/2-lt", ye), z1)
            s += 'Solid.Add "ant:Line", "ant:Trans"\n'
        else:
            s += _brick("Line", "ant", "Cu", ("-w/2", "w/2"), ("-By/2", ye), z1)
        s += 'Solid.Add "ant:Patch1", "ant:Line"\n'
    if float(P["air2"]) <= 0 and not one:
        s += 'Solid.Insert "ant:Sub2", "ant:Patch1"\n'
    H("lower patch", s)
    if not single:
        H("upper patch", _brick("Patch2", "ant", "Cu", ("-Wx2/2", "Wx2/2"),
                                ("yp+yu-Ly2/2", "yp+yu+Ly2/2"), ("h1+h2", "h1+h2+tcu")))
    if ap:
        zl = ("-tcu-hf-tcu", "-tcu-hf")
        if float(P.get("l1", 0)) + float(P.get("l2", 0)) > 0:
            # согласующая цепь перед участком wt: от порта линия w, секция 2 (w2, l2), секция 1 (w1, l1)
            s = (_brick("SubF", "ant", "DF", bx, by, ("-tcu-hf", "-tcu")) +
                 _brick("Line", "ant", "Cu", ("-w/2", "w/2"), ("-By/2-tab", "yp+ys-lt-l1-l2"), zl) +
                 _brick("Sec2", "ant", "Cu", ("-w2/2", "w2/2"), ("yp+ys-lt-l1-l2", "yp+ys-lt-l1"), zl) +
                 _brick("Sec1", "ant", "Cu", ("-w1/2", "w1/2"), ("yp+ys-lt-l1", "yp+ys-lt"), zl) +
                 _brick("Trans", "ant", "Cu", ("-wt/2", "wt/2"), ("yp+ys-lt", "yp+ys+Lst"), zl) +
                 'Solid.Add "ant:Line", "ant:Sec2"\nSolid.Add "ant:Line", "ant:Sec1"\nSolid.Add "ant:Line", "ant:Trans"\n')
        elif float(P["lt"]) > 0:
            # ступенчатый трансформатор: участок ширины wt длиной lt до центра щели, дальше шлейф той же ширины
            s = (_brick("SubF", "ant", "DF", bx, by, ("-tcu-hf", "-tcu")) +
                 _brick("Line", "ant", "Cu", ("-w/2", "w/2"), ("-By/2-tab", "yp+ys-lt"), zl) +
                 _brick("Trans", "ant", "Cu", ("-wt/2", "wt/2"), ("yp+ys-lt", "yp+ys+Lst"), zl) +
                 'Solid.Add "ant:Line", "ant:Trans"\n')
        else:
            s = (_brick("SubF", "ant", "DF", bx, by, ("-tcu-hf", "-tcu")) +
                 _brick("Line", "ant", "Cu", ("-w/2", "w/2"), ("-By/2-tab", "yp+ys+Lst"), zl))
        if float(P.get("tab", 0)) > 0:
            s += (_brick("SubFT", "ant", "DF", ("-wtab/2", "wtab/2"), ("-By/2-tab", "-By/2"), ("-tcu-hf", "-tcu")) +
                  'Solid.Add "ant:SubF", "ant:SubFT"\n')
        H("feed board", s)
    disc = ap and float(P.get("disc", 0)) > 0
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "%s"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With' % ("expanded open" if disc else "open"))
    if disc:
        # дискретный порт 50 Ом на торце платы (как торцевой разъём): от полоски до экрана, конструкция свободна
        H("port",
          'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "edge"\n.Impedance "50"\n'
          '.VoltagePortImpedance "0"\n.Voltage "1"\n.Current "1"\n'
          '.SetP1 "False", "0", "-By/2", "-tcu-hf"\n.SetP2 "False", "0", "-By/2", "-tcu"\n'
          '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
          '.Wire ""\n.Position "end1"\n.Create\nEnd With')
    elif ap:
        pz = ('"-tcu-hf-tcu-4*hf"', '"0"')
        hp = "hf"
        H("port",
          'With Port\n.Reset\n.PortNumber "1"\n.Label "line"\n.NumberOfModes "1"\n'
          '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
          '.Coordinates "Free"\n.Orientation "ymin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
          '.Xrange "-3*w-3*%s", "3*w+3*%s"\n.Yrange "-By/2-tab", "-By/2-tab"\n'
          '.Zrange %s, %s\n.Create\nEnd With' % ((hp, hp) + pz))
    else:
        # линия над землёй в z = h1; порт от земли до h1 + 4*h1 (или до верха верхнего слоя, если выше)
        H("port",
          'With Port\n.Reset\n.PortNumber "1"\n.Label "line"\n.NumberOfModes "1"\n'
          '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
          '.Coordinates "Free"\n.Orientation "ymin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
          '.Xrange "-(3*w+3*h1)", "3*w+3*h1"\n.Yrange "-By/2", "-By/2"\n'
          '.Zrange "-tcu", "h1+5*h1"\n.Create\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    mon = ""
    for f in ff_freqs:
        mon += ('With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n'
                '.Create\nEnd With\n' % (ff_name(f), f))
    if mon:
        H("farfield monitors", mon)
    M = mesh
    if M.get("td"):
        H("mesh and solver",
          'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
          'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
          '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
          '.Set "WavelengthRefinementSameAsNear", "1"\n'
          '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
          '.Set "RatioLimitGeometry", "%d"\n.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\n'
          'End With\n'
          'ChangeSolverType "HF Time Domain"\n'
          'With Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.StimulationPort "1"\n'
          '.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
          '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.CalculateModesOnly "False"\n'
          '.SParaSymmetry "False"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\n'
          'End With' % (M["nwl"], M["nwl"], M["nbox"], M["ratio"]))
        return
    ad = ('.AddSampleInterval "%g", "%g", "1", "Single", "True"\n' % (M["adapt"][0], M["adapt"][0])
          if len(M["adapt"]) == 1 else
          '.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (M["adapt"][0], M["adapt"][-1], len(M["adapt"])))
    H("mesh and solver",
      'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
      '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
      '.Set "VolMeshGradation", "1.5"\n.Set "SrfMeshGradation", "1.5"\nEnd With\n'
      'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
      '.MinPasses "%d"\n.MaxPasses "%d"\n.MaxDeltaS "%g"\n.NumberOfDeltaSChecks "1"\n'
      '.MultiFrequencyRefinement "True"\nEnd With\n'
      'ChangeSolverType "HF Frequency Domain"\n'
      'With FDSolver\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "1"\n'
      '.MeshAdaptionTet "True"\n.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
      '.AddMonitorSamples "True"\n.ExtrudeOpenBC "True"\n'
      '.ResetSampleIntervals "all"\n%s'
      '.AddSampleInterval "", "", "", "Automatic", "False"\n'
      '.SetNumberOfResultDataSamples "1001"\nEnd With'
      % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"], ad))


def solve(prj, workdir, timeout=7200, td=False):
    t0 = time.time()
    f = Path(workdir) / "_solver.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = %s.Start\n' % ("Solver" if td else "FDSolver") +
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok\n  Close #h\nEnd Sub\n' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_s11(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S1,1"
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    f = np.array(it.get_xdata())
    s = np.array([complex(z) for z in it.get_ydata()])
    zl = None
    for t in m3.get_tree_items():
        if "Line Impedance" in t or "Port Impedance" in t:
            try:
                j = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
                y = np.array([complex(z) for z in j.get_ydata()])
                zl = float(np.real(y[len(y) // 2]))
            except Exception:
                pass
    return f, s, zl


def export_ff(prj, workdir, freqs):
    """Реализованное усиление (сечения E и H), КПД. phi=90 - плоскость yz (вдоль питания)."""
    out = {}
    th = list(range(-180, 181, 2))
    for f in freqs:
        fn = Path(workdir) / ("ff_%s.txt" % ff_name(f))
        pts = []
        for ph in (0, 90):
            for t in th:
                tt, pp = (t, ph) if t >= 0 else (-t, ph + 180)
                pts.append((tt, pp))
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (a, b, f)
                        for a, b in pts)
        code = ('  SelectTreeItem "Farfields\\%s [1]"\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim a, i As Long, h As Integer\n  a = FarfieldPlot.GetList("Spherical abs")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  Print #h, "rad=" & FarfieldPlot.GetRadiationEfficiency\n'
                '  Print #h, "tot=" & FarfieldPlot.GetTotalEfficiency\n'
                '  For i = 0 To UBound(a)\n    Print #h, a(i)\n  Next i\n  Close #h' % (ff_name(f), add, fn))
        prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=1800)
        L = [x.strip() for x in open(fn)]
        rad = float(L[0].split("=")[1].replace(",", "."))
        tot = float(L[1].split("=")[1].replace(",", "."))
        g = np.array([float(x.replace(",", ".")) for x in L[2:]])
        n = len(th)
        out[f] = dict(rad=rad, tot=tot, th=np.array(th, float), g_phi0=g[:n], g_phi90=g[n:2 * n])
    return out


def run(de, P, tag, ff_freqs=(), mesh="fd", log=print):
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
        build(prj, full, list(ff_freqs), MESH[mesh])
        prj.save()
        st, dt = solve(prj, d, td=bool(MESH[mesh].get("td")))
        prj.save()
        f, s, zl = read_s11(prj_path)
        ff = export_ff(prj, d, list(ff_freqs)) if ff_freqs else {}
        g = np.abs(s)
        vswr = (1 + g) / (1 - np.minimum(g, 0.999999))
        np.savez(d / "data.npz", f=f, s11=s, **{"%s_%s" % (ff_name(k), q): v[q] for k, v in ff.items()
                                                 for q in ("th", "g_phi0", "g_phi90")})
        o = dict(tag=tag, params=full, mesh=mesh, solver=st, t_min=dt / 60, zline=zl,
                 eff={("%.3f" % k): (v["rad"], v["tot"]) for k, v in ff.items()},
                 gmax_dbi={("%.3f" % k): float(10 * np.log10(max(v["g_phi0"].max(), 1e-9))) for k, v in ff.items()},
                 **band_metrics(f, vswr))
        (d / "metrics.json").write_text(json.dumps(o, indent=1, ensure_ascii=False), encoding="utf-8")
        log("  %s: %s за %.1f мин | %s" % (tag, st, dt / 60, summary(o)))
        return o
    finally:
        try:
            prj.close()
        except Exception:
            pass


BAND = (1.365, 1.635)


def band_metrics(f, vswr, band=BAND):
    sel = (f >= band[0] - 1e-9) & (f <= band[1] + 1e-9)
    i0 = int(np.argmin(vswr))
    # непрерывная полоса КСВН <= 1,4 и <= 2 вокруг минимума
    def span(th):
        if vswr[i0] > th:
            return None
        a = i0
        while a > 0 and vswr[a - 1] <= th:
            a -= 1
        b = i0
        while b < len(f) - 1 and vswr[b + 1] <= th:
            b += 1
        return [float(f[a]), float(f[b])]
    return dict(vswr_max_band=float(vswr[sel].max()), vswr_min=float(vswr[i0]), f_min=float(f[i0]),
                band14=span(1.4), band2=span(2.0),
                vswr_at={("%.3f" % x): float(np.interp(x, f, vswr)) for x in (1.365, 1.43, 1.5, 1.57, 1.635)})


def summary(o):
    b14, b2 = o["band14"], o["band2"]
    fb = lambda b: "-" if not b else "%.3f-%.3f (%.1f%%)" % (b[0], b[1], 200 * (b[1] - b[0]) / (b[1] + b[0]))
    return "КСВН в 1365-1635 <= %.2f; мин %.2f на %.3f ГГц; КСВН<=1,4: %s; КСВН<=2: %s" % (
        o["vswr_max_band"], o["vswr_min"], o["f_min"], fb(b14), fb(b2))


def start_de():
    import atexit
    import cst.interface as ci
    for lok in (ROOT / "runs").rglob("*.lok") if (ROOT / "runs").exists() else []:
        try:
            lok.unlink()
        except Exception:
            pass
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    (ROOT / ("_my_cst_pid_%d.txt" % os.getpid())).write_text(str(de.pid()))
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de


if __name__ == "__main__":
    import sys
    tag = sys.argv[1]
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
    ffs = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
    mesh = sys.argv[4] if len(sys.argv) > 4 else "fd"
    de = start_de()
    run(de, P, tag, ff_freqs=ffs, mesh=mesh)
