# -*- coding: utf-8 -*-
"""Сердцевина фазовращателя Фарадея: пластина (квадруполь, 4 сектора) - участок Фарадея
(продольная остаточная намагниченность |m|*Mr, знак m) - пластина, стержень s x s.

  faraday_core.py <метка> m=0.5 Lf=32 Lp=2.97 s=3.4 Mp=2200 M4pi=2200 [allports=1]
Выход: out/<метка>.json - S по модам (2 моды на порт)."""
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
P = dict(s=3.4, Mp=2200.0, Lp=2.97, Hq=10.0, M4pi=2200.0, Lf=32.0, m=1.0, Hin=1.0, Lb=4.0, eps_f=15.0,
         gL=2.0, dHf=20.0, f_min=12.5, f_max=16.0, sb=-1.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
P["mlev"] = abs(P["m"]) if abs(P["m"]) > 1e-3 else 1e-3
P["msign"] = 1.0 if P["m"] >= 0 else -1.0
prj_path = W / "work" / (tag + ".cst")
prj_path.parent.mkdir(exist_ok=True)
for p in (prj_path, prj_path.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()

SECT = {
    "xp": ([(0, 0), (1, -1), (1, 1)], ("Hq", "0", "0")),
    "xn": ([(0, 0), (-1, 1), (-1, -1)], ("-Hq", "0", "0")),
    "yp": ([(0, 0), (1, 1), (-1, 1)], ("0", "-Hq", "0")),
    "yn": ([(0, 0), (-1, -1), (1, -1)], ("0", "Hq", "0")),
}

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
H("materials", mat_dielectric("buf", "eps_f", 0.0003) +
  "".join(mat_ferrite("fq" + k + "a", "Mp", *hb) for k, (_, hb) in SECT.items()) +
  "".join(mat_ferrite("fq" + k + "b", "Mp", *("sb*(%s)" % h for h in hb)) for k, (_, hb) in SECT.items()) +
  mat_ferrite("ferZ", "mlev*M4pi", "0", "0", "msign*Hin"))
z = ["0", "Lb", "Lb+Lp", "Lb+Lp+Lf", "Lb+2*Lp+Lf", "2*Lb+2*Lp+Lf"]
H("buffer1", brick("B1", "PS", "buf", "-s/2", "s/2", "-s/2", "s/2", z[0], z[1]))
for end, z0 in (("a", z[1]), ("b", z[3])):
    for k, (tri, _) in SECT.items():
        pts = "\n".join('.%s "(%g)*s/2", "(%g)*s/2"' % ("Point" if i == 0 else "LineTo", x, y)
                        for i, (x, y) in enumerate(tri + [tri[0]]))
        H("sector %s%s" % (k, end),
          'WCS.ActivateWCS "local"\nWCS.SetNormal 0, 0, 1\nWCS.SetOrigin 0, 0, "%s"\nWCS.SetUVector 1, 0, 0\n'
          'With Polygon\n.Reset\n.Name "p%s%s"\n.Curve "c%s%s"\n%s\n.Create\nEnd With\n'
          'With ExtrudeCurve\n.Reset\n.Name "Q%s%s"\n.Component "PS"\n.Material "fq%s%s"\n.Thickness "Lp"\n'
          '.Twistangle "0.0"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "c%s%s:p%s%s"\n.Create\nEnd With\n'
          'WCS.ActivateWCS "global"' % (z0, k, end, k, end, pts, k, end, k, end, k, end, k, end))
H("faraday", brick("F", "PS", "ferZ", "-s/2", "s/2", "-s/2", "s/2", z[2], z[3]))
H("buffer2", brick("B2", "PS", "buf", "-s/2", "s/2", "-s/2", "s/2", z[4], z[5]))
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "2"\n.AdjustPolarization "True"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-s/2", "s/2"\n.Yrange "-s/2", "s/2"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With')
H("ports", port % (1, "zmin", z[0], z[0]) + "\n" + port % (2, "zmax", z[5], z[5]))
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
