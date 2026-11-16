# -*- coding: utf-8 -*-
"""ДН Вивальди из готового проекта. Плата в xy, раскрыв к +y, поле щели вдоль x.
Плоскость E = xy (theta=90, угол от оси +y), плоскость H = yz (phi=90, угол от оси +y к +z).
Основная поляризация в обеих плоскостях E_phi, кросс E_theta.
  ffexport_viv.py run_tag f1,f2,...   -> runs/<tag>/ffcut.npz (угол a от направления излучения, -180..180)"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\viv20")
sys.path.insert(0, r"C:\WORK\bilet15")
import viv20 as vv
import dplib as dl

tag = sys.argv[1]
freqs = [float(x) for x in sys.argv[2].split(",")]
d = vv.ROOT / "runs" / tag
de = vv.start_de()
prj = de.open_project(str(d / (tag + ".cst")))
a = np.arange(-180, 181, 1)
pts = []
for q in a:                       # E: theta=90, phi = 90 - q (q>0 к -x... знак не важен, ДН симметрична)
    pts.append((90.0, (90 - q) % 360))
for q in a:                       # H: в плоскости yz, угол от +y к +z: theta = 90 - q
    t = 90 - q
    pts.append((t, 90.0) if 0 <= t <= 180 else ((-t, 270.0) if t < 0 else (360 - t, 270.0)))
out = {"a": a}
try:
    for f in freqs:
        fn = d / ("ffc_%s.txt" % dl.ff_name(f))
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (t, p, f)
                        for t, p in pts)
        code = ('  SelectTreeItem "Farfields\\%s [1]"\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim a, b, c, e, i As Long, h As Integer\n'
                '  a = FarfieldPlot.GetList("Spherical linear theta re")\n  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
                '  c = FarfieldPlot.GetList("Spherical linear phi re")\n  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim g\n  g = FarfieldPlot.GetList("Spherical abs")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i) & " " & g(i)\n  Next i\n  Close #h'
                % (dl.ff_name(f), add, add, fn))
        prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=1800)
        arr = np.array([[float(x.replace(",", ".")) for x in line.split()] for line in open(fn)])
        Et, Ep, G = arr[:, 0] + 1j * arr[:, 1], arr[:, 2] + 1j * arr[:, 3], arr[:, 4]
        e2 = np.maximum(np.abs(Et) ** 2 + np.abs(Ep) ** 2, 1e-30)
        Gt, Gp = G * np.abs(Et) ** 2 / e2, G * np.abs(Ep) ** 2 / e2
        n = len(a)
        k = dl.ff_name(f)
        out[k + "_E_co"], out[k + "_E_x"] = Gp[:n], Gt[:n]
        out[k + "_H_co"], out[k + "_H_x"] = Gp[n:], Gt[n:]
        i0 = n // 2
        print(k, "G(+y) %.2f дБи, max %.2f дБи, кросс(+y) %.1f дБ" % (
            10 * np.log10(G[i0]), 10 * np.log10(G.max()), 10 * np.log10(Gt[i0] / max(Gp[i0], 1e-30))), flush=True)
    np.savez(d / "ffcut.npz", **out)
finally:
    prj.close()
