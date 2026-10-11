# -*- coding: utf-8 -*-
"""Planar T-shaped monopole: top loading done IN-PLANE, so it stays one flat contour.

No separate top disc - the horizontal bar at the top provides the same capacitive
loading and cuts in a single pass. Envelope: 140 mm wide x 150 mm tall, standing on
the 140 mm ground disc.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci

OUT = Path(r"C:\WORK\antenna_check\cst_run\tee.cst")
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
  StoreParameter "W_stem", "20"    ' vertical stem width
  StoreParameter "H_stem", "60"    ' stem height
  StoreParameter "W_bar", "130"    ' horizontal top bar width (in-plane top loading)
  StoreParameter "H_bar", "40"     ' bar height
  StoreParameter "h_gap", "1.5"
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
prj.model3d.add_to_history("T radiator", '''With Extrude
.Reset
.Name "Rad"
.Component "Ant"
.Material "PEC"
.Mode "Pointlist"
.Height "t_pl"
.Twist "0"
.Taper "0"
.Origin "0", "-t_pl/2", "0"
.Uvector "1", "0", "0"
.Vvector "0", "0", "1"
.Point "-W_stem/2", "h_gap"
.LineTo "W_stem/2", "h_gap"
.LineTo "W_stem/2", "h_gap+H_stem"
.LineTo "W_bar/2", "h_gap+H_stem"
.LineTo "W_bar/2", "h_gap+H_stem+H_bar"
.LineTo "-W_bar/2", "h_gap+H_stem+H_bar"
.LineTo "-W_bar/2", "h_gap+H_stem"
.LineTo "-W_stem/2", "h_gap+H_stem"
.Create
End With''')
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
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\teechk.txt" For Output As #f
  Print #f, "solids_after_rebuild=" & Solid.GetNumberOfShapes
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\teechk.txt").read_text(errors="replace").strip(), flush=True)
prj.save(); de.close()
