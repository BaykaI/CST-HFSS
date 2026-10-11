import sys, time
from pathlib import Path
import cst.interface as ci
from lib_cst import get_project
sys.path.insert(0, r"C:\WORK\antenna_check")
de, prj = get_project(Path(r"C:\WORK\antenna_check\cst_run\plate.cst"))
vba = r'''
Sub Main()
  On Error Resume Next
  Plot.DrawBox False
  Plot.DrawWorkplane False
  SelectTreeItem("Components")
  Plot.ResetView
  Plot.RotationAngle 70
  Plot.Rotate "x"
  Plot.RotationAngle 25
  Plot.Rotate "y"
  Plot.ZoomToStructure
  Plot.Update
  Plot.StoreImage "C:\WORK\antenna_check\cst_run\export\antenna_3d.png", 1300, 1000
  On Error GoTo 0
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=900)
p = Path(r"C:\WORK\antenna_check\cst_run\export\antenna_3d.png")
print("ok", p.exists(), p.stat().st_size)
