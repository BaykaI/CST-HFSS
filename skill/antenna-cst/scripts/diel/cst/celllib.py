# -*- coding: utf-8 -*-
"""Модель измерительной ячейки 16x8 с образцом в CST Studio Suite 2026 (FD, тетраэдры).

Система координат: ось волновода z; канал x -a/2..a/2, y -b/2..b/2 (E вдоль y);
ячейка z 0..Lc (плоскости отсчёта TRL = её торцы); идеальные отрезки волновода
(PEC, = откалиброванные КВП) z -Lf..0 и Lc..Lc+Lf; порты на z = -Lf и Lc+Lf.

Металл рисуется явно (половины ячейки - lossy metal или PEC, отрезки - PEC), фон -
вакуум; область расчёта = габарит блока W x H, поэтому снаружи металла пустоты нет.
Разъём - плоскость x = 0 (середина широких стенок): щель seam прорезается насквозь
до граней y = +-H/2, где граница "open" поглощает всё, что вытекло через щель.

Запуск расчётов - run_case(); S-параметры приводятся к торцам ячейки аналитически
(отрезки - идеальный волновод a x b) и обрабатываются nrw_waveguide.py.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\diel\cst")
sys.path.insert(0, r"C:\WORK\diel\dielectric-waveguide")
import nrw_waveguide as nw  # noqa: E402

DEFAULT = dict(
    a=16.0, b=8.0,          # номинальный канал (и отрезки-КВП)
    Lc=15.0,                # длина ячейки между фланцами
    Lf=10.0,                # идеальные отрезки до портов
    W=35.0, H=35.0,         # габарит блока по x и y (фланец ГОСТ 13317-89 16x8: квадрат 35)
    # образец
    smp=1,                  # 1 - образец есть, 0 - пустая ячейка
    Ls=15.0, z1=0.0,        # длина образца и его отступ от торца порта 1
    eps=2.7, tand=0.008,    # образец (tgδ постоянный)
    gb=0.0,                 # зазор по b (у верхней широкой стенки)
    ga=0.0,                 # суммарный зазор по a (поровну у узких стенок)
    # разъём
    seam=0.0,               # щель разъёма по x, мм (0 - сомкнуто)
    dy=0.0,                 # сдвиг половины B по y (ступенька широких стенок)
    # стенки ячейки: sigma = 0 -> PEC
    sigma=0.0,
    # расчёт
    fmin=12.0, fmax=17.5,
    order=2,                # порядок тетраэдров (2/3)
    dS=0.01,                # критерий адаптации сетки по S (грубо; точно: 0.001)
    passes=12,
    nwl=6,                  # начальная сетка: шагов на длину волны (грубо; точно: 12-15)
    minp=2,                 # минимум проходов адаптации
)


NOT_CST = ("order", "dS", "passes", "nwl", "minp")


def _brick(name, comp, mat, xr, yr, zr):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With'
            % (name, comp, mat, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))


def build(prj, P):
    """Строит модель по полному словарю параметров P (все ключи DEFAULT)."""
    V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
    # в CST - только геометрия/материалы; управляющие ключи расчёта не храним
    # ("dS" CST отвергает как имя VBA-функции)
    P = dict(P, dyp=max(float(P["dy"]), 0.0), dym=max(-float(P["dy"]), 0.0))
    V("\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in P.items()
                if k not in NOT_CST))
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n'
                    '.XminSpace "0"\n.XmaxSpace "0"\n.YminSpace "0"\n'
                    '.YmaxSpace "0"\n.ZminSpace "0"\n.ZmaxSpace "0"\nEnd With')
    open_y = float(P["seam"]) > 0
    H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "%s"\n.Ymax "%s"\n'
                    '.Zmin "electric"\n.Zmax "electric"\n.Xsymmetry "none"\n.Ysymmetry "none"\n'
                    '.Zsymmetry "none"\nEnd With' % (("open", "open") if open_y else ("electric", "electric")))
    if float(P["sigma"]) > 0:
        H("material wall", 'With Material\n.Reset\n.Name "Wall"\n.Folder ""\n.FrqType "all"\n'
                           '.Type "Lossy metal"\n.MaterialUnit "Frequency", "GHz"\n'
                           '.MaterialUnit "Geometry", "mm"\n.Mu "1.0"\n.Sigma "sigma"\n'
                           '.Rho "2670"\n.Colour "0.75", "0.75", "0.8"\n.Create\nEnd With')
        wall = "Wall"
    else:
        wall = "PEC"
    H("material sample", 'With Material\n.Reset\n.Name "Sample"\n.Folder ""\n.FrqType "all"\n'
                         '.Type "Normal"\n.MaterialUnit "Frequency", "GHz"\n.MaterialUnit "Geometry", "mm"\n'
                         '.Epsilon "eps"\n.Mu "1"\n.TanD "tand"\n.TanDFreq "15"\n.TanDGiven "True"\n'
                         '.TanDModel "ConstTanD"\n.Colour "0.9", "0.6", "0.2"\n.Create\nEnd With')
    # отрезки-КВП (PEC) с номинальным каналом
    for nm, zr in (("Feed1", ("-Lf", "0")), ("Feed2", ("Lc", "Lc+Lf"))):
        H(nm, _brick(nm, "Feed", "PEC", ("-W/2", "W/2"), ("-H/2", "H/2"), zr) + "\n" +
          _brick(nm + "_ch", "Feed", "PEC", ("-a/2", "a/2"), ("-b/2", "b/2"), zr) +
          '\nSolid.Subtract "Feed:%s", "Feed:%s_ch"' % (nm, nm))
    # половины ячейки: A (x<0) и B (x>0); при щели seam канал шире на seam
    H("HalfA", _brick("HalfA", "Cell", wall, ("-W/2", "-seam/2"), ("-H/2", "H/2"), ("0", "Lc")) + "\n" +
      _brick("HalfA_ch", "Cell", wall, ("-a/2-seam/2", "-seam/2"), ("-b/2", "b/2"), ("0", "Lc")) +
      '\nSolid.Subtract "Cell:HalfA", "Cell:HalfA_ch"')
    H("HalfB", _brick("HalfB", "Cell", wall, ("seam/2", "W/2"), ("-H/2", "H/2"), ("0", "Lc")) + "\n" +
      _brick("HalfB_ch", "Cell", wall, ("seam/2", "a/2+seam/2"), ("-b/2+dy", "b/2+dy"), ("0", "Lc")) +
      '\nSolid.Subtract "Cell:HalfB", "Cell:HalfB_ch"')
    if float(P["smp"]) > 0:
        # при ступеньке dy жёсткий образец помещается только в общую часть пазов A и B
        H("sample", _brick("Sample", "Sample", "Sample", ("-a/2-seam/2+ga/2", "a/2+seam/2-ga/2"),
                           ("-b/2+dyp", "b/2-dym-gb"), ("z1", "z1+Ls")))
    port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.Coordinates "Free"\n'
            '.Orientation "%s"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
            '.Xrange "-a/2", "a/2"\n.Yrange "-b/2", "b/2"\n.Zrange "%s", "%s"\n.Create\nEnd With')
    H("ports", port % (1, "zmin", "-Lf", "-Lf") + "\n" + port % (2, "zmax", "Lc+Lf", "Lc+Lf"))
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    H("mesh", 'With Mesh\n.MeshType "Tetrahedral"\n.SetCreator "High Frequency"\nEnd With\n'
              'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
              '.Set "CellsPerWavelengthPolicy", "cellsperwavelength"\n'
              '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
              '.Set "StepsPerBoxNear", "6"\n.Set "StepsPerBoxFar", "6"\nEnd With\n'
              'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
              '.MinPasses "%d"\n.MaxPasses "%d"\nEnd With'
              % (int(P["nwl"]), int(P["nwl"]), int(P["minp"]), int(P["passes"])))
    # критерий остановки адаптации (по умолчанию 0,01 за 2 проверки - грубо для фазы)
    H("mesh adaptation accuracy", 'On Error Resume Next\nWith MeshAdaption3D\n'
                                  '.MaxDeltaS "%g"\n.NumberOfDeltaSChecks "2"\nEnd With' % float(P["dS"]))
    order = {2: "Second", 3: "Third"}.get(int(P["order"]), "Second")
    H("solver", 'ChangeSolverType "HF Frequency Domain"\n'
                'With FDSolver\n.Reset\n.SetMethod "Tetrahedral", "General purpose"\n'
                '.OrderTet "%s"\n.Stimulation "All", "All"\n.ResetExcitationList\n'
                '.AutoNormImpedance "False"\n.MeshAdaptionTet "True"\n'
                '.FreqDistAdaptMode "Distributed"\n'
                '.RemoveAllStopCriteria "Tet"\n'
                '.AddStopCriterion "All S-Parameters", "%g", "2", "Tet", "True"\n'
                '.ResetSampleIntervals "all"\n'
                '.AddSampleInterval "", "", "1", "Automatic", "True"\n'
                '.AddSampleInterval "", "", "", "Automatic", "False"\n'
                '.SetNumberOfResultDataSamples "1101"\n'
                '.SweepWeightEvanescent "1.0"\n.AccuracyROM "1e-5"\n'
                'End With' % (order, float(P["dS"])))


def solve(prj, workdir, timeout=7200):
    f = Path(workdir) / "_solver.txt"
    t0 = time.time()
    prj.schematic.execute_vba_code(
        'Sub Main()\n  RebuildOnParametricChange False, False\n  Dim ok As Boolean\n  ok = FDSolver.Start\n'
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok\n  Close #h\nEnd Sub\n' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


DC_BLOCK = '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.MaximumNumberOfCPUDevices "2"
.RemoteCalculation "False"
.UseDistributedComputing "False"
.DistributeMatrixCalculation "False"
.MPIParallelization "False"
.AutomaticMPI "False"
.HardwareAcceleration "False"
End With
With FDSolver
.UseDistributedComputing "False"
End With
UseDistributedComputingForParameters "True"
MaxNumberOfDistributedComputingParameters "64"
UseDistributedComputingMemorySetting "False"
MinDistributedComputingMemoryLimit "0"
UseDistributedComputingSharedDirectory "False"'''


def solve_dc(prj, workdir, timeout=2400):
    """Одна точка на кластере CST DC: параметрический перебор из ОДНОГО варианта
    (несколько вариантов в одном переборе кластер теряет - см. память cst-dc-cluster)."""
    t0 = time.time()
    V = lambda c, t=600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
    prj.model3d.add_to_history("distributed computing", 'On Error Resume Next\n' + DC_BLOCK)
    V('  StoreParameter "ci", "1"\n  RebuildOnParametricChange False, False')
    prj.save()
    V('  With ParameterSweep\n    .SetSimulationType "Frequency"\n    .UseDistributedComputing "True"\n'
      '    .DeleteAllSequences\n    .AddSequence "S"\n    .AddParameter_ArbitraryPoints "S", "ci", "1"\n  End With')
    V("  ParameterSweep.Start", timeout)
    prj.save()
    return "ok=True dc", time.time() - t0


def read_S(prj_path):
    """Полная S-матрица 2x2 по последнему прогону: (f [ГГц], S[N,2,2])."""
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    S = None
    for i in (1, 2):
        for j in (1, 2):
            tp = "1D Results\\S-Parameters\\S%d,%d" % (i, j)
            it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
            f = np.array(it.get_xdata())
            y = np.array([complex(z) for z in it.get_ydata()])
            if S is None:
                S = np.zeros((len(f), 2, 2), complex)
            S[:, i - 1, j - 1] = y
    return f, S


def to_cell_faces(fG, S, P):
    """Перенос плоскостей с портов на торцы ячейки (отрезки Lf - идеальный волновод a x b)."""
    a = float(P["a"]) * 1e-3
    Lf = float(P["Lf"]) * 1e-3
    return nw.shift_planes(fG * 1e9, S, a, Lf, Lf)


def extract(fG, Sc, P, a_meas=None):
    """ε по S на торцах ячейки: NRW (с L1=z1, L2 = Lc-z1-Ls) и итерационный (combo)."""
    a = (a_meas if a_meas is not None else float(P["a"])) * 1e-3
    L = float(P["Ls"]) * 1e-3
    L1 = float(P["z1"]) * 1e-3
    L2 = (float(P["Lc"]) - float(P["z1"]) - float(P["Ls"])) * 1e-3
    f = fG * 1e9
    Ss = nw.shift_planes(f, Sc, a, L1, L2)
    e_nrw, mu, e_nrw1 = nw.nrw(f, Ss, a, L, eps_guess=float(P["eps"]))
    e_it, conv = nw.iterative(f, Sc, a, L, L1 + L2, float(np.median(e_nrw1.real)))
    return dict(eps_it=e_it, conv=conv, eps_nrw=e_nrw1, mu_nrw=mu)


def summary(fG, ex, P, edge=0.05):
    n = len(fG)
    sel = slice(int(n * edge), n - int(n * edge))
    e = ex["eps_it"][sel]
    tan = -e.imag / e.real
    en = ex["eps_nrw"][sel]
    return dict(
        eps_it=float(np.median(e.real)), eps_it_sd=float(np.std(e.real)),
        eps_it_min=float(e.real.min()), eps_it_max=float(e.real.max()),
        tand_it=float(np.median(tan)), tand_it_sd=float(np.std(tan)),
        eps_nrw=float(np.median(en.real)), mu_nrw=float(np.median(ex["mu_nrw"][sel].real)),
        err_eps_pct=float(100 * (np.median(e.real) - float(P["eps"])) / float(P["eps"])),
        err_tand=float(np.median(tan) - float(P["tand"])),
        conv=float(ex["conv"].mean()),
    )


def start_de():
    import atexit
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    atexit.register(lambda: de.close() if de.is_connected() else None)
    (ROOT / "pids").mkdir(exist_ok=True)
    try:
        (ROOT / "pids" / ("de_%d.txt" % os.getpid())).write_text(str(de.pid()))
    except Exception:
        pass
    return de


def run_case(de, tag, over, keep=True, dc=False):
    """Строит и считает вариант (dc=True - на кластере, при неудаче - локально);
    пишет runs/<tag>/res.npz и metrics.json."""
    P = dict(DEFAULT)
    P.update(over)
    d = ROOT / "runs" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    path = d / (tag + ".cst")
    prj = de.new_mws()
    try:
        prj.save(str(path), allow_overwrite=True)
        build(prj, P)
        prj.save()
        fG = None
        if dc:
            try:
                st, dt = solve_dc(prj, d)
                fG, S = read_S(path)
            except Exception as e:
                st = "dc сбой (%s), считаю локально" % repr(e)[:120]
                fG = None
        if fG is None:
            st2, dt = solve(prj, d)
            st = (st + "; " if dc else "") + st2
            prj.save()
            if "ok=True" not in st2:
                raise RuntimeError("solver: " + st)
    finally:
        try:
            prj.close()
        except Exception:
            pass
    if fG is None or not dc or "локально" in st:
        fG, S = read_S(path)
    Sc = to_cell_faces(fG, S, P)
    np.savez(d / "res.npz", f=fG, S=S, Sc=Sc)
    m = dict(tag=tag, params=P, t_min=dt / 60, solver=st)
    m["S11max_dB"] = float(20 * np.log10(np.abs(Sc[:, 0, 0]).max()))
    m["S21min_dB"] = float(20 * np.log10(np.abs(Sc[:, 1, 0]).min()))
    m["pass_dB"] = float(10 * np.log10((np.abs(Sc[:, 0, 0]) ** 2 + np.abs(Sc[:, 1, 0]) ** 2).min()))
    if float(P["smp"]) > 0:
        ex = extract(fG, Sc, P)
        m.update(summary(fG, ex, P))
        if float(P["seam"]) > 0:      # обработка с фактическим a = a + щель (меряется по наружным базам)
            ex2 = extract(fG, Sc, P, a_meas=float(P["a"]) + float(P["seam"]))
            s2 = summary(fG, ex2, P)
            m["err_eps_pct_aeff"] = s2["err_eps_pct"]
            m["err_tand_aeff"] = s2["err_tand"]
        np.savez(d / "eps.npz", f=fG, eps_it=ex["eps_it"], eps_nrw=ex["eps_nrw"], mu=ex["mu_nrw"])
        # отклонение от аналитической модели идеального слоя
        if float(P["z1"]) == 0 and float(P["Ls"]) == float(P["Lc"]):
            eps_c = float(P["eps"]) * (1 - 1j * float(P["tand"]))
            S11m, S21m = nw.model_S(fG * 1e9, float(P["a"]) * 1e-3, float(P["Ls"]) * 1e-3, eps_c)
            m["dS11_model"] = float(np.abs(Sc[:, 0, 0] - S11m).max())
            m["dS21_model"] = float(np.abs(Sc[:, 1, 0] - S21m).max())
            m["dphi21_model_deg"] = float(np.abs(np.angle(Sc[:, 1, 0] / S21m, deg=True)).max())
    (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    if not keep:
        shutil.rmtree(d / tag, ignore_errors=True)
    return m


if __name__ == "__main__":
    # python celllib.py tag '{"eps": 2.7}'
    tag = sys.argv[1]
    over = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    de = start_de()
    try:
        m = run_case(de, tag, over)
        print(json.dumps({k: v for k, v in m.items() if k != "params"}, ensure_ascii=False, indent=1))
    finally:
        de.close()
