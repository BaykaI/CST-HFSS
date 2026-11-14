# -*- coding: utf-8 -*-
"""Поиск имён круговых составляющих в FarfieldPlot (CalculatePoint / GetList) на сохранённом проекте."""
import sys
from pathlib import Path

import cst.interface as ci

prj_path = sys.argv[1]
out = Path(r"C:\WORK\patch24\stacked\work\cpnames.txt")
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
import atexit
atexit.register(lambda: de.close() if de.is_connected() else None)
prj = de.open_project(prj_path)
V = lambda c, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
comps = ["spherical abs", "spherical theta", "spherical phi", "spherical circular left", "spherical circular right",
         "spherical left", "spherical right", "circular left", "circular right", "spherical circular left abs",
         "spherical circular right abs", "spherical linear theta abs", "spherical axial ratio", "axial ratio",
         "spherical circular axial ratio", "spherical circular left re", "spherical circular left im",
         "spherical circular right re", "spherical circular right im"]
lists = ["Spherical circular left abs", "Spherical circular right abs", "Spherical circular left re",
         "Spherical circular left im", "Spherical circular right re", "Spherical circular right im",
         "Spherical axial ratio", "Spherical circular axial ratio", "Spherical left abs", "Spherical right abs",
         "Spherical linear theta abs", "Spherical linear theta re", "Spherical linear theta im",
         "Spherical linear phi re", "Spherical linear phi im", "Spherical circular axialratio", "Axial ratio"]
code = ('  SelectTreeItem "Farfields\\farfield (f=2.45) [1]"\n  FarfieldPlot.Reset\n'
        '  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear "True"\n'
        '  Dim h As Integer, v As Double, L\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  On Error Resume Next\n' % out)
for c in comps:
    for (t, p) in ((0, 0), (30, 0), (30, 90)):
        code += ('  v = -999\n  Err.Clear\n  v = FarfieldPlot.CalculatePoint(%d, %d, "%s", "")\n'
                 '  Print #h, "P|%s|%d|%d|" & v & "|" & Err.Description\n' % (t, p, c, c, t, p))
code += ('  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear "True"\n'
         '  FarfieldPlot.AddListEvaluationPoint 0, 0, 0, "spherical", "frequency", 2.45\n'
         '  FarfieldPlot.AddListEvaluationPoint 30, 0, 0, "spherical", "frequency", 2.45\n'
         '  FarfieldPlot.AddListEvaluationPoint 30, 90, 0, "spherical", "frequency", 2.45\n'
         '  FarfieldPlot.CalculateList ""\n')
for n in lists:
    code += ('  Err.Clear\n  L = Empty\n  L = FarfieldPlot.GetList("%s")\n'
             '  If IsArray(L) Then\n    Print #h, "L|%s|" & L(0) & "|" & L(1) & "|" & L(2)\n'
             '  Else\n    Print #h, "L|%s|none|" & Err.Description\n  End If\n' % (n, n, n))
code += '  Close #h'
V(code)
de.close()
print(out.read_text(errors="replace"))
