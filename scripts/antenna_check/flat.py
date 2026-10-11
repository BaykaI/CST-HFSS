# -*- coding: utf-8 -*-
"""ОДНА плоскость, один контур, одна фрезеровка.

Низ трапеции = широкополосный элемент верхней полосы: пластина такой формы уже
давала КСВН<2 на 1769-2414 МГц (646 МГц полосы). От её верхних углов отходят
узкие плечи, добирающие электрическую длину для 824-960.
Всё лежит в одной плоскости и режется одним контуром.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\flat.cst")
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
  StoreParameter "h_gap", "1.5"
  ' --- широкополосная трапеция: верхняя полоса ---
  StoreParameter "Wb_t", "6"      ' ширина у питания
  StoreParameter "Wt_t", "48"     ' ширина вверху
  StoreParameter "H_t", "40"      ' высота трапеции
  ' --- плечи: добирают длину для нижней полосы ---
  StoreParameter "w_a", "5"       ' ширина плеча
  StoreParameter "H_a", "46"      ' высота плеча
  StoreParameter "L_a", "30"      ' горизонтальный загиб плеча
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
End Sub
''', timeout=600)
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("ground disc", '''With Cylinder
.Reset
.Name "Gnd"
.Component "F"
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
H("wideband trapezoid (upper band)", '''With Extrude
.Reset
.Name "Rad"
.Component "F"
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
.LineTo "Wt_t/2", "h_gap+H_t"
.LineTo "-Wt_t/2", "h_gap+H_t"
.Create
End With''')
def brick(name, x1, x2, z1, z2):
    return '''With Brick
.Reset
.Name "%s"
.Component "F"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "-t_cu/2", "t_cu/2"
.Zrange "%s", "%s"
.Create
End With''' % (name, x1, x2, z1, z2)
H("low-band arms (same plane)", "\n".join([
    brick("ArmR", "Wt_t/2-w_a", "Wt_t/2", "h_gap+H_t", "h_gap+H_t+H_a"),
    brick("ArmL", "-Wt_t/2", "-Wt_t/2+w_a", "h_gap+H_t", "h_gap+H_t+H_a"),
    brick("TipR", "Wt_t/2-w_a-L_a", "Wt_t/2", "h_gap+H_t+H_a-w_a", "h_gap+H_t+H_a"),
    brick("TipL", "-Wt_t/2", "-Wt_t/2+w_a+L_a", "h_gap+H_t+H_a-w_a", "h_gap+H_t+H_a"),
    'Solid.Add "F:Rad", "F:ArmR"',
    'Solid.Add "F:Rad", "F:ArmL"',
    'Solid.Add "F:Rad", "F:TipR"',
    'Solid.Add "F:Rad", "F:TipL"']))
H("feed port", '''With DiscretePort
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
  Open "C:\WORK\antenna_check\cst_run\flatchk.txt" For Output As #f
  Print #f, "solids=" & Solid.GetNumberOfShapes & "  rad_vol=" & Solid.GetVolume("F:Rad")
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\flatchk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\flat_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
