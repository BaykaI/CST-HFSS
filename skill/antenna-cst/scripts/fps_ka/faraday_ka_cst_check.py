# -*- coding: utf-8 -*-
"""Перекрёстная проверка в CST 2024 (Python 3.9!): ферритовый стержень s×s (PEC снаружи), 4πM вдоль z, Hin = 1 Э,
буферы ε=eps_f по 2 мм, порты с 2 модами (поляризация зафиксирована). Выход: results_faraday_ka/cst/<tag>.json.
  "C:\\Program Files (x86)\\Microsoft Visual Studio\\Shared\\Python39_64\\python.exe" faraday_ka_cst_check.py <tag> s=1.45 Lf=25 M4pi=2200 m=1
"""
import json
import os
import shutil
import sys

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci
import cst.results as cr

W = r"C:\Users\koste\HFSS\results_faraday_ka\cst"
os.makedirs(W, exist_ok=True)
tag = sys.argv[1]
P = dict(s=1.45, Lf=25.0, Lb=2.0, eps_f=15.0, M4pi=2200.0, m=1.0, Hin=1.0, gL=2.0, dHf=20.0, f_min=30.0, f_max=38.0,
         f0=34.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
P["mlev"] = max(abs(P["m"]), 1e-3)
P["msign"] = 1.0 if P["m"] >= 0 else -1.0
prj_path = os.path.join(W, tag + ".cst")
for p in (prj_path, prj_path[:-4]):
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)
    elif os.path.exists(p):
        os.unlink(p)

de = ci.DesignEnvironment.new()
de.set_quiet_mode(True)
prj = de.new_mws()
prj.save(prj_path, allow_overwrite=True)
V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items() if k != "m"))
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
H("materials", '''
With Material
 .Reset
 .Name "buf"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_f"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "f0"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0.6", "0.8", "1"
 .Create
End With
With Material
 .Reset
 .Name "ferZ"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_f"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "f0"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .DispModelMu "Gyrotropic"
 .UseSISystem "False"
 .GyroMuFreq "f0"
 .DispCoeff1Mu "gL"
 .DispCoeff2Mu "mlev*M4pi"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "0"
 .DispCoeff4MuY "0"
 .DispCoeff4MuZ "msign*Hin"
 .Colour "0.55", "0.25", "0.25"
 .Create
End With''')
brick = lambda n, mat, z1, z2: ('With Brick\n.Reset\n.Name "%s"\n.Component "PS"\n.Material "%s"\n'
                                '.Xrange "-s/2", "s/2"\n.Yrange "-s/2", "s/2"\n.Zrange "%s", "%s"\n.Create\nEnd With'
                                % (n, mat, z1, z2))
H("buffer1", brick("B1", "buf", "0", "Lb"))
H("faraday", brick("F", "ferZ", "Lb", "Lb+Lf"))
H("buffer2", brick("B2", "buf", "Lb+Lf", "2*Lb+Lf"))
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "2"\n.AdjustPolarization "True"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-s/2", "s/2"\n.Yrange "-s/2", "s/2"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With')
H("ports", port % (1, "zmin", "0", "0") + "\n" + port % (2, "zmax", "2*Lb+Lf", "2*Lb+Lf"))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
V('  ChangeSolverType "HF Time Domain"\n'
  '  With Mesh\n    .MeshType "PBA"\n  End With\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
  '    .Set "StepsPerBoxNear", "10"\n  End With\n'
  '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "All"\n    .StimulationMode "All"\n'
  '    .SteadyStateLimit "-40"\n    .MeshAdaption "False"\n  End With')
prj.save()
V("  Dim ok As Boolean\n  ok = Solver.Start", 7200)
prj.save()
de.close()

m3 = cr.ProjectFile(prj_path, allow_interactive=True).get_3d()
out = {"params": P}
for n in m3.get_tree_items():
    if n.startswith("1D Results\\S-Parameters\\"):
        it = m3.get_result_item(n)
        out.setdefault("f", list(it.get_xdata()))
        out[n.split("\\")[-1]] = [[complex(z).real, complex(z).imag] for z in it.get_ydata()]
with open(os.path.join(W, tag + ".json"), "w") as fh:
    json.dump(out, fh)
print(tag, "gotovo, results:", len(out) - 2)
