# -*- coding: utf-8 -*-
import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project()
diag = r'''
Sub Main()
  Dim s As String, f As Integer, n As String
  n = ResultTree.GetFirstChildName("1D Results\S-Parameters")
  While n <> ""
    s = s & "   " & n & vbCrLf
    n = ResultTree.GetNextItemName(n)
  Wend
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\dcdiag.txt" For Output As #f
  Print #f, "S-parameter curves in tree:" & vbCrLf & s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(diag, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\dcdiag.txt").read_text(errors="replace"))
print("--- timing a single solve with DC enabled ---", flush=True)
prj.schematic.execute_vba_code(
    'Sub Main()\n  FDSolver.UseDistributedComputing ("True")\n'
    '  StoreParameter "w_arm", "4.4"\n  RebuildOnParametricChange False, False\n'
    '  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\nEnd Sub\n', timeout=1800)
t0 = time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("solve with DC: %.1f min  (local baseline ~2.5 min)" % ((time.time()-t0)/60), flush=True)
