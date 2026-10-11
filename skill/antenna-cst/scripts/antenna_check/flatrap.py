# -*- coding: utf-8 -*-
"""Трапеция + ЗАПИРАЮЩИЙ МЕАНДР + плечи. Синтез всего проверенного.

Ошибка прежней конструкции: трапеция и плечи соединены напрямую, поэтому путь
тока нижней полосы идёт через трапецию, и её высота управляет обеими полосами.
Меандр между ними - параллельный LC-контур: на верхней полосе он запирает плечи,
и трапеция работает одна. Секции становятся независимыми, каждый резонанс можно
поставить в середину своей полосы.
"""
N_TURNS = 12
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\flatrap12.cst")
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
  StoreParameter "t_cu", "0.2"
  StoreParameter "t_sub", "0.8"
  StoreParameter "eps_r", "4.3"
  StoreParameter "h_gap", "1.5"
  StoreParameter "Wb_t", "38"
  StoreParameter "Wt_t", "58"
  StoreParameter "H_t", "90"
  ' --- запирающий меандр ---
  StoreParameter "w_m", "1.0"
  StoreParameter "a_m", "6"
  StoreParameter "p_m", "2.2"
  ' --- плечи нижней полосы ---
  StoreParameter "w_a", "10"
  StoreParameter "H_a", "26"
  StoreParameter "L_a", "30"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
  StoreParameter "z_m", "h_gap+H_t"
  StoreParameter "z_a", "h_gap+H_t+12*p_m"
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
H("ground", '''With Cylinder
.Reset
.Name "Gnd"
.Component "G"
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
.Component "G"
.Material "FR4"
.Xrange "-(Wt_t/2+3)", "Wt_t/2+3"
.Yrange "t_cu/2", "t_cu/2+t_sub"
.Zrange "h_gap", "z_a+H_a+3"
.Create
End With''')
H("trapezoid", '''With Extrude
.Reset
.Name "Rad"
.Component "G"
.Material "PEC"
.Mode "Pointlist"
.Height "t_cu"
.Twist "0"
.Taper "0"
.Origin "0", "-t_cu/2", "0"
.Uvector "1", "0", "0"
.Vvector "0", "0", "1"
.Point "-Wb_t/2", "h_gap"
.LineTo "Wb_t/2", "h_gap"
.LineTo "Wt_t/2", "z_m"
.LineTo "-Wt_t/2", "z_m"
.Create
End With''')
def br(n, x1, x2, z1, z2):
    return '''With Brick
.Reset
.Name "%s"
.Component "G"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "-t_cu/2", "t_cu/2"
.Zrange "%s", "%s"
.Create
End With''' % (n, x1, x2, z1, z2)
# меандр в каждом верхнем углу трапеции
mea = []
for side, sx in (("R", "Wt_t/2-a_m"), ("L", "-Wt_t/2")):
    for i in range(N_TURNS):
        z = "z_m+%d*p_m" % i
        mea.append(br("M%s%dh" % (side, i), sx, sx+"+a_m", z, z+"+w_m"))
        vx = sx+"+a_m-w_m" if i % 2 == 0 else sx
        mea.append(br("M%s%dv" % (side, i), vx, vx+"+w_m", z, z+"+p_m+w_m"))
    for i in range(N_TURNS):
        mea += ['Solid.Add "G:Rad", "G:M%s%dh"' % (side, i),
                'Solid.Add "G:Rad", "G:M%s%dv"' % (side, i)]
H("trap meanders", "\n".join(mea))
H("low-band arms", "\n".join([
    br("AR", "Wt_t/2-w_a", "Wt_t/2", "z_a", "z_a+H_a"),
    br("AL", "-Wt_t/2", "-Wt_t/2+w_a", "z_a", "z_a+H_a"),
    br("TR", "Wt_t/2-w_a-L_a", "Wt_t/2", "z_a+H_a-w_a", "z_a+H_a"),
    br("TL", "-Wt_t/2", "-Wt_t/2+w_a+L_a", "z_a+H_a-w_a", "z_a+H_a"),
    'Solid.Add "G:Rad", "G:AR"', 'Solid.Add "G:Rad", "G:AL"',
    'Solid.Add "G:Rad", "G:TR"', 'Solid.Add "G:Rad", "G:TL"']))
H("port", '''With DiscretePort
.Reset
.Type "SParameter"
.PortNumber "1"
.SetP1 "False", "0", "0", "0"
.SetP2 "False", "0", "0", "h_gap"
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
  Open "C:\WORK\antenna_check\cst_run\ft12chk.txt" For Output As #f
  Print #f, "solids=" & Solid.GetNumberOfShapes & "  rad=" & Solid.GetVolume("G:Rad")
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\ft12chk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\flatrap12_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
