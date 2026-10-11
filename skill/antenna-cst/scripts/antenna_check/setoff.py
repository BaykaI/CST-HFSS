import sys; sys.path.insert(0, r"C:\WORK\antenna_check")
from lib_cst import get_project
import cst.interface as ci
from pathlib import Path
de = ci.DesignEnvironment()
prj = de.open_project(r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst")
prj.schematic.execute_vba_code(
  'Sub Main()\n  StoreParameter "x_par_off", "0"\n'
  '  StoreParameter "x_par0", "x_gnd+L_ground_h+x_par_off"\n'
  '  RebuildOnParametricChange False, False\nEnd Sub\n', timeout=1800)
prj.save()
print("x_par_off добавлен, x_par0 теперь выражение")
de.close()
