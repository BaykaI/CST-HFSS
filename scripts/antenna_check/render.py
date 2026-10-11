# -*- coding: utf-8 -*-
import sys, time
from pathlib import Path
import cst.interface as ci
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(3)
de = ci.DesignEnvironment()
prj = de.open_project(r"C:\WORK\antenna_check\cst_run\plate.cst")
vba = r'''
Sub Main()
  StoreParameter "H_pl", "200"
  StoreParameter "W_top", "212"
  StoreParameter "W_bot", "19"
  StoreParameter "h_gap", "1.5"
  RebuildOnParametricChange False, False
  Dim s As String, f As Integer
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  Dim i As Integer, n As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape(n, x1, x2, y1, y2, z1, z2)
    s = s & n & " x[" & x1 & ".." & x2 & "] y[" & y1 & ".." & y2 & "] z[" & z1 & ".." & z2 & "]" & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\render.txt" For Output As #f
  Print #f, s
  Close #f
  ' вид и снимок
  On Error Resume Next
  SelectTreeItem("Components")
  Plot.RestoreView "Perspective"
  Plot.Update
  Plot.StoreImage "C:\WORK\antenna_check\cst_run\export\antenna_3d.png", 1400, 1000
  On Error GoTo 0
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\render.txt").read_text(errors="replace"))
img = Path(r"C:\WORK\antenna_check\cst_run\export\antenna_3d.png")
print("снимок:", img.exists(), img.stat().st_size if img.exists() else "-")
prj.save()
