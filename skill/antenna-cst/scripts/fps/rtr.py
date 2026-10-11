# -*- coding: utf-8 -*-
"""ВОЗДУШНЫЙ переход: двухгребневый волновод a x b (гребни wr, зазор gr; E || x) -> гребни заходят на Lr в
ступень 1 (eps1, w1 x h1) -> ступень 2 (eps2) -> квадратный ферритовый стержень s x s, eps 15.
Тот же скрипт для выхода канала к гребню Вивальди: a=10.005 b=6.4508 wr=2.3088 gr=1.2.
Оптимизация Нелдера-Мида по max|S11| в 13.5-15 ГГц в одном экземпляре CST.

  faraday_tr.py <метка> [eps1=4 eps2=9.8]
Выход: out/<метка>_tr.json (история и лучшее)."""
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
P = dict(a=10.0, b=5.0, wr=3.0, gr=1.5, s=3.8, eps_f=15.0, eps1=2.55, eps2=6.15, Lfd=4.0, Lb=4.0,
         w1=9.0, h1=4.6, L1=4.0, w2=6.0, h2=4.3, L2=3.0, Lr=1.0, f_min=12.5, f_max=16.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
X = ["w1", "h1", "L1", "w2", "h2", "L2", "Lr"]
LO = dict(w1=4.0, h1=2.0, L1=0.5, w2=3.4, h2=3.4, L2=0.5, Lr=0.05)
HI = dict(w1=10.0, h1=6.5, L1=10.0, w2=10.0, h2=6.5, L2=8.0, Lr=6.0)
prj_path = W / "work" / (tag + "_rtr.cst")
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
H("materials", mat_dielectric("t1", "eps1", 0.0003) +
  mat_dielectric("t2", "eps2", 0.0003) + mat_dielectric("buf", "eps_f", 0.0003))
z = ["0", "Lfd", "Lfd+L1", "Lfd+L1+L2", "Lfd+L1+L2+Lb"]
H("feed", brick("FD", "TR", "Vacuum", "-b/2", "b/2", "-a/2", "a/2", z[0], z[1]) +
  brick("RG1", "TR", "PEC", "gr/2", "b/2", "-wr/2", "wr/2", z[0], "Lfd+Lr") +
  brick("RG2", "TR", "PEC", "-b/2", "-gr/2", "-wr/2", "wr/2", z[0], "Lfd+Lr") +
  '\nSolid.Subtract "TR:FD", "TR:RG1"\nSolid.Subtract "TR:FD", "TR:RG2"\n')
H("sec1", brick("S1", "TR", "t1", "-h1/2", "h1/2", "-w1/2", "w1/2", z[1], z[2]) +
  brick("RG3", "TR", "PEC", "gr/2", "b/2", "-wr/2", "wr/2", z[1], "Lfd+Lr") +
  brick("RG4", "TR", "PEC", "-b/2", "-gr/2", "-wr/2", "wr/2", z[1], "Lfd+Lr") +
  '\nSolid.Subtract "TR:S1", "TR:RG3"\nSolid.Subtract "TR:S1", "TR:RG4"\n')
H("sec2", brick("S2", "TR", "t2", "-h2/2", "h2/2", "-w2/2", "w2/2", z[2], z[3]))
H("rod", brick("RD", "TR", "buf", "-s/2", "s/2", "-s/2", "s/2", z[3], z[4]))
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "%d"\n.AdjustPolarization "%s"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With')
H("ports", port % (1, 1, "False", "zmin", "-b/2", "b/2", "-a/2", "a/2", z[0], z[0]) + "\n" +
  port % (2, 2, "True", "zmax", "-s/2", "s/2", "-s/2", "s/2", z[4], z[4]))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
V('  ChangeSolverType "HF Time Domain"\n'
  '  With Mesh\n    .MeshType "PBA"\n  End With\n'
  '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
  '    .Set "StepsPerBoxNear", "10"\n  End With\n'
  '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "1"\n    .StimulationMode "All"\n'
  '    .SteadyStateLimit "-45"\n    .MeshAdaption "False"\n  End With')
prj.save()

hist = []


def evaluate(v):
    v = np.clip(v, [LO[k] for k in X], [HI[k] for k in X])
    V("\n".join('  StoreParameter "%s", "%.4f"' % (k, x) for k, x in zip(X, v)) + "\n  Rebuild\n"
      "  Dim ok As Boolean\n  ok = Solver.Start", 7200)
    prj.save()
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    tp = [n for n in m3.get_tree_items() if n.split("\\")[-1] in ("S1,1", "S1(1),1(1)")][0]
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    f = np.array(it.get_xdata())
    s = np.abs(np.array(it.get_ydata()))
    band = (f >= 13.5) & (f <= 15.0)
    r = 20 * np.log10(s[band].max())
    hist.append(dict(x=dict(zip(X, map(float, v))), s11=r))
    print("%3d  %s  ->  %.2f дБ" % (len(hist), " ".join("%s=%.3f" % (k, x) for k, x in zip(X, v)), r), flush=True)
    return r


x0 = np.array([P[k] for k in X])
if P.get("one", 0):
    # один расчёт с возбуждением всех портов -> полная S-матрица для каскада
    V('  Solver.StimulationPort "All"\n' + "\n".join('  StoreParameter "%s", "%.4f"' % (k, P[k]) for k in X) +
      "\n  Rebuild\n  Dim ok As Boolean\n  ok = Solver.Start", 7200)
    prj.save()
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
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
res = minimize(evaluate, x0, method="Nelder-Mead",
               options=dict(maxfev=int(P.get("maxfev", 90)), xatol=0.02, fatol=0.1,
                            initial_simplex=np.vstack([x0] + [x0 + np.eye(len(X))[i] * d
                                                              for i, d in enumerate([0.8, 0.4, 0.8, 0.5, 0.3, 0.6, 0.8])])))
best = min(hist, key=lambda h: h["s11"])
(W / "out" / (tag + "_rtr.json")).write_text(json.dumps(dict(params=P, best=best, hist=hist), ensure_ascii=False,
                                                        indent=1), encoding="utf-8")
evaluate(np.array([best["x"][k] for k in X]))
prj.save()
de.close()
print("лучшее:", best)
