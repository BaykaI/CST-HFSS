import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project(Path(r"C:\WORK\antenna_check\cst_run\flat.cst"))
probe = r'''
Sub Main()
  Dim s As String, f As Integer
  On Error Resume Next
  Optimizer.SelectParameter("H_t", True)
  Err.Clear : Optimizer.SetParameterMinMax("H_t", 40, 56)
  s = s & "SetParameterMinMax(n,min,max) -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetParameterRange("H_t", 40, 56)
  s = s & "SetParameterRange(n,min,max) -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetMinRange(40)
  s = s & "SetMinRange(v) -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetMaxRange(56)
  s = s & "SetMaxRange(v) -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetGoalOperator("<")
  s = s & "SetGoalOperator -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetGoalTarget(-10)
  s = s & "SetGoalTarget -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetGoalRange(0.824, 0.960)
  s = s & "SetGoalRange -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetGoalTargetOp("<")
  s = s & "SetGoalTargetOp -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear : Optimizer.SetGoal1DResultName("1D Results\S-Parameters\S1,1")
  s = s & "SetGoal1DResultName -> " & IIf(Err.Number=0,"OK","FAIL") & vbCrLf
  Err.Clear
  On Error GoTo 0
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\optprobe2.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(probe, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\optprobe2.txt").read_text(errors="replace"))
