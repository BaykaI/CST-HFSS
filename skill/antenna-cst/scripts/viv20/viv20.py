# -*- coding: utf-8 -*-
"""Вариант 20: печатная антенна Вивальди L-диапазона, полоса 25 % (1312,5-1687,5 МГц при f0 = 1,5 ГГц), КСВН <= 1,7.

Плата FR4 (eps, h) в плоскости xy, ось раскрыва +y (излучение вдоль +y, к верхнему краю платы).
Верхняя медь (z = h): металл с щелью: круглый резонатор R_c в (0, yc), щелевая линия ширины s от yc до y0,
экспоненциальный раскрыв от y0 до верхнего края yt = Lb:
    x(y) = +-(c1 * exp(R * (y - y0)) + c2),  x(y0) = s/2,  x(yt) = Wa/2.
Нижняя медь (z = 0): полосковая линия w от нижнего края (порт) вверх при x = xl, поворот со срезом 45°,
горизонтально через щель на высоте yx до x = xs, радиальный шлейф (радиус rs, угол as) в точке (xs, yx).
Параметрическое описание раскрыва (поверхность меди одного лепестка, u - вдоль оси, v - поперёк, 0..1):
    x(u, v) = (1 - v) * (c1 * exp(R * u) + c2) + v * B/2,  y(u, v) = y0 + u,  z(u, v) = h,  u in [0, Lt], v in [0, 1].
Расчёт: CST, временная область на гекса-сетке (FR4), проверка частотным решателем на тетраэдрах.
  viv20.py tag '{json}' 'f1,f2' mesh
"""
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

ROOT = Path(r"C:\WORK\viv20")
DEFAULT = dict(
    eps=4.5, tand=0.022, h=1.5, tcu=0.035,
    B=140.0, Lb=200.0,               # плата: ширина (x), длина (y)
    s=0.8, Rc=9.0, yc=30.0, y0=60.0,  # щелевая линия, резонатор, начало раскрыва
    Wa=120.0, R=0.03,                # раскрыв на верхнем крае, темп экспоненты, 1/мм
    w=2.85, xl=-25.0, yx=48.0, xs=14.0, rs=14.0, ast=80.0,   # линия, поворот, пересечение, шлейф
    lp=3.0, w1=2.85, l1=0.0, w2=2.85, l2=0.0,                # согласующая цепь на вертикальном участке линии
    fmin=1.0, fmax=2.2,
)
FB = (1.3125, 1.6875)


def taper(P, n=60):
    y0, yt, s, Wa, R = P["y0"], P["Lb"], P["s"], P["Wa"], P["R"]
    L = yt - y0
    e = math.exp(R * L)
    c1 = (Wa / 2 - s / 2) / (e - 1)
    c2 = s / 2 - c1
    ys = np.linspace(y0, yt, n)
    xs = c1 * np.exp(R * (ys - y0)) + c2
    return ys, xs, c1, c2


def _poly(name, comp, mat, pts, z0, hgt):
    s = ('With Extrude\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Mode "Pointlist"\n'
         '.Height "%s"\n.Twist "0"\n.Taper "0"\n.Origin "0", "0", "%s"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n'
         % (name, comp, mat, hgt, z0))
    s += '.Point "%.4f", "%.4f"\n' % pts[0]
    for x, y in pts[1:]:
        s += '.LineTo "%.4f", "%.4f"\n' % (x, y)
    return s + '.Create\nEnd With\n'


def build(prj, P, ff_freqs, mesh):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items() if not isinstance(v, str)]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n.TanD "tand"\n.TanDFreq "1.5"\n'
      '.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.3","0.6","0.3"\n.Transparency "50"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n.Rho "8930"\n'
      '.Colour "1","0.6","0.2"\n.Create\nEnd With')
    B, Lb = P["B"], P["Lb"]
    H("board", 'With Brick\n.Reset\n.Name "Sub"\n.Component "ant"\n.Material "FR4"\n'
               '.Xrange "-B/2", "B/2"\n.Yrange "0", "Lb"\n.Zrange "0", "h"\n.Create\nEnd With')
    # верхняя медь с щелью
    ys, xs, c1, c2 = taper(P)
    right = list(zip(xs, ys))
    left = [(-x, y) for x, y in zip(xs[::-1], ys[::-1])]
    slot = right + [(xs[-1] + 2, Lb + 1), (-xs[-1] - 2, Lb + 1)] + left
    s = ('With Brick\n.Reset\n.Name "Top"\n.Component "ant"\n.Material "Cu"\n'
         '.Xrange "-B/2", "B/2"\n.Yrange "0", "Lb"\n.Zrange "h", "h+tcu"\n.Create\nEnd With\n')
    s += _poly("Taper", "ant", "Cu", slot, "h", "tcu")
    s += ('With Brick\n.Reset\n.Name "SlotLine"\n.Component "ant"\n.Material "Cu"\n'
          '.Xrange "-s/2", "s/2"\n.Yrange "yc", "y0+0.01"\n.Zrange "h", "h+tcu"\n.Create\nEnd With\n')
    s += ('With Cylinder\n.Reset\n.Name "Cav"\n.Component "ant"\n.Material "Cu"\n.OuterRadius "Rc"\n'
          '.InnerRadius "0"\n.Axis "z"\n.Zrange "h", "h+tcu"\n.Xcenter "0"\n.Ycenter "yc"\n.Segments "0"\n'
          '.Create\nEnd With\n')
    s += ('Solid.Subtract "ant:Top", "ant:Taper"\nSolid.Subtract "ant:Top", "ant:SlotLine"\n'
          'Solid.Subtract "ant:Top", "ant:Cav"\n')
    H("top metal", s)
    # нижняя медь: линия с поворотом (срез 45°) и радиальный шлейф
    w, xl, yx, xe = P["w"], P["xl"], P["yx"], P["xs"]
    c = 0.9 * w                                   # срез внешнего угла поворота
    lp, l1, l2 = P.get("lp", 3.0), P.get("l1", 0.0), P.get("l2", 0.0)
    ys0 = lp + l1 + l2 if l1 + l2 > 0 else 0.0     # начало многоугольника линии (выше цепи)
    line = [(xl - w / 2, ys0), (xl + w / 2, ys0), (xl + w / 2, yx - w / 2), (xe, yx - w / 2), (xe, yx + w / 2),
            (xl - w / 2 + c, yx + w / 2), (xl - w / 2, yx + w / 2 - c)]
    a = math.radians(P["ast"]) / 2
    stub = [(xe - 0.01, yx)] + [(xe + P["rs"] * math.cos(t), yx + P["rs"] * math.sin(t))
                                for t in np.linspace(-a, a, 25)]
    s = _poly("Line", "ant", "Cu", line, "-tcu", "tcu") + _poly("Stub", "ant", "Cu", stub, "-tcu", "tcu")
    s += 'Solid.Add "ant:Line", "ant:Stub"\n'
    if l1 + l2 > 0:
        # согласующая цепь на вертикальном участке: от порта линия w (lp), секция 2 (w2, l2), секция 1 (w1, l1)
        def br(name, ww, ya, yb):
            return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n'
                    '.Xrange "%.4f", "%.4f"\n.Yrange "%.4f", "%.4f"\n.Zrange "-tcu", "0"\n.Create\nEnd With\n'
                    % (name, xl - ww / 2, xl + ww / 2, ya, yb))
        s += br("L0", w, 0.0, lp) + br("S2", P["w2"], lp, lp + l2) + br("S1", P["w1"], lp + l2, lp + l2 + l1)
        s += 'Solid.Add "ant:Line", "ant:L0"\nSolid.Add "ant:Line", "ant:S2"\nSolid.Add "ant:Line", "ant:S1"\n'
    H("feed", s)
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port",
      'With Port\n.Reset\n.PortNumber "1"\n.Label "line"\n.NumberOfModes "1"\n'
      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
      '.Coordinates "Free"\n.Orientation "ymin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "xl-3*w-3*h", "xl+3*w+3*h"\n.Yrange "0", "0"\n'
      '.Zrange "-tcu-5*h", "h+tcu"\n.Create\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    mon = ""
    for f in ff_freqs:
        mon += ('With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n'
                '.Create\nEnd With\n' % (dl.ff_name(f), f))
    if mon:
        H("farfield monitors", mon)
    # сетка и решатель - те же, что в dplib (гекса TD или тетраэдры FD)
    dl_build_mesh(H, mesh)


def dl_build_mesh(H, M):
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
    ad = ('.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (M["adapt"][0], M["adapt"][-1], len(M["adapt"]))
          if len(M["adapt"]) > 1 else '.AddSampleInterval "%g", "%g", "1", "Single", "True"\n' % (M["adapt"][0], M["adapt"][0]))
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


def run(de, P, tag, ff_freqs=(), mesh="tdm3", log=print):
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
        M = dl.MESH[mesh]
        build(prj, full, list(ff_freqs), M)
        prj.save()
        st, dt = dl.solve(prj, d, td=bool(M.get("td")))
        prj.save()
        f, s, zl = dl.read_s11(prj_path)
        ff = dl.export_ff(prj, d, list(ff_freqs)) if ff_freqs else {}
        g = np.abs(s)
        vswr = (1 + g) / (1 - np.minimum(g, 0.999999))
        np.savez(d / "data.npz", f=f, s11=s)
        sel = (f >= FB[0]) & (f <= FB[1])
        o = dict(tag=tag, params=full, mesh=mesh, solver=st, t_min=dt / 60, zline=zl,
                 vswr_max_band=float(vswr[sel].max()),
                 eff={("%.3f" % k): (v["rad"], v["tot"]) for k, v in ff.items()},
                 gmax_dbi={("%.3f" % k): float(10 * np.log10(max(v["g_phi0"].max(), v["g_phi90"].max(), 1e-9)))
                           for k, v in ff.items()})
        ok = vswr <= 1.7
        o["band17"] = None
        i0 = int(np.argmin(np.where(sel, vswr, 99)))
        if ok[i0]:
            a = b = i0
            while a > 0 and ok[a - 1]:
                a -= 1
            while b < len(f) - 1 and ok[b + 1]:
                b += 1
            o["band17"] = [float(f[a]), float(f[b])]
        (d / "metrics.json").write_text(json.dumps(o, indent=1, ensure_ascii=False), encoding="utf-8")
        log("  %s: %.1f мин, линия %.1f Ом, КСВН в 1312-1688 <= %.2f, полоса КСВН<=1,7 %s" % (
            tag, dt / 60, zl or 0, o["vswr_max_band"], o["band17"]))
        return o
    finally:
        try:
            prj.close()
        except Exception:
            pass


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
    tag = sys.argv[1]
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
    ffs = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
    mesh = sys.argv[4] if len(sys.argv) > 4 else "tdm3"
    de = start_de()
    run(de, P, tag, ff_freqs=ffs, mesh=mesh)
