# -*- coding: utf-8 -*-
"""Трап-антенна с ЁМКОСТНОЙ СВЯЗЬЮ вместо прямого питания.

Питающая полоска не касается излучателя - связь через зазор g_c. Излучатель
закорочен на землю. Пара "ёмкость связи + индуктивность закоротки" даёт ВТОРОЙ
резонанс рядом с основным; два близких резонанса сливаются в широкую полосу.
Измеренная добротность прямого питания 9.6 при нужной 4.7 - связь должна закрыть
этот разрыв без увеличения объёма.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\coup.cst")
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(2)
for p in (OUT, OUT.with_suffix("")):
    if p.is_dir(): shutil.rmtree(p, ignore_errors=True)
    elif p.exists(): p.unlink()
de = ci.DesignEnvironment(); prj = de.new_mws(); prj.save(str(OUT), allow_overwrite=True)
prj.schematic.execute_vba_code('''
Sub Main()
  StoreParameter "D_gnd", "140"
  StoreParameter "t_gnd", "0.5"
  StoreParameter "t_sub", "0.8"
  StoreParameter "t_cu", "0.2"
  StoreParameter "eps_r", "4.3"
  StoreParameter "Wb", "30"
  StoreParameter "Lb", "110"
  StoreParameter "Lg", "10"
  StoreParameter "g_f", "1.0"
  StoreParameter "w_c", "2.0"
  StoreParameter "L_c", "22"
  StoreParameter "g_c", "0.5"
  StoreParameter "w_r", "3.0"
  StoreParameter "L_sh", "8"
  StoreParameter "w_hi", "4.0"
  StoreParameter "w_lo", "4.0"
  StoreParameter "L_hi", "30"
  StoreParameter "L_lo", "34"
  StoreParameter "s_gap", "1.0"
  StoreParameter "a_mea", "1.5"
  StoreParameter "p_mea", "1.2"
  StoreParameter "w_mea", "0.8"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
  StoreParameter "yc", "t_sub/2"
  StoreParameter "x_r", "w_c/2+g_c"
  StoreParameter "z0", "Lg+L_sh"
End Sub
''', timeout=600)
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("fr4", '''With Material
.Reset
.Name "FR4"
.Type "Normal"
.Epsilon "eps_r"
.Mue "1"
.TanD "0.02"
.TanDFreq "1.0"
.TanDGiven "True"
.Colour "0.85","0.80","0.35"
.Create
End With''')
H("ground disc", '''With Cylinder
.Reset
.Name "Gnd"
.Component "C"
.Material "PEC"
.OuterRadius "D_gnd/2"
.InnerRadius "0"
.Axis "z"
.Zrange "-t_gnd", "0"
.Xcenter "0"
.Ycenter "0"
.Segments "0"
.Create
End With''')
H("board", '''With Brick
.Reset
.Name "Board"
.Component "C"
.Material "FR4"
.Xrange "-Wb/2", "Wb/2"
.Yrange "-t_sub/2", "t_sub/2"
.Zrange "0", "Lb"
.Create
End With''')
def cu(name, x1, x2, z1, z2):
    return '''With Brick
.Reset
.Name "%s"
.Component "C"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "yc", "yc+t_cu"
.Zrange "%s", "%s"
.Create
End With''' % (name, x1, x2, z1, z2)
H("ground pad", cu("Pad", "-Wb/2", "Wb/2", "0", "Lg"))
H("coupling feed strip (НЕ касается излучателя)",
  cu("Feed", "-w_c/2", "w_c/2", "Lg+g_f", "Lg+g_f+L_c"))
# закороченный излучатель целиком, потом присоединяется к земле
H("shorted radiator stem", cu("Rad", "x_r", "x_r+w_r", "Lg", "z0"))
H("hi-band arms", "\n".join([
    cu("Core", "x_r", "x_r+w_r", "z0", "z0+L_hi"),
    cu("A3", "x_r+w_r+s_gap", "x_r+w_r+s_gap+w_hi", "z0", "z0+L_hi"),
    cu("Tie", "x_r", "x_r+w_r+s_gap+w_hi", "z0", "z0+w_hi"),
    'Solid.Add "C:Rad", "C:Core"',
    'Solid.Add "C:Rad", "C:A3"',
    'Solid.Add "C:Rad", "C:Tie"']))
mea = []
for i in range(4):
    z = "z0+L_hi+%d*p_mea" % i
    mea.append(cu("M%dh" % i, "x_r", "x_r+a_mea", z, z+"+w_mea"))
    side = "x_r+a_mea-w_mea" if i % 2 == 0 else "x_r"
    mea.append(cu("M%dv" % i, side, side+"+w_mea", z, z+"+p_mea+w_mea"))
for i in range(4):
    mea += ['Solid.Add "C:Rad", "C:M%dh"' % i, 'Solid.Add "C:Rad", "C:M%dv"' % i]
H("meander trap", "\n".join(mea))
H("lo-band arms", "\n".join([
    cu("Stem", "x_r", "x_r+w_r", "z0+L_hi+4*p_mea", "z0+L_hi+4*p_mea+3"),
    cu("A1", "x_r+w_r+s_gap", "x_r+w_r+s_gap+w_lo", "z0+L_hi+4*p_mea", "z0+L_hi+4*p_mea+L_lo"),
    cu("Tie2", "x_r", "x_r+w_r+s_gap+w_lo", "z0+L_hi+4*p_mea", "z0+L_hi+4*p_mea+w_lo"),
    'Solid.Add "C:Rad", "C:Stem"',
    'Solid.Add "C:Rad", "C:A1"',
    'Solid.Add "C:Rad", "C:Tie2"']))
H("short radiator to ground", 'Solid.Add "C:Gnd", "C:Pad"\nSolid.Add "C:Gnd", "C:Rad"')
H("feed port", '''With DiscretePort
.Reset
.Type "SParameter"
.PortNumber "1"
.SetP1 "False", "0", "yc+t_cu/2", "Lg"
.SetP2 "False", "0", "yc+t_cu/2", "Lg+g_f"
.Impedance "50"
.Voltage "1"
.Current "1"
.Radius "0"
.Create
End With''')
H("boundaries", '''With Boundary
.Xmin "expanded open"
.Xmax "expanded open"
.Ymin "expanded open"
.Ymax "expanded open"
.Zmin "expanded open"
.Zmax "expanded open"
End With''')
H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
prj.schematic.execute_vba_code('''
Sub Main()
  MeshAdaption3D.SetAdaptionStrategy "Energy"
  FDSolver.ExtrudeOpenBC "True"
  PostProcess1D.ActivateOperation "vswr", "true"
  With MeshSettings
    .SetMeshType "Tet"
    .Set "Version", 1%
  End With
  With Mesh
    .MeshType "Tetrahedral"
  End With
  ChangeSolverType("HF Frequency Domain")
  With FDSolver
    .Stimulation "All", "1"
    .MeshAdaptionTet "True"
    .SetNumberOfResultDataSamples "1001"
  End With
End Sub
''', timeout=900)
prj.save()
prj.schematic.execute_vba_code(r'''
Sub Main()
  RebuildOnParametricChange False, False
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\coupchk.txt" For Output As #f
  Print #f, "solids=" & Solid.GetNumberOfShapes & "  gnd_vol=" & Solid.GetVolume("C:Gnd") & "  feed_vol=" & Solid.GetVolume("C:Feed")
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\coupchk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\coup_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
