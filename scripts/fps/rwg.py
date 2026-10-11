# -*- coding: utf-8 -*-
"""Воздушный двухгребневый волновод 10 (y) x 5 (x, E) мм: гребни шириной wr (по y) на стенках x = ±b/2, зазор gr (по x).
Отрезок длиной Lz между двумя портами, TD -> β(f) из фазы S21 -> частота среза, дисперсия; волновое сопротивление
порта (Port Information). Перебор: rwg.py <метка> "wr1,wr2,..." "gr1,gr2,..."."""
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np

import cst.interface as ci
import cst.results as cr

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
WR = [float(v) for v in sys.argv[2].split(",")]
GR = [float(v) for v in sys.argv[3].split(",")]
P = dict(a=10.0, b=5.0, wr=3.0, gr=2.0, Lz=20.0, f_min=8.0, f_max=18.0)
prj_path = W / "work" / (tag + "_rwg.cst")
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
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()))
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
br = lambda n, x1, x2, y1, y2, z1, z2: ('With Brick\n.Reset\n.Name "%s"\n.Component "C"\n.Material "Vacuum"\n'
                                         '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n'
                                         % (n, x1, x2, y1, y2, z1, z2))
H("guide", br("G", "-b/2", "b/2", "-a/2", "a/2", "0", "Lz") +
  br("R1", "gr/2", "b/2", "-wr/2", "wr/2", "0", "Lz") + br("R2", "-b/2", "-gr/2", "-wr/2", "wr/2", "0", "Lz") +
  'Solid.Subtract "C:G", "C:R1"\nSolid.Subtract "C:G", "C:R2"')
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "2"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-b/2", "b/2"\n.Yrange "-a/2", "a/2"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With\n')
H("ports", port % (1, "zmin", "0", "0") + port % (2, "zmax", "Lz", "Lz"))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
V('  ChangeSolverType "HF Time Domain"\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
  '    .Set "StepsPerBoxNear", "10"\n  End With\n'
  '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "1"\n    .StimulationMode "1"\n'
  '    .SteadyStateLimit "-50"\n  End With')
prj.save()
res = []
C0 = 299.792458
for wr in WR:
    for gr in GR:
        V('  StoreParameter "wr", "%g"\n  StoreParameter "gr", "%g"\n  Rebuild\n  Dim ok As Boolean\n  ok = Solver.Start'
          % (wr, gr), 3600)
        prj.save()
        m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
        items = m3.get_tree_items()
        n21 = [n for n in items if n.startswith("1D Results\\S-Parameters\\S2(1),1(1)")][0]
        it = m3.get_result_item(n21, run_id=max(m3.get_run_ids(n21)))
        f = np.array(it.get_xdata())
        s = np.array([complex(z) for z in it.get_ydata()])
        # CST де-эмбеддит порты -> фаза S21 = -β Lz (порт в плоскости торца)
        ph = -np.unwrap(np.angle(s))
        ok = np.abs(s) > 0.9
        beta = ph / P["Lz"]
        k = 2 * math.pi * f / C0
        kc2 = np.median((k ** 2 - beta ** 2)[ok & (f > 12)])
        fc = math.sqrt(max(kc2, 0)) * C0 / (2 * math.pi)
        zi = [n for n in items if "Port Information" in n and "Impedance" in n and "1(1)" in n]
        Z = None
        if zi:
            itz = m3.get_result_item(zi[0], run_id=max(m3.get_run_ids(zi[0])))
            fz = np.array(itz.get_xdata())
            Z = float(np.real(complex(itz.get_ydata()[int(np.argmin(abs(fz - 14.25)))])))
        # вторая мода: частота, где |S21| моды 2 растёт (распространение) - по данным порта
        vg = [2 * math.pi * C0 / 1 for _ in ()]
        lam_ratio = (beta / k)[int(np.argmin(abs(f - 13.5)))], (beta / k)[int(np.argmin(abs(f - 15.0)))]
        res.append(dict(wr=wr, gr=gr, fc=fc, Z=Z, bk=lam_ratio))
        print("wr %.2f gr %.2f: fc %.2f ГГц, β/k 13.5/15 = %.3f/%.3f, Z %s | %s" % (
            wr, gr, fc, lam_ratio[0], lam_ratio[1], "%.1f" % Z if Z else "-", "; ".join(zi[:2])), flush=True)
(W / "out" / (tag + "_rwg.json")).write_text(json.dumps(res), encoding="utf-8")
de.close()
