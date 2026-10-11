# -*- coding: utf-8 -*-
"""СТУПЕНЧАТЫЙ вариант (rstep.py): в диэлектрике 3 участка гребня высотой k_i*hr0 длиной L_i, затем гребней нет.
Переход воздушный двухгребневый волновод (10 x 5, гребни wr, зазор gr; E || x) -> волновод 10 x 5 eps 2.55
(вход старого отлаженного перехода к стержню trS38). Диэлектрик начинается на z = Lfd - dz (гребни ещё полной
высоты), затем гребни сходят на нет за Lt по закону h = hr0 (1 - t)^p. Оптимизация max|S11| в 13.5-15 ГГц.
  rtaper.py <метка> [a=.. b=.. wr=.. gr=..] [full=1]"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
from geom import mat_dielectric, brick

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
P = dict(a=10.0, b=5.0, wr=3.0, gr=1.5, eps_w=2.55, Lfd=5.0, k1=0.7, k2=0.45, k3=0.2, L1=4.0, L2=4.0, L3=4.0, dz=0.0, Lt=0.0, p=1.0, Lo=5.0, f_min=12.5, f_max=16.0,
         maxfev=50)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
X = ["k1", "k2", "k3", "L1", "L2", "L3"]
LO = dict(k1=0.02, k2=0.02, k3=0.02, L1=0.5, L2=0.5, L3=0.5)
HI = dict(k1=1.0, k2=1.0, k3=1.0, L1=12.0, L2=12.0, L3=12.0)
prj_path = W / "work" / (tag + "_rst.cst")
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
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()))
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
H("materials", mat_dielectric("wg", "eps_w", 0.0005))
# гребни: профиль в плоскости (x, z) - VBA-цикл, чтобы геометрия была параметрической
RIDGE = '''Dim b As Double, gr As Double, Lfd As Double, Lt As Double, pp As Double, wr As Double, hr As Double
Dim i As Integer, t As Double, sg As Integer, nm As String
b = RestoreDoubleParameter("b"): gr = RestoreDoubleParameter("gr"): Lfd = RestoreDoubleParameter("Lfd")
Dim k1 As Double, k2 As Double, k3 As Double, L1 As Double, L2 As Double, L3 As Double
k1 = RestoreDoubleParameter("k1")
k2 = RestoreDoubleParameter("k2")
k3 = RestoreDoubleParameter("k3")
L1 = RestoreDoubleParameter("L1")
L2 = RestoreDoubleParameter("L2")
L3 = RestoreDoubleParameter("L3")
Lt = RestoreDoubleParameter("Lt"): pp = RestoreDoubleParameter("p"): wr = RestoreDoubleParameter("wr")
hr = (b - gr) / 2
Const N As Integer = 40
For sg = -1 To -1 Step 2      ' второй гребень - зеркалом (обход многоугольника меняет сторону выдавливания)
  nm = "R" & (sg + 2)
  WCS.ActivateWCS "local"
  WCS.SetNormal 0, 1, 0
  WCS.SetOrigin 0, wr / 2, 0
  WCS.SetUVector 1, 0, 0
  With Polygon
    .Reset
    .Name "p" & nm
    .Curve "c" & nm
    .Point sg * b / 2, 0
    .LineTo sg * (b / 2 - hr), 0
    .LineTo sg * (b / 2 - hr), -Lfd
    .LineTo sg * (b / 2 - k1 * hr), -Lfd
    .LineTo sg * (b / 2 - k1 * hr), -(Lfd + L1)
    .LineTo sg * (b / 2 - k2 * hr), -(Lfd + L1)
    .LineTo sg * (b / 2 - k2 * hr), -(Lfd + L1 + L2)
    .LineTo sg * (b / 2 - k3 * hr), -(Lfd + L1 + L2)
    .LineTo sg * (b / 2 - k3 * hr), -(Lfd + L1 + L2 + L3)
    .LineTo sg * b / 2, -(Lfd + L1 + L2 + L3)
    .LineTo sg * b / 2, 0
    .Create
  End With
  With ExtrudeCurve
    .Reset
    .Name nm
    .Component "TR"
    .Material "PEC"
    .Thickness wr
    .Twistangle "0.0"
    .Taperangle "0.0"
    .DeleteProfile "True"
    .Curve "c" & nm & ":p" & nm
    .Create
  End With
  WCS.ActivateWCS "global"
Next sg
With Transform
  .Reset
  .Name "TR:R1"
  .Origin "Free"
  .Center "0", "0", "0"
  .PlaneNormal "1", "0", "0"
  .MultipleObjects "True"
  .GroupObjects "False"
  .Repetitions "1"
  .MultipleSelection "False"
  .Destination ""
  .Material ""
  .Transform "Shape", "Mirror"
End With'''
H("body", brick("FD", "TR", "Vacuum", "-b/2", "b/2", "-a/2", "a/2", "0", "Lfd-dz") +
  brick("DI", "TR", "wg", "-b/2", "b/2", "-a/2", "a/2", "Lfd-dz", "Lfd+L1+L2+L3+Lo"))
H("ridges", RIDGE + '\nSolid.Insert "TR:FD", "TR:R1"\nSolid.Insert "TR:FD", "TR:R1_1"\n'
                    'Solid.Insert "TR:DI", "TR:R1"\nSolid.Insert "TR:DI", "TR:R1_1"')
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-b/2", "b/2"\n.Yrange "-a/2", "a/2"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With\n')
H("ports", port % (1, "zmin", "0", "0") + port % (2, "zmax", "Lfd+L1+L2+L3+Lo", "Lfd+L1+L2+L3+Lo"))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\n.Ysymmetry "%s"\nEnd With' % ("magnetic" if P.get("sym", 1) else "none"))
H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
V('  ChangeSolverType "HF Time Domain"\n'
  '  With Mesh\n    .MeshType "PBA"\n  End With\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n'
  '    .Set "StepsPerBoxNear", "%d"\n  End With\n' % (P.get("msh", 20), P.get("msh", 20), P.get("mbox", 10)) +
  '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "1"\n    .StimulationMode "All"\n'
  '    .SteadyStateLimit "-45"\n    .MeshAdaption "False"\n  End With')
prj.save()
hist = []


def run(v, allp=False):
    V(('  Solver.StimulationPort "All"\n' if allp else "") +
      "\n".join('  StoreParameter "%s", "%.4f"' % (k, x) for k, x in zip(X, v)) +
      "\n  Rebuild\n  Dim ok As Boolean\n  ok = Solver.Start", 7200)
    prj.save()
    return cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()


def evaluate(v):
    v = np.clip(v, [LO[k] for k in X], [HI[k] for k in X])
    m3 = run(v)
    tp = [n for n in m3.get_tree_items() if n.split("\\")[-1] in ("S1,1", "S1(1),1(1)")][0]
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    f = np.array(it.get_xdata())
    s = np.abs(np.array(it.get_ydata()))
    band = (f >= 13.5) & (f <= 15.0)
    r = 20 * np.log10(s[band].max())
    hist.append(dict(x=dict(zip(X, map(float, v))), s11=r))
    print("%3d  %s  ->  %.2f дБ" % (len(hist), " ".join("%s=%.3f" % (k, x) for k, x in zip(X, v)), r), flush=True)
    return max(r, -40.0) + 0.03 * (v[3] + v[4] + v[5])     # слегка штрафуем длину


x0 = np.array([P[k] for k in X])
if P.get("full", 0):
    m3 = run(x0, True)
    out = {"params": P}
    for n in m3.get_tree_items():
        if n.startswith("1D Results\\S-Parameters\\"):
            it = m3.get_result_item(n, run_id=max(m3.get_run_ids(n)))
            out.setdefault("f", list(it.get_xdata()))
            out[n.split("\\")[-1]] = [[complex(z).real, complex(z).imag] for z in it.get_ydata()]
    (W / "out" / (tag + "_full.json")).write_text(json.dumps(out), encoding="utf-8")
    de.close()
    print(tag, "полная S:", len(out) - 2)
    sys.exit()
if P.get("one", 0):
    evaluate(x0)
    de.close()
    sys.exit()
minimize(evaluate, x0, method="Nelder-Mead", options=dict(maxfev=int(P["maxfev"]), xatol=0.02, fatol=0.05,
         initial_simplex=np.vstack([x0] + [x0 + np.eye(6)[i] * d for i, d in enumerate([0.15, 0.15, 0.1, 1.5, 1.5, 1.5])])))
best = min(hist, key=lambda h: h["s11"])
(W / "out" / (tag + "_rst.json")).write_text(json.dumps(dict(params=P, best=best, hist=hist), ensure_ascii=False,
                                                         indent=1), encoding="utf-8")
de.close()
print("лучшее:", best)
