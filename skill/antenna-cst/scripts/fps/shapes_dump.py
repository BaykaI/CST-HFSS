"""Габариты всех тел проекта CST -> печать по фильтру имени (regex) и минимальному z."""
import re
import sys
import tempfile

import cst.interface as ci

prj_path, pat = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "."
zmin = float(sys.argv[3]) if len(sys.argv) > 3 else -1e9
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    prj = de.open_project(prj_path)
    out = tempfile.gettempdir() + "\\cst_shapes2.txt"
    prj.schematic.execute_vba_code('''Sub Main()
  Dim i As Long, n As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  Open "%s" For Output As #1
  For i = 0 To Solid.GetNumberOfShapes - 1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape n, x1, x2, y1, y2, z1, z2
    Print #1, n & ";" & x1 & ";" & x2 & ";" & y1 & ";" & y2 & ";" & z1 & ";" & z2
  Next i
  Close #1
End Sub''' % out)
finally:
    de.close()
for line in open(out, encoding="cp1251", errors="ignore"):
    p = line.strip().split(";")
    if len(p) < 7 or not re.search(pat, p[0]):
        continue
    v = [float(x.replace(",", ".")) for x in p[1:]]
    if v[4] >= zmin:
        print("%-14s x %7.2f..%7.2f  y %7.2f..%7.2f  z %7.2f..%7.2f" % (p[0], *v))
