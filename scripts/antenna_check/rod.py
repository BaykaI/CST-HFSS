# -*- coding: utf-8 -*-
"""Минимальная проверка: штырь 83 мм над диском. Ничего больше.
Классика: четвертьволновый монополь, резонанс ~860 МГц, R~36 Ом, КСВН ~1.4.
Если это не воспроизводится - дефект в моей схеме порта/границ, а не в антенне.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\rod.cst")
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
  StoreParameter "L_rod", "83"
  StoreParameter "R_rod", "1.5"
  StoreParameter "D_gnd", "140"
  StoreParameter "t_gnd", "0.5"
  StoreParameter "h_gap", "1.5"
End Sub
''', timeout=600)
prj.model3d.add_to_history("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
prj.model3d.add_to_history("ground", '''With Cylinder
.Reset
.Name "Gnd"
.Component "R"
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
prj.model3d.add_to_history("rod", '''With Cylinder
.Reset
.Name "Rod"
.Component "R"
.Material "PEC"
.OuterRadius "R_rod"
.InnerRadius "0"
.Axis "z"
.Zrange "h_gap", "h_gap+L_rod"
.Xcenter "0"
.Ycenter "0"
.Segments "0"
.Create
End With''')
prj.model3d.add_to_history("port", '''With DiscretePort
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
prj.model3d.add_to_history("boundaries", '''With Boundary
.Xmin "expanded open"
.Xmax "expanded open"
.Ymin "expanded open"
.Ymax "expanded open"
.Zmin "expanded open"
.Zmax "expanded open"
End With''')
prj.model3d.add_to_history("freq", 'Solver.FrequencyRange "0.5", "2.0"')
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
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
for item, fn in (("1D Results\S-Parameters\S1,1", "rod_S11.txt"),
                 ("1D Results\Z Matrix\Z1,1", "rod_Z11.txt")):
    try:
        prj.schematic.execute_vba_code(
          'Sub Main()\n  SelectTreeItem("%s")\n'
          '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
          '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
          % (item, r"C:\WORK\antenna_check\cst_run\export\\"+fn), timeout=900)
        print("выгружено", fn, flush=True)
    except Exception as e:
        print("не выгрузилось", fn, str(e).strip().splitlines()[-1][:90], flush=True)
prj.save(); de.close()
