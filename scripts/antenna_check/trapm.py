# -*- coding: utf-8 -*-
"""Трап-антенна + ПЕЧАТНОЕ согласующее звено (шлейфы вместо SMD).

Последовательный узкий отрезок = индуктивность, поперечный разомкнутый шлейф =
ёмкость. Оба - просто дорожки, без мелких зазоров, режутся тем же инструментом.
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\trapm.cst")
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
  StoreParameter "Wb", "20"
  StoreParameter "Lb", "105"
  StoreParameter "Lg", "10"
  StoreParameter "g_f", "1.0"
  StoreParameter "w_f", "1.2"
  StoreParameter "w_s", "3.0"
  StoreParameter "s_gap", "1.0"
  ' --- печатное согласующее звено ---
  StoreParameter "L_ser", "8"      ' длина последовательного участка = индуктивность
  StoreParameter "w_ser", "0.5"    ' его ширина: уже - больше индуктивность
  StoreParameter "L_st", "6"       ' длина разомкнутого шлейфа = ёмкость
  StoreParameter "w_st", "1.5"     ' ширина шлейфа
  StoreParameter "z_st", "3"       ' положение шлейфа на последовательном участке
  ' --- антенна ---
  StoreParameter "L_hi", "28"
  StoreParameter "L_lo", "30"
  StoreParameter "a_mea", "1.5"
  StoreParameter "p_mea", "1.2"
  StoreParameter "w_mea", "0.8"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
  StoreParameter "yc", "t_sub/2"
  StoreParameter "z0", "Lg+g_f+L_ser"   ' начало вибраторов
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
H("series section (inductance)", cu("Line", "-w_ser/2", "w_ser/2", "Lg+g_f", "z0"))
H("open stub (capacitance)", "\n".join([
    cu("Stub", "w_ser/2", "w_ser/2+L_st", "Lg+g_f+z_st", "Lg+g_f+z_st+w_st"),
    'Solid.Add "T:Line", "T:Stub"']))
H("hi-band arms", "\n".join([
    cu("Core", "-w_f/2", "w_f/2", "z0", "z0+L_hi"),
    cu("A3", "w_f/2+s_gap", "w_f/2+s_gap+w_s", "z0", "z0+L_hi"),
    cu("A4", "-(w_f/2+s_gap+w_s)", "-(w_f/2+s_gap)", "z0", "z0+L_hi"),
    cu("Tie", "-(w_f/2+s_gap+w_s)", "w_f/2+s_gap+w_s", "z0", "z0+w_s"),
    'Solid.Add "T:Line", "T:Core"',
    'Solid.Add "T:Line", "T:A3"',
    'Solid.Add "T:Line", "T:A4"',
    'Solid.Add "T:Line", "T:Tie"']))
mea = []
for i in range(4):
    z = "z0+L_hi+%d*p_mea" % i
    mea.append(cu("M%dh" % i, "-a_mea/2", "a_mea/2", z, z+"+w_mea"))
    side = "a_mea/2-w_mea" if i % 2 == 0 else "-a_mea/2"
    mea.append(cu("M%dv" % i, side, side+"+w_mea", z, z+"+p_mea+w_mea"))
for i in range(4):
    mea += ['Solid.Add "T:Line", "T:M%dh"' % i, 'Solid.Add "T:Line", "T:M%dv"' % i]
H("meander trap", "\n".join(mea))
H("lo-band arms", "\n".join([
    cu("Stem", "-w_f/2", "w_f/2", "z0+L_hi+4*p_mea", "z0+L_hi+4*p_mea+3"),
    cu("A1", "w_f/2+s_gap", "w_f/2+s_gap+w_s", "z0+L_hi+4*p_mea", "z0+L_hi+4*p_mea+L_lo"),
    cu("A2", "-(w_f/2+s_gap+w_s)", "-(w_f/2+s_gap)", "z0+L_hi+4*p_mea", "z0+L_hi+4*p_mea+L_lo"),
    cu("Tie2", "-(w_f/2+s_gap+w_s)", "w_f/2+s_gap+w_s", "z0+L_hi+4*p_mea", "z0+L_hi+4*p_mea+w_s"),
    'Solid.Add "T:Line", "T:Stem"',
    'Solid.Add "T:Line", "T:A1"',
    'Solid.Add "T:Line", "T:A2"',
    'Solid.Add "T:Line", "T:Tie2"']))
H("pad to disc", 'Solid.Add "T:Gnd", "T:Pad"')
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
  Dim f As Integer
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\trapmchk.txt" For Output As #f
  Print #f, "solids=" & Solid.GetNumberOfShapes & "  line_vol=" & Solid.GetVolume("T:Line")
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\trapmchk.txt").read_text(errors="replace").strip(), flush=True)
prj.save(); de.close()
