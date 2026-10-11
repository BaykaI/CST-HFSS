# -*- coding: utf-8 -*-
"""Проверка узлов воздушного гребневого тракта (rfeedgeom):
  rcomp.py <метка> sb L=25 dx=8.55   - E-изгиб со смещением dx на длине L
  rcomp.py <метка> tw L=17.5          - скрутка 90°
  rcomp.py <метка> ld                 - нагрузка (1 порт)
  [wr=3 gr=1.5 sig=0.05,0.2,0.7,2.5 lds=3,3,3,3]
Печатает max|S11| и min|S21| в 13.5-15 ГГц."""
import sys
import shutil
from pathlib import Path

import numpy as np

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\fps")
sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
import rfeedgeom as rg
from feedgeom import Geo, A, B

W = Path(r"C:\WORK\fps")
tag, kind = sys.argv[1], sys.argv[2]
O = dict(a.split("=", 1) for a in sys.argv[3:])
if "wr" in O:
    rg.WR = float(O["wr"])
if "gr" in O:
    rg.GR = float(O["gr"])
    rg.HR = (B - rg.GR) / 2
if "sig" in O:
    rg.LOAD_SIG = tuple(float(v) for v in O["sig"].split(","))
if "eps" in O:
    rg.LOAD_EPS = tuple(float(v) for v in O["eps"].split(","))
if "tws" in O:
    rg.TW_SEG = int(O["tws"])
if "twsg" in O:
    rg.TW_SIGN = int(O["twsg"])
if "lds" in O:
    rg.LOAD_L = tuple(float(v) for v in O["lds"].split(","))
g = Geo("F")
L = float(O.get("L", 20))
p1 = ("zmin", -B / 2, B / 2, -A / 2, A / 2, 0.0)
if kind == "sb":
    dx = float(O.get("dx", 8.55))
    g.straight(0, 0, 0, 5)
    g.sbend("E", 0.0, 0.0, dx, 5, L)
    g.straight(dx, 0, 5 + L, 10 + L)
    p2 = ("zmax", dx - B / 2, dx + B / 2, -A / 2, A / 2, 10 + L)
elif kind == "tw":
    g.straight(0, 0, 0, 5)
    g.twist(0, 0, 5, L, B, A)
    g.rbox(-A / 2, A / 2, -B / 2, B / 2, 5 + L, 10 + L)
    p2 = ("zmax", -A / 2, A / 2, -B / 2, B / 2, 10 + L)
elif kind == "ld":
    g.straight(0, 0, 0, 5)
    g.load(0, 0, 5, +1)
    p2 = None
else:
    g.straight(0, 0, 0, L)
    p2 = ("zmax", -B / 2, B / 2, -A / 2, A / 2, L)
prj_path = W / "work" / (tag + "_rc.cst")
for q in (prj_path, prj_path.with_suffix("")):
    if q.is_dir():
        shutil.rmtree(q, ignore_errors=True)
    elif q.exists():
        q.unlink()
de = ci.DesignEnvironment()
import atexit
atexit.register(lambda: de.close() if de.is_connected() else None)
de.set_quiet_mode(True)
prj = de.new_mws()
prj.save(str(prj_path), allow_overwrite=True)
V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
H("materials", rg.load_materials())
H("geom", g.text())
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%.4f", "%.4f"\n.Yrange "%.4f", "%.4f"\n'
        '.Zrange "%.4f", "%.4f"\n.Create\nEnd With\n')
pt = port % (1, p1[0], *p1[1:5], p1[5], p1[5])
if p2:
    pt += port % (2, p2[0], *p2[1:5], p2[5], p2[5])
H("ports", pt)
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "12.5", "16"')
V('  ChangeSolverType "HF Time Domain"\n  With Mesh\n    .MeshType "PBA"\n  End With\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
  '    .Set "StepsPerBoxNear", "10"\n  End With\n'
  '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "1"\n    .StimulationMode "All"\n'
  '    .SteadyStateLimit "-45"\n  End With')
prj.save()
V("  Dim ok As Boolean\n  ok = Solver.Start", 7200)
prj.save()
m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()


def get(n):
    tp = "1D Results\\S-Parameters\\" + n
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


f, s11 = get("S1,1")
band = (f >= 13.5) & (f <= 15.0)
msg = "%s %s %s: S11 макс %.1f дБ" % (tag, kind, " ".join("%s=%s" % kv for kv in O.items()),
                                       20 * np.log10(abs(s11[band]).max()))
if p2:
    _, s21 = get("S2,1")
    msg += ", |S21| мин %.3f дБ" % (20 * np.log10(abs(s21[band]).min()))
print(msg, flush=True)
print("   S11 по частоте:", " ".join("%.1f:%.1f" % (ff, 20 * np.log10(abs(ss))) for ff, ss in zip(f[::6], s11[::6])), flush=True)
de.close()
