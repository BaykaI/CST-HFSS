# -*- coding: utf-8 -*-
"""Быстрая модель комбинированной Вивальди: лапы (лист t) от y = 0, вкладыш ПЭ, рамка (магнитный диполь) из того
же листа за горловиной, дискретный порт 50 Ом поперёк щели в горловине (идеальный ввод), половина модели (z - магн.).
Без рамки (wl = 0) - та же модель для сравнения. Импульс PPM0731 -> rE (p7.analyze).
python v7frame.py <tag> '<json: W, L, wl, hl, ... + параметры формы>'"""
import json
import shutil
import sys
import time

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402
import p7  # noqa: E402

V = L.V
sys.stdout.reconfigure(encoding="utf-8")
DEF = dict(fmin=0.2, fmax=5.5, sp=150.0, nwn=15, nwf=10, rlim=15, Wb=15.0, Tb=8.0, Lb=100.0, eps_b=2.3, tand_b=0.0003,
           wl=0.0, hl=40.0, wtop=6.0)


def params(Pj):
    Pj = dict(Pj)
    P = L.shape(Pj.pop("W"), Pj.pop("L"))
    P.update(DEF)
    P["redge"] = 0
    P.update(Pj)
    return P


def build(prj, P):
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    H("material BLK", 'With Material\n.Reset\n.Name "BLK"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
      '.Epsilon "%g"\n.Mu "1"\n.TanD "%g"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.9", "0.75", "0.3"\n.Create\nEnd With' % (P["eps_b"], P["tand_b"]))
    H("component", 'Component.New "ant"')
    Q = dict(P)
    Q["Lext"] = 0.0
    pr = V.arm_outline(Q)
    pl = [(-x, y) for x, y in pr][::-1]
    t = P["t"]
    H("arm R", V.extrude_pts("armR", "PEC", pr, "%g" % (-t / 2), "%g" % t))
    H("arm L", V.extrude_pts("armL", "PEC", pl, "%g" % (-t / 2), "%g" % t))
    wl = float(P["wl"])
    if wl > 0:
        xo, hl, ytop = float(P["xc"]), float(P["hl"]), float(P["yd"]) + float(P["wtop"])
        pts = [(-xo, -hl - wl), (xo, -hl - wl), (xo, ytop), (xo - wl, ytop), (xo - wl, -hl), (-xo + wl, -hl),
               (-xo + wl, ytop), (-xo, ytop), (-xo, -hl - wl)]
        H("frame", V.extrude_pts("frame", "PEC", pts, "%g" % (-t / 2), "%g" % t))
        H("frame merge", 'Solid.Add "ant:armR", "ant:frame"\nSolid.Add "ant:armR", "ant:armL"')
    if P["Lb"] > 0:
        H("block", 'With Brick\n.Reset\n.Name "block"\n.Component "ant"\n.Material "BLK"\n.Xrange "%g", "%g"\n'
          '.Yrange "-5", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\nSolid.Insert "ant:block", "ant:armR"'
          % (-P["Wb"], P["Wb"], P["Lb"], -P["Tb"], P["Tb"]) + ('' if wl > 0 else '\nSolid.Insert "ant:block", "ant:armL"'))
    xe = P["xe"]
    H("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label ""\n.Impedance "50"\n'
      '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n.SetP1 "False", "%g", "0.5", "0"\n'
      '.SetP2 "False", "%g", "0.5", "0"\n.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n'
      '.Radius "0.0"\n.Wire ""\n.Position "end1"\n.Create\nEnd With' % (-xe, xe))
    sp = P["sp"]
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
      '.XminSpace "%g"\n.XmaxSpace "%g"\n.YminSpace "%g"\n.YmaxSpace "%g"\n.ZminSpace "%g"\n.ZmaxSpace "%g"\n'
      '.ApplyInAllDirections "False"\nEnd With' % (sp, sp, sp, sp, sp, sp))
    H("boundaries", 'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "open"\n.Zmax "open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "magnetic"\n.ApplyInAllDirections "False"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "%g", "%g"' % (P["fmin"], P["fmax"]))
    for f in V.FF:
        H("ff %g" % f, 'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f))
    for i, (th, ph) in enumerate([(90, 90), (90, 75), (90, 60), (75, 90), (60, 90), (90, 105), (90, 120)]):
        H("probe %d" % i, 'With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efarfield"\n'
          '.SetCoordinateSystemType "Spherical"\n.SetPosition1 "%g"\n.SetPosition2 "%g"\n.SetPosition3 "1000"\n'
          '.Orientation "all"\n.Origin "zero"\n.Create\nEnd With' % (i, th, ph))
    H("mesh", 'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "WavelengthRefinementSameAsNear", "0"\n'
      '.Set "StepsPerBoxNear", "10"\n.Set "StepsPerBoxFar", "1"\n.Set "RatioLimitGeometry", "%d"\n'
      '.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With' % (int(P["nwn"]), int(P["nwf"]), int(P["rlim"])))
    H("solver", 'ChangeSolverType "HF Time Domain"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
      '.StimulationPort "1"\n.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
      '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


def run(de, tag, P):
    d = L.ROOT / "runs" / tag
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    prj = de.new_mws()
    path = d / (tag + ".cst")
    try:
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
    finally:
        try:
            prj.close()
        except Exception:
            pass
    m.update(G0=g0, eff=eff, solver=st, t_min=dt / 60, params=P)
    np.savez(d / "res.npz", f=f, s50=s11)
    (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return m


def summary(tag):
    d = L.ROOT / "runs" / tag
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    p = json.load(open(d / "p7.json", encoding="utf-8"))
    z = np.load(d / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    pts = " ".join("%.2g:%.2f" % (x, np.interp(x, f, v)) for x in (0.5, 0.6, 0.8, 1.0, 1.5, 2, 3, 4, 5))
    return ("%-10s КСВН макс %.2f сред %.2f (%s) | отраж. %.0f %% | rE ось %.2f кВ (рис.1 %.2f), E-пл 30° %.2f, H-пл 30° %.2f"
            " | G0 0,5/1/2/5 ГГц %s | %.1f мин"
            % (tag, m["vswr_max"], m["vswr_mean"], pts, 100 * p["refl_energy"], p["rE_pk_90_90"] / 1e3,
               p["rE_pk_90_90_fig1"] / 1e3, p.get("rE_pk_90_60", 0) / 1e3, p.get("rE_pk_60_90", 0) / 1e3,
               "/".join("%.1f" % m["G0"].get(k, -99) for k in ("0.5", "1", "2", "5")), m.get("t_min", 0)))


if __name__ == "__main__":
    tag = sys.argv[1]
    P = params(json.loads(sys.argv[2]))
    de = V.start_de()
    try:
        run(de, tag, P)
    finally:
        de.close()
    p7.analyze(tag, plot=True)
    print(summary(tag), flush=True)
