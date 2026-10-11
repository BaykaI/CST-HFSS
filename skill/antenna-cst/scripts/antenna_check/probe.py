# -*- coding: utf-8 -*-
from pathlib import Path
import cst.interface as ci
target = Path(r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst")
envs = list(ci.running_design_environments())
print("running envs:", envs)
prj = None
for info in envs:
    try:
        de = ci.DesignEnvironment.connect(info)
    except Exception as e:
        print("  connect failed", info, e); continue
    ps = de.list_open_projects()
    print("  ", info, ps)
    for op in ps:
        if Path(op).name.lower() == target.name.lower():
            prj = de.get_open_project(op)
print("found:", prj)
vba = r'''
Sub Main()
  Dim s As String, i As Integer
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  s = s & "fmin=" & Solver.GetFmin & "  fmax=" & Solver.GetFmax & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    s = s & "shape: " & Solid.GetNameOfShapeFromIndex(i) & vbCrLf
  Next i
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\probe.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=300)
print(Path(r"C:\WORK\antenna_check\cst_run\probe.txt").read_text(encoding="utf-8", errors="replace"))
