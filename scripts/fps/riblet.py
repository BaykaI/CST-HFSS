# -*- coding: utf-8 -*-
"""Развязанный неравный делитель по y: щелевой мост Риблета (плоскость H) в волноводе 10x5 мм, eps 2.55.
Волноводы A (y > 0) и B (y < 0) стоят бок о бок, общая узкая стенка t; центры разнесены на a + t = 11.5 мм
(= шаг решётки). Стенка убрана на длине Ls, область связи шириной wc (сужение гасит H30), в центре -
ёмкостный выступ высотой hc (от стенки x = +b/2) длиной Lc для согласования.
Порты: 1 - вход A (z-), 2 - прямой A (z+, большая доля), 3 - связанный B (z+), 4 - развязанный B (z-).

  riblet.py <метка> R=5.25 [full=1] [Ls= wc= hc= Lc=]"""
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
P = dict(a=10.0, b=5.0, t=1.505, eps_w=2.55, Lz=18.0, Ls=15.0, wc=18.5, hc=0.5, Lc=4.0, R=5.25,
         f_min=12.5, f_max=16.0, maxfev=70)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
X = ["Ls", "wc", "hc", "Lc"] + (["rp"] if P.get("post", 0) else [])
LO = dict(Ls=4.0, wc=15.0, hc=0.0, Lc=0.5, rp=0.05)
HI = dict(Ls=30.0, wc=21.5, hc=2.5, Lc=12.0, rp=1.5)
P.setdefault("rp", 0.4)
prj_path = W / "work" / (tag + "_rib.cst")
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
# волноводы - только вне зоны связи; в зоне связи - одна область шириной wc (сужение наружных узких стенок гасит H30)
H("guides", brick("GA1", "C", "wg", "-b/2", "b/2", "t/2", "t/2+a", "-Lz", "-Ls/2") +
  brick("GA2", "C", "wg", "-b/2", "b/2", "t/2", "t/2+a", "Ls/2", "Lz") +
  brick("GB1", "C", "wg", "-b/2", "b/2", "-t/2-a", "-t/2", "-Lz", "-Ls/2") +
  brick("GB2", "C", "wg", "-b/2", "b/2", "-t/2-a", "-t/2", "Ls/2", "Lz") +
  brick("CPL1", "C", "wg", "-b/2", "b/2", "-wc/2", "wc/2", "-Ls/2", "-Lc/2") +
  brick("CPL2", "C", "wg", "-b/2", "b/2", "-wc/2", "wc/2", "Lc/2", "Ls/2") +
  brick("CPL3", "C", "wg", "-b/2", "b/2-hc", "-wc/2", "wc/2", "-Lc/2", "Lc/2"))
if P.get("post", 0):
    # индуктивный штырь в центре области связи (на всю высоту)
    H("post", 'With Cylinder\n.Reset\n.Name "POST"\n.Component "M"\n.Material "PEC"\n.OuterRadius "rp"\n'
              '.InnerRadius "0"\n.Axis "x"\n.Xrange "-b/2", "b/2"\n.Ycenter "0"\n.Zcenter "0"\n.Segments "0"\n'
              '.Create\nEnd With\nSolid.Insert "C:CPL3", "M:POST"')
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-b/2", "b/2"\n.Yrange "%s", "%s"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With\n')
ya, yb = ("t/2", "t/2+a"), ("-t/2-a", "-t/2")
H("ports", port % (1, "zmin", *ya, "-Lz", "-Lz") + port % (2, "zmax", *ya, "Lz", "Lz") +
  port % (3, "zmax", *yb, "Lz", "Lz") + port % (4, "zmin", *yb, "-Lz", "-Lz"))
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
    d = dict(zip(X, v))
    if d["Lc"] > d["Ls"] or ("rp" in d and 2 * d["rp"] > d["Lc"] - 0.1):
        return 50.0
    V("\n".join('  StoreParameter "%s", "%.4f"' % (k, x) for k, x in zip(X, v)) + "\n  Rebuild\n"
      "  Dim ok As Boolean\n  ok = Solver.Start", 7200)
    prj.save()
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    try:
        f, s11 = get(m3, "S1,1")
        _, s21 = get(m3, "S2,1")
        _, s31 = get(m3, "S3,1")
        _, s41 = get(m3, "S4,1")
    except Exception as e:
        print("  сбой расчёта:", e, flush=True)
        return 50.0
    band = (f >= 13.5) & (f <= 15.0)
    r11 = 20 * np.log10(np.abs(s11[band]).max())
    r41 = 20 * np.log10(np.abs(s41[band]).max())
    ratio = 20 * np.log10(np.abs(s21[band]) / np.abs(s31[band]))
    rerr = np.abs(ratio - P["R"]).max()
    cost = max(r11, r41, -35.0) + 5.0 * rerr
    hist.append(dict(x={k: float(x) for k, x in d.items()}, s11=float(r11), s41=float(r41),
                     ratio=[float(ratio.min()), float(ratio.max())], cost=float(cost)))
    print("%3d  %s  ->  S11 %.2f  S41 %.2f дБ, деление %.2f..%.2f дБ, цель %.2f" %
          (len(hist), " ".join("%s=%.3f" % (k, x) for k, x in d.items()), r11, r41, ratio.min(), ratio.max(), cost),
          flush=True)
    return cost


x0 = np.array([P[k] for k in X])
if P.get("grid", 0):
    # разведка: сетка (Ls, wc) при hc = 0, вывод S на 13.5 / 14.25 / 15
    for wc in (19.0, 18.0, 17.0):
        for Ls in (8.0, 11.0, 14.0, 17.0, 20.0):
            V('  StoreParameter "Ls", "%g"\n  StoreParameter "wc", "%g"\n  StoreParameter "hc", "0"\n'
              '  StoreParameter "Lc", "1"\n  Rebuild\n  Dim ok As Boolean\n  ok = Solver.Start' % (Ls, wc), 7200)
            prj.save()
            m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
            f, s11 = get(m3, "S1,1")
            r = {n: get(m3, n)[1] for n in ("S2,1", "S3,1", "S4,1")}
            idx = [int(np.argmin(abs(f - q))) for q in (13.5, 14.25, 15.0)]
            db = lambda s: "/".join("%.1f" % (20 * np.log10(abs(s[i]) + 1e-12)) for i in idx)
            print("wc=%.1f Ls=%.0f | S11 %s | S21 %s | S31 %s | S41 %s" % (wc, Ls, db(s11), db(r["S2,1"]), db(r["S3,1"]),
                                                                        db(r["S4,1"])), flush=True)
    de.close()
    sys.exit()
if P.get("full", 0):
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
minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=int(P["maxfev"]), xatol=0.02, fatol=0.1,
                      initial_simplex=np.vstack([x0] + [x0 + np.eye(len(X))[i] * dd
                                                        for i, dd in enumerate([2.0, 1.0, 0.4, 2.0, 0.3][:len(X)])])))
best = min(hist, key=lambda h: h["cost"])
(W / "out" / (tag + "_rib.json")).write_text(json.dumps(dict(params=P, best=best, hist=hist), ensure_ascii=False,
                                                         indent=1), encoding="utf-8")
de.close()
print("лучшее:", best)
