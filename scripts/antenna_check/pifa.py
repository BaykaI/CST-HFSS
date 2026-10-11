# -*- coding: utf-8 -*-
"""Quad-band PIFA, 38 x 25 x 6 mm: suspended plate, ground etched away beneath it.

Per the published design the element carries two branches - a narrow inner one for
~900 MHz and a wider outer one for ~1900 - formed by a slot. Bandwidth comes from the
6 mm AIR gap, which is what every flat-on-FR4 attempt lacked.
Manufacturing: one flat cut with a shorting tab bent down, soldered to the disc.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\pifa.cst")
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
  StoreParameter "t_p", "0.5"      ' лист излучателя
  StoreParameter "Lp", "38"        ' длина пластины
  StoreParameter "Wp", "25"        ' ширина пластины
  StoreParameter "h_p", "6"        ' высота над землёй - источник полосы
  StoreParameter "y_slot", "12"    ' положение прорези
  StoreParameter "L_slot", "30"    ' длина прорези
  StoreParameter "g_slot", "1.5"   ' ширина прорези
  StoreParameter "x_s", "3"        ' положение закорачивающей перемычки
  StoreParameter "w_s", "4"        ' её ширина
  StoreParameter "x_f", "11"       ' положение питания
  StoreParameter "cut", "2"        ' запас выреза земли вокруг пластины
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
End Sub
''', timeout=600)
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("ground disc", '''With Cylinder
.Reset
.Name "Gnd"
.Component "P"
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
H("etch ground under element", '''With Brick
.Reset
.Name "Cut"
.Component "P"
.Material "PEC"
.Xrange "-cut", "Lp+cut"
.Yrange "0", "Wp+cut"
.Zrange "-t_gnd-1", "1"
.Create
End With
Solid.Subtract "P:Gnd", "P:Cut"''')
H("radiating plate", '''With Brick
.Reset
.Name "Plate"
.Component "P"
.Material "PEC"
.Xrange "0", "Lp"
.Yrange "0", "Wp"
.Zrange "h_p", "h_p+t_p"
.Create
End With
With Brick
.Reset
.Name "Slot"
.Component "P"
.Material "PEC"
.Xrange "Lp-L_slot", "Lp+1"
.Yrange "y_slot", "y_slot+g_slot"
.Zrange "h_p-1", "h_p+t_p+1"
.Create
End With
Solid.Subtract "P:Plate", "P:Slot"''')
H("shorting tab", '''With Brick
.Reset
.Name "Short"
.Component "P"
.Material "PEC"
.Xrange "x_s", "x_s+w_s"
.Yrange "-cut", "-cut+t_p"
.Zrange "0", "h_p+t_p"
.Create
End With
With Brick
.Reset
.Name "Bridge"
.Component "P"
.Material "PEC"
.Xrange "x_s", "x_s+w_s"
.Yrange "-cut", "0"
.Zrange "h_p", "h_p+t_p"
.Create
End With
Solid.Add "P:Plate", "P:Bridge"
Solid.Add "P:Plate", "P:Short"''')
H("feed port", '''With DiscretePort
.Reset
.Type "SParameter"
.PortNumber "1"
.SetP1 "False", "x_f", "-cut/2", "0"
.SetP2 "False", "x_f", "-cut/2", "h_p"
.Impedance "50"
.Voltage "1"
.Current "1"
.Radius "0"
.Create
End With
With Brick
.Reset
.Name "FeedTab"
.Component "P"
.Material "PEC"
.Xrange "x_f-1", "x_f+1"
.Yrange "-cut", "0"
.Zrange "h_p", "h_p+t_p"
.Create
End With
Solid.Add "P:Plate", "P:FeedTab"''')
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
  Dim f As Integer, s As String, i As Integer, n As String
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    s = s & n & " vol=" & Solid.GetVolume(n) & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\pifachk.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\pifachk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\pifa_S11.txt", timeout=900)
prj.save(); de.close()
print("готово", flush=True)
