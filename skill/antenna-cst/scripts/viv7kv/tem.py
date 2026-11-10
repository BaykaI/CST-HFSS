# -*- coding: utf-8 -*-
"""Эталон для сравнения: ТЕМ-рупор 130 x 100 x 400 мм (раскрыв: ширина пластин Wa = 130, расстояние H = 100,
длина Lh = 400), пластины 1 мм, у вершины зазор h0 и ширина w0, питание - дискретный порт 50 Ом в вершине.
Результаты в runs/<tag> в том же виде, что у Вивальди (res.npz, metrics.json, зонды дальнего поля) -> p7.py.
python tem.py <tag> [json]"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402

V = L.V
P0 = dict(Wa=130.0, H=100.0, Lh=400.0, h0=2.0, w0=12.0, tp=1.0, fmin=0.1, fmax=5.5, sp=150.0, nwn=15, nwf=10, rlim=15)


def build(prj, P):
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    H("component", 'Component.New "ant"')
    Lh, Hh, h0, w0, Wa, tp = P["Lh"], P["H"], P["h0"], P["w0"], P["Wa"], P["tp"]
    a = np.degrees(np.arctan((Hh - h0) / 2 / Lh))
    Ls = Lh / np.cos(np.radians(a))
    trap = [(-w0 / 2, 0.0), (w0 / 2, 0.0), (Wa / 2, Ls), (-Wa / 2, Ls), (-w0 / 2, 0.0)]
    for nm, sgn in (("top", 1), ("bot", -1)):
        H("plate " + nm, V.extrude_pts(nm, "PEC", trap, "0" if sgn > 0 else "-%g" % tp, "%g" % tp))
        H("rot " + nm, 'With Transform\n.Reset\n.Name "ant:%s"\n.Origin "Free"\n.Center "0", "0", "0"\n'
          '.Angle "%.6f", "0", "0"\n.MultipleObjects "False"\n.GroupObjects "False"\n.Repetitions "1"\n'
          '.MultipleSelection "False"\n.Transform "Shape", "Rotate"\nEnd With' % (nm, sgn * a))
        H("move " + nm, 'With Transform\n.Reset\n.Name "ant:%s"\n.Vector "0", "0", "%g"\n.UsePickedPoints "False"\n'
          '.InvertPickedPoints "False"\n.MultipleObjects "False"\n.GroupObjects "False"\n.Repetitions "1"\n'
          '.MultipleSelection "False"\n.Transform "Shape", "Translate"\nEnd With' % (nm, sgn * h0 / 2))
    H("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label ""\n.Impedance "50"\n'
      '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n.SetP1 "False", "0", "0.2", "%g"\n'
      '.SetP2 "False", "0", "0.2", "-%g"\n.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n'
      '.Radius "0.0"\n.Wire ""\n.Position "end1"\n.Create\nEnd With' % (h0 / 2, h0 / 2))
    sp = P["sp"]
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
      '.XminSpace "%g"\n.XmaxSpace "%g"\n.YminSpace "%g"\n.YmaxSpace "%g"\n.ZminSpace "%g"\n.ZmaxSpace "%g"\n'
      '.ApplyInAllDirections "False"\nEnd With' % (sp, sp, sp, sp, sp, sp))
    H("boundaries", 'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "open"\n.Zmax "open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\n.ApplyInAllDirections "False"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "%g", "%g"' % (P["fmin"], P["fmax"]))
    for f in V.FF:
        H("ff %g" % f, 'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f))
    # те же направления, что у Вивальди: ось +y = (90, 90); плоскость E (здесь yz) = (75 90)/(60 90), H = (90 75)/(90 60)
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


def run(tag, Pj):
    P = dict(P0)
    P.update(Pj)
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
    print(json.dumps({k: v for k, v in m.items() if k != "params"}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    run(sys.argv[1], json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else {})
