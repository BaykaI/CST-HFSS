# -*- coding: utf-8 -*-
"""Печатная трап-антенна (как на присланной картинке).

Принцип: меандр в центральной линии = печатная индуктивность. Вместе с паразитной
ёмкостью образует параллельный LC-контур на ~1.9 ГГц. На 1800/1900 он запирает
дальнюю часть - излучают только ближние вибраторы. На 900 контур прозрачен и
работает вся длина. Полосы разделяет реактивный элемент, а не геометрия.

Плата стоит вертикально на земляном диске, нижний торец припаян.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\trapw.cst")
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
  StoreParameter "t_sub", "0.8"
  StoreParameter "t_cu", "0.2"
  StoreParameter "eps_r", "4.3"
  StoreParameter "Wb", "40"       ' ширина платы
  StoreParameter "Lb", "95"       ' длина платы
  StoreParameter "Lg", "10"       ' высота земляного пятачка
  StoreParameter "g_f", "1.0"     ' зазор питания
  StoreParameter "w_f", "1.2"     ' ширина центральной линии
  StoreParameter "w_s", "3.0"
  StoreParameter "w_hi", "3.0"   ' ширина ближних вибраторов
  StoreParameter "w_lo", "3.0"   ' ширина дальних вибраторов     ' ширина боковых вибраторов
  StoreParameter "s_gap", "1.0"   ' зазор между линией и вибратором
  StoreParameter "L_hi", "28"     ' длина ближних вибраторов (1800/1900)
  StoreParameter "n_mea", "4"     ' число колен меандра
  StoreParameter "w_mea", "0.8"   ' ширина дорожки меандра
  StoreParameter "a_mea", "3.5"   ' размах меандра
  StoreParameter "p_mea", "1.8"   ' шаг меандра
  StoreParameter "L_lo", "30"     ' длина дальних вибраторов (850/900)
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
  StoreParameter "yc", "t_sub/2"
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
H("ground disc", '''With Cylinder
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
.Xrange "-Wb/2", "Wb/2"
.Yrange "-t_sub/2", "t_sub/2"
.Zrange "0", "Lb"
.Create
End With''')
def cu(name, x1, x2, z1, z2):
    return '''With Brick
.Reset
.Name "%s"
.Component "T"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "yc", "yc+t_cu"
.Zrange "%s", "%s"
.Create
End With''' % (name, x1, x2, z1, z2)
H("ground pad", cu("Pad", "-Wb/2", "Wb/2", "0", "Lg"))
H("feed line", cu("Line", "-w_f/2", "w_f/2", "Lg+g_f", "Lg+g_f+L_hi"))
# ближние вибраторы 1800/1900 - по обе стороны линии
H("hi-band arms", "\n".join([
    cu("A3", "w_f/2+s_gap", "w_f/2+s_gap+w_hi", "Lg+g_f", "Lg+g_f+L_hi"),
    cu("A4", "-(w_f/2+s_gap+w_hi)", "-(w_f/2+s_gap)", "Lg+g_f", "Lg+g_f+L_hi"),
    cu("Tie", "-(w_f/2+s_gap+w_hi)", "w_f/2+s_gap+w_hi", "Lg+g_f", "Lg+g_f+w_hi"),
    'Solid.Add "T:Line", "T:A3"',
    'Solid.Add "T:Line", "T:A4"',
    'Solid.Add "T:Line", "T:Tie"']))
# меандр - печатная индуктивность = запирающий контур
mea = []
for i in range(4):
    z0 = "Lg+g_f+L_hi+%d*p_mea" % i
    mea.append(cu("M%dh" % i, "-a_mea/2", "a_mea/2", z0, z0+"+w_mea"))
    side = "a_mea/2-w_mea" if i % 2 == 0 else "-a_mea/2"
    mea.append(cu("M%dv" % i, side, side+"+w_mea", z0, z0+"+p_mea+w_mea"))
for i in range(4):
    mea.append('Solid.Add "T:Line", "T:M%dh"' % i)
    mea.append('Solid.Add "T:Line", "T:M%dv"' % i)
H("meander trap", "\n".join(mea))
# дальние согнутые вибраторы 850/900
H("lo-band arms", "\n".join([
    cu("Stem", "-w_f/2", "w_f/2", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+3"),
    cu("A1", "w_f/2+s_gap", "w_f/2+s_gap+w_lo", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+L_lo"),
    cu("A2", "-(w_f/2+s_gap+w_lo)", "-(w_f/2+s_gap)", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+L_lo"),
    cu("Tie2", "-(w_f/2+s_gap+w_lo)", "w_f/2+s_gap+w_lo", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+w_lo"),
    'Solid.Add "T:Line", "T:Stem"',
    'Solid.Add "T:Line", "T:A1"',
    'Solid.Add "T:Line", "T:A2"',
    'Solid.Add "T:Line", "T:Tie2"']))
H("connect pad to disc", 'Solid.Add "T:Gnd", "T:Pad"')
H("feed port", '''With DiscretePort
.Reset
.Type "SParameter"
.PortNumber "1"
.SetP1 "False", "0", "yc+t_cu/2", "Lg"
.SetP2 "False", "0", "yc+t_cu/2", "Lg+g_f"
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
  Dim f As Integer, s As String, i As Integer, n As String
  s = "solids=" & Solid.GetNumberOfShapes & vbCrLf
  For i = 0 To Solid.GetNumberOfShapes-1
    n = Solid.GetNameOfShapeFromIndex(i)
    s = s & n & " vol=" & Solid.GetVolume(n) & vbCrLf
  Next i
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\trapwchk.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\trapwchk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\trapw_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
