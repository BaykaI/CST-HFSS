# -*- coding: utf-8 -*-
"""Two inverted-L branches in parallel at the feed - the standard dual-band planar monopole.

Each branch is a quarter-wave monopole for its own band: 84 mm of path at 892 MHz,
40.5 mm at 1850 MHz. The L bend folds that length into a lower height. Branches are
made WIDE, because handset versions are narrow strips and only reach ~7% bandwidth
while both target bands need ~15%.

Single flat contour: the two branches touch at x=0 and are united into one solid.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci

OUT = Path(r"C:\WORK\antenna_check\cst_run\dualL.cst")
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
  StoreParameter "D_gnd", "140"
  StoreParameter "t_gnd", "0.5"
  StoreParameter "t_pl", "0.4"
  StoreParameter "h_gap", "1.5"
  ' длинная ветвь - нижняя полоса
  StoreParameter "Wa", "30"    ' ширина вертикального участка
  StoreParameter "Ha", "60"    ' высота
  StoreParameter "La", "40"    ' вылет горизонтального участка
  StoreParameter "Ta", "25"    ' толщина горизонтального участка
  ' короткая ветвь - верхняя полоса
  StoreParameter "Wb", "15"
  StoreParameter "Hb", "30"
  StoreParameter "Lb", "15"
  StoreParameter "Tb", "12"
  StoreParameter "Z_port", "50"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
End Sub
''', timeout=600)
prj.model3d.add_to_history("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
prj.model3d.add_to_history("ground disc", '''With Cylinder
.Reset
.Name "Ground"
.Component "Ant"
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
prj.model3d.add_to_history("branch low (inverted L, to the left)", '''With Extrude
.Reset
.Name "BranchA"
.Component "Ant"
.Material "PEC"
.Mode "Pointlist"
.Height "t_pl"
.Twist "0"
.Taper "0"
.Origin "0", "-t_pl/2", "0"
.Uvector "1", "0", "0"
.Vvector "0", "0", "1"
.Point "0", "h_gap"
.LineTo "0", "h_gap+Ha"
.LineTo "-(Wa+La)", "h_gap+Ha"
.LineTo "-(Wa+La)", "h_gap+Ha-Ta"
.LineTo "-Wa", "h_gap+Ha-Ta"
.LineTo "-Wa", "h_gap"
.Create
End With''')
prj.model3d.add_to_history("branch high (inverted L, to the right)", '''With Extrude
.Reset
.Name "BranchB"
.Component "Ant"
.Material "PEC"
.Mode "Pointlist"
.Height "t_pl"
.Twist "0"
.Taper "0"
.Origin "0", "-t_pl/2", "0"
.Uvector "1", "0", "0"
.Vvector "0", "0", "1"
.Point "0", "h_gap"
.LineTo "0", "h_gap+Hb"
.LineTo "Wb+Lb", "h_gap+Hb"
.LineTo "Wb+Lb", "h_gap+Hb-Tb"
.LineTo "Wb", "h_gap+Hb-Tb"
.LineTo "Wb", "h_gap"
.Create
End With''')
prj.model3d.add_to_history("unite branches", 'Solid.Add "Ant:BranchA", "Ant:BranchB"')
prj.model3d.add_to_history("feed port", '''With DiscretePort
.Reset
.Type "SParameter"
.PortNumber "1"
.SetP1 "False", "0", "0", "0"
.SetP2 "False", "0", "0", "h_gap"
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
  s = "solids_after_rebuild=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    s = s & n & " vol=" & Solid.GetVolume(n) & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\dLchk.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\dLchk.txt").read_text(errors="replace").strip(), flush=True)
prj.save(); de.close()
