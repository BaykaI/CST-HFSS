import sys; sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project()
vba = r'''
Sub Main()
  Dim s As String, f As Integer
  Dim names As Variant
  names = Array("L_cross","L_arm","w_arm","L_return","alpha_return","L_ground_h","gap_cpw","w_feed","w_gnd","L_feed","feed_gap","alpha_arm","W_top","W_sub","H_total","bow")
  Dim i As Integer
  For i = 0 To UBound(names)
    s = s & names(i) & " = " & RestoreDoubleParameter(CStr(names(i))) & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\curpar.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\curpar.txt").read_text(errors="replace"))
