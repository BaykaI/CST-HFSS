# -*- coding: utf-8 -*-
"""Входное сопротивление трап-антенны - основа для расчёта согласования."""
import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(2)
de = ci.DesignEnvironment()
prj = de.open_project(r"C:\WORK\antenna_check\cst_run\trap.cst")
# лучшая точка прошлой серии
prj.schematic.execute_vba_code('''
Sub Main()
  StoreParameter "a_mea", "1.5"
  StoreParameter "p_mea", "1.2"
  On Error Resume Next
  DeleteResults
  On Error GoTo 0
  RebuildOnParametricChange False, False
End Sub
''', timeout=1800)
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
vba = r'''
Sub Main()
  Dim s As String, n As String, f As Integer
  n = ResultTree.GetFirstChildName("1D Results\Z Matrix")
  While n <> ""
    s = s & n & vbCrLf
    n = ResultTree.GetNextItemName(n)
  Wend
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\ztree.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\ztree.txt").read_text(errors="replace"))
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\Z Matrix\Z1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n    .Mode "FixedNumber"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\trapZ.txt", timeout=900)
p = Path(r"C:\WORK\antenna_check\cst_run\export\trapZ.txt")
print("файл:", p.exists(), p.stat().st_size if p.exists() else "-")
print("\n".join(p.read_text(errors="replace").splitlines()[:5]))
prj.save(); de.close()
