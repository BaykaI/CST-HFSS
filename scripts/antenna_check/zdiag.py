import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(2)
de = ci.DesignEnvironment()
prj = de.open_project(r"C:\WORK\antenna_check\cst_run\pb0.cst")   # копия воркера с последним вариантом
vba = r'''
Sub Main()
  Dim s As String, f As Integer, i As Integer, n As String
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    s = s & n & " vol=" & Solid.GetVolume(n) & vbCrLf
  Next i
  s = s & "H1=" & RestoreDoubleParameter("H1") & " L1=" & RestoreDoubleParameter("L1") & vbCrLf
  s = s & "w_tr=" & RestoreDoubleParameter("w_tr") & " h_gap=" & RestoreDoubleParameter("h_gap") & vbCrLf
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  On Error Resume Next
  Solid.GetLooseBoundingBoxOfShape("A:S1", x1, x2, y1, y2, z1, z2)
  s = s & "трасса bbox x[" & x1 & ".." & x2 & "] y[" & y1 & ".." & y2 & "] z[" & z1 & ".." & z2 & "]" & vbCrLf
  On Error GoTo 0
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\zdiag.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\zdiag.txt").read_text(errors="replace"))
de.close()
