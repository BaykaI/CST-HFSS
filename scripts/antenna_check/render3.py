import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project(Path(r"C:\WORK\antenna_check\cst_run\plate.cst"))
vba = r'''
Sub Main()
  On Error Resume Next
  Plot.DrawBox False
  Plot.DrawWorkplane False
  SelectTreeItem("Components")
  Plot.RestoreView "Front"
  Plot.ZoomToStructure
  Plot.Update
  Plot.StoreImage "C:\WORK\antenna_check\cst_run\export\antenna_front.png", 1100, 1300
  Plot.RestoreView "Left"
  Plot.ZoomToStructure
  Plot.Update
  Plot.StoreImage "C:\WORK\antenna_check\cst_run\export\antenna_side.png", 1100, 1300
  On Error GoTo 0
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=900)
for n in ("antenna_front.png","antenna_side.png"):
    p = Path(r"C:\WORK\antenna_check\cst_run\export")/n
    print(n, p.exists(), p.stat().st_size if p.exists() else "-")
