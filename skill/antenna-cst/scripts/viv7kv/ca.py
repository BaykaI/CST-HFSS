# -*- coding: utf-8 -*-
"""Комбинированная антенна (по Кошелеву: ТЕМ-рупор + активный магнитный диполь), быстрая модель:
  основание (земля) z = 0, y = 0..D, ширина W;
  электрод ТЕМ-рупора - наклонная трапеция от вершины (y0, z = g, ширина w0) до верхней кромки раскрыва (y = D, z = H,
  ширина Wa); у кромки раскрыва электрод соединён с верхней пластиной z = H (y = 0..D, ширина Wl), задняя стенка y = 0
  (z = 0..H, ширина Wl) замыкает виток на основание -> магнитный диполь; по желанию боковые рамки (пассивные диполи).
Питание - дискретный порт 50 Ом между основанием и вершиной электрода (x = 0), половина модели (x = 0 - магнитная).
Излучение вдоль +y (theta 90, phi 90). Импульс PPM0731 - p7.analyze.
python ca.py <tag> '<json параметров>'"""
import json
import shutil
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402
import p7  # noqa: E402

V = L.V
sys.stdout.reconfigure(encoding="utf-8")
DEF = dict(D=200.0, H=180.0, W=200.0, Wa=180.0, Wl=200.0, w0=6.0, g=6.0, y0=10.0, tp=2.0,
           side=0.0, sw=10.0,                       # боковые рамки: side=1, ширина полосы sw
           loop=1.0,                                # 1 - виток (верх + задняя стенка), 0 - чистый ТЕМ-рупор
           fmin=0.2, fmax=5.5, sp=120.0, nwn=15, nwf=10, rlim=15)


def extr(name, pts, org, u, v, h):
    """Плоская пластина: многоугольник pts (u, v) в плоскости origin + u*a + v*b, толщина h по нормали u x v."""
    s = ['With Extrude', '.Reset', '.Name "%s"' % name, '.Component "ant"', '.Material "PEC"', '.Mode "Pointlist"',
         '.Height "%g"' % h, '.Twist "0.0"', '.Taper "0.0"', '.Origin "%.5f", "%.5f", "%.5f"' % tuple(org),
         '.Uvector "%.6f", "%.6f", "%.6f"' % tuple(u), '.Vvector "%.6f", "%.6f", "%.6f"' % tuple(v)]
    s.append('.Point "%.4f", "%.4f"' % pts[0])
    s += ['.LineTo "%.4f", "%.4f"' % p for p in pts[1:]]
    s += ['.Create', 'End With']
    return "\n".join(s)


def build(prj, P):
    H_ = prj.model3d.add_to_history
    H_("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    H_("component", 'Component.New "ant"')
    D, Hh, W, Wa, Wl, w0, g, y0, tp = (P[k] for k in ("D", "H", "W", "Wa", "Wl", "w0", "g", "y0", "tp"))
    # основание: z = -tp..0
    H_("base", 'With Brick\n.Reset\n.Name "base"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
       '.Yrange "%g", "%g"\n.Zrange "%g", "0"\n.Create\nEnd With' % (-W / 2, W / 2, -tp, D, -tp))
    # электрод: участок 1 от (y0, g, w0) до (y1, g1, w1) - полосок над основанием; участок 2 до (D, H - tp, Wa)
    y1, g1, w1 = float(P.get("y1", y0)), float(P.get("g1", g)), float(P.get("w1", w0))
    segs = [((y0, g, w0), (y1, g1, w1)), ((y1, g1, w1), (D, Hh - tp, Wa))] if y1 > y0 + 1 else \
        [((y0, g, w0), (D, Hh - tp, Wa))]
    for i, ((ya, za, wa_), (yb, zb, wb)) in enumerate(segs):
        v = np.array([0.0, yb - ya, zb - za])
        Ls = float(np.linalg.norm(v))
        v /= Ls
        trap = [(-wa_ / 2, 0.0), (wa_ / 2, 0.0), (wb / 2, Ls), (-wb / 2, Ls), (-wa_ / 2, 0.0)]
        H_("electrode %d" % i, extr("elec" if i == 0 else "elec%d" % i, trap, (0.0, ya, za), (1, 0, 0), v, tp))
        if i > 0:
            H_("electrode merge %d" % i, 'Solid.Add "ant:elec", "ant:elec%d"' % i)
    if float(P.get("pe", 0)) > 0:          # вкладыш ПЭ под вершиной электрода
        H_("material PE", 'With Material\n.Reset\n.Name "PE"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n.Epsilon "2.3"\n'
           '.Mu "1"\n.TanD "0.0003"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
           '.Colour "0.9", "0.75", "0.3"\n.Create\nEnd With')
        H_("pe block", 'With Brick\n.Reset\n.Name "peblk"\n.Component "ant"\n.Material "PE"\n.Xrange "%g", "%g"\n'
           '.Yrange "%g", "%g"\n.Zrange "0", "%g"\n.Create\nEnd With\nSolid.Insert "ant:peblk", "ant:elec"'
           % (-(max(w0, w1) / 2 + 8), max(w0, w1) / 2 + 8, y0 - 3, float(P.get("Lpe", 40.0)), max(g, g1) + 3))
    # верхняя пластина z = H-tp..H, y = 0..D; задняя стенка y = -tp..0, z = 0..H
    if float(P.get("loop", 1)) > 0:
        H_("top", 'With Brick\n.Reset\n.Name "top"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
           '.Yrange "0", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With' % (-Wl / 2, Wl / 2, D, Hh - tp, Hh))
        H_("rear", 'With Brick\n.Reset\n.Name "rear"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
           '.Yrange "%g", "0"\n.Zrange "-%g", "%g"\n.Create\nEnd With' % (-Wl / 2, Wl / 2, -tp, tp, Hh))
        H_("merge", 'Solid.Add "ant:base", "ant:rear"\nSolid.Add "ant:elec", "ant:top"\nSolid.Add "ant:base", "ant:elec"')
    if float(P.get("side", 0)) > 0:      # пассивные магнитные диполи: боковые П-рамки на основании (x = +-W/2)
        sw = P["sw"]
        for sgn, nm in ((1, "R"), (-1, "L")):
            x1, x2 = sorted((sgn * W / 2, sgn * (W / 2 - tp)))
            pts = [(0.0, 0.0), (D, 0.0), (D, Hh * 0.8), (D - sw, Hh * 0.8), (D - sw, sw), (sw, sw), (sw, Hh * 0.8),
                   (0.0, Hh * 0.8), (0.0, 0.0)]
            H_("side " + nm, extr("side" + nm, [(p[0], p[1]) for p in pts], (x1, 0.0, 0.0), (0, 1, 0), (0, 0, 1), tp))
    H_("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label ""\n.Impedance "50"\n'
       '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n.SetP1 "False", "0", "%g", "0"\n'
       '.SetP2 "False", "0", "%g", "%g"\n.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n'
       '.Radius "0.0"\n.Wire ""\n.Position "end1"\n.Create\nEnd With' % (y0, y0, g))
    _tail(prj, P)


def _tail(prj, P):
    """Окружение, границы (x = 0 - магнитная), мониторы дальнего поля, зонды, сетка, решатель."""
    H_ = prj.model3d.add_to_history
    sp = P["sp"]
    H_("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
       '.XminSpace "%g"\n.XmaxSpace "%g"\n.YminSpace "%g"\n.YmaxSpace "%g"\n.ZminSpace "%g"\n.ZmaxSpace "%g"\n'
       '.ApplyInAllDirections "False"\nEnd With' % (sp, sp, sp, sp, sp, sp))
    H_("boundaries", 'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "open"\n.Zmax "open"\n'
       '.Xsymmetry "magnetic"\n.Ysymmetry "none"\n.Zsymmetry "none"\n.ApplyInAllDirections "False"\nEnd With')
    H_("frequency", 'Solver.FrequencyRange "%g", "%g"' % (P["fmin"], P["fmax"]))
    for f in V.FF:
        H_("ff %g" % f, 'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
           '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f))
    for i, (th, ph) in enumerate([(90, 90), (90, 75), (90, 60), (75, 90), (60, 90), (105, 90), (120, 90)]):
        H_("probe %d" % i, 'With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efarfield"\n'
           '.SetCoordinateSystemType "Spherical"\n.SetPosition1 "%g"\n.SetPosition2 "%g"\n.SetPosition3 "1000"\n'
           '.Orientation "all"\n.Origin "zero"\n.Create\nEnd With' % (i, th, ph))
    H_("mesh", 'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
       'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
       '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "WavelengthRefinementSameAsNear", "0"\n'
       '.Set "StepsPerBoxNear", "10"\n.Set "StepsPerBoxFar", "1"\n.Set "RatioLimitGeometry", "%d"\n'
       '.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With' % (int(P["nwn"]), int(P["nwf"]), int(P["rlim"])))
    H_("solver", 'ChangeSolverType "HF Time Domain"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
       '.StimulationPort "1"\n.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
       '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


def run(tag, P):
    d = L.ROOT / "runs" / tag
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    de = V.start_de()
    try:
        prj = de.new_mws()
        path = d / (tag + ".cst")
        prj.save(str(path), allow_overwrite=True)
        build(prj, P)
        prj.save()
        st, dt = V.solve(prj, d)
        prj.save()
        import cst.results as cr
        m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
        f, s11 = V._item(m3, "1D Results\\S-Parameters\\S1,1")
        m = V.metrics(f, s11)
        eff, g0 = V.farfield_axis(prj, d)
        prj.save()
        prj.close()
    finally:
        de.close()
    m.update(G0=g0, eff=eff, solver=st, t_min=dt / 60, params=P)
    np.savez(d / "res.npz", f=f, s50=s11)
    (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (L.ROOT / (tag + ".json")).write_text(json.dumps(P, ensure_ascii=False, indent=0), encoding="utf-8")
    return m


def line(tag):
    d = L.ROOT / "runs" / tag
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    p = json.load(open(d / "p7.json", encoding="utf-8"))
    z = np.load(d / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    b = (f >= 0.5) & (f <= 5.0)
    er = np.array([m["eff"][k][0] for k in m["eff"]])
    et = np.array([m["eff"][k][1] for k in m["eff"]])
    return ("%-12s КСВН %s | макс %.2f@%.2f, <=2: %.0f%% | КПДизл %.2f-%.2f, полный мин %.2f сред %.2f | rE %.2f кВ | %.1f мин"
            % (tag, " ".join("%.2g:%.2f" % (x, np.interp(x, f, v)) for x in (0.5, 0.6, 0.7, 0.8, 1, 1.5, 2, 3, 4, 5)),
               v[b].max(), f[b][np.argmax(v[b])], 100 * np.mean(v[b] <= 2), er.min(), er.max(), et.min(), et.mean(),
               p["rE_pk_90_90"] / 1e3, m.get("t_min", 0)))


if __name__ == "__main__":
    tag = sys.argv[1]
    P = dict(DEF)
    P.update(json.loads(sys.argv[2]))
    run(tag, P)
    p7.analyze(tag, plot=True)
    print(line(tag), flush=True)
