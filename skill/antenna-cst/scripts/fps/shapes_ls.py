import sys
import tempfile

import cst.interface as ci

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    prj = de.open_project(sys.argv[1])
    out = tempfile.gettempdir() + "\\cst_shapes.txt"
    prj.schematic.execute_vba_code('''Sub Main()
  Dim i As Long, n As String
  Open "%s" For Output As #1
  For i = 0 To Solid.GetNumberOfShapes - 1
    n = Solid.GetNameOfShapeFromIndex(i)
    Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
    Solid.GetLooseBoundingBoxOfShape n, x1, x2, y1, y2, z1, z2
    Print #1, x1 & " " & x2 & " " & y1 & " " & y2 & " " & z1 & " " & z2
    Print #1, n & "  |  " & Solid.GetMaterialNameForShape(n) & "  | V=" & Solid.GetVolume(n) & "  A=" & Solid.GetArea(n)
  Next i
  Close #1
End Sub''' % out)
    print(open(out, encoding="cp1251", errors="ignore").read())
finally:
    de.close()
