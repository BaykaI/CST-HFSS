# -*- coding: utf-8 -*-
"""Отрезок микрополосковой линии на той же подложке: сопротивление линии в порту, эффективная проницаемость
(из порта и из набега фазы на длине), погонные потери. Нужен, чтобы подобрать ширину линии 50 Ом в самой модели CST
и вычесть потери подводов из потерь моста.

  python linecal.py '<json: список [имя, {параметры}]>'      параметры как у langelib + pec (1 - идеальный металл)
"""
import json
import shutil
import sys

import numpy as np

import langelib as ll
import langemetrics as lm


def line(de, tag, P, LL=10.0, mesh="fd"):
    pec = bool(P.pop("pec", 0))
    P = ll.full_params(P)
    ns = ll.evaluate(P)
    d = ll.RUNS / tag
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    cu = "PEC" if pec else "Cu"
    prj = de.new_mws()
    try:
        prj.save(str(d / (tag + ".cst")), allow_overwrite=True)
        ll.store_parameters(prj, P)
        prj.schematic.execute_vba_code('Sub Main()\n StoreParameter "Lline", "%g"\n StoreParameter "Wb", "w_l/2+kp*h+xm"\nEnd Sub\n' % LL,
                                       timeout=600)
        H = prj.model3d.add_to_history
        H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
        H("materials",
          'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n.TanD "tand"\n'
          '.TanDFreq "12.6"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Create\nEnd With\n'
          'With Material\n.Reset\n.Name "Cu"\n.FrqType "all"\n.Type "Lossy metal"\n'
          '.MaterialUnit "Frequency", "GHz"\n.MaterialUnit "Geometry", "mm"\n.Mue "1"\n.Kappa "sig"\n'
          '.LossyMetalSIRoughness "rough"\n.Create\nEnd With')
        H("geometry",
          ll._brick("Sub", "pcb", "FR4", ("rect", "-Wb", "Wb", "-Lline/2", "Lline/2", "-h", "0")) +
          ll._brick("Gnd", "cu", cu, ("rect", "-Wb", "Wb", "-Lline/2", "Lline/2", "-h-tcu", "-h")) +
          ll._brick("Line", "cu", cu, ("rect", "-w_l/2", "w_l/2", "-Lline/2", "Lline/2", "0", "tcu")))
        H("boundaries",
          'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "electric"\n.Zmax "open"\n'
          '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With\n'
          'With Background\n.XminSpace "0.0"\n.XmaxSpace "0.0"\n.YminSpace "0.0"\n.YmaxSpace "0.0"\n'
          '.ZminSpace "0.0"\n.ZmaxSpace "ha"\nEnd With')
        s = ""
        for n, ori, yb in ((1, "ymin", "-Lline/2"), (2, "ymax", "Lline/2")):
            s += ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
                  '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
                  '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-(w_l/2+kp*h)", "w_l/2+kp*h"\n'
                  '.Yrange "%s", "%s"\n.Zrange "-h-tcu", "z_p"\n.Create\nEnd With\n' % (n, ori, yb, yb))
        H("ports", s)
        H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
        M = ll.MESH[mesh]
        H("mesh and solver",
          'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
          'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
          '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\nEnd With\n'
          'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
          '.MinPasses "%d"\n.MaxPasses "%d"\n.MaxDeltaS "%g"\n.NumberOfDeltaSChecks "1"\nEnd With\n'
          'ChangeSolverType "HF Frequency Domain"\n'
          'With FDSolver\n.Reset\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "All"\n'
          '.MeshAdaptionTet "True"\n.AutoNormImpedance "False"\n'
          '.ResetSampleIntervals "all"\n.AddSampleInterval "14.5", "14.5", "1", "Equidistant", "True"\n'
          '.AddSampleInterval "", "", "", "Automatic", "False"\n.SetNumberOfResultDataSamples "701"\nEnd With'
          % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"]))
        prj.save()
        st, dt = ll.solve(prj, d)
        prj.save()
    finally:
        prj.close()
    f, S, zl, tree = ll.read_results(d / (tag + ".cst"))
    s21 = S[(2, 1)]
    a = -lm.db(s21) / LL
    beta = -np.unwrap(np.angle(s21)) / LL
    # набег фазы известен с точностью до 2*pi*n: выбрать n по проницаемости из порта
    e_port = [v for k, v in zl.items() if "Effective" in k][0]
    k0 = 2 * np.pi * 12.6 / 299.792458
    b0 = float(np.interp(12.6, f, beta))
    n = round((np.sqrt(e_port) * k0 - b0) * LL / (2 * np.pi))
    e_phase = ((b0 + 2 * np.pi * n / LL) / k0) ** 2
    res = dict(tag=tag, w_line=ns["w_l"], h=ns["h"], pec=pec, rough=ns["rough"], kp=ns["kp"], ph=ns["ph"],
               Z_line=[v for k, v in zl.items() if "Line Imp" in k][0], eps_eff_port=e_port, eps_eff_phase=float(e_phase),
               alpha_dB_mm={("%.1f" % q): float(np.interp(q, f, a)) for q in (10.7, 12.6, 14.5)},
               s11_max_dB=float(lm.db(S[(1, 1)]).max()), solver=st, t_min=dt / 60)
    shutil.rmtree(d, ignore_errors=True)
    return res


if __name__ == "__main__":
    jobs = json.loads(sys.argv[1]) if not sys.argv[1].endswith(".json") else json.loads(open(sys.argv[1], encoding="utf-8").read())
    de = ll.start_de()
    out = []
    for tag, P in jobs:
        r = line(de, tag, dict(P))
        out.append(r)
        print("%-14s w %.3f h %.3f %s шерох. %.4f | Z линии %.2f Ом, eps эфф. порт %.3f, по фазе %.3f | потери %.4f дБ/мм на 12,6 ГГц | S11 ≤ %.1f дБ"
              % (tag, r["w_line"], r["h"], "PEC" if r["pec"] else "медь", r["rough"], r["Z_line"], r["eps_eff_port"], r["eps_eff_phase"],
                 r["alpha_dB_mm"]["12.6"], r["s11_max_dB"]), flush=True)
    (ll.RES / "linecal.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
