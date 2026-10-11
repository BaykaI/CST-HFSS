# -*- coding: utf-8 -*-
"""Build A34_W125 from the consolidated macro in a fresh CST project."""
import sys, re, time
from pathlib import Path
import cst.interface

root = Path(r"C:\WORK\antenna_check")
mcs  = root / "Build_Antenna_A34_W125.mcs"
out  = root / "cst_run" / "A34_W125_rebuild.cst"
out.parent.mkdir(parents=True, exist_ok=True)

code = mcs.read_text(encoding="utf-8", errors="replace")
# MsgBox would block a headless run
code = re.sub(r'^\s*MsgBox .*$', '    ReportInformationToWindow "geometry built"',
              code, flags=re.M)

de = cst.interface.DesignEnvironment()
prj = de.new_mws()
prj.save(str(out), allow_overwrite=True)
print("project:", out, flush=True)

t0 = time.time()
ok = prj.schematic.execute_vba_code(code, timeout=1800)
print("macro executed:", ok, "in %.1f s" % (time.time() - t0), flush=True)

probe = r'''
Sub Main()
  Dim s As String
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  s = s & "port_count=" & Port.GetNumberOfPorts & vbCrLf
  s = s & "fmin=" & Solver.GetFmin & " fmax=" & Solver.GetFmax & vbCrLf
  Dim i As Integer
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
prj.schematic.execute_vba_code(probe, timeout=300)
prj.save()
print("saved", flush=True)
print((root / "cst_run" / "probe.txt").read_text(encoding="utf-8", errors="replace"))
