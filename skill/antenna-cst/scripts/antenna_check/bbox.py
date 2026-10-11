# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, r"C:\WORK\antenna_check")
from lib_cst import get_project, run_vba
de, prj = get_project()
vba = r'''
Sub Main()
  Dim s As String, i As Integer, n As String
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    Pick.ClearAllPicks
    s = s & n & "  vol=" & Solid.GetVolume(n) & vbCrLf
  Next i
  Dim xmin As Double, xmax As Double, ymin As Double, ymax As Double, zmin As Double, zmax As Double
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape(n, xmin, xmax, ymin, ymax, zmin, zmax)
    s = s & n & " bbox x[" & xmin & "," & xmax & "] y[" & ymin & "," & ymax & "] z[" & zmin & "," & zmax & "]" & vbCrLf
  Next i
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\bbox.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
print(run_vba(prj, vba, r"C:\WORK\antenna_check\cst_run\bbox.txt"))
