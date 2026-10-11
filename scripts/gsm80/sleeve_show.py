# -*- coding: utf-8 -*-
"""Снимки модели рукавного диполя в CST и выгрузка ДН (реализованное усиление) в плоскостях phi=0 и phi=90."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

TAG = sys.argv[1] if len(sys.argv) > 1 else "show_yn15"
D = gl.ROOT / "runs" / TAG
OUT = Path(r"C:\WORK\gsm125"); OUT.mkdir(exist_ok=True)
de = gl.start_de()
prj = de.open_project(str(D / (TAG + ".cst")))
V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
for view, nm, reg in (("Front", "cst_top.png", "-14, -40, -1, 133, 40, 1"), ("Back", "cst_bottom.png", "-14, -40, -1, 133, 40, 1"),
                      ("Perspective", "cst_persp.png", None)):
    img = OUT / nm
    V(' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n %s\n Plot.Update\n'
      ' Plot.ExportImage "%s", 1600, 1000' % (view, ("Plot.ZoomToRegion " + reg) if reg else "Plot.ZoomToStructure", img))
ths = list(range(0, 181, 3))
for fr in (0.92, 1.795):
    for ph in (0, 90):
        fn = OUT / ("ff_%g_%d.txt" % (fr, ph))
        pts = "\n".join('  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, p, fr)
                        for p in (ph, ph + 180) for t in ths)
        V('  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
          '  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
          '  Dim a, i As Long, h As Integer\n  a = FarfieldPlot.GetList("Spherical abs")\n'
          '  h = FreeFile\n  Open "%s" For Output As #h\n  For i = 0 To UBound(a)\n    Print #h, a(i)\n  Next i\n  Close #h' % (fr, pts, fn))
prj.close(); de.close()
print("ok")
