import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(2)
de = ci.DesignEnvironment(); prj = de.open_project(r"C:\WORK\antenna_check\cst_run\flat.cst")
probe = r'''
Sub Main()
  Dim s As String, f As Integer
  On Error Resume Next
  Err.Clear : Optimizer.SetOptimizerType("Trust_Region")
  s = s & "SetOptimizerType Trust_Region -> " & IIf(Err.Number=0,"OK","FAIL " & Err.Description) & vbCrLf
  Err.Clear : Optimizer.ResetParameterList
  s = s & "ResetParameterList -> " & IIf(Err.Number=0,"OK","FAIL " & Err.Description) & vbCrLf
  Err.Clear : Optimizer.SelectParameter("H_t", True)
  s = s & "SelectParameter -> " & IIf(Err.Number=0,"OK","FAIL " & Err.Description) & vbCrLf
  Err.Clear : Optimizer.SetParameterMin("H_t", 40)
  s = s & "SetParameterMin -> " & IIf(Err.Number=0,"OK","FAIL " & Err.Description) & vbCrLf
  Err.Clear : Optimizer.SetParameterMax("H_t", 56)
  s = s & "SetParameterMax -> " & IIf(Err.Number=0,"OK","FAIL " & Err.Description) & vbCrLf
  Err.Clear : Optimizer.DeleteAllGoals
  s = s & "DeleteAllGoals -> " & IIf(Err.Number=0,"OK","FAIL " & Err.Description) & vbCrLf
  Err.Clear : Optimizer.AddGoal("1DC Primary Result")
  s = s & "AddGoal 1DC Primary Result -> " & IIf(Err.Number=0,"OK","FAIL " & Err.Description) & vbCrLf
  Err.Clear
  On Error GoTo 0
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\optprobe.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(probe, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\optprobe.txt").read_text(errors="replace"))
