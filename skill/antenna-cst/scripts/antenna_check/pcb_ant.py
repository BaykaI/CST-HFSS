# -*- coding: utf-8 -*-
"""PC23/PC30-class antenna: folded dual-band monopole on FR4, real materials.

Industry builds these small by folding the electrical length into a small board and
accepting ~50% efficiency. That trade is invisible in a PEC model, so this one uses
lossy copper and FR4 with tan_d - efficiency becomes a computed result, not an
assumption. Two branches in parallel at the feed: a folded long one for 824-960,
a short one for 1710-1990.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci

OUT = Path(r"C:\WORK\antenna_check\cst_run\pcb.cst")
for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(3)
for p in (OUT, OUT.with_suffix("")):
    if p.is_dir(): shutil.rmtree(p, ignore_errors=True)
    elif p.exists(): p.unlink()
de = ci.DesignEnvironment(); prj = de.new_mws(); prj.save(str(OUT), allow_overwrite=True)

prj.schematic.execute_vba_code('''
Sub Main()
  StoreParameter "D_gnd", "140"      ' земляной диск
  StoreParameter "t_gnd", "0.5"
  StoreParameter "t_sub", "0.8"      ' стеклотекстолит, как у PC23/PC30
  StoreParameter "t_cu", "0.035"     ' фольга 35 мкм
  StoreParameter "eps_r", "4.3"
  StoreParameter "tan_d", "0.02"
  StoreParameter "Wb", "70"          ' плата: ширина
  StoreParameter "Hb", "45"          ' плата: высота
  StoreParameter "h_gap", "1.5"      ' зазор до земли
  StoreParameter "w_tr", "3"         ' ширина дорожки
  ' длинная ветвь, сложена в два колена
  StoreParameter "H1", "14"
  StoreParameter "L1", "28"
  StoreParameter "H2", "12"
  StoreParameter "L2", "26"
  ' короткая ветвь
  StoreParameter "H3", "12"
  StoreParameter "L3", "22"
  StoreParameter "Z_port", "50"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
  StoreParameter "y_cu", "t_sub/2"
End Sub
''', timeout=600)

prj.model3d.add_to_history("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
prj.model3d.add_to_history("materials", '''With Material
.Reset
.Name "FR4_lossy"
.Type "Normal"
.Epsilon "eps_r"
.Mue "1"
.TanD "tan_d"
.TanDFreq "1.0"
.TanDGiven "True"
.Colour "0.85", "0.80", "0.35"
.Create
End With
With Material
.Reset
.Name "Copper_real"
.Type "Normal"
.Epsilon "1"
.Mue "1"
.Kappa "5.8e7"
.Colour "0.72", "0.35", "0.17"
.Create
End With''')
prj.model3d.add_to_history("ground disc", '''With Cylinder
.Reset
.Name "Ground"
.Component "A"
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
prj.model3d.add_to_history("fr4 board", '''With Brick
.Reset
.Name "Board"
.Component "A"
.Material "FR4_lossy"
.Xrange "-Wb/2", "Wb/2"
.Yrange "-t_sub/2", "t_sub/2"
.Zrange "h_gap", "h_gap+Hb"
.Create
End With''')

def seg(name, x1, x2, z1, z2):
    return '''With Brick
.Reset
.Name "%s"
.Component "A"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "y_cu", "y_cu+t_cu"
.Zrange "%s", "%s"
.Create
End With''' % (name, x1, x2, z1, z2)

# длинная ветвь: стойка -> влево -> вверх -> вправо
prj.model3d.add_to_history("branch low", "\n".join([
    seg("S1", "-w_tr/2", "w_tr/2", "h_gap", "h_gap+H1"),
    seg("S2", "-L1", "w_tr/2", "h_gap+H1-w_tr", "h_gap+H1"),
    seg("S3", "-L1", "-L1+w_tr", "h_gap+H1", "h_gap+H1+H2"),
    seg("S4", "-L1", "-L1+L2", "h_gap+H1+H2-w_tr", "h_gap+H1+H2"),
    'Solid.Add "A:S1", "A:S2"',
    'Solid.Add "A:S1", "A:S3"',
    'Solid.Add "A:S1", "A:S4"']))
# короткая ветвь: стойка -> вправо
prj.model3d.add_to_history("branch high", "\n".join([
    seg("S5", "-w_tr/2", "w_tr/2", "h_gap", "h_gap+H3"),
    seg("S6", "-w_tr/2", "L3", "h_gap+H3-w_tr", "h_gap+H3"),
    'Solid.Add "A:S5", "A:S6"',
    'Solid.Add "A:S1", "A:S5"']))
prj.model3d.add_to_history("feed port", '''With DiscretePort
.Reset
.Type "SParameter"
.PortNumber "1"
.SetP1 "False", "0", "y_cu+t_cu/2", "0"
.SetP2 "False", "0", "y_cu+t_cu/2", "h_gap"
.Impedance "Z_port"
.Voltage "1"
.Current "1"
.Radius "0"
.Create
End With''')
prj.model3d.add_to_history("open boundaries", '''With Boundary
.Xmin "expanded open"
.Xmax "expanded open"
.Ymin "expanded open"
.Ymax "expanded open"
.Zmin "expanded open"
.Zmax "expanded open"
End With''')
prj.model3d.add_to_history("frequency range", 'Solver.FrequencyRange "f_min", "f_max"')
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
  Dim f As Integer, s As String, i As Integer, n As String
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    s = s & n & " vol=" & Solid.GetVolume(n) & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\pcbchk.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\pcbchk.txt").read_text(errors="replace").strip(), flush=True)
prj.save(); de.close()
