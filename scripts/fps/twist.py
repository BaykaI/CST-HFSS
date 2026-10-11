# -*- coding: utf-8 -*-
"""Плавная скрутка волновода 10x5 мм (eps 2.55) на 90° длиной Lt: E || y на входе -> E || x на выходе.
  twist.py <метка> Lt=30"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
from geom import mat_dielectric, brick

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
P = dict(a=10.0, b=5.0, Lt=30.0, Lf=5.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
prj_path = W / "work" / (tag + "_tw.cst")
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
V = lambda c, t=3600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()) + '\n  StoreParameter "eps_w", "2.55"')
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
H("materials", mat_dielectric("wg", "eps_w", 0.0005))
a, b, Lt, Lf = P["a"], P["b"], P["Lt"], P["Lf"]
H("in", brick("IN", "T", "wg", "-a/2", "a/2", "-b/2", "b/2", "-Lf", "0"))          # E || y (широкая по x)
pts = [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2), (-a / 2, -b / 2)]
txt = "\n".join('.%s "%g", "%g"' % ("Point" if i == 0 else "LineTo", u, v) for i, (u, v) in enumerate(pts))
H("twist", 'WCS.ActivateWCS "local"\nWCS.SetNormal 0, 0, 1\nWCS.SetOrigin 0, 0, 0\nWCS.SetUVector 1, 0, 0\n'
           'With Polygon\n.Reset\n.Name "pt"\n.Curve "ct"\n%s\n.Create\nEnd With\n'
           'With ExtrudeCurve\n.Reset\n.Name "TW"\n.Component "T"\n.Material "wg"\n.Thickness "Lt"\n'
           '.Twistangle "90"\n.Taperangle "0.0"\n.DeleteProfile "True"\n.Curve "ct:pt"\n.Create\nEnd With\n'
           'WCS.ActivateWCS "global"' % txt)
H("out", brick("OUT", "T", "wg", "-b/2", "b/2", "-a/2", "a/2", "Lt", "Lt+Lf"))     # E || x
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With\n')
H("ports", port % (1, "zmin", "-a/2", "a/2", "-b/2", "b/2", "-Lf", "-Lf") +
  port % (2, "zmax", "-b/2", "b/2", "-a/2", "a/2", "Lt+Lf", "Lt+Lf"))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "12.5", "16"')
V('  ChangeSolverType "HF Time Domain"\n  With Mesh\n    .MeshType "PBA"\n  End With\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
  '  End With\n  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "All"\n    .SteadyStateLimit "-45"\n  End With')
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
(W / "out" / (tag + "_tw.json")).write_text(json.dumps(out), encoding="utf-8")
f = np.array(out["f"])
band = (f >= 13.5) & (f <= 15)
s11 = np.array([complex(*z) for z in out["S1,1"]])
s21 = np.array([complex(*z) for z in out["S2,1"]])
print(tag, "Lt=%g: |S11| макс %.1f дБ, |S21| мин %.2f дБ" % (Lt, 20 * np.log10(abs(s11[band])).max(),
                                                           20 * np.log10(abs(s21[band])).min()))
