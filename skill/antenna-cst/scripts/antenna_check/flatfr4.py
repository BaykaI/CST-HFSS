# -*- coding: utf-8 -*-
"""Тот же плоский контур, но НА СТЕКЛОТЕКСТОЛИТЕ - как будет изготовлено.

Всё предыдущее считалось в воздухе. Диэлектрик снизит резонансы и добавит потери.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
SRC = Path(r"C:\WORK\antenna_check\cst_run\flat.cst")
OUT = Path(r"C:\WORK\antenna_check\cst_run\flatfr4.cst")
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(3)
for p in (OUT, OUT.with_suffix("")):
    if p.is_dir(): shutil.rmtree(p, ignore_errors=True)
    elif p.exists(): p.unlink()
shutil.copy2(SRC, OUT)
if SRC.with_suffix("").is_dir():
    shutil.copytree(SRC.with_suffix(""), OUT.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok","Temp","ModelCache","*.tmp"))
de = ci.DesignEnvironment(); prj = de.open_project(str(OUT))
prj.schematic.execute_vba_code('''
Sub Main()
  StoreParameter "Wb_t", "24"
  StoreParameter "Wt_t", "48"
  StoreParameter "H_t", "48"
  StoreParameter "w_a", "8"
  StoreParameter "H_a", "40"
  StoreParameter "L_a", "30"
  StoreParameter "h_gap", "1.5"
  StoreParameter "t_sub", "1.6"    ' стандартный стеклотекстолит
  StoreParameter "eps_r", "4.3"
  StoreParameter "tan_d", "0.02"
  StoreParameter "m_edge", "3"     ' поле платы вокруг меди
End Sub
''', timeout=1800)
prj.model3d.add_to_history("fr4 substrate", '''With Material
.Reset
.Name "FR4"
.Type "Normal"
.Epsilon "eps_r"
.Mue "1"
.TanD "tan_d"
.TanDFreq "1.0"
.TanDGiven "True"
.Colour "0.85","0.80","0.35"
.Create
End With
With Brick
.Reset
.Name "Sub"
.Component "F"
.Material "FR4"
.Xrange "-(Wt_t/2+m_edge)", "Wt_t/2+m_edge"
.Yrange "t_cu/2", "t_cu/2+t_sub"
.Zrange "h_gap", "h_gap+H_t+H_a+m_edge"
.Create
End With''')
prj.save()
prj.schematic.execute_vba_code(r'''
Sub Main()
  RebuildOnParametricChange False, False
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\fr4chk.txt" For Output As #f
  Print #f, "solids=" & Solid.GetNumberOfShapes & "  sub_vol=" & Solid.GetVolume("F:Sub")
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\fr4chk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\fr4_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
