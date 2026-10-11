# -*- coding: utf-8 -*-
"""Фазовращатель Фарадея (двухмодовый, с памятью): участок продольно намагниченного
ферритового стержня квадратного сечения s x s (металлизированного) - фаза круговой волны.

Модель: металлический квадратный волновод s x s вдоль z; буфер из изотропного
диэлектрика eps_f (порты с двумя модами - порт в гиротропе не ставим) - ферритовый
участок длины Lf с подмагничиванием вдоль z (Hz = msign*Hin), |4piM| = mlev*4piMr - буфер.
Порты: 2 моды (E по x и по y, AdjustPolarization). Круговая волна: e = (x -+ j y)/sqrt2.

  faraday_section.py <метка> s=3.4 M4pi=2200 Lf=20 mlev=1 msign=1
Выход: out/<метка>.json - S-матрица (4x4 по модам) на сетке частот."""
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
from geom import mat_dielectric, mat_ferrite, brick

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
P = dict(s=3.4, M4pi=2200.0, Lf=20.0, mlev=1.0, msign=1.0, Lb=4.0, eps_f=15.0, gL=2.0, dHf=20.0, Hin=1.0,
         f_min=12.5, f_max=16.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
(W / "out").mkdir(exist_ok=True)
prj_path = W / "work" / (tag + ".cst")
prj_path.parent.mkdir(exist_ok=True)
for p in (prj_path, prj_path.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
prj = de.new_mws()
prj.save(str(prj_path), allow_overwrite=True)
V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()))
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
H("materials", mat_dielectric("buf", "eps_f", 0.0003) +
  mat_ferrite("ferZ", "mlev*M4pi", "0", "0", "msign*Hin"))
H("buffer1", brick("B1", "PS", "buf", "-s/2", "s/2", "-s/2", "s/2", "0", "Lb"))
H("ferrite", brick("F", "PS", "ferZ", "-s/2", "s/2", "-s/2", "s/2", "Lb", "Lb+Lf"))
H("buffer2", brick("B2", "PS", "buf", "-s/2", "s/2", "-s/2", "s/2", "Lb+Lf", "2*Lb+Lf"))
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
  '    .SteadyStateLimit "-45"\n    .MeshAdaption "False"\n  End With')
prj.save()
V("  Dim ok As Boolean\n  ok = Solver.Start", 7200)
prj.save()
de.close()

m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
names = [n for n in m3.get_tree_items() if n.startswith("1D Results\\S-Parameters\\")]
out = {"params": P}
for n in names:
    it = m3.get_result_item(n)
    out.setdefault("f", list(it.get_xdata()))
    out[n.split("\\")[-1]] = [[complex(z).real, complex(z).imag] for z in it.get_ydata()]
(W / "out" / (tag + ".json")).write_text(json.dumps(out), encoding="utf-8")
print("%s: %s -> %d результатов" % (tag, {k: P[k] for k in ("s", "M4pi", "Lf", "mlev", "msign")}, len(names)))
print("имена:", ", ".join(n.split("\\")[-1] for n in names[:8]))
