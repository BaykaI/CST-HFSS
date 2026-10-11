# -*- coding: utf-8 -*-
"""Add a grounded quarter-wave parasitic strip for the upper band.

A galvanic branch cannot work: every current path from the port includes the 56 mm
feed run, capping any branch at ~1570 MHz, while 1710-1990 needs a ~48 mm path.
A strip attached to the GROUND arm is free of that constraint - its length alone
sets its resonance.

Attached at the return shoulder, running up beside the signal arm; the gap between
them sets the coupling.
"""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci

PROJ = Path(r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst")
de = ci.DesignEnvironment()
prj = de.open_project(str(PROJ))

setup = r'''
Sub Main()
  StoreParameter "L_par", "48"
  StoreParameter "alpha_par", "35"
  StoreParameter "w_par", "2.5"
  StoreParameter "x_par0", "x_gnd+L_ground_h"
  StoreParameter "z_par0", "z_shoulder_L"
End Sub
'''
prj.schematic.execute_vba_code(setup, timeout=600)

vba = r'''
Dim pr_i As Integer, pr_s As Double, pr_side As Double
Dim pr_ax As Double, pr_az As Double, pr_px As Double, pr_pz As Double
Dim pr_x0 As Double, pr_z0 As Double, pr_x1 As Double, pr_z1 As Double
Dim pr_L As Double, pr_w As Double, pr_a As Double
pr_L = RestoreDoubleParameter("L_par")
pr_w = RestoreDoubleParameter("w_par")
pr_a = RestoreDoubleParameter("alpha_par")*RestoreDoubleParameter("deg_to_rad")
pr_x0 = RestoreDoubleParameter("x_par0")
pr_z0 = RestoreDoubleParameter("z_par0")
pr_ax = Sin(pr_a) : pr_az = Cos(pr_a)
pr_px = pr_az : pr_pz = -pr_ax
pr_x1 = pr_x0 + pr_L*pr_ax : pr_z1 = pr_z0 + pr_L*pr_az
If pr_z1 > RestoreDoubleParameter("H_sub") Then Err.Raise 513, , "Parasite tip above board"
For pr_i = 0 To 1
  pr_side = 1 - 2*pr_i
  With Extrude
    .Reset
    .Name "Parasite" & CStr(pr_i)
    .Component "Antenna"
    .Material "PEC"
    .Mode "Pointlist"
    .Height "t_cu"
    .Twist "0"
    .Taper "0"
    .Origin "0", "-t_sub/2-t_cu", "t_ref"
    .Uvector "1", "0", "0"
    .Vvector "0", "0", "1"
    .Point Replace(CStr(pr_side*(pr_x0 + pr_px*pr_w/2)), ",", "."), Replace(CStr(pr_z0 + pr_pz*pr_w/2), ",", ".")
    .LineTo Replace(CStr(pr_side*(pr_x1 + pr_px*pr_w/2)), ",", "."), Replace(CStr(pr_z1 + pr_pz*pr_w/2), ",", ".")
    .LineTo Replace(CStr(pr_side*(pr_x1 - pr_px*pr_w/2)), ",", "."), Replace(CStr(pr_z1 - pr_pz*pr_w/2), ",", ".")
    .LineTo Replace(CStr(pr_side*(pr_x0 - pr_px*pr_w/2)), ",", "."), Replace(CStr(pr_z0 - pr_pz*pr_w/2), ",", ".")
    .Create
  End With
Next pr_i
Solid.Add "Antenna:Ground", "Antenna:Parasite0"
Solid.Add "Antenna:Ground", "Antenna:Parasite1"
'''
prj.model3d.add_to_history("Parasitic upper-band arms", vba)
print("history block added", flush=True)

chk = r'''
Sub Main()
  Dim s As String, i As Integer, n As String, f As Integer
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape(n, x1, x2, y1, y2, z1, z2)
    s = s & n & "  vol=" & Solid.GetVolume(n) & "  z[" & z1 & ".." & z2 & "] x[" & x1 & ".." & x2 & "]" & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\parcheck.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(chk, timeout=600)
prj.save()
print(Path(r"C:\WORK\antenna_check\cst_run\parcheck.txt").read_text(errors="replace"))
