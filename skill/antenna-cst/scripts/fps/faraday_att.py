# -*- coding: utf-8 -*-
"""Управляемый аттенюатор на эффекте Фарадея в том же квадратном стержне s x s:
плёнка A (резистивная, в плоскости x = 0, поглощает E_y) - ротатор (продольная остаточная
намагниченность m, угол поворота θ(m)) - плёнка B. Пропускание x -> x = cos θ, взаимное.

  faraday_att.py <метка> m=0.5 La=15 M4pi=1600 Rs=200 Lr=8 Lt=3
Выход: out/<метка>.json - S по модам."""
import json
import shutil
import sys
from pathlib import Path

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
from geom import mat_dielectric, mat_ferrite, brick

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
P = dict(s=3.4, M4pi=1600.0, La=15.0, m=1.0, Hin=1.0, eps_f=15.0, gL=2.0, dHf=20.0, Rs=200.0, Lr=8.0, Lt=3.0,
         tf=0.1, Lg=1.0, f_min=12.5, f_max=16.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
P["mlev"] = abs(P["m"]) if abs(P["m"]) > 1e-3 else 1e-3
P["msign"] = 1.0 if P["m"] >= 0 else -1.0
prj_path = W / "work" / (tag + ".cst")
for p in (prj_path, prj_path.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()

de = ci.DesignEnvironment()
import atexit
atexit.register(lambda: de.close() if de.is_connected() else None)
de.set_quiet_mode(True)
prj = de.new_mws()
prj.save(str(prj_path), allow_overwrite=True)
V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items() if k != "m"))
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
H("materials", mat_dielectric("buf", "eps_f", 0.0003) + mat_ferrite("ferZ", "mlev*M4pi", "0", "0", "msign*Hin") +
  # импедансный лист (Ohmic sheet) решатель TD здесь игнорирует -> тонкий проводящий слой tf, σ = 1/(Rs·tf)
  # проводимость только касательная к плёнке (y, z): нормальное поле E_x не поглощается, как у тонкой плёнки
  '\nWith Material\n .Reset\n .Name "film"\n .FrqType "all"\n .Type "Anisotropic"\n'
  ' .EpsilonX "eps_f"\n .EpsilonY "eps_f"\n .EpsilonZ "eps_f"\n .MuX "1"\n .MuY "1"\n .MuZ "1"\n'
  ' .SigmaX "0"\n .SigmaY "%g"\n .SigmaZ "%g"\n .Colour "0.1", "0.1", "0.1"\n .Create\nEnd With'
  % ((1.0 / (P["Rs"] * P["tf"] * 1e-3),) * 2))
Lb = "(Lg+Lr+Lg)"
z = ["0", Lb, Lb + "+La", "2*" + Lb + "+La"]
H("buffer1", brick("B1", "ATT", "buf", "-s/2", "s/2", "-s/2", "s/2", z[0], z[1]))
H("rotator", brick("R", "ATT", "ferZ", "-s/2", "s/2", "-s/2", "s/2", z[1], z[2]))
H("buffer2", brick("B2", "ATT", "buf", "-s/2", "s/2", "-s/2", "s/2", z[2], z[3]))
for nm, z0, host in (("A", "Lg", "B1"), ("B", Lb + "+La+Lg", "B2")):
    # слой в плоскости x = 0 толщиной tf: u = z, v = -y; шестиугольник со скосами Lt на концах
    H("film " + nm,
      'WCS.ActivateWCS "local"\nWCS.SetNormal 1, 0, 0\nWCS.SetOrigin "-tf/2", 0, 0\nWCS.SetUVector 0, 0, 1\n'
      'With Polygon\n.Reset\n.Name "f%s"\n.Curve "cf%s"\n'
      '.Point "%s", "0"\n.LineTo "%s+Lt", "s/2"\n.LineTo "%s+Lr-Lt", "s/2"\n.LineTo "%s+Lr", "0"\n'
      '.LineTo "%s+Lr-Lt", "-s/2"\n.LineTo "%s+Lt", "-s/2"\n.LineTo "%s", "0"\n.Create\nEnd With\n'
      'With ExtrudeCurve\n.Reset\n.Name "F%s"\n.Component "ATT"\n.Material "film"\n.Thickness "tf"\n'
      '.Twistangle "0.0"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "cf%s:f%s"\n.Create\nEnd With\n'
      'WCS.ActivateWCS "global"\nSolid.Insert "ATT:%s", "ATT:F%s"'
      % (nm, nm, z0, z0, z0, z0, z0, z0, z0, nm, nm, nm, host, nm))
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "2"\n.AdjustPolarization "True"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-s/2", "s/2"\n.Yrange "-s/2", "s/2"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With')
H("ports", port % (1, "zmin", z[0], z[0]) + "\n" + port % (2, "zmax", z[3], z[3]))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
V('  ChangeSolverType "HF Time Domain"\n'
  '  With Mesh\n    .MeshType "PBA"\n  End With\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
  '    .Set "StepsPerBoxNear", "10"\n  End With\n'
  '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "All"\n    .StimulationMode "All"\n'
  '    .SteadyStateLimit "-45"\n    .MeshAdaption "False"\n  End With')
prj.save()
V("  Dim ok As Boolean\n  ok = Solver.Start", 7200)
prj.save()
de.close()

m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
out = {"params": P}
for n in m3.get_tree_items():
    if n.startswith("1D Results\\S-Parameters\\"):
        it = m3.get_result_item(n)
        out.setdefault("f", list(it.get_xdata()))
        out[n.split("\\")[-1]] = [[complex(z).real, complex(z).imag] for z in it.get_ydata()]
(W / "out" / (tag + ".json")).write_text(json.dumps(out), encoding="utf-8")
print(tag, "готово, результатов", len(out) - 2)
