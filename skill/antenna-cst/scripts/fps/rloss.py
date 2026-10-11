# -*- coding: utf-8 -*-
"""Потери на 100 мм: воздушный гребневый 10x5 (гребни wr, зазор gr) и прежний 10x5 eps 2.55 (tanδ 5e-4),
стенки - металл с проводимостью sig (печатный AlSi10Mg с шероховатостью ~1e7 См/м эфф., Al 3.5e7, Cu 5.8e7).
  rloss.py <метка> sig=1e7"""
import shutil
import sys
from pathlib import Path

import numpy as np

import cst.interface as ci
import cst.results as cr

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
O = dict(a.split("=", 1) for a in sys.argv[2:])
SIG = float(O.get("sig", 1e7))
WR, GR, A, B, L = 3.0, 1.5, 10.0, 5.0, 100.0
res = {}
for kind in ("ridge", "diel"):
    prj_path = W / "work" / ("%s_%s_loss.cst" % (tag, kind))
    for q in (prj_path, prj_path.with_suffix("")):
        if q.is_dir():
            shutil.rmtree(q, ignore_errors=True)
        elif q.exists():
            q.unlink()
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    prj = de.new_mws()
    prj.save(str(prj_path), allow_overwrite=True)
    V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
    H = prj.model3d.add_to_history
    br = lambda n, m, x1, x2, y1, y2: ('With Brick\n.Reset\n.Name "%s"\n.Component "C"\n.Material "%s"\n'
                                       '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "0", "%g"\n.Create\nEnd With\n'
                                       % (n, m, x1, x2, y1, y2, L))
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\nEnd With')
    H("mat", 'With Material\n.Reset\n.Name "wall"\n.FrqType "all"\n.Type "Lossy metal"\n.Mu "1"\n.Sigma "%g"\n.Create\nEnd With\n'
             'With Material\n.Reset\n.Name "d255"\n.FrqType "all"\n.Type "Normal"\n.Epsilon "2.55"\n.Mu "1"\n'
             '.TanD "0.0005"\n.TanDFreq "14.25"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Create\nEnd With' % SIG)
    g = br("M", "wall", -B / 2 - 1, B / 2 + 1, -A / 2 - 1, A / 2 + 1)
    if kind == "ridge":
        g += br("V1", "Vacuum", -B / 2, B / 2, -A / 2, -WR / 2) + br("V2", "Vacuum", -B / 2, B / 2, WR / 2, A / 2) + \
             br("V3", "Vacuum", -GR / 2, GR / 2, -WR / 2, WR / 2)
        g += 'Solid.Insert "C:M", "C:V1"\nSolid.Insert "C:M", "C:V2"\nSolid.Insert "C:M", "C:V3"\n'
    else:
        g += br("V1", "d255", -B / 2, B / 2, -A / 2, A / 2) + 'Solid.Insert "C:M", "C:V1"\n'
    H("geom", g)
    port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.Coordinates "Free"\n.Orientation "%s"\n'
            '.PortOnBound "True"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\n')
    H("ports", port % (1, "zmin", -B / 2, B / 2, -A / 2, A / 2, 0, 0) + port % (2, "zmax", -B / 2, B / 2, -A / 2, A / 2, L, L))
    H("bnd", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
             '.Zmin "electric"\n.Zmax "electric"\nEnd With')
    H("freq", 'Solver.FrequencyRange "12.5", "16"')
    V('  ChangeSolverType "HF Time Domain"\n  With MeshSettings\n    .SetMeshType "Hex"\n'
      '    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n  End With\n'
      '  With Solver\n    .StimulationPort "1"\n    .SteadyStateLimit "-50"\n  End With')
    prj.save()
    V("  Dim ok As Boolean\n  ok = Solver.Start", 7200)
    prj.save()
    de.close()
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S2,1"
    it = m3.get_result_item(tp)
    f = np.array(it.get_xdata())
    s = np.abs(np.array([complex(z) for z in it.get_ydata()]))
    res[kind] = [(q, -20 * np.log10(s[np.argmin(abs(f - q))])) for q in (13.5, 14.25, 15.0)]
    print("%s σ=%.2g: потери на 100 мм %s дБ" % (kind, SIG, " ".join("%.3f@%.2f" % (b, a) for a, b in res[kind])),
          flush=True)
