# -*- coding: utf-8 -*-
"""ЭМ-модель стенда v4 в CST (FD, тетраэдры): порт 1 | стык 1 | пластина-вставка | стык 2 | порт 2.

Оси: z - ось канала; канал x -a/2..a/2, y -b/2..b/2; пластина z 0..Li; плоскости калибровки (торцы портов)
z = -g1 и z = Li+g2. Порты-отрезки (PEC, = откалиброванный тракт) длиной Lf, волноводные порты CST на их концах.
Металл рисуется явно, фон - вакуум; область = бобышка порта S x S. Если в стыках есть щель, границы x/y - "open":
всё, что вытекло в щель, уходит наружу (как в реальности за краем бобышки □35).

Варианты: равномерная щель стыков g1/g2; клин (перекос) tilt1 - щель от 0 у y=-S/2 до tilt1 у y=+S/2;
поясок land: на торцах пластины вне кольца (a+2lw) x (b+2lw) занижение rel; смещение канала пластины dx/dy;
образец (ε, tgδ) длиной Ls с началом z1 (может уходить в порт: z1 < 0), зазор gb по b; потери стенок пластины sigma.
S-параметры приводятся к торцам портов аналитически и обрабатываются nrw_waveguide.py; по фазам S11/S22
оценивается положение образца (L1, L2).
"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\diel\cst")
import celllib as cl  # noqa: E402

nw = cl.nw
ROOT = Path(r"C:\WORK\diel\cst")
RUNS = ROOT / "runs4"

DEFAULT = dict(
    a=16.0, b=8.0, Li=15.0, Lf=10.0, S=35.0,
    smp=1, Ls=14.85, z1=0.075, eps=2.7, tand=0.008, gb=0.0,
    g1=0.0, g2=0.0, tilt1=0.0, land=0, lw=1.5, rel=0.03, dx=0.0, dy=0.0, pr=0.0, gbs=0.0, bxx=9.5, byy=5.5, absb=0.0, absg=2.0, sigp=0.0,
    sigma=0.0,
    fmin=12.0, fmax=17.5, order=2, dS=0.003, passes=12, nwl=8, minp=3, nsamp=15,
)
NOT_CST = ("order", "dS", "passes", "nwl", "minp", "nsamp")
_brick = cl._brick


def build(prj, P):
    V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
    V("\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items() if k not in NOT_CST))
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.XminSpace "0"\n.XmaxSpace "0"\n'
                    '.YminSpace "0"\n.YmaxSpace "0"\n.ZminSpace "0"\n.ZmaxSpace "0"\nEnd With')
    gaps = float(P["g1"]) > 0 or float(P["g2"]) > 0 or float(P["tilt1"]) > 0 or float(P["land"]) > 0 or float(P["pr"]) > 0
    xy = "open" if gaps else "electric"
    H("boundaries", 'With Boundary\n.Xmin "%s"\n.Xmax "%s"\n.Ymin "%s"\n.Ymax "%s"\n.Zmin "electric"\n.Zmax "electric"\n'
                    '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With' % (xy, xy, xy, xy))
    wall = "PEC"
    if float(P["sigma"]) > 0:
        H("material wall", 'With Material\n.Reset\n.Name "Wall"\n.Folder ""\n.FrqType "all"\n.Type "Lossy metal"\n'
                           '.MaterialUnit "Frequency", "GHz"\n.MaterialUnit "Geometry", "mm"\n.Mu "1.0"\n.Sigma "sigma"\n'
                           '.Rho "2670"\n.Colour "0.75", "0.75", "0.8"\n.Create\nEnd With')
        wall = "Wall"
    if float(P.get("sigp", 0)) > 0:
        H("material wallp", 'With Material\n.Reset\n.Name "WallP"\n.Folder ""\n.FrqType "all"\n.Type "Lossy metal"\n'
                            '.MaterialUnit "Frequency", "GHz"\n.MaterialUnit "Geometry", "mm"\n.Mu "1.0"\n.Sigma "sigp"\n'
                            '.Rho "2670"\n.Colour "0.7", "0.7", "0.75"\n.Create\nEnd With')
    H("material sample", 'With Material\n.Reset\n.Name "Sample"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
                         '.MaterialUnit "Frequency", "GHz"\n.MaterialUnit "Geometry", "mm"\n.Epsilon "eps"\n.Mu "1"\n'
                         '.TanD "tand"\n.TanDFreq "15"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
                         '.Colour "0.9", "0.6", "0.2"\n.Create\nEnd With')
    # порт 1
    if float(P["tilt1"]) > 0:
        H("Port1", _brick("Port1", "Port", "PEC", ("-S/2", "S/2"), ("-S/2", "S/2"), ("-Lf", "0")) + "\n" +
          'With Extrude\n.Reset\n.Name "wedge"\n.Component "Cut"\n.Material "Vacuum"\n.Mode "Pointlist"\n.Height "S"\n'
          '.Twist "0.0"\n.Taper "0.0"\n.Origin "-S/2", "0.0", "0.0"\n.Uvector "0.0", "1.0", "0.0"\n'
          '.Vvector "0.0", "0.0", "1.0"\n.Point "-S/2", "0"\n.LineTo "S/2", "0"\n.LineTo "S/2", "-tilt1"\n'
          '.LineTo "-S/2", "0"\n.Create\nEnd With\nSolid.Subtract "Port:Port1", "Cut:wedge"')
    else:
        H("Port1", _brick("Port1", "Port", "PEC", ("-S/2", "S/2"), ("-S/2", "S/2"), ("-Lf", "-g1")))
    H("Port1 ch", _brick("p1ch", "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"), ("-Lf", "0")) +
      '\nSolid.Subtract "Port:Port1", "Cut:p1ch"')
    # порт 2
    H("Port2", _brick("Port2", "Port", "PEC", ("-S/2", "S/2"), ("-S/2", "S/2"), ("Li+g2", "Li+g2+Lf")) + "\n" +
      _brick("p2ch", "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"), ("Li+g2", "Li+g2+Lf")) +
      '\nSolid.Subtract "Port:Port2", "Cut:p2ch"')
    # бобышка порта размером с поясок: вне прямоугольника (a+2lw) x (b+2lw) торцы портов отведены на pr
    if float(P.get("pr", 0)) > 0:
        for nm, za, zb in (("Port1", "-g1-pr", "-g1"), ("Port2", "Li+g2", "Li+g2+pr")):
            H(nm + " boss", _brick(nm + "_r", "Cut", "Vacuum", ("-S/2", "S/2"), ("-S/2", "S/2"), (za, zb)) + "\n" +
              _brick(nm + "_b", "Cut", "Vacuum", ("-bxx", "bxx"), ("-byy", "byy"), (za, zb)) +
              '\nSolid.Subtract "Cut:%s_r", "Cut:%s_b"\nSolid.Subtract "Port:%s", "Cut:%s_r"' % (nm, nm, nm, nm))
        # поглотитель в полости вокруг бобышки: слой absb от плиты порта, с отступом 1 мм от бобышки
        if float(P.get("absb", 0)) > 0:
            H("material absorber", 'With Material\n.Reset\n.Name "Absorber"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
                                   '.Epsilon "4"\n.Mu "1"\n.Sigma "absg"\n.Colour "0.2", "0.2", "0.2"\n.Create\nEnd With')
            for nm, za, zb in (("A1", "-g1-pr", "-g1-pr+absb"), ("A2", "Li+g2+pr-absb", "Li+g2+pr")):
                H(nm + " absorber", _brick(nm, "Absorber", "Absorber", ("-S/2", "S/2"), ("-S/2", "S/2"), (za, zb)) + "\n" +
                  _brick(nm + "_h", "Cut", "Vacuum", ("-bxx-1", "bxx+1"), ("-byy-1", "byy+1"), (za, zb)) +
                  '\nSolid.Subtract "Absorber:%s", "Cut:%s_h"' % (nm, nm))
    # пластина с каналом (смещение dx, dy) и пояском
    H("Plate",_brick("Plate", "Plate", wall, ("-S/2", "S/2"), ("-S/2", "S/2"), ("0", "Li")) + "\n" +
      _brick("plch", "Cut", "Vacuum", ("-a/2+dx", "a/2+dx"), ("-b/2+dy", "b/2+dy"), ("0", "Li")) +
      '\nSolid.Subtract "Plate:Plate", "Cut:plch"')
    if float(P["land"]) > 0:
        for e, (za, zb) in enumerate((("0", "rel"), ("Li-rel", "Li")), 1):
            H("relief %d" % e, _brick("rel%d" % e, "Cut", "Vacuum", ("-S/2", "S/2"), ("-S/2", "S/2"), (za, zb)) + "\n" +
              _brick("ring%d" % e, "Cut", "Vacuum", ("-a/2-lw+dx", "a/2+lw+dx"), ("-b/2-lw+dy", "b/2+lw+dy"), (za, zb)) +
              '\nSolid.Subtract "Cut:rel%d", "Cut:ring%d"\nSolid.Subtract "Plate:Plate", "Cut:rel%d"' % (e, e, e))
    if float(P["smp"]) > 0:
        H("sample", _brick("Sample", "Sample", "Sample", ("-a/2+dx", "a/2+dx"), ("-b/2+dy+gb*gbs/2", "b/2+dy-gb+gb*gbs/2"),
                           ("z1", "z1+Ls")))
    port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.Coordinates "Free"\n.Orientation "%s"\n'
            '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "-a/2", "a/2"\n.Yrange "-b/2", "b/2"\n'
            '.Zrange "%s", "%s"\n.Create\nEnd With')
    H("ports", port % (1, "zmin", "-Lf", "-Lf") + "\n" + port % (2, "zmax", "Li+g2+Lf", "Li+g2+Lf"))
    if float(P.get("sigp", 0)) > 0:      # стенки портов с потерями (важно для щелей стыка в единицы мкм)
        H("ports lossy", 'Solid.ChangeMaterial "Port:Port1", "WallP"\nSolid.ChangeMaterial "Port:Port2", "WallP"')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    H("mesh", 'With Mesh\n.MeshType "Tetrahedral"\n.SetCreator "High Frequency"\nEnd With\n'
              'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
              '.Set "CellsPerWavelengthPolicy", "cellsperwavelength"\n'
              '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
              '.Set "StepsPerBoxNear", "6"\n.Set "StepsPerBoxFar", "6"\nEnd With\n'
              'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
              '.MinPasses "%d"\n.MaxPasses "%d"\nEnd With'
              % (int(P["nwl"]), int(P["nwl"]), int(P["minp"]), int(P["passes"])))
    H("mesh adaptation accuracy", 'On Error Resume Next\nWith MeshAdaption3D\n.MaxDeltaS "%g"\n'
                                  '.NumberOfDeltaSChecks "2"\nEnd With' % float(P["dS"]))
    order = {2: "Second", 3: "Third"}.get(int(P["order"]), "Second")
    H("solver", 'ChangeSolverType "HF Frequency Domain"\nWith FDSolver\n.Reset\n.SetMethod "Tetrahedral", "General purpose"\n'
                '.OrderTet "%s"\n.Stimulation "All", "All"\n.ResetExcitationList\n.AutoNormImpedance "False"\n'
                '.MeshAdaptionTet "True"\n.FreqDistAdaptMode "Distributed"\n.ResetSampleIntervals "all"\n'
                '.AddSampleInterval "", "", "1", "Automatic", "True"\n.AddSampleInterval "", "", "", "Automatic", "False"\n'
                '.SweepWeightEvanescent "1.0"\n.AccuracyROM "1e-5"\nEnd With' % order)
    # минимум частотных точек широкополосного свипа (иначе 7-9 точек и ошибка интерполяции у краёв полосы)
    H("sweep samples", 'On Error Resume Next\nWith FDSolver\n.SweepMinimumSamples "%d"\nEnd With' % int(P["nsamp"]))


def positions(fG, Sc, eps_c, P):
    """Оценка L1, L2 (воздух у порта 1/2, мм) по фазам S11/S22 при известной сумме L1+L2."""
    a = float(P["a"]) * 1e-3
    f = fG * 1e9
    b0 = np.imag(nw.gamma_air(f, a))
    # фаза S22/S11 = 2*b0*(L1-L2) (образец симметричен, его собственное отражение сокращается);
    # разворачиваем по частоте и берём наклон по 2*b0 - так нет неоднозначности в полволны
    lair = (float(P["Li"]) + float(P["g1"]) + float(P["g2"]) - float(P["Ls"])) * 1e-3
    w = np.abs(Sc[:, 0, 0]) > 0.03
    if w.sum() < 5:
        return float("nan"), float("nan")
    ph = np.unwrap(np.angle(Sc[w, 1, 1] / Sc[w, 0, 0]))
    d = float(np.polyfit(2 * b0[w], ph, 1)[0])                   # L1 - L2, м
    return 1e3 * (lair + d) / 2, 1e3 * (lair - d) / 2


def run_case(de, tag, over, dc=True):
    P = dict(DEFAULT)
    P.update(over)
    d = RUNS / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    path = d / (tag + ".cst")
    prj = de.new_mws()
    st = ""
    fG = None
    try:
        prj.save(str(path), allow_overwrite=True)
        build(prj, P)
        prj.save()
        t0 = time.time()
        if dc:
            try:
                st, _ = cl.solve_dc(prj, d)
                fG, S = cl.read_S(path)
            except Exception as e:
                st = "dc сбой (%s), локально" % repr(e)[:100]
                fG = None
        if fG is None:
            st2, _ = cl.solve(prj, d)
            st = (st + "; " if st else "") + st2
            prj.save()
            if "ok=True" not in st2:
                raise RuntimeError("solver: " + st)
            fG, S = cl.read_S(path)
        dt = time.time() - t0
    finally:
        try:
            prj.close()
        except Exception:
            pass
    a = float(P["a"]) * 1e-3
    Lf = float(P["Lf"]) * 1e-3
    Sc = nw.shift_planes(fG * 1e9, S, a, Lf, Lf)          # к торцам портов (плоскости калибровки)
    np.savez(d / "res.npz", f=fG, S=S, Sc=Sc)
    m = dict(tag=tag, params=P, t_min=dt / 60, solver=st)
    m["S11max_dB"] = float(20 * np.log10(np.abs(Sc[:, 0, 0]).max()))
    m["S21min_dB"] = float(20 * np.log10(np.abs(Sc[:, 1, 0]).min()))
    m["loss_max_dB"] = float(-10 * np.log10((np.abs(Sc[:, 0, 0]) ** 2 + np.abs(Sc[:, 1, 0]) ** 2).min()))
    if float(P["smp"]) > 0:
        Lc = float(P["Li"]) + float(P["g1"]) + float(P["g2"])
        Pe = dict(P, Lc=Lc, z1=float(P["z1"]) + float(P["g1"]))   # для extract: ячейка = между плоскостями
        Pe["z1"] = max(Pe["z1"], 0.0)                              # NRW-отрезки не могут быть < 0
        ex = cl.extract(fG, Sc, Pe)
        m.update(cl.summary(fG, ex, P))
        if float(P["gb"]) > 0:                                     # поправка на зазор по b
            e2 = nw.gap_correction(ex["eps_it"], float(P["b"]) * 1e-3, (float(P["b"]) - float(P["gb"])) * 1e-3)
            m["err_eps_pct_gapcorr"] = float(100 * (np.median(e2.real[55:-55]) / float(P["eps"]) - 1))
            m["err_tand_gapcorr"] = float(np.median((-e2.imag / e2.real)[55:-55]) - float(P["tand"]))
        L1, L2 = positions(fG, Sc, None, P)
        m["L1_est_mm"], m["L2_est_mm"] = L1, L2
        m["L1_true_mm"] = float(P["z1"]) + float(P["g1"])
        np.savez(d / "eps.npz", f=fG, eps_it=ex["eps_it"], eps_nrw=ex["eps_nrw"], mu=ex["mu_nrw"])
    (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return m


start_de = cl.start_de
