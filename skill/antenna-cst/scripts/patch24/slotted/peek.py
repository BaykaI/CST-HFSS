# -*- coding: utf-8 -*-
"""Проверка геометрии сохранённого проекта: габариты тел и снимок. peek.py <проект.cst> <png>"""
import sys
from pathlib import Path

import ant

prj = Path(sys.argv[1])
png = Path(sys.argv[2])
c = ant.Cst(prj.parent / "peek_dummy.cst")
c.prj = c.de.open_project(str(prj))
out = prj.with_suffix(".bbox.txt")
c.V('  Dim n As Long, i As Long, s As String, h As Integer\n'
    '  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double\n'
    '  h = FreeFile\n  Open "%s" For Output As #h\n'
    '  n = Solid.GetNumberOfShapes\n'
    '  For i = 0 To n - 1\n    s = Solid.GetNameOfShapeFromIndex(i)\n'
    '    Solid.GetLooseBoundingBoxOfShape s, x0, x1, y0, y1, z0, z1\n'
    '    Print #h, s & " x " & x0 & " " & x1 & " y " & y0 & " " & y1 & " z " & z0 & " " & z1\n  Next i\n'
    '  Close #h' % out)
print(out.read_text(errors="replace"))
try:
    c.V('  Plot.ResetView\n  Plot.DrawBox False\n  Plot.Update\n'
        '  Plot.ExportImage "%s", 1200, 900' % png)
except Exception as e:
    print("снимок:", e)
c.close()
