# -*- coding: utf-8 -*-
"""Неравный делитель мощности: H-плоскостной T в волноводе 10x5 мм, eps 2.55 (E || x, широкая стенка по y).
Вход по z (y ∈ ±a/2, z < 0), выходы по ±y (перекладина z ∈ 0..a). Деление задаёт перегородка
(PEC, толщина ts) в плоскости y = dy, от задней стенки z = a до z = -Ls; согласование - штырь
радиуса rp в точке (yp, zp) на всю высоту.
Цель: max|S11| в 13.5-15 ГГц + штраф за отклонение отношения |S21|²/|S31|² от R дБ.

  div_t.py <метка> R=5.25 [maxfev=80]"""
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
P = dict(a=10.0, b=5.0, eps_w=2.55, Lin=8.0, Lo=8.0, ts=0.3, dy=1.0, Ls=3.0, yp=0.0, zp=-3.0, rp=0.6,
         R=5.25, f_min=12.5, f_max=16.0, maxfev=80)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
X = ["dy", "Ls", "yp", "zp", "rp"]
LO = dict(dy=-4.0, Ls=-9.5, yp=-4.5, zp=-7.0, rp=0.2)
HI = dict(dy=4.0, Ls=-1.0, yp=4.5, zp=9.0, rp=0.8)
prj_path = W / "work" / (tag + "_div.cst")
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
H("materials", mat_dielectric("wg", "eps_w", 0.0005))
H("input", brick("IN", "D", "wg", "-b/2", "b/2", "-a/2", "a/2", "-Lin", "0"))
H("bar", brick("BAR", "D", "wg", "-b/2", "b/2", "-a/2-Lo", "a/2+Lo", "0", "a"))
H("septum", brick("SEP", "M", "PEC", "-b/2", "b/2", "dy-ts/2", "dy+ts/2", "-Ls", "a"))
H("post", 'With Cylinder\n.Reset\n.Name "POST"\n.Component "M"\n.Material "PEC"\n.OuterRadius "rp"\n'
          '.InnerRadius "0"\n.Axis "x"\n.Xrange "-b/2", "b/2"\n.Ycenter "yp"\n.Zcenter "zp"\n.Segments "0"\n'
          '.Create\nEnd With')
H("cut", 'Solid.Insert "D:IN", "M:SEP"\nSolid.Insert "D:BAR", "M:SEP"\nSolid.Insert "D:IN", "M:POST"\n'
         'Solid.Insert "D:BAR", "M:POST"')
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-b/2", "b/2"\n.Yrange "%s", "%s"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With\n')
H("ports", port % (1, "zmin", "-a/2", "a/2", "-Lin", "-Lin") +
  port % (2, "ymax", "a/2+Lo", "a/2+Lo", "0", "a") + port % (3, "ymin", "-a/2-Lo", "-a/2-Lo", "0", "a"))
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


def get(m3, name):
    tp = "1D Results\\S-Parameters\\" + name
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array(it.get_ydata())


def evaluate(v):
    v = np.clip(v, [LO[k] for k in X], [HI[k] for k in X])
    V("\n".join('  StoreParameter "%s", "%.4f"' % (k, x) for k, x in zip(X, v)) + "\n  Rebuild\n"
      "  Dim ok As Boolean\n  ok = Solver.Start", 7200)
    prj.save()
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    try:
        f, s11 = get(m3, "S1,1")
        _, s21 = get(m3, "S2,1")
        _, s31 = get(m3, "S3,1")
    except Exception as e:
        print("  сбой расчёта:", e, flush=True)
        return 50.0
    band = (f >= 13.5) & (f <= 15.0)
    r11 = 20 * np.log10(np.abs(s11[band]).max())
    ratio = 20 * np.log10(np.abs(s21[band]) / np.abs(s31[band]))
    rerr = np.abs(ratio - P["R"]).max()
    cost = max(r11, -30.0) + 5.0 * rerr
    hist.append(dict(x=dict(zip(X, map(float, v))), s11=float(r11), ratio=[float(ratio.min()), float(ratio.max())],
                     cost=float(cost)))
    print("%3d  %s  ->  S11 %.2f дБ, деление %.2f..%.2f дБ, цель %.2f" %
          (len(hist), " ".join("%s=%.3f" % (k, x) for k, x in zip(X, v)), r11, ratio.min(), ratio.max(), cost),
          flush=True)
    return cost


x0 = np.array([P[k] for k in X])
if P.get("full", 0):
    # финал: все порты возбуждаются -> полная S 3x3 для сети делителя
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
if P.get("one", 0):
    evaluate(x0)
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    f, s11 = get(m3, "S1,1")
    _, s21 = get(m3, "S2,1")
    _, s31 = get(m3, "S3,1")
    for q in np.arange(12.5, 16.01, 0.25):
        i = np.argmin(abs(f - q))
        print("%.2f  S11 %6.1f  S21 %6.2f  S31 %6.2f" % (f[i], 20 * np.log10(abs(s11[i])),
                                                     20 * np.log10(abs(s21[i])), 20 * np.log10(abs(s31[i]))))
    prj.save()
    de.close()
    sys.exit()
minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=int(P["maxfev"]), xatol=0.02, fatol=0.1,
                      initial_simplex=np.vstack([x0] + [x0 + np.eye(len(X))[i] * d
                                                        for i, d in enumerate([0.8, 1.5, 1.5, 1.5, 0.3])])))
best = min(hist, key=lambda h: h["cost"])
(W / "out" / (tag + "_div.json")).write_text(json.dumps(dict(params=P, best=best, hist=hist), ensure_ascii=False,
                                                         indent=1), encoding="utf-8")
evaluate(np.array([best["x"][k] for k in X]))
prj.save()
de.close()
print("лучшее:", best)
