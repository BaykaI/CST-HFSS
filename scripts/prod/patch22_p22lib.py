# -*- coding: utf-8 -*-
"""Общие функции для патча с двумя U-щелями (2,2-2,9 ГГц): копии проекта CST, свой DE, расчёт, выгрузка результатов.
Оригинал (src/patch22.cst) не меняется: каждый расчёт - в своей копии в runs/<tag>/."""
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\prod\patch22")
SRC = W / "src" / "patch22.cst"
RUNS = W / "runs"
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
FF_FREQS = [2.2, 2.55, 2.9]                       # ДН: края и центр полосы
EFF_FREQS = [round(2.1 + 0.05 * i, 3) for i in range(19)]   # КПД/усиление по частоте 2,10..3,00


def start_de():
    import atexit
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de


def copy_project(src, tag):
    """Копия проекта (файл .cst + распакованная папка) в runs/<tag>/<tag>.cst."""
    src = Path(src)
    d = RUNS / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    dst = d / (tag + ".cst")
    shutil.copy2(src, dst)
    sd = src.with_suffix("")
    if sd.is_dir():
        shutil.copytree(sd, d / tag, ignore=shutil.ignore_patterns("*.lok", "Result", "Temp"))
    for p in d.rglob("*.lok"):
        p.unlink()
    return dst


def V(prj, code, t=1800):
    return prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)


def solids_info(prj, fn):
    """Список тел: имя, материал, габарит, объём."""
    V(prj, '''  Dim h As Integer, i As Long, n As String, x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double
  h = FreeFile
  Open "%s" For Output As #h
  For i = 0 To Solid.GetNumberOfShapes - 1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape n, x0, x1, y0, y1, z0, z1
    Print #h, n & ";" & Solid.GetMaterialNameForShape(n) & ";" & x0 & ";" & x1 & ";" & y0 & ";" & y1 & ";" & z0 & ";" & z1 & ";" & Solid.GetVolume(n)
  Next i
  Close #h''' % fn, 600)
    out = []
    for ln in Path(fn).read_text(errors="replace").splitlines():
        a = ln.split(";")
        if len(a) >= 9:
            out.append(dict(name=a[0], mat=a[1], bb=[float(v.replace(",", ".")) for v in a[2:8]], vol=float(a[8].replace(",", "."))))
    return out


def params(prj, fn):
    V(prj, '''  Dim h As Integer, i As Long
  h = FreeFile
  Open "%s" For Output As #h
  For i = 0 To GetNumberOfParameters - 1
    Print #h, GetParameterName(i) & "=" & GetParameterSValue(i) & "=" & CStr(GetParameterNValue(i))
  Next i
  Close #h''' % fn, 300)
    out = {}
    for ln in Path(fn).read_text(errors="replace").splitlines():
        a = ln.split("=")
        if len(a) >= 3:
            out[a[0].strip()] = (a[1].strip(), float(a[-1].strip().replace(",", ".")))
    return out


def solve(prj, workdir, timeout=7200):
    t0 = time.time()
    f = Path(workdir) / "_solver.txt"
    V(prj, '  Dim ok As Boolean\n  ok = Solver.Start\n  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
           '  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n  Close #h' % f, timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_1d(path, tp):
    import cst.results as cr
    m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


def tree(path):
    import cst.results as cr
    return cr.ProjectFile(str(path), allow_interactive=True).get_3d().get_tree_items()


def vswr(s):
    g = np.abs(s)
    return (1 + g) / (1 - np.minimum(g, 0.9999))


FFNAME = "farfield (broadband) [1]"


def ff_eff(prj, workdir, freqs=EFF_FREQS, ffname=FFNAME):
    """КПД излучательный/полный и реализованное усиление: максимум по сфере (сетка 2°x5°) и в нормали (θ=0)."""
    fn = Path(workdir) / "ff_eff.txt"
    th = np.arange(0, 180.1, 2.0); ph = np.arange(0, 360, 5.0)
    code = ['  Dim h As Integer, a, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in freqs:
        pts = "\n".join('  FarfieldPlot.AddListEvaluationPoint %.3f, %.3f, 0, "spherical", "frequency", %g' % (t, p, fr) for t in th for p in ph)
        code += ['  SelectTreeItem "Farfields\\%s"' % ffname, '  FarfieldPlot.Reset', '  FarfieldPlot.SetFrequency "%g"' % fr,
                 '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear True', '  FarfieldPlot.Plot',
                 '  Print #h, "E %g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr,
                 pts, '  FarfieldPlot.CalculateList ""', '  a = FarfieldPlot.GetList("Spherical abs")',
                 '  For i = 0 To UBound(a)', '    Print #h, a(i)', '  Next i']
    code.append('  Close #h')
    V(prj, "\n".join(code), 7200)
    lines = [ln.strip() for ln in open(fn) if ln.strip()]
    n = len(th) * len(ph); i = 0; out = {}
    while i < len(lines):
        a = lines[i].split(); k = "%.3f" % float(a[1])
        G = np.array([float(v.replace(",", ".")) for v in lines[i + 1:i + 1 + n]]).reshape(len(th), len(ph))
        out[k] = dict(eff_rad=float(a[2].replace(",", ".")), eff_tot=float(a[3].replace(",", ".")),
                      g_max=float(10 * np.log10(G.max())), g_bs=float(10 * np.log10(G[0].mean())),
                      th_max=float(th[np.unravel_index(G.argmax(), G.shape)[0]]), ph_max=float(ph[np.unravel_index(G.argmax(), G.shape)[1]]))
        i += 1 + n
    return out


def ff_cuts(prj, workdir, freqs=FF_FREQS, ffname=FFNAME, step=1.0):
    """Сечения ДН φ=0 и φ=90 (θ от -180 до 180) - реализованное усиление, компоненты θ и φ (линейно, по мощности)."""
    fn = Path(workdir) / "ff_cuts.txt"
    th = np.arange(0, 180.01, step)
    code = ['  Dim h As Integer, a, b, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in freqs:
        pts = []
        for p in (0, 90, 180, 270):
            pts += ['  FarfieldPlot.AddListEvaluationPoint %.3f, %.3f, 0, "spherical", "frequency", %g' % (t, p, fr) for t in th]
        code += ['  SelectTreeItem "Farfields\\%s"' % ffname, '  FarfieldPlot.Reset', '  FarfieldPlot.SetFrequency "%g"' % fr,
                 '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear True', '  FarfieldPlot.Plot',
                 "\n".join(pts), '  FarfieldPlot.CalculateList ""',
                 '  a = FarfieldPlot.GetList("Spherical linear theta abs")', '  b = FarfieldPlot.GetList("Spherical linear phi abs")',
                 '  Print #h, "F %g"' % fr,
                 '  For i = 0 To UBound(a)', '    Print #h, a(i) & " " & b(i)', '  Next i']
    code.append('  Close #h')
    V(prj, "\n".join(code), 3600)
    lines = [ln.strip() for ln in open(fn) if ln.strip()]
    out = {"theta": th}; i = 0; n = 4 * len(th)
    while i < len(lines):
        k = "%.3f" % float(lines[i].split()[1].replace(",", "."))
        arr = np.array([[float(v.replace(",", ".")) for v in ln.split()] for ln in lines[i + 1:i + 1 + n]])
        out[k] = arr.reshape(4, len(th), 2)            # [phi 0/90/180/270, theta, (Gth, Gph)] линейно
        i += 1 + n
    return out


def export_images(prj, outdir, prefix=""):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    res = {}
    for view, nm in (("Perspective", "persp"), ("Top", "top"), ("Bottom", "bottom")):
        p = outdir / ("%smodel_%s.png" % (prefix, nm))
        try:
            V(prj, ' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n Plot.ZoomToStructure\n'
                   ' Plot.Update\n Plot.ExportImage "%s", 1600, 1100' % (view, p), 600)
            res[nm] = p.exists()
        except Exception as e:
            res[nm] = repr(e)[:150]
    return res
