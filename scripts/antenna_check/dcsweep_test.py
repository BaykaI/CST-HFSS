# -*- coding: utf-8 -*-
"""Small distributed parameter sweep: verify jobs reach the cluster and parse the stacked export."""
import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project()
OUT = Path(r"C:\WORK\antenna_check\cst_run\dc"); OUT.mkdir(parents=True, exist_ok=True)

setup = r'''
Sub Main()
  ' leader configuration as the base point
  StoreParameter "W_sub", "120"
  StoreParameter "W_top", "95"
  StoreParameter "H_total", "95"
  StoreParameter "alpha_return", "44"
  StoreParameter "L_ground_h", "6"
  StoreParameter "gap_cpw", "0.9"
  StoreParameter "L_arm", "34"
  StoreParameter "alpha_arm", "35"
  StoreParameter "w_arm", "4.3"
  StoreParameter "L_return", "72"
  ' feed length must track the return shoulder - keep it an expression, not a number
  StoreParameter "L_feed", "L_return*Cos(alpha_return*deg_to_rad)+3"
  RebuildOnParametricChange False, False

  FDSolver.UseDistributedComputing ("True")
  ParameterSweep.UseDistributedComputing (True)

  With ParameterSweep
    .SetSimulationType "Frequency"
    .DeleteAllSequences
    .AddSequence "grid"
    .AddParameter_ArbitraryPoints "grid", "w_arm", "4.0;4.3;4.6"
    .AddParameter_ArbitraryPoints "grid", "L_return", "71;73"
  End With
End Sub
'''
prj.schematic.execute_vba_code(setup, timeout=1800)
print("sweep configured, starting", time.strftime("%H:%M:%S"), flush=True)
t0 = time.time()
prj.schematic.execute_vba_code('Sub Main()\n  ParameterSweep.Start\nEnd Sub\n', timeout=10800)
print("sweep finished in %.1f min" % ((time.time()-t0)/60), flush=True)
prj.save()

exp = OUT / "sweep_stacked.txt"
code = ('Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
        '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
        '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n') % str(exp)
prj.schematic.execute_vba_code(code, timeout=900)
txt = exp.read_text(errors="replace")
print("export bytes:", len(txt), " lines:", txt.count("\n"))
print("\n".join(txt.splitlines()[:6]))
