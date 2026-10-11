# -*- coding: utf-8 -*-
import sys, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project()
cfg = r'''
Sub Main()
  MeshAdaption3D.SetAdaptionStrategy "Energy"
  FDSolver.ExtrudeOpenBC "True"
  PostProcess1D.ActivateOperation "vswr", "true"
  PostProcess1D.ActivateOperation "yz-matrices", "true"
  With MeshSettings
     .SetMeshType "Tet"
     .Set "Version", 1%
     .Set "VolMeshGradation", "1.5"
     .Set "SrfMeshGradation", "1.5"
  End With
  With Mesh
     .MeshType "Tetrahedral"
  End With
  ChangeSolverType("HF Frequency Domain")
  With FDSolver
     .Stimulation "All", "1"
     .MeshAdaptionHex "False"
     .MeshAdaptionTet "True"
     .SweepMinimumSamples "3"
     .SetNumberOfResultDataSamples "1001"
  End With
End Sub
'''
prj.schematic.execute_vba_code(cfg, timeout=600)
prj.save()
print("configured: tet mesh + HF Frequency Domain", flush=True)

t0 = time.time()
print("solver start", time.strftime("%H:%M:%S"), flush=True)
run = r'''
Sub Main()
  Dim ok As Boolean
  ok = FDSolver.Start
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\solver_done.txt" For Output As #f
  Print #f, "solver_returned=" & ok
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(run, timeout=36000)
print("solver finished in %.1f min" % ((time.time()-t0)/60), flush=True)
print(Path(r"C:\WORK\antenna_check\cst_run\solver_done.txt").read_text(errors="replace"), flush=True)
prj.save()
