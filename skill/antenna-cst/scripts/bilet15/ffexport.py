# -*- coding: utf-8 -*-
"""Выгрузка ДН из готового проекта: сечения phi=0 (H, xz) и phi=90 (E, yz), theta -180..180 шаг 1,
комплексные E_theta/E_phi + реализованное усиление (абс.) для калибровки.
  ffexport.py run_tag f1,f2,...   -> runs/<tag>/ffcut.npz"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

tag = sys.argv[1]
freqs = [float(x) for x in sys.argv[2].split(",")]
d = dl.ROOT / "runs" / tag
de = dl.start_de()
prj = de.open_project(str(d / (tag + ".cst")))
th = np.arange(-180, 181, 1)
pts = []
for ph in (0, 90):
    for t in th:
        pts.append((t, ph) if t >= 0 else (-t, ph + 180))
out = {"th": th}
try:
    for f in freqs:
        fn = d / ("ffc_%s.txt" % dl.ff_name(f))
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (a, b, f)
                        for a, b in pts)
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
        Et = arr[:, 0] + 1j * arr[:, 1]
        Ep = arr[:, 2] + 1j * arr[:, 3]
        G = arr[:, 4]
        e2 = np.abs(Et) ** 2 + np.abs(Ep) ** 2
        Gt = G * np.abs(Et) ** 2 / np.maximum(e2, 1e-30)
        Gp = G * np.abs(Ep) ** 2 / np.maximum(e2, 1e-30)
        n = len(th)
        k = dl.ff_name(f)
        out[k + "_H_co"], out[k + "_H_x"] = Gp[:n], Gt[:n]          # phi=0: ток по y -> E_phi основная
        out[k + "_E_co"], out[k + "_E_x"] = Gt[n:], Gp[n:]          # phi=90: E_theta основная
        print(k, "G max %.2f dBi" % (10 * np.log10(G.max())), flush=True)
    np.savez(d / "ffcut.npz", **out)
finally:
    prj.close()
