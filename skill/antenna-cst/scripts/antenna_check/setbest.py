import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(2)
de = ci.DesignEnvironment(); prj = de.open_project(r"C:\WORK\antenna_check\cst_run\lcb.cst")
prj.schematic.execute_vba_code('''
Sub Main()
  StoreParameter "bev", "3"
  StoreParameter "Wb_t", "34"
  StoreParameter "Wt_t", "58"
  StoreParameter "H_t", "80"
  StoreParameter "w_a", "10"
  StoreParameter "H_a", "26"
  StoreParameter "L_a", "30"
  On Error Resume Next
  DeleteResults
  On Error GoTo 0
  RebuildOnParametricChange False, False
End Sub
''', timeout=1800)
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
prj.save(); de.close(); print("лучший вариант пересчитан")
