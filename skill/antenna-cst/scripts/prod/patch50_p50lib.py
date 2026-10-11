# -*- coding: utf-8 -*-
"""Патч с двумя U-щелями 5,0-6,0 ГГц (KB-6160): общая библиотека расчётов в CST.
Все расчёты - в СВОИХ копиях исходного проекта (src/patch50.cst не меняется), свой DE, в конце de.close().
Дополнения к модели - только через add_to_history (иначе перестроение их стирает)."""
import atexit
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\prod\patch50")
SRC = ROOT / "src" / "patch50.cst"
RUNS = ROOT / "runs"
FF_FREQS = [round(4.8 + 0.1 * i, 1) for i in range(15)]       # 4,8 ... 6,2 ГГц
BAND = (5.0, 6.0)

# исходные значения параметров (выгрузка info/params.txt)
P0 = dict(L_T=3.3551669671785, a=15.006334554497, a0=0.57442027135571, a1=3.2471859578411, a2=9.4146210974165,
          ang=0.0, b=23.281555941072, b1=2.6972244646864, b2=6.8557782653218, c1=3.5665991797775, c2=2.8404741337462,
          d1=1.5, d4=3.2654289666049, d_T=2.0, d_X=35.0, d_Y=35.0, eps=4.45, eps2=4.45, h1=1.0, h2=3.0, h3=1.0,
          t=0.1, t_=0.1, w0=1.9, w1=0.7126439066435, w2=1.1313062332163, w_T=1.1889128397633)


def start_de():
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)

    def _close():
        try:
            if de.is_connected():
                de.close()
        except Exception:
            pass
    atexit.register(_close)
    return de


def vba(prj, body, timeout=1800):
    return prj.schematic.execute_vba_code("Sub Main()\n" + body + "\nEnd Sub\n", timeout=timeout)


def copy_src(tag):
    """Чистая копия исходного проекта: runs/<tag>/<tag>.cst (CST распакует папку сам)."""
    d = RUNS / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    p = d / (tag + ".cst")
    shutil.copy2(SRC, p)
    return p


def store_params(prj, P, rebuild=True):
    lines = ['  StoreParameter "%s", "%s"' % (k, repr(float(v)) if not isinstance(v, str) else v) for k, v in P.items()]
    if rebuild:
        lines.append("  RebuildOnParametricChange False, True")
    vba(prj, "\n".join(lines), timeout=900)


def solve(prj, workdir, timeout=7200):
    t0 = time.time()
    f = Path(workdir) / "_solver.txt"
    vba(prj, '  Dim ok As Boolean\n  ok = Solver.Start\n  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
             '  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n  Close #h' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_s11(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S1,1"
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


def read_1d_any(prj_path, tp):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


def tree(prj_path):
    import cst.results as cr
    return cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d().get_tree_items()


def vswr(s):
    g = np.abs(s)
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def band_max(f, v, band=BAND):
    m = (f >= band[0] - 1e-9) & (f <= band[1] + 1e-9)
    return float(v[m].max())


# ------------------------------------------------------------------ дополнения к модели (пункты истории)
def ff_monitors_code(freqs):
    out = []
    for fr in freqs:
        out.append(("define farfield monitor: farfield (f=%g)" % fr,
                    'With Monitor\n  .Reset\n  .Name "farfield (f=%g)"\n  .Domain "Frequency"\n  .FieldType "Farfield"\n'
                    '  .MonitorValue "%g"\n  .ExportFarfieldSource "False"\n  .UseSubvolume "False"\n  .Coordinates "Structure"\n'
                    '  .SetSubvolume "-25", "25", "-25", "25", "-1.5", "4.1"\n  .SetSubvolumeOffset "10", "10", "10", "10", "10", "10"\n'
                    '  .SetSubvolumeInflateWithOffset "False"\n  .SetSubvolumeOffsetType "FractionOfWavelength"\n'
                    '  .EnableNearfieldCalculation "True"\n  .Create\nEnd With' % (fr, fr)))
    return out


LOSSY = [
    ("define material: FR4_KB6160",
     'With Material\n  .Reset\n  .Name "FR4_KB6160"\n  .Folder ""\n  .FrqType "all"\n  .Type "Normal"\n  .SetMaterialUnit "GHz", "mm"\n'
     '  .Epsilon "eps"\n  .Mu "1.0"\n  .Kappa "0.0"\n  .TanD "tdFR4"\n  .TanDFreq "5.5"\n  .TanDGiven "True"\n  .TanDModel "ConstTanD"\n'
     '  .KappaM "0.0"\n  .TanDM "0.0"\n  .TanDMFreq "0.0"\n  .TanDMGiven "False"\n  .TanDMModel "ConstKappa"\n'
     '  .DispModelEps "None"\n  .DispModelMu "None"\n  .DispersiveFittingSchemeEps "General 1st"\n  .DispersiveFittingSchemeMu "General 1st"\n'
     '  .UseGeneralDispersionEps "False"\n  .UseGeneralDispersionMu "False"\n  .Rho "0.0"\n  .ThermalType "Normal"\n'
     '  .ThermalConductivity "0.3"\n  .SetActiveMaterial "all"\n  .Colour "0.6", "0.8", "0.5"\n  .Wireframe "False"\n'
     '  .Transparency "0"\n  .Create\nEnd With'),
    ("define material: Cu_lossy",
     'With Material\n  .Reset\n  .Name "Cu_lossy"\n  .Folder ""\n  .FrqType "all"\n  .Type "Lossy metal"\n  .SetMaterialUnit "GHz", "mm"\n'
     '  .Mu "1.0"\n  .Sigma "sigCu"\n  .Rho "8930.0"\n  .ThermalType "PTC"\n  .ThermalConductivity "401.0"\n'
     '  .SetActiveMaterial "all"\n  .Colour "1", "0.6", "0.2"\n  .Wireframe "False"\n  .Transparency "0"\n  .Create\nEnd With'),
    ("change material: platy -> FR4_KB6160",
     'Solid.ChangeMaterial "component1:solid1", "FR4_KB6160"\nSolid.ChangeMaterial "component1:solid6", "FR4_KB6160"'),
    ("change material: med -> Cu_lossy",
     "\n".join('Solid.ChangeMaterial "component1:%s", "Cu_lossy"' % s
               for s in ("solid2", "solid3", "solid4", "solid8", "solid9", "solid10"))),
]
# eps2 (верхняя плата) в исходной модели = eps (4,45); у FR4_KB6160 eps общий для обеих плат


def info_vba(fn):
    return ('  Dim h As Integer, i As Long, n As String\n  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double\n'
            '  h = FreeFile\n  Open "%s" For Output As #h\n'
            '  Print #h, "shapes=" & Solid.GetNumberOfShapes\n'
            '  For i = 0 To Solid.GetNumberOfShapes - 1\n'
            '    n = Solid.GetNameOfShapeFromIndex(i)\n'
            '    Solid.GetLooseBoundingBoxOfShape n, x1, x2, y1, y2, z1, z2\n'
            '    Print #h, n & "|" & Solid.GetMaterialNameForShape(n) & "|" & x1 & "|" & x2 & "|" & y1 & "|" & y2 & "|" & z1 & "|" & z2 & "|" & Solid.GetVolume(n)\n'
            '  Next i\n'
            '  Print #h, "params=" & GetNumberOfParameters\n'
            '  Close #h' % fn)


def read_info(fn):
    lines = Path(fn).read_text(errors="replace").splitlines()
    out = dict(shapes={})
    for ln in lines:
        if ln.startswith("shapes="):
            out["n_shapes"] = int(ln.split("=")[1])
        elif ln.startswith("params="):
            out["n_params"] = int(ln.split("=")[1])
        elif "|" in ln:
            p = ln.split("|")
            out["shapes"][p[0]] = dict(mat=p[1], bb=[float(v.replace(",", ".")) for v in p[2:8]], vol=float(p[8].replace(",", ".")))
    return out


def save_json(p, d):
    Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


# ------------------------------------------------------------------ дальнее поле
def ff_points():
    """Сетка (theta 0..180 шаг 3, phi 0..357 шаг 3) + сечения phi = 0/90/180/270, theta 0..180 шаг 1."""
    grid = [(t, p) for t in range(0, 181, 5) for p in range(0, 360, 5)]     # 3° (исходная модель) -> 5°: выгрузка в 2,4 раза быстрее
    cuts = [(t, p) for p in (0, 90, 180, 270) for t in range(0, 181, 1)]
    return grid, cuts


def ff_name(fr):
    return "farfield (f=%g)" % fr


def export_ff(prj, workdir, freqs):
    """Комплексные E_theta/E_phi (режим efield) на сетке и сечениях + калибровка по реализованному усилению
    в зените (theta=0) + КПД излучения/полный из FarfieldPlot. Возвращает dict по частотам."""
    grid, cuts = ff_points()
    pts = grid + cuts
    workdir = Path(workdir)
    out = {}
    for fr in freqs:
        addpts = "\n".join('  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, p, fr) for t, p in pts)
        fn = workdir / ("ff_%g.txt" % fr)
        cf = workdir / ("cal_%g.txt" % fr)
        done = False
        if fn.exists() and cf.exists():                 # продолжение прерванной выгрузки
            try:
                done = sum(1 for _ in open(fn)) == len(pts) and "tot=" in cf.read_text()
            except Exception:
                done = False
        code = ('  SelectTreeItem "Farfields\\%s [1]"\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plot\n'
                '%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim a, b, c, e, i As Long, h As Integer\n'
                '  a = FarfieldPlot.GetList("Spherical linear theta re")\n  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
                '  c = FarfieldPlot.GetList("Spherical linear phi re")\n  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i)\n  Next i\n  Close #h\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n'
                '  Dim g As Double\n  g = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n  Print #h, "grz=" & g\n'
                '  Print #h, "rad=" & FarfieldPlot.GetRadiationEfficiency\n  Print #h, "tot=" & FarfieldPlot.GetTotalEfficiency\n'
                '  Close #h' % (ff_name(fr), addpts, fn, cf))
        if not done:
            vba(prj, code, 1800)
        arr = np.array([[float(x.replace(",", ".")) for x in line.split()] for line in open(fn)])
        cal = {}
        for line in open(cf):
            k, v = line.strip().split("=")
            cal[k] = float(v.replace(",", "."))
        out[fr] = dict(Et=arr[:, 0] + 1j * arr[:, 1], Ep=arr[:, 2] + 1j * arr[:, 3], **cal)
    return out, grid, cuts


def ff_metrics(ff, grid, cuts):
    """Реализованное усиление (сетка, сечения), КПД, направление максимума, поляризация (доля x/y Людвиг-3 в зените)."""
    ng = len(grid)
    th = np.radians([t for t, _ in grid + cuts]); ph = np.radians([p for _, p in grid + cuts])
    res = {}
    for fr, d in ff.items():
        Et, Ep = d["Et"], d["Ep"]
        e2 = np.abs(Et) ** 2 + np.abs(Ep) ** 2
        cal = d["grz"] / e2[0]                       # точка 0 сетки: theta=0, phi=0
        G = cal * e2
        # Людвиг-3 (опорная ось x): co = x-компонента, cross = y
        Ex = Et * np.cos(ph) - Ep * np.sin(ph)           # Людвиг-3, опорная поляризация x
        Ey = Et * np.sin(ph) + Ep * np.cos(ph)
        k = int(np.argmax(G[:ng]))
        res[fr] = dict(G=G, Gt=cal * np.abs(Et) ** 2, Gp=cal * np.abs(Ep) ** 2, Gx=cal * np.abs(Ex) ** 2, Gy=cal * np.abs(Ey) ** 2,
                       gmax_dbi=float(10 * np.log10(G[:ng].max())), gz_dbi=float(10 * np.log10(G[0])),
                       dir_max=(grid[k][0], grid[k][1]), rad=d.get("rad"), tot=d.get("tot"))
    return res
