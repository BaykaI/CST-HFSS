# -*- coding: utf-8 -*-
"""Исходная конструкция (нижняя полоса) + широкополосная пластина (верхняя).

Обоснование из измерений этой сессии:
  - исходная топология давала низ до 1.82, верх никогда лучше 2.6
  - пластина 85 мм давала КСВН<2 на 1769-2414 (646 МГц) - верх с запасом
Обе питаются параллельно от одного порта. Пластина для 1850 МГц нужна вчетверо
меньше, чем для 900, поэтому влезает рядом.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
SRC = Path(r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst")
OUT = Path(r"C:\WORK\antenna_check\cst_run\combo.cst")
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
# лучшие параметры нижней полосы из этой сессии
prj.schematic.execute_vba_code('''
Sub Main()
  StoreParameter "W_sub", "120"
  StoreParameter "W_top", "95"
  StoreParameter "H_total", "95"
  StoreParameter "L_return", "71"
  StoreParameter "alpha_return", "42"
  StoreParameter "L_ground_h", "7"
  StoreParameter "gap_cpw", "0.9"
  StoreParameter "w_arm", "4.4"
  StoreParameter "L_feed", "55.9"
  StoreParameter "L_par", "0.5"
  ' --- широкополосная пластина верхней полосы ---
  StoreParameter "H_up", "42"      ' высота пластины
  StoreParameter "Wb_up", "6"      ' ширина у питания
  StoreParameter "Wt_up", "46"     ' ширина вверху
  StoreParameter "y_up", "14"      ' вынос назад от основной платы
  StoreParameter "t_up", "0.4"
  StoreParameter "g_up", "1.5"     ' зазор до земли
End Sub
''', timeout=1800)
prj.model3d.add_to_history("upper-band wideband plate", '''With Extrude
.Reset
.Name "UpPlate"
.Component "Antenna"
.Material "PEC"
.Mode "Pointlist"
.Height "t_up"
.Twist "0"
.Taper "0"
.Origin "0", "y_up-t_up/2", "0"
.Uvector "1", "0", "0"
.Vvector "0", "0", "1"
.Point "-Wb_up/2", "t_ref+feed_gap"
.LineTo "Wb_up/2", "t_ref+feed_gap"
.LineTo "Wt_up/2", "t_ref+feed_gap+H_up"
.LineTo "-Wt_up/2", "t_ref+feed_gap+H_up"
.Create
End With
With Brick
.Reset
.Name "UpLink"
.Component "Antenna"
.Material "PEC"
.Xrange "-Wb_up/2", "Wb_up/2"
.Yrange "-t_sub/2-t_cu", "y_up"
.Zrange "t_ref+feed_gap-t_cu", "t_ref+feed_gap"
.Create
End With
Solid.Add "Antenna:Signal", "Antenna:UpLink"
Solid.Add "Antenna:Signal", "Antenna:UpPlate"''')
prj.save()
prj.schematic.execute_vba_code(r'''
Sub Main()
  RebuildOnParametricChange False, False
  Dim f As Integer, s As String, i As Integer, n As String
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    s = s & n & " vol=" & Solid.GetVolume(n) & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\combochk.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\combochk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\combo_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
