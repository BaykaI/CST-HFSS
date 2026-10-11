# -*- coding: utf-8 -*-
"""ВОЗДУШНЫЙ E-плоскостной шлейфный ответвитель в двухгребневом волноводе 10 (y) x 5 (x, E) мм
(гребни ширины wr, зазор gr - как в тракте, rwg.py). Волноводы A (x > 0) и B (x < 0) разнесены по x на Lb.
Шлейфы (nb = 3 | 4) - гребневые: окно шириной w_i по z через стенку Lb, в окне гребни от торцов окна (по z) на
полосе |y| < wr/2 оставляют зазор gb_i; внутренние гребни A и B в месте шлейфа имеют вырез шириной gb_i -
зазор шлейфа выходит прямо в зазор основного волновода.
Порты: 1 - вход A (z-), 2 - прямой A (z+), 3 - связанный B (z+), 4 - развязанный B (z-).
Цель как в coupler.py: max(|S11|, |S41|) + wr·|деление - R| (+ ровность квадратуры при quad=1).
  rcoupler.py <метка> R=5.25 nb=4 [quad=1] [full=1] [Lb=.. w1=.. w2=.. gb1=.. gb2=.. sp=..]"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import cst.interface as ci
import cst.results as cr

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
P = dict(a=10.0, b=5.0, wr=3.0, gr=1.5, Lz=14.0, Lb=6.0, w1=2.0, w2=3.0, gb1=1.0, gb2=1.2, sp=6.5, R=5.25,
         f_min=12.5, f_max=16.0, maxfev=90, nb=4)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])})
NB = int(P["nb"])
HALF = {3: 1.0, 4: 1.5, 5: 2.0}[NB]                    # полудлина набора шлейфов в шагах sp
if "Lz" not in " ".join(sys.argv[2:]):
    P["Lz"] = HALF * P["sp"] + 7.0
P.setdefault("wrb", P["wr"])                          # ширина гребня шлейфов (по y)
P.setdefault("w3", P["w2"])
P.setdefault("gb3", P["gb2"])
X = ["Lb", "w1", "w2", "gb1", "gb2", "sp"] + (["w3", "gb3"] if NB == 5 else []) + (["wrb"] if P.get("vwrb", 0) else [])
LO = dict(Lb=0.8, w1=0.45, w2=0.45, gb1=0.35, gb2=0.35, sp=3.0, wrb=2.8, w3=0.45, gb3=0.35)   # зазоры >= 0.35 - печать
HI = dict(Lb=12.0, w1=6.0, w2=8.0, gb1=6.0, gb2=8.0, sp=12.0, wrb=6.0, w3=8.0, gb3=8.0)
prj_path = W / "work" / (tag + "_rcpl.cst")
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


def br(n, x1, x2, y1, y2, z1, z2):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "C"\n.Material "Vacuum"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n'
            % (n, x1, x2, y1, y2, z1, z2))


if NB == 3:
    BR = [("-sp", "w1", "gb1"), ("0", "w2", "gb2"), ("sp", "w1", "gb1")]
elif NB == 4:
    BR = [("-1.5*sp", "w1", "gb1"), ("-0.5*sp", "w2", "gb2"), ("0.5*sp", "w2", "gb2"), ("1.5*sp", "w1", "gb1")]
else:
    BR = [("-2*sp", "w1", "gb1"), ("-sp", "w2", "gb2"), ("0", "w3", "gb3"), ("sp", "w2", "gb2"), ("2*sp", "w1", "gb1")]
hr = "((b-gr)/2)"                                             # высота гребня
g = br("G", "Lb/2", "Lb/2+b", "-a/2", "a/2", "-Lz", "Lz") + br("GB", "-Lb/2-b", "-Lb/2", "-a/2", "a/2", "-Lz", "Lz")
g += 'Solid.Add "C:G", "C:GB"\n'
for i, (zc, w, gb) in enumerate(BR):
    g += br("BR%d" % i, "-Lb/2", "Lb/2", "-a/2", "a/2", "(%s)-(%s)/2" % (zc, w), "(%s)+(%s)/2" % (zc, w))
    g += 'Solid.Add "C:G", "C:BR%d"\n' % i
# гребни основных волноводов (внешние и внутренние), во всю длину
for n, (x1, x2) in dict(RAo=("Lb/2+b-%s" % hr, "Lb/2+b"), RAi=("Lb/2", "Lb/2+%s" % hr),
                        RBo=("-Lb/2-b", "-Lb/2-b+%s" % hr), RBi=("-Lb/2-%s" % hr, "-Lb/2")).items():
    g += br(n, x1, x2, "-wr/2", "wr/2", "-Lz", "Lz") + 'Solid.Subtract "C:G", "C:%s"\n' % n
# гребни шлейфов (от торцов окна по z) и вырезы внутренних гребней
for i, (zc, w, gb) in enumerate(BR):
    lo1, hi1 = "(%s)-(%s)/2" % (zc, w), "(%s)-(%s)/2" % (zc, gb)
    lo2, hi2 = "(%s)+(%s)/2" % (zc, gb), "(%s)+(%s)/2" % (zc, w)
    g += br("BRa%d" % i, "-Lb/2", "Lb/2", "-wrb/2", "wrb/2", lo1, hi1) + 'Solid.Subtract "C:G", "C:BRa%d"\n' % i
    g += br("BRb%d" % i, "-Lb/2", "Lb/2", "-wrb/2", "wrb/2", lo2, hi2) + 'Solid.Subtract "C:G", "C:BRb%d"\n' % i
    g += br("NA%d" % i, "-Lb/2-%s" % hr, "Lb/2+%s" % hr, "-wrb/2", "wrb/2", hi1, lo2) + 'Solid.Add "C:G", "C:NA%d"\n' % i
H("geometry", g)
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%s", "%s"\n.Yrange "-a/2", "a/2"\n'
        '.Zrange "%s", "%s"\n.Create\nEnd With\n')
xa, xb = ("Lb/2", "Lb/2+b"), ("-Lb/2-b", "-Lb/2")
H("ports", port % (1, "zmin", *xa, "-Lz", "-Lz") + port % (2, "zmax", *xa, "Lz", "Lz") +
  port % (3, "zmax", *xb, "Lz", "Lz") + port % (4, "zmin", *xb, "-Lz", "-Lz"))
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\n.Ysymmetry "magnetic"\nEnd With')   # y = 0 - магнитная стенка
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
    # геометрия: зазор меньше ширины окна, окна не сливаются
    if d["gb1"] > d["w1"] - 0.1 or d["gb2"] > d["w2"] - 0.1 or d.get("gb3", 0) > d.get("w3", 9) - 0.1:
        return 50.0 + max(d["gb1"] - d["w1"], d["gb2"] - d["w2"])
    wmax = max(d["w1"], d["w2"], d.get("w3", 0))
    if d["sp"] < wmax + 0.3:
        return 50.0
    V("\n".join('  StoreParameter "%s", "%.4f"' % (k, x) for k, x in zip(X, v)) +
      '\n  StoreParameter "Lz", "%.4f"\n  Rebuild\n  Dim ok As Boolean\n  ok = Solver.Start' %
      (HALF * d["sp"] + 7.0), 7200)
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
    il = -10 * np.log10((np.abs(s21[band]) ** 2 + np.abs(s31[band]) ** 2).min())
    cost = max(r11, r41, -35.0) + P.get("wr_", 5.0) * rerr
    qph = np.degrees(np.unwrap(np.angle(s31[band] / s21[band])))
    if P.get("quad", 0):
        cost += 0.3 * (qph.max() - qph.min())
    hist.append(dict(x={k: float(x) for k, x in d.items()}, s11=float(r11), s41=float(r41),
                     ratio=[float(ratio.min()), float(ratio.max())], q=[float(qph.min()), float(qph.max())],
                     cost=float(cost)))
    print("%3d  %s  ->  S11 %.1f  S41 %.1f дБ, деление %.2f..%.2f, квадр. %.1f..%.1f°, цель %.2f" %
          (len(hist), " ".join("%s=%.3f" % (k, x) for k, x in d.items()), r11, r41, ratio.min(), ratio.max(),
           qph.min(), qph.max(), cost), flush=True)
    return cost


x0 = np.array([P[k] for k in X])
if P.get("full", 0):
    V('  Solver.StimulationPort "All"\n' + "\n".join('  StoreParameter "%s", "%.4f"' % (k, P[k]) for k in X) +
      '\n  StoreParameter "Lz", "%.4f"\n  Rebuild\n  Dim ok As Boolean\n  ok = Solver.Start' % P["Lz"], 7200)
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
    de.close()
    sys.exit()
minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=int(P["maxfev"]), xatol=0.02, fatol=0.1,
                      initial_simplex=np.vstack([x0] + [x0 + np.eye(len(X))[i] * dd
                                                        for i, dd in enumerate(([0.5, 0.3, 0.4, 0.1, 0.15, 0.4] + ([0.4, 0.15] if NB == 5 else []) + [0.5])[:len(X)])])))
best = min(hist, key=lambda h: h["cost"])
(W / "out" / (tag + "_rcpl.json")).write_text(json.dumps(dict(params=P, best=best, hist=hist), ensure_ascii=False,
                                                          indent=1), encoding="utf-8")
de.close()
print("лучшее:", best)
