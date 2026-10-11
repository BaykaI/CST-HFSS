# -*- coding: utf-8 -*-
"""Две ПАРАЛЛЕЛЬНЫЕ ветви с двумя контурами.

Ветвь A: трапеция (верхняя полоса) + контур2 у основания, настроенный на 890 МГц -
         на нижней полосе трапеция отключена и не влияет на неё.
Ветвь B: тонкая линия от питания вверх к плечам (нижняя полоса), минуя трапецию.
Контур2: L=8 нГн, C=4 пФ -> резонанс 890 МГц, на 1850 даёт ~28 Ом (пропускает).
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\two.cst")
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
  ' ветвь A: трапеция
  StoreParameter "Wb_t", "24"
  StoreParameter "Wt_t", "50"
  StoreParameter "H_t", "70"
  ' контур 2 (890 МГц): C=4 пФ -> 20 пальцев по 9 мм; L=8 нГн -> меандр
  StoreParameter "g_f2", "0.3"
  StoreParameter "w_f2", "0.5"
  StoreParameter "l_f2", "9"
  StoreParameter "n_f2", "20"
  StoreParameter "m2_a", "4"
  StoreParameter "m2_p", "1.4"
  ' ветвь B: линия к плечам
  StoreParameter "w_b", "6"
  StoreParameter "x_b", "34"
  StoreParameter "H_b", "86"
  ' плечи
  StoreParameter "w_a", "10"
  StoreParameter "H_a", "26"
  StoreParameter "L_a", "30"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
  StoreParameter "z_t0", "h_gap+l_f2+2"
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
.Component "T"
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
.Component "T"
.Material "FR4"
.Xrange "-(x_b+w_b+3)", "x_b+w_b+3"
.Yrange "t_cu/2", "t_cu/2+t_sub"
.Zrange "h_gap", "z_t0+H_t+H_a+6"
.Create
End With''')
def br(n, x1, x2, z1, z2):
    return '''With Brick
.Reset
.Name "%s"
.Component "T"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "-t_cu/2", "t_cu/2"
.Zrange "%s", "%s"
.Create
End With''' % (n, x1, x2, z1, z2)
# --- общий пятачок питания ---
H("feed pad", br("Pad", "-(x_b+w_b)", "x_b+w_b", "h_gap", "h_gap+1.5"))
# --- контур 2 в ветви A: конденсатор 20 пальцев + меандр ---
NF2 = 20
cap = []
x0 = "-(n_f2*(w_f2+g_f2))/2"
for i in range(NF2):
    xi = "%s+%d*(w_f2+g_f2)" % (x0, i)
    if i % 2 == 0: cap.append(br("DF%d" % i, xi, xi+"+w_f2", "h_gap+1.5", "h_gap+1.5+l_f2"))
    else:          cap.append(br("DF%d" % i, xi, xi+"+w_f2", "z_t0-l_f2", "z_t0"))
cap.append(br("DBu", x0, x0+"+n_f2*(w_f2+g_f2)", "z_t0", "z_t0+w_f2"))
H("trap2 capacitor", "\n".join(cap))
mea = []
for i in range(4):
    z = "h_gap+1.5+%d*m2_p" % i
    mea.append(br("N%dh" % i, "x_b-m2_a-8", "x_b-8", z, z+"+w_f2"))
    vx = "x_b-8-w_f2" if i % 2 == 0 else "x_b-m2_a-8"
    mea.append(br("N%dv" % i, vx, vx+"+w_f2", z, z+"+m2_p+w_f2"))
mea.append(br("NT", "x_b-m2_a-8", "x_b-8", "z_t0", "z_t0+w_f2"))
mea.append(br("NL", "x_b-m2_a-8", x0+"+n_f2*(w_f2+g_f2)", "z_t0", "z_t0+w_f2"))
H("trap2 inductor", "\n".join(mea))
# --- ветвь A: трапеция над контуром ---
H("trapezoid", '''With Extrude
.Reset
.Name "Rad"
.Component "T"
.Material "PEC"
.Mode "Pointlist"
.Height "t_cu"
.Twist "0"
.Taper "0"
.Origin "0", "-t_cu/2", "0"
.Uvector "1", "0", "0"
.Vvector "0", "0", "1"
.Point "-Wb_t/2", "z_t0"
.LineTo "Wb_t/2", "z_t0"
.LineTo "Wt_t/2", "z_t0+H_t"
.LineTo "-Wt_t/2", "z_t0+H_t"
.Create
End With''')
# --- ветвь B: линия по краю платы к плечам ---
H("branch B", "\n".join([
    br("BL", "x_b", "x_b+w_b", "h_gap", "h_gap+H_b"),
    br("BR", "-(x_b+w_b)", "-x_b", "h_gap", "h_gap+H_b")]))
# --- плечи на верху ветви B ---
H("arms", "\n".join([
    br("AT", "-(x_b+w_b)", "x_b+w_b", "h_gap+H_b-w_a", "h_gap+H_b"),
    br("TR", "x_b+w_b-L_a", "x_b+w_b", "h_gap+H_b", "h_gap+H_b+w_a"),
    br("TL", "-(x_b+w_b)", "-(x_b+w_b)+L_a", "h_gap+H_b", "h_gap+H_b+w_a")]))
adds = ['Solid.Add "T:Pad", "T:DF%d"' % i for i in range(0, NF2, 2)]
adds += ['Solid.Add "T:Pad", "T:N%dh"' % i for i in range(4)]
adds += ['Solid.Add "T:Pad", "T:N%dv"' % i for i in range(4)]
adds += ['Solid.Add "T:Pad", "T:BL"', 'Solid.Add "T:Pad", "T:BR"']
adds += ['Solid.Add "T:Pad", "T:AT"', 'Solid.Add "T:Pad", "T:TR"', 'Solid.Add "T:Pad", "T:TL"']
adds += ['Solid.Add "T:Rad", "T:DF%d"' % i for i in range(1, NF2, 2)]
adds += ['Solid.Add "T:Rad", "T:DBu"', 'Solid.Add "T:Rad", "T:NT"', 'Solid.Add "T:Rad", "T:NL"']
adds += ['Solid.Add "T:Pad", "T:Rad"']
H("unite", "\n".join(adds))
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
  Open "C:\WORK\antenna_check\cst_run\twochk.txt" For Output As #f
  Print #f, "solids=" & Solid.GetNumberOfShapes
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\twochk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\two_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
