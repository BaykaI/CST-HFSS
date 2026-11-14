# -*- coding: utf-8 -*-
"""Валькнут как метаповерхность: ячейка гексагональной решётки над землёй (поглотитель / ИМП).
Ячейка Флоке: границы unit cell (Ds1 = p, Ds2 = p, угол 60° - центры элементов в узлах треугольной сетки,
поэтому сохраняется поворотная симметрия рисунка 120°), снизу земля, сверху воздух Lair и порт Флоке Zmax
(2 моды: TE00, TM00). Частотный решатель на тетраэдрах (косые зазоры 0,4 мм гекса-сетка не держит).
python mcell.py <tag> '{json параметров}' [img]"""
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl  # noqa: E402

ROOT = Path(r"C:\WORK\valknut")
pl.ROOT = ROOT
PIECES = json.load(open(ROOT / "pieces.json"))["pieces"]

DEFAULT = dict(
    sc=0.863,      # масштаб рисунка (как у патча на 2,45 ГГц)
    p=52.0,        # период треугольной решётки, мм (шаг рядов p*sqrt(3)/2)
    h=1.6, eps=4.4, tand=0.02, tcu=0.035, tgnd=0.035,
    cx=-2.0, cy=5.77,    # центр рамки рисунка при sc=1 (по нему центруется прямоугольник ячейки)
    Lair=40.0,     # воздух над рисунком до порта Флоке
    th_s=0.0, ph_s=0.0,  # угол падения
    fmin=1.0, fmax=3.6,
)
MESH = dict(cpw=6, cpb=10, minp=3, maxp=12, dS=0.01, adapt=[1.3, 2.45, 3.1])


def build(prj, P):
    sc = float(P["sc"])
    Q = dict(P)
    Q["cx"], Q["cy"] = sc * float(P["cx"]), sc * float(P["cy"])
    Q["dy"] = float(P["p"]) * math.sqrt(3) / 2
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in Q.items()]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n'
      '.TanD "tand"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.2","0.6","0.2"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n'
      '.Rho "8930"\n.Colour "1","0.6","0.2"\n.Create\nEnd With')
    # прямоугольник ячейки p x dy вокруг центра рисунка: земля, FR4, воздух до порта
    xr, yr = '"cx-p/2", "cx+p/2"', '"cy-dy/2", "cy+dy/2"'
    H("ground", 'With Brick\n.Reset\n.Name "Gnd"\n.Component "cell"\n.Material "Cu"\n'
                '.Xrange %s\n.Yrange %s\n.Zrange "-tgnd", "0"\n.Create\nEnd With' % (xr, yr))
    H("substrate", 'With Brick\n.Reset\n.Name "Sub"\n.Component "cell"\n.Material "FR4"\n'
                   '.Xrange %s\n.Yrange %s\n.Zrange "0", "h"\n.Create\nEnd With' % (xr, yr))
    if not P.get("noair"):
      H("air", 'With Brick\n.Reset\n.Name "Air"\n.Component "air"\n.Material "Vacuum"\n'
             '.Xrange %s\n.Yrange %s\n.Zrange "h", "h+Lair"\n.Create\nEnd With' % (xr, yr))
    s = ""
    for n, pc in enumerate(PIECES):
        s += ('With Extrude\n.Reset\n.Name "V%d_%d"\n.Component "valknut"\n.Material "Cu"\n'
              '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0"\n.Taper "0"\n'
              '.Origin "0", "0", "h"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n' % (pc["tri"], n))
        x, y = pc["pts"][0]
        s += '.Point "sc*(%g)", "sc*(%g)"\n' % (x, y)
        for x, y in pc["pts"][1:]:
            s += '.LineTo "sc*(%g)", "sc*(%g)"\n' % (x, y)
        s += '.Create\nEnd With\n'
        if not P.get("noair"):
            s += 'Solid.Insert "air:Air", "valknut:V%d_%d"\n' % (pc["tri"], n)
    H("valknut", s)
    ds2 = float(P["p"])
    H("boundaries",
      'With Boundary\n.Xmin "unit cell"\n.Xmax "unit cell"\n.Ymin "unit cell"\n.Ymax "unit cell"\n'
      '.Zmin "electric"\n.Zmax "open"\n.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\n'
      '.XPeriodicShift "0.0"\n.YPeriodicShift "0.0"\n.ZPeriodicShift "0.0"\n'
      '.PeriodicUseConstantAngles "False"\n.SetPeriodicBoundaryAngles "th_s", "ph_s"\n'
      '.SetPeriodicBoundaryAnglesDirection "inward"\n'
      '.UnitCellFitToBoundingBox "False"\n.UnitCellDs1 "p"\n.UnitCellDs2 "%g"\n.UnitCellAngle "60.0"\n'
      'End With\n'
      'With FloquetPort\n.Reset\n.SetDialogTheta "0"\n.SetDialogPhi "0"\n'
      '.SetPolarizationIndependentOfScanAnglePhi "0.0", "False"\n.SetSortCode "+beta/pw"\n'
      '.SetCustomizedListFlag "False"\n.Port "Zmax"\n.SetNumberOfModesConsidered "2"\n'
      '.SetDistanceToReferencePlane "0.0"\n.SetUseCircularPolarization "False"\nEnd With' % ds2)
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    M = MESH
    ad = '.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (M["adapt"][0], M["adapt"][-1], len(M["adapt"]))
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
      'With FDSolver\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "All"\n'
      '.MeshAdaptionTet "True"\n.AutoNormImpedance "False"\n'
      '.ResetSampleIntervals "all"\n%s'
      '.AddSampleInterval "", "", "", "Automatic", "False"\n'
      '.SetNumberOfResultDataSamples "1001"\nEnd With'
      % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"], ad))


def solve(prj, timeout=7200):
    t0 = time.time()
    f = ROOT / ("_solver_%d.txt" % os.getpid())
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\n'
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok\n  Close #h\nEnd Sub\n' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_s(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    out = {}
    for tp in m3.get_tree_items():
        if tp.startswith("1D Results\\S-Parameters\\SZmax"):
            it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
            out[tp.split("\\")[-1]] = (np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()]))
    return out


def images(prj, d):
    img = d / "img"
    img.mkdir(exist_ok=True)
    for view, nm in (("Front", "top"), ("Perspective", "persp")):
        try:
            prj.schematic.execute_vba_code(
                'Sub Main()\n SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n'
                ' Plot.RestoreView "%s"\n Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100\n'
                'End Sub\n' % (view, img / ("cell_%s.png" % nm)), timeout=600)
        except Exception as e:
            print("картинка", nm, repr(e)[:150])


def run(de, P, tag, img=False, log=print):
    d = ROOT / "mruns" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    prj_path = d / (tag + ".cst")
    full = dict(DEFAULT)
    full.update(P)
    prj = de.new_mws()
    try:
        prj.save(str(prj_path), allow_overwrite=True)
        build(prj, full)
        prj.save()
        if img:
            images(prj, d)
        st, dt = solve(prj)
        log("  %s: решатель %s за %.1f мин" % (tag, st, dt / 60))
        prj.save()
        S = read_s(prj_path)
        out = dict(params=full, t_min=dt / 60,
                   S={k: dict(f=v[0].tolist(), re=v[1].real.tolist(), im=v[1].imag.tolist()) for k, v in S.items()})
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


def absorb(out):
    """Поглощение для падающих TE и TM: A = 1 - сумма |S|^2 по обеим модам отражения."""
    S = {k: np.array(v["re"]) + 1j * np.array(v["im"]) for k, v in out["S"].items()}
    f = np.array(next(iter(out["S"].values()))["f"])
    res = {}
    for m in (1, 2):
        tot = np.zeros_like(f)
        for n in (1, 2):
            k = "SZmax(%d),Zmax(%d)" % (n, m)
            if k in S:
                tot = tot + abs(S[k]) ** 2
        res[m] = 1 - tot
    return f, res, S


if __name__ == "__main__":
    tag = sys.argv[1]
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
    de = pl.start_de()
    o = run(de, P, tag, img=len(sys.argv) > 3 and sys.argv[3] == "img")
    f, A, S = absorb(o)
    print("ключи S:", sorted(S))
    for m, nm in ((1, "TE"), (2, "TM")):
        a = A[m]
        pk = [i for i in range(1, len(f) - 1) if a[i] > a[i - 1] and a[i] >= a[i + 1] and a[i] > 0.3]
        print("%s: пики поглощения " % nm + ", ".join("%.3f ГГц %.2f" % (f[i], a[i]) for i in pk))
