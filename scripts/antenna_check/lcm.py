# -*- coding: utf-8 -*-
"""Трапеция -> НАСТОЯЩИЙ запирающий контур -> плечи.

Контур: меандр (L=8 нГн) ПАРАЛЛЕЛЬНО встречно-штыревому конденсатору (C=0.93 пФ),
резонанс 1850 МГц. Размеры по опубликованным формулам:
  C = eps0*eps_eff*K(k)/K'(k)*L_сум, 8 пальцев по 5 мм, w=0.5, зазор 0.3
  L = 0.2*l*(ln(2l/w)+0.5+...), проводник ~13 мм
"""
import sys, time, shutil
from pathlib import Path
import cst.interface as ci
OUT = Path(r"C:\WORK\antenna_check\cst_run\lcm.cst")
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
  StoreParameter "t_sub", "0.8"
  StoreParameter "eps_r", "4.3"
  StoreParameter "h_gap", "1.5"
  StoreParameter "Wb_t", "38"
  StoreParameter "Wt_t", "58"
  StoreParameter "H_t", "90"
  ' --- контур: конденсатор ---
  StoreParameter "f_w", "0.5"     ' ширина пальца
  StoreParameter "f_s", "0.3"     ' зазор
  StoreParameter "f_l", "5.0"     ' длина пальца
  StoreParameter "n_f", "8"       ' число пальцев
  ' --- контур: меандр ---
  StoreParameter "m_w", "0.5"
  StoreParameter "m_a", "4.0"     ' размах
  StoreParameter "m_p", "1.4"     ' шаг
  StoreParameter "x_m", "12"      ' смещение меандра от оси
  ' --- плечи ---
  StoreParameter "bev", "8"
  StoreParameter "ln1", "4.0"
  StoreParameter "ln2", "4.0"
  StoreParameter "wn", "0.3"
  StoreParameter "cf_w", "0.5"
  StoreParameter "cf_s", "0.3"
  StoreParameter "cf_l", "6.5"
  StoreParameter "x_c", "8"
  StoreParameter "z_net", "h_gap+ln1+ln2"
  StoreParameter "w_a", "10"
  StoreParameter "H_a", "26"
  StoreParameter "L_a", "30"
  StoreParameter "f_min", "0.6"
  StoreParameter "f_max", "3.0"
  StoreParameter "z_m", "h_gap+H_t"
  StoreParameter "z_a", "z_m+f_l+1.5"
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
H("ground", '''With Cylinder
.Reset
.Name "Gnd"
.Component "L"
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
.Component "L"
.Material "FR4"
.Xrange "-(Wt_t/2+3)", "Wt_t/2+3"
.Yrange "t_cu/2", "t_cu/2+t_sub"
.Zrange "h_gap", "z_a+H_a+3"
.Create
End With''')
H("trapezoid", '''With Extrude
.Reset
.Name "Rad"
.Component "L"
.Material "PEC"
.Mode "Pointlist"
.Height "t_cu"
.Twist "0"
.Taper "0"
.Origin "0", "-t_cu/2", "0"
.Uvector "1", "0", "0"
.Vvector "0", "0", "1"
.Point "-Wb_t/2+bev", "z_net"
.LineTo "Wb_t/2-bev", "z_net"
.LineTo "Wb_t/2", "z_net+bev"
.LineTo "Wt_t/2", "z_m"
.LineTo "-Wt_t/2", "z_m"
.LineTo "-Wb_t/2", "z_net+bev"
.Create
End With''')
def br(n, x1, x2, z1, z2, comp="L"):
    return '''With Brick
.Reset
.Name "%s"
.Component "%s"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "-t_cu/2", "t_cu/2"
.Zrange "%s", "%s"
.Create
End With''' % (n, comp, x1, x2, z1, z2)
# --- встречно-штыревой конденсатор: 8 пальцев, чередование низ/верх ---
NF = 8; pitch = "(f_w+f_s)"
cap = []
x0 = "-(n_f*(f_w+f_s))/2"
for i in range(NF):
    xi = "%s+%d*%s" % (x0, i, pitch)
    if i % 2 == 0:   # от трапеции вверх
        cap.append(br("CF%d" % i, xi, xi+"+f_w", "z_m", "z_m+f_l"))
    else:            # от плеч вниз
        cap.append(br("CF%d" % i, xi, xi+"+f_w", "z_a-f_l", "z_a"))
# шины конденсатора
cap.append(br("CBl", x0, x0+"+n_f*(f_w+f_s)", "z_m-f_w", "z_m"))
cap.append(br("CBu", x0, x0+"+n_f*(f_w+f_s)", "z_a", "z_a+f_w"))
H("interdigital capacitor", "\n".join(cap))
# --- меандр параллельно, сбоку ---
mea = []
NT = 4
for i in range(NT):
    z = "z_m+%d*m_p" % i
    mea.append(br("MH%d" % i, "x_m", "x_m+m_a", z, z+"+m_w"))
    vx = "x_m+m_a-m_w" if i % 2 == 0 else "x_m"
    mea.append(br("MV%d" % i, vx, vx+"+m_w", z, z+"+m_p+m_w"))
mea.append(br("MB", "x_m", "x_m+m_a", "z_m-m_w", "z_m"))          # к трапеции
mea.append(br("MT", "x_m", "x_m+m_a", "z_a", "z_a+m_w"))          # к плечам
H("meander inductor", "\n".join(mea))
# --- плечи ---
H("arms", "\n".join([
    br("BAR", "-(Wt_t/2)", "Wt_t/2", "z_a", "z_a+w_a"),
    br("AR", "Wt_t/2-w_a", "Wt_t/2", "z_a", "z_a+H_a"),
    br("AL", "-Wt_t/2", "-Wt_t/2+w_a", "z_a", "z_a+H_a"),
    br("TR", "Wt_t/2-w_a-L_a", "Wt_t/2", "z_a+H_a-w_a", "z_a+H_a"),
    br("TL", "-Wt_t/2", "-Wt_t/2+w_a+L_a", "z_a+H_a-w_a", "z_a+H_a")]))
# объединение всего в одно тело
adds = ['Solid.Add "L:Rad", "L:CF%d"' % i for i in range(0, NF, 2)]
adds += ['Solid.Add "L:Rad", "L:CBl"', 'Solid.Add "L:Rad", "L:MB"']
adds += ['Solid.Add "L:Rad", "L:MH%d"' % i for i in range(NT)]
adds += ['Solid.Add "L:Rad", "L:MV%d"' % i for i in range(NT)]
adds += ['Solid.Add "L:Rad", "L:MT"', 'Solid.Add "L:Rad", "L:BAR"']
adds += ['Solid.Add "L:Rad", "L:CF%d"' % i for i in range(1, NF, 2)]
adds += ['Solid.Add "L:Rad", "L:CBu"']
adds += ['Solid.Add "L:Rad", "L:%s"' % n for n in ("AR","AL","TR","TL")]
H("unite", "\n".join(adds))
# последовательная индуктивность: узкая линия от порта к трапеции
NETBLOCK = br("N1", "-wn/2", "wn/2", "h_gap", "z_net")
# конденсатор: пальцы ГОРИЗОНТАЛЬНЫЕ, всё растёт ВВЕРХ от узла
ZC = "h_gap+ln1"
for _i in range(12):
    _z = ZC + "+%d*(cf_w+cf_s)" % _i
    if _i % 2 == 0:
        NETBLOCK += chr(10) + br("NC%d" % _i, "x_c", "x_c+cf_l", _z, _z+"+cf_w")
    else:
        NETBLOCK += chr(10) + br("NC%d" % _i, "x_c+cf_w+cf_s", "x_c+cf_l+cf_w+cf_s", _z, _z+"+cf_w")
# шина A (к узлу) слева, шина B (к земле) справа
NETBLOCK += chr(10) + br("NBa", "x_c-cf_w", "x_c", ZC, ZC+"+12*(cf_w+cf_s)")
NETBLOCK += chr(10) + br("NBb", "x_c+cf_l+cf_w+cf_s", "x_c+cf_l+2*cf_w+cf_s", ZC, ZC+"+12*(cf_w+cf_s)")
# перемычка от узла к шине A и стойка от шины B на землю
NETBLOCK += chr(10) + br("NLink", "wn/2", "x_c", ZC, ZC+"+cf_w")
NETBLOCK += chr(10) + br("NG", "x_c+cf_l+cf_w+cf_s", "x_c+cf_l+2*cf_w+cf_s", "0", ZC)
H("matching network", NETBLOCK)
UN = ['Solid.Add "L:Rad", "L:N1"', 'Solid.Add "L:Rad", "L:NLink"', 'Solid.Add "L:Rad", "L:NBa"']
UN += ['Solid.Add "L:Rad", "L:NC%d"' % i for i in range(0,12,2)]
UN += ['Solid.Add "L:Gnd", "L:NG"', 'Solid.Add "L:Gnd", "L:NBb"']
UN += ['Solid.Add "L:Gnd", "L:NC%d"' % i for i in range(1,12,2)]
H("net unite", chr(10).join(UN))
H("port", '''With DiscretePort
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
  Open "C:\WORK\antenna_check\cst_run\lcmchk.txt" For Output As #f
  Print #f, "solids=" & Solid.GetNumberOfShapes & "  rad=" & Solid.GetVolume("L:Rad")
  Close #f
End Sub
''', timeout=1800)
print(Path(r"C:\WORK\antenna_check\cst_run\lcmchk.txt").read_text(errors="replace").strip(), flush=True)
t0=time.time()
prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=7200)
print("решено за %.1f мин" % ((time.time()-t0)/60), flush=True)
prj.schematic.execute_vba_code(
  'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
  '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
  '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n'
  % r"C:\WORK\antenna_check\cst_run\export\lcm_S11.txt", timeout=900)
prj.save(); de.close(); print("готово", flush=True)
