# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project()
probe = r'''
Sub Main()
  Dim s As String
  Dim f As Integer
  On Error Resume Next
  Err.Clear : ParameterSweep.UseDistributedComputing (True)
  s = s & "ParameterSweep.UseDistributedComputing -> " & IIf(Err.Number=0,"OK","FAIL: " & Err.Description) & vbCrLf
  Err.Clear : FDSolver.UseDistributedComputing ("True")
  s = s & "FDSolver.UseDistributedComputing -> " & IIf(Err.Number=0,"OK","FAIL: " & Err.Description) & vbCrLf
  Err.Clear : Solver.UseDistributedComputing (True)
  s = s & "Solver.UseDistributedComputing -> " & IIf(Err.Number=0,"OK","FAIL: " & Err.Description) & vbCrLf
  Err.Clear : Optimizer.SetOptimizerType ("Trust_Region")
  s = s & "Optimizer.SetOptimizerType -> " & IIf(Err.Number=0,"OK","FAIL: " & Err.Description) & vbCrLf
  Err.Clear
  On Error GoTo 0
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\dcprobe.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(probe, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\dcprobe.txt").read_text(errors="replace"))
