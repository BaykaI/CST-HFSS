import sys; sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci
from lib_cst import get_project
de, prj = get_project(Path(r"C:\WORK\antenna_check\cst_run\plate.cst"))
vba = r'''
Sub Main()
  Dim s As String, f As Integer, i As Integer, n As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape(n, x1, x2, y1, y2, z1, z2)
    s = s & n & " vol=" & Solid.GetVolume(n) & " x[" & x1 & ".." & x2 & "] y[" & y1 & ".." & y2 & "] z[" & z1 & ".." & z2 & "]" & vbCrLf
  Next i
  s = s & "--- дерево 1D ---" & vbCrLf
  n = ResultTree.GetFirstChildName("1D Results")
  While n <> ""
    s = s & "  " & n & vbCrLf
    n = ResultTree.GetNextItemName(n)
  Wend
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\platediag.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\platediag.txt").read_text(encoding="utf-8", errors="replace"))
