import sys; sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
import time; time.sleep(2)
de = ci.DesignEnvironment()
prj = de.open_project(r"C:\WORK\antenna_check\cst_run\pl0.cst")
vba = r'''
Sub Main()
  Dim s As String, f As Integer
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  s = s & "H_pl=" & RestoreDoubleParameter("H_pl") & vbCrLf
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\pldiag.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\pldiag.txt").read_text(errors="replace"))
de.close()
