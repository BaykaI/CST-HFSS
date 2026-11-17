# -*- coding: utf-8 -*-
"""Диагностика ДН фрагмента: точки θ = 0..30 в плоскости φ = 0 в режимах directivity, gain, realized gain, efield."""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

tag = sys.argv[1]
d = Path(r"C:\WORK\starlink_mini\cst\arr") / tag
de = cell.start_de(clean=False)
prj = de.open_project(str(d / (tag + ".cst")))
try:
    out = d / "_ffchk.txt"
    pts = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, 0, 0, "spherical", "frequency", 11.7' % t for t in (0, 5, 10, 20, 30))
    modes = ["directivity", "gain", "realized gain", "efield"]
    code = '  Dim h As Integer, i As Long, g\n  h = FreeFile\n  Open "%s" For Output As #h\n' % out
    code += '  Print #h, "дерево: " & Resulttree.GetFirstChildName("Farfields")\n'
    for m in modes:
        code += ('  SelectTreeItem "Farfields\\ff11700 [beam]"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetAxesType "user"\n'
                 '  FarfieldPlot.Phistart 1, 0, 0\n  FarfieldPlot.Thetastart 0, 0, 1\n  FarfieldPlot.SetPlotMode "%s"\n'
                 '  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n%s\n'
                 '  FarfieldPlot.CalculateList ""\n  g = FarfieldPlot.GetList("Spherical abs")\n'
                 '  Print #h, "%s:"\n  For i = 0 To UBound(g)\n    Print #h, g(i)\n  Next i\n'
                 '  Print #h, "rad=" & FarfieldPlot.GetRadiationEfficiency & " tot=" & FarfieldPlot.GetTotalEfficiency\n'
                 % (m, pts, m))
    code += '  Close #h'
    prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=1800)
    print(out.read_text(errors="replace"))
finally:
    prj.close()
