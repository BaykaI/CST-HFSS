# -*- coding: utf-8 -*-
"""Wideband trapezoidal PLATE monopole - sheet metal, no PCB.

Rationale: a trapezoidal plate monopole reaches >10:1 impedance bandwidth, while the
old design used the trapezoid only as a board outline and put a 4.4 mm trace on it,
throwing that bandwidth away. Target 824-1990 MHz is a 2.42:1 span - easy for a plate.

Sheet metal also removes the FR4 assumptions (eps_r 4.3, tan_d 0.02 were assumed,
never measured) and matches the PEC model we simulate.
"""
import sys, time
from pathlib import Path
import cst.interface as ci

OUT = Path(r"C:\WORK\antenna_check\cst_run\plate.cst")
for p in (OUT, OUT.with_suffix("")):
    if p.is_dir():
        import shutil; shutil.rmtree(p, ignore_errors=True)
    elif p.exists(): p.unlink()

de = ci.DesignEnvironment()
prj = de.new_mws()
prj.save(str(OUT), allow_overwrite=True)

build = r'''
Sub Main()
  StoreParameter "D_gnd", "140"        ' ground disc diameter, mm
  StoreParameter "t_gnd", "0.5"        ' sheet thickness of the ground
  StoreParameter "t_pl", "0.4"         ' radiator sheet thickness (brass 0.4 mm)
  StoreParameter "H_pl", "85"          ' plate height
  StoreParameter "W_bot", "8"          ' narrow at the feed
  StoreParameter "W_top", "90"         ' wide at the top
  StoreParameter "h_gap", "1.5"        ' feed gap above ground
  StoreParameter "Z_port", "50"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"

  With Units
    .Geometry "mm"
    .Frequency "GHz"
    .Time "ns"
  End With

  With Cylinder
    .Reset
    .Name "Ground"
    .Component "Plate"
    .Material "PEC"
    .OuterRadius "D_gnd/2"
    .InnerRadius "0"
    .Axis "z"
    .Zrange "-t_gnd", "0"
    .Xcenter "0"
    .Ycenter "0"
    .Segments "0"
    .Create
  End With

  With Extrude
    .Reset
    .Name "Radiator"
    .Component "Plate"
    .Material "PEC"
    .Mode "Pointlist"
    .Height "t_pl"
    .Twist "0"
    .Taper "0"
    .Origin "0", "-t_pl/2", "0"
    .Uvector "1", "0", "0"
    .Vvector "0", "0", "1"
    .Point "-W_bot/2", "h_gap"
    .LineTo "W_bot/2", "h_gap"
    .LineTo "W_top/2", "h_gap+H_pl"
    .LineTo "-W_top/2", "h_gap+H_pl"
    .Create
  End With

  With DiscretePort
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
  End With

  With Boundary
    .Xmin "expanded open" : .Xmax "expanded open"
    .Ymin "expanded open" : .Ymax "expanded open"
    .Zmin "expanded open" : .Zmax "expanded open"
  End With

  Solver.FrequencyRange "f_min", "f_max"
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
'''
prj.schematic.execute_vba_code(build, timeout=1800)
prj.save()
print("геометрия построена", flush=True)

t0 = time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=10800)
print("расчёт завершён за %.1f мин" % ((time.time()-t0)/60), flush=True)

exp = Path(r"C:\WORK\antenna_check\cst_run\export\plate_S11.txt")
prj.schematic.execute_vba_code(
    'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
    '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
    '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n' % str(exp), timeout=900)
prj.save()
print("выгружено:", exp, flush=True)
