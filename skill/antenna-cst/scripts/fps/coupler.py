# -*- coding: utf-8 -*-
"""Развязанный неравный делитель: E-плоскостной шлейфный направленный ответвитель (3 шлейфа)
в волноводе 10x5 мм, eps 2.55 (E || x). Основные волноводы разнесены по x: A (x > 0) и B (x < 0),
шлейфы - отрезки того же волновода длиной Lb по x, шириной w1 (крайние) / w2 (средний) по z,
центры на z = -sp, 0, +sp.
Порты: 1 - вход A (z-), 2 - прямой A (z+, большая доля), 3 - связанный B (z+), 4 - развязанный B (z-, нагрузка).
Цель: max(|S11|, |S41|) в 13.5-15 ГГц + 5·|10lg(P2/P3) - R|.

  coupler.py <метка> R=5.25 [full=1]"""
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
P = dict(a=10.0, b=5.0, eps_w=2.55, Lz=10.0, Lb=4.4, w1=1.0, w2=2.0, sp=4.8, R=5.25, f_min=12.5, f_max=16.0,
         maxfev=80)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
NB = int(P.get("nb", 3))                               # число шлейфов: 3, 4 или 5
if NB >= 4 and "Lz" not in " ".join(sys.argv):
    P["Lz"] = 14.0
P.setdefault("w3", 5.0)
X = ["Lb", "w1", "w2", "sp"] + (["w3"] if NB == 5 else [])
LO = dict(Lb=2.0, w1=0.2, w2=0.3, sp=2.0, w3=0.3)
HI = dict(Lb=8.0, w1=4.0, w2=7.0, sp=8.0, w3=8.0)
prj_path = W / "work" / (tag + "_cpl.cst")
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
H("guides", brick("GA", "C", "wg", "Lb/2", "Lb/2+b", "-a/2", "a/2", "-Lz", "Lz") +
  brick("GB", "C", "wg", "-Lb/2-b", "-Lb/2", "-a/2", "a/2", "-Lz", "Lz"))
if NB == 3:
    BR = [("-sp", "w1"), ("0", "w2"), ("sp", "w1")]
elif NB == 4:
    BR = [("-1.5*sp", "w1"), ("-0.5*sp", "w2"), ("0.5*sp", "w2"), ("1.5*sp", "w1")]
else:
    BR = [("-2*sp", "w1"), ("-sp", "w2"), ("0", "w3"), ("sp", "w2"), ("2*sp", "w1")]
H("branches", "".join(brick("BR%d" % i, "C", "wg", "-Lb/2", "Lb/2", "-a/2", "a/2", "(%s)-%s/2" % (zc, w),
                            "(%s)+%s/2" % (zc, w)) for i, (zc, w) in enumerate(BR)))
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%s", "%s"\n.Yrange "-a/2", "a/2"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With\n')
xa, xb = ("Lb/2", "Lb/2+b"), ("-Lb/2-b", "-Lb/2")
H("ports", port % (1, "zmin", *xa, "-Lz", "-Lz") + port % (2, "zmax", *xa, "Lz", "Lz") +
  port % (3, "zmax", *xb, "Lz", "Lz") + port % (4, "zmin", *xb, "-Lz", "-Lz"))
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
    wmax = max(d["w1"], d["w2"], d.get("w3", 0))
    if d["sp"] < wmax + 0.3 or (NB == 3 and d["sp"] < (d["w1"] + d["w2"]) / 2 + 0.3):   # шлейфы не сливаются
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
    cost = max(r11, r41, -35.0) + P.get("wr", 5.0) * rerr
    if P.get("quad", 0):                                    # ровность квадратуры по полосе
        qph = np.degrees(np.unwrap(np.angle(s31[band] / s21[band])))
        cost += 0.3 * (qph.max() - qph.min())
    hist.append(dict(x={k: float(x) for k, x in d.items()}, s11=float(r11), s41=float(r41),
                     ratio=[float(ratio.min()), float(ratio.max())], cost=float(cost)))
    print("%3d  %s  ->  S11 %.2f  S41 %.2f дБ, деление %.2f..%.2f дБ, цель %.2f" %
          (len(hist), " ".join("%s=%.3f" % (k, x) for k, x in d.items()), r11, r41, ratio.min(), ratio.max(), cost),
          flush=True)
    return cost


x0 = np.array([P[k] for k in X])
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
                                                        for i, dd in enumerate([0.5, 0.3, 0.5, 0.5, 0.5][:len(X)])])))
best = min(hist, key=lambda h: h["cost"])
(W / "out" / (tag + "_cpl.json")).write_text(json.dumps(dict(params=P, best=best, hist=hist), ensure_ascii=False,
                                                         indent=1), encoding="utf-8")
de.close()
print("лучшее:", best)
