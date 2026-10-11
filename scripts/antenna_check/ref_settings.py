# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
cp = Path(r"C:\WORK\antenna_check\cst_run\A34_W125_reference.cst")
de, prj = get_project(cp)
vba = r'''
Sub Main()
  Dim s As String, i As Integer
  s = "fmin=" & Solver.GetFmin & " fmax=" & Solver.GetFmax & vbCrLf
  s = s & "cells=" & Mesh.GetNumberOfMeshCells & vbCrLf
  s = s & "nx=" & Mesh.GetNx & " ny=" & Mesh.GetNy & " nz=" & Mesh.GetNz & vbCrLf
  s = s & "nsolids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    s = s & "shape: " & Solid.GetNameOfShapeFromIndex(i) & vbCrLf
  Next i
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\ref_settings.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\ref_settings.txt").read_text(encoding="utf-8", errors="replace"))
