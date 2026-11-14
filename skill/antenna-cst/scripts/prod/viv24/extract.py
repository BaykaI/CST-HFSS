# -*- coding: utf-8 -*-
"""Выгрузка результатов расчёта run\\<tag>: S11, КПД, мощности, ДН (сечения E и H через 1°, сфера через 5°)
на всех частотах мониторов, картинки модели и 3D-ДН (опция img=1). Свой DE, в конце закрывается.
Система координат модели: плата в плоскости XY, x поперёк, y вдоль (от разъёма y=0 к раскрыву), z - нормаль.
Ось излучения +y: theta=90, phi=90.  E-плоскость = плоскость платы (theta=90, phi 0..360),
H-плоскость = YZ (phi=90 и 270, theta 0..180).
  extract.py tag [img=1]"""
import atexit
import json
import sys
from pathlib import Path

import numpy as np
import cst.interface as ci
import cst.results as cr

ROOT = Path(r"C:\WORK\prod\viv24")
NAME = "Vivaldi_2.4GHz_91x171"
TAG = sys.argv[1]
OPT = dict(a.split("=", 1) for a in sys.argv[2:])
D = ROOT / "run" / TAG
PRJ = D / (NAME + ".cst")
FF = json.load(open(D / "run.json", encoding="utf-8"))["ff"]
out = {}

# ---- 1D результаты (без DE)
m3 = cr.ProjectFile(str(PRJ), allow_interactive=True).get_3d()
items = m3.get_tree_items()
(D / "tree.txt").write_text("\n".join(items), encoding="utf-8")


def get1d(path):
    ids = m3.get_run_ids(path)
    it = m3.get_result_item(path, run_id=max(ids))
    return np.array(it.get_xdata(), dtype=float), np.array(it.get_ydata(), dtype=complex)


for key, path in (("s11", r"1D Results\S-Parameters\S1,1"), ("erad", r"1D Results\Efficiencies\Rad. Efficiency [1]"),
                  ("etot", r"1D Results\Efficiencies\Tot. Efficiency [1]"),
                  ("pacc", r"1D Results\Power\Excitation [1]\Power Accepted"),
                  ("prad", r"1D Results\Power\Excitation [1]\Power Radiated"),
                  ("pdiel", r"1D Results\Power\Excitation [1]\Loss in Dielectrics"),
                  ("pmet", r"1D Results\Power\Excitation [1]\Loss in Metals"),
                  ("zline", r"1D Results\Port Information\Line Impedance\1(1)")):
    try:
        x, y = get1d(path)
        out["f_" + key] = x; out[key] = y
        print(key, len(x), flush=True)
    except Exception as e:
        print("нет", key, repr(e)[:100], flush=True)
if OPT.get("ffonly") != "0" and OPT.get("noff") == "1":
    np.savez(D / "data.npz", **out); sys.exit(0)

# ---- дальнее поле через DE
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
atexit.register(de.close)
prj = de.open_project(str(PRJ))
V = lambda code, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
# Оси дальнего поля задаются явно (theta от +z, phi от +x): в истории проекта разработчика оси пользовательские
# (Thetastart = +y), и без этого список точек считается в них.
AX = ('  FarfieldPlot.SetAxesType "user"\n  FarfieldPlot.Phistart "1.0", "0.0", "0.0"\n'
      '  FarfieldPlot.Thetastart "0.0", "0.0", "1.0"\n  FarfieldPlot.PolarizationVector "0.0", "1.0", "0.0"\n'
      '  FarfieldPlot.SetCoordinateSystemType "spherical"\n  FarfieldPlot.SetAutomaticCoordinateSystem "False"\n')
SETS = {"E": [(90.0, float(p)) for p in range(0, 360)],
        "H": [(float(t), 90.0) for t in range(0, 181)] + [(float(t), 270.0) for t in range(180, -1, -1)],
        "grid": [(float(t), float(p)) for t in range(0, 181, 5) for p in range(0, 360, 5)]}
for f in FF:
    for nm, pts in SETS.items():
        for mode, key in (("realized gain", "rg"),) + ((("directivity", "dir"),) if nm == "grid" else ()):
            fn = D / ("ff_%s_%s_%g.txt" % (key, nm, f))
            body = "\n".join('  FarfieldPlot.AddListEvaluationPoint %.4f, %.4f, 0, "spherical", "frequency", %g' % (t, p, f) for t, p in pts)
            V(('  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n' % f) + AX +
              ('  FarfieldPlot.SetPlotMode "%s"\n'
               '  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
               '  Dim a, i As Long, h As Integer\n  a = FarfieldPlot.GetList("Spherical abs")\n'
               '  h = FreeFile\n  Open "%s" For Output As #h\n  For i = 0 To UBound(a)\n    Print #h, a(i)\n  Next i\n  Close #h'
               % (mode, body, fn)))
            g = np.array([float(s.strip().replace(",", ".")) for s in open(fn) if s.strip()])
            out["%s_%s_%g" % (key, nm, f)] = 10 * np.log10(np.maximum(g, 1e-9))
    print("ДН", f, "макс. реализ. усиление %.2f дБи, по оси +y %.2f дБи" % (out["rg_grid_%g" % f].max(), out["rg_E_%g" % f][90]),
          flush=True)
for nm, pts in SETS.items():
    out["pts_" + nm] = np.array(pts)
out["ff"] = np.array(FF)
np.savez(D / "data.npz", **out)

if OPT.get("img") == "1":
    imgs = D / "img"; imgs.mkdir(exist_ok=True)
    for view, nm in (("Front", "top"), ("Back", "bottom"), ("Perspective", "persp")):
        try:
            V(' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n Plot.ZoomToStructure\n'
              ' Plot.Update\n Plot.ExportImage "%s", 1800, 1100' % (view, imgs / ("model_%s.png" % nm)), 600)
        except Exception as e:
            print("картинка", nm, repr(e)[:150])
    for f in (2.3, 2.4, 2.5):
        try:
            V('  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
              '  FarfieldPlot.PlotType "3d"\n  FarfieldPlot.SetScaleLinear False\n  FarfieldPlot.Plot\n  Plot.RestoreView "Perspective"\n'
              '  Plot.Update\n  Plot.ExportImage "%s", 1400, 1100' % (f, imgs / ("ff3d_%g.png" % f)), 600)
        except Exception as e:
            print("3D ДН", f, repr(e)[:150])
prj.close()
print("ok", D / "data.npz")
