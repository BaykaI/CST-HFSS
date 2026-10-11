# -*- coding: utf-8 -*-
"""Fresh CST instance + probe which DC VBA calls this version accepts."""
import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci

proj = r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst"
# close every stale instance first
for info in list(ci.running_design_environments()):
    try:
        de = ci.DesignEnvironment.connect(info)
        if any("A34_W125_rebuild" in p for p in de.list_open_projects()):
            de.close(); print("closed stale instance", info, flush=True)
    except Exception as e:
        print("skip", info, str(e)[:80], flush=True)
time.sleep(3)

de = ci.DesignEnvironment()
prj = de.open_project(proj)
print("reopened fresh", flush=True)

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
  Err.Clear : DSSolver.UseDistributedComputing (True)
  s = s & "DSSolver.UseDistributedComputing -> " & IIf(Err.Number=0,"OK","FAIL: " & Err.Description) & vbCrLf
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
