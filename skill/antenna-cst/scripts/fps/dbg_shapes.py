import sys
import cst.interface as ci
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
prj = de.open_project(r"C:\WORK\fps\work\pltest.cst")
out = r"C:\WORK\fps\dbg.txt"
prj.schematic.execute_vba_code('Sub Main()\n  Dim h As Integer, i As Integer, n As String\n  h = FreeFile\n  Open "%s" For Output As #h\n'
  '  For i = 0 To Solid.GetNumberOfShapes - 1\n    n = Solid.GetNameOfShapeFromIndex(i)\n'
  '    Print #h, n & " vol=" & Solid.GetVolume(n) & " mat=" & Solid.GetMaterialNameForShape(n)\n  Next i\n'
  '  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double\n'
  '  Solid.GetLooseBoundingBoxOfShape "PS:Qxp", x0, x1, y0, y1, z0, z1\n'
  '  Print #h, "Qxp bbox " & x0 & " " & x1 & " " & y0 & " " & y1 & " " & z0 & " " & z1\n  Close #h\nEnd Sub\n' % out, timeout=600)
de.close()
print(open(out, encoding="cp1251", errors="replace").read())
