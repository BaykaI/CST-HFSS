# -*- coding: utf-8 -*-
"""Валькнут-антенна в CST: три плетёных треугольных рамки (куски из pieces.json) на FR4 над землёй,
коаксиальный штырь SMA снизу к одному куску. Расчёт и выгрузка - функциями patchlib
(C:\\WORK\\patch24\\thick_fr4), геометрия своя."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl  # noqa: E402

ROOT = Path(r"C:\WORK\valknut")
pl.ROOT = ROOT
PIECES = json.load(open(ROOT / "pieces.json"))["pieces"]

DEFAULT = dict(
    sc=1.0,        # масштаб рисунка (1 -> сторона треугольника 40 мм, полоса 4,5, зазор 0,5)
    h=1.6, eps=4.4, tand=0.02,
    G=82.0,        # сторона квадратной земли и платы, мм (не масштабируется)
    cx=-2.0, cy=5.77,   # центр рамки рисунка при sc=1
    xf=9.55, yf=15.91,  # точка питания при sc=1 (средняя линия большого куска рамки 0)
    tcu=0.035, tgnd=0.035, ri=0.635, ro=2.05, tsh=0.5, Lcx=12.0, rp=0.635,
    fmin=0.8, fmax=4.0,
)


def build(prj, P, ff_freqs, mesh=pl.MESH_COARSE, pieces=PIECES):
    sc = float(P["sc"])
    Q = dict(P)
    for k in ("xf", "yf", "cx", "cy"):
        Q[k] = sc * float(P[k])
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in Q.items()]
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
    H("ground",
      'With Brick\n.Reset\n.Name "Gnd"\n.Component "ant"\n.Material "Cu"\n'
      '.Xrange "cx-G/2", "cx+G/2"\n.Yrange "cy-G/2", "cy+G/2"\n.Zrange "-tgnd", "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "GHole"\n.Component "ant"\n.Material "Cu"\n'
      '.OuterRadius "ro"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-tgnd", "0"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:Gnd", "ant:GHole"')
    H("substrate",
      'With Brick\n.Reset\n.Name "Sub"\n.Component "ant"\n.Material "FR4"\n'
      '.Xrange "cx-G/2", "cx+G/2"\n.Yrange "cy-G/2", "cy+G/2"\n.Zrange "0", "h"\n.Create\nEnd With')
    s = ""
    for n, pc in enumerate(pieces):
        s += ('With Extrude\n.Reset\n.Name "V%d_%d"\n.Component "valknut"\n.Material "Cu"\n'
              '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
              '.Origin "0", "0", "h"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n' % (pc["tri"], n))
        x, y = pc["pts"][0]
        s += '.Point "sc*(%g)", "sc*(%g)"\n' % (x, y)
        for x, y in pc["pts"][1:]:
            s += '.LineTo "sc*(%g)", "sc*(%g)"\n' % (x, y)
        s += '.Create\nEnd With\n'
    H("valknut", s)
    H("coax",
      'With Cylinder\n.Reset\n.Name "PTFE"\n.Component "ant"\n.Material "PTFE"\n'
      '.OuterRadius "ro"\n.InnerRadius "ri"\n.Axis "z"\n.Zrange "-Lcx", "0"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Shield"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "ro+tsh"\n.InnerRadius "ro"\n.Axis "z"\n.Zrange "-Lcx", "-tgnd"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Pin"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "ri"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "-Lcx", "0"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'With Cylinder\n.Reset\n.Name "Pin2"\n.Component "ant"\n.Material "PEC"\n'
      '.OuterRadius "rp"\n.InnerRadius "0"\n.Axis "z"\n.Zrange "0", "h"\n'
      '.Xcenter "xf"\n.Ycenter "yf"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Insert "ant:Sub", "ant:Pin2"')
    H("boundaries",
      'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
      '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port",
      'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
      '.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "xf-(ro+tsh)", "xf+(ro+tsh)"\n.Yrange "yf-(ro+tsh)", "yf+ro+tsh"\n'
      '.Zrange "-Lcx", "-Lcx"\n.Create\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    mon = ""
    for f in ff_freqs:
        mon += ('With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n'
                '.Create\nEnd With\n' % (pl.ff_name(f), f))
    if mon:
        H("farfield monitors", mon)
    if mesh.get("tet"):
        # частотный решатель на тетраэдрах: косые зазоры 0,3-0,5 мм между ветвями гекса-сетка TD
        # не разрешает (ветви то замыкаются, то нет), тетраэдры повторяют их точно
        ad = '.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (
            mesh["adapt"][0], mesh["adapt"][-1], len(mesh["adapt"]))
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
          % (mesh["cpw"], mesh["cpw"], mesh["cpb"], mesh["minp"], mesh["maxp"], mesh["dS"], ad))
        return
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


def solve(prj, fd=False, timeout=7200):
    import os
    import time
    t0 = time.time()
    f = ROOT / ("_solver_%d.txt" % os.getpid())
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = %s.Start\n'
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok\n  Close #h\nEnd Sub\n' % ("FDSolver" if fd else "Solver", f),
        timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def cut_points():
    """Сечения phi = 0/90/180/270, theta 0..180 шаг 1 + сфера шаг 5° (для КНД и проверки)."""
    pts = [(t, p) for p in (0, 90, 180, 270) for t in range(0, 181)]
    pts += [(t, p) for t in range(0, 181, 5) for p in range(0, 360, 10)]
    return pts


def run(de, P, tag, ff_freqs=(), mesh=pl.MESH_COARSE, log=print):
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
        build(prj, full, ff_freqs, mesh=mesh)
        prj.save()
        st, dt = solve(prj, fd=bool(mesh.get("tet")))
        log("  %s: решатель %s за %.1f мин" % (tag, st, dt / 60))
        prj.save()
        res = pl.read_1d(prj_path)
        out = dict(params=full, solver=st, t_min=dt / 60, f=res["f"].tolist(),
                   s11_re=res["s11"].real.tolist(), s11_im=res["s11"].imag.tolist())
        if ff_freqs:
            pts = cut_points()
            ff = pl.export_ff(prj, d, freqs=list(ff_freqs), pts=pts)
            out["pts"] = pts
            out["ff"] = {"%g" % f: dict(Et_re=v["Et"].real.tolist(), Et_im=v["Et"].imag.tolist(),
                                       Ep_re=v["Ep"].real.tolist(), Ep_im=v["Ep"].imag.tolist(),
                                       grz=v["grz"], rad=v.get("rad"), tot=v.get("tot"))
                         for f, v in ff.items()}
        (d / "res.json").write_text(json.dumps(out), encoding="utf-8")
        return out
    finally:
        try:
            prj.save()
        except Exception:
            pass
        try:
            prj.close()
        except Exception:
            pass


def summary(out):
    f = np.array(out["f"])
    s = np.array(out["s11_re"]) + 1j * np.array(out["s11_im"])
    z = 50 * (1 + s) / (1 - s)
    db = 20 * np.log10(np.abs(s))
    mins = [i for i in range(1, len(f) - 1) if db[i] < db[i - 1] and db[i] <= db[i + 1] and db[i] < -2]
    txt = "минимумы S11: " + ", ".join("%.3f ГГц %.1f дБ (Z=%.0f%+.0fj)" % (f[i], db[i], z[i].real, z[i].imag)
                                       for i in mins)
    pk = [i for i in range(1, len(f) - 1) if z[i].real > z[i - 1].real and z[i].real >= z[i + 1].real
          and z[i].real > 20]
    txt += "\nпики Re Z: " + ", ".join("%.3f ГГц %.0f Ом" % (f[i], z[i].real) for i in pk)
    return txt


if __name__ == "__main__":
    tag = sys.argv[1]
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
    ffs = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
    de = pl.start_de()
    MESHES = dict(coarse=pl.MESH_COARSE, fine=pl.MESH_FINE, xfine=dict(nwl=50, nbox=50, ratio=40),
                  fd=dict(tet=1, cpw=6, cpb=10, minp=3, maxp=10, dS=0.01, adapt=[1.8, 2.45, 3.1]))
    mesh = MESHES[sys.argv[4] if len(sys.argv) > 4 else "coarse"]
    o = run(de, P, tag, ff_freqs=ffs, mesh=mesh)
    print(summary(o))
