# -*- coding: utf-8 -*-
"""Этажерка из двух патчей круговой поляризации 2,4-2,5 ГГц (ветка stacked).

Конструкция (ось z - нормаль, излучение в +z):
  - металлическая земля G x G, толщина tg, верх на z = 0;
  - воздушный зазор h1, плата 1 FR4 толщиной t1, на её верхней стороне ведущий
    патч a1 x a1 со срезанными углами c1 (катет среза);
  - воздушный зазор h2, плата 2 FR4 толщиной t2, на её верхней стороне пассивный
    патч a2 x a2 со срезом c2;
  - один коаксиальный зонд (SMA: жила 1,27, PTFE 4,1 мм) в точке (xp, 0) к ведущему
    патчу; снизу отрезок коаксиала Lc, на торце - волноводный порт на границе Zmin "open".
Направление вращения задаёт параметр hand: +1 - правая (RHCP, IEEE), -1 - левая
(зеркало y -> -y срезанных углов). Срезаны углы (+x,-y) и (-x,+y) при hand = +1: мода
вдоль диагонали (1,-1) короче, выше по частоте и опережает по фазе моду вдоль (1,1);
поле вращается от (1,-1) к (1,1), т.е. x -> y - правое вращение относительно +z.

Метрики (фазоры CST e^{+jwt}): E_R = (E_th + j E_ph)/sqrt2, E_L = (E_th - j E_ph)/sqrt2,
r = (|E_R| - |E_L|)/(|E_R| + |E_L|) - знаковый коэффициент эллиптичности (r > 0 - правая).
"""
import atexit
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

import cst.interface as ci
import cst.results as cr

W = Path(r"C:\WORK\patch24\stacked")
FF = (2.4, 2.425, 2.45, 2.475, 2.5)          # частоты мониторов дальнего поля, ГГц
TH = np.arange(0, 91, 5.0)                    # сетка дальнего поля
PH = np.arange(0, 360, 5.0)
ZC = 59.9585 / np.sqrt(2.1) * np.log(4.1 / 1.27)   # волновое сопротивление модели SMA, Ом
PROBES = [(0, 0)] + [(45, p) for p in range(0, 360, 45)]   # зонды дальнего поля (theta, phi)

# полный набор параметров (пишется целиком перед каждым расчётом)
P0 = dict(
    hand=1,          # +1 правая, -1 левая поляризация
    G=100.0,         # сторона земли, мм
    tg=1.0,          # толщина земли (металл)
    B=100.0,         # сторона плат FR4
    h1=3.0,          # воздух: земля - низ платы 1
    t1=0.8,          # плата 1 FR4
    h2=8.0,          # воздух: верх платы 1 - низ платы 2
    t2=0.8,          # плата 2 FR4
    tc=0.035,        # медь
    a1=48.0,         # сторона ведущего патча
    c1=6.0,          # катет среза углов ведущего патча
    a2=50.0,         # сторона пассивного патча
    c2=6.0,          # катет среза углов пассивного патча
    xp=10.0,         # смещение зонда от центра по x
    ri=0.635,        # радиус жилы (1,27 мм)
    ro=2.05,         # радиус PTFE (4,1 мм) = отверстие в земле
    tsh=0.5,         # толщина оплётки модели
    Lc=30.0,         # отрезок коаксиала под землёй до порта (~ лямбда/4 - граница Zmin отнесена)
    hr=0.0,          # высота бортика по периметру земли (0 - нет)
    wr=1.0,          # толщина бортика
    eps_fr4=4.4,
    tand_fr4=0.02,
    fmin=1.9,
    fmax=3.0,
)

MESH = dict(coarse=dict(spw=15, rl=10, spb=10), fine=dict(spw=26, rl=20, spb=16),
            vfine=dict(spw=34, rl=25, spb=20))


def log(msg, fh=None):
    s = time.strftime("%H:%M:%S ") + msg
    print(s, flush=True)
    if fh:
        with open(fh, "a", encoding="utf-8") as f:
            f.write(s + "\n")


def patch_vba(name, a, c, z):
    """Квадрат a x a со срезом углов (+x,-y), (-x,+y) при hand = +1."""
    pts = [("-%s/2" % a, "-hand*%s/2" % a),
           ("%s/2-%s" % (a, c), "-hand*%s/2" % a),
           ("%s/2" % a, "hand*(-%s/2+%s)" % (a, c)),
           ("%s/2" % a, "hand*%s/2" % a),
           ("-%s/2+%s" % (a, c), "hand*%s/2" % a),
           ("-%s/2" % a, "hand*(%s/2-%s)" % (a, c))]
    s = ('With Extrude\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "PEC"\n.Mode "Pointlist"\n'
         '.Height "tc"\n.Twist "0.0"\n.Taper "0.0"\n.Origin "0.0", "0.0", "%s"\n'
         '.Uvector "1.0", "0.0", "0.0"\n.Vvector "0.0", "1.0", "0.0"\n' % (name, z))
    s += '.Point "%s", "%s"\n' % pts[0]
    for p in pts[1:]:
        s += '.LineTo "%s", "%s"\n' % p
    s += '.Create\nEnd With'
    return s


def cyl(name, comp, mat, ro, ri, z1, z2, x="xp", y="0"):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%s"\n'
            '.InnerRadius "%s"\n.Axis "z"\n.Zrange "%s", "%s"\n.Xcenter "%s"\n.Ycenter "%s"\n'
            '.Segments "0"\n.Create\nEnd With' % (name, comp, mat, ro, ri, z1, z2, x, y))


def brick(name, comp, mat, x1, x2, y1, y2, z1, z2):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Xrange "%s", "%s"\n'
            '.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With' % (name, comp, mat, x1, x2, y1, y2, z1, z2))


def mesh_vba(level):
    m = MESH[level]
    return ('With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
            'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
            '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
            '.Set "WavelengthRefinementSameAsNear", "1"\n'
            '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
            '.Set "UseRatioLimitGeometry", "1"\n.Set "RatioLimitGeometry", "%d"\n'
            '.Set "EdgeRefinementOn", "1"\n.Set "EdgeRefinementRatio", "2"\n'
            'End With' % (m["spw"], m["spw"], m["spb"], m["rl"]))


class Model:
    """Свой экземпляр CST, параметрическая модель в History List, расчёт и выгрузка."""

    def __init__(self, tag, mesh="coarse", P=None, logf=None):
        self.tag, self.mesh = tag, mesh
        self.logf = logf or (W / (tag + ".log"))
        self.path = W / "work" / (tag + ".cst")
        self.path.parent.mkdir(exist_ok=True)
        self.tmp = W / "work" / (tag + "_tmp")
        self.tmp.mkdir(exist_ok=True)
        for p in (self.path, self.path.with_suffix("")):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.exists():
                p.unlink()
        self.P = dict(P0)
        if P:
            self.P.update(P)
        self.start()

    # ------------------------------------------------------------------ запуск
    def start(self):
        self.de = ci.DesignEnvironment()
        self.de.set_quiet_mode(True)
        self.pid = self.de.pid()
        (W / "work" / (self.tag + ".pid")).write_text(str(self.pid))
        atexit.register(self.close)
        log("CST запущен, pid %d" % self.pid, self.logf)
        self.prj = self.de.new_mws()
        self.prj.save(str(self.path), allow_overwrite=True)
        self.store(self.P)
        self.build()

    def close(self):
        try:
            if self.de.is_connected():
                self.de.close()
        except Exception:
            pass

    def V(self, code, t=1800):
        return self.prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

    def store(self, P):
        self.V("\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v)) if not isinstance(v, str) else v)
                         for k, v in P.items()))

    # --------------------------------------------------------------- геометрия
    def build(self):
        H = self.prj.model3d.add_to_history
        H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
        H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
                        'End With')
        H("fr4", 'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps_fr4"\n.Mu "1"\n'
                 '.TanD "tand_fr4"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
                 '.Colour "0.2", "0.6", "0.2"\n.Create\nEnd With')
        H("ptfe", 'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mu "1"\n'
                  '.TanD "0.0002"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
                  '.Colour "0.9", "0.9", "0.9"\n.Create\nEnd With')
        H("ground", brick("gnd", "ant", "PEC", "-G/2", "G/2", "-G/2", "G/2", "-tg", "0") + "\n" +
          cyl("hole", "ant", "PEC", "ro", "0", "-tg", "0") + '\nSolid.Subtract "ant:gnd", "ant:hole"')
        # бортик по периметру земли (hr > 0): высота hr, толщина wr
        H("rim", 'If RestoreDoubleParameter("hr") > 0.05 Then\n' +
          brick("rim", "ant", "PEC", "-G/2", "G/2", "-G/2", "G/2", "0", "hr") + "\n" +
          brick("rimcut", "ant", "PEC", "-G/2+wr", "G/2-wr", "-G/2+wr", "G/2-wr", "0", "hr") + "\n" +
          'Solid.Subtract "ant:rim", "ant:rimcut"\nSolid.Add "ant:gnd", "ant:rim"\nEnd If')
        H("boards", brick("board1", "pcb", "FR4", "-B/2", "B/2", "-B/2", "B/2", "h1", "h1+t1") + "\n" +
          brick("board2", "pcb", "FR4", "-B/2", "B/2", "-B/2", "B/2", "h1+t1+h2", "h1+t1+h2+t2"))
        H("patch1", patch_vba("patch1", "a1", "c1", "h1+t1"))
        H("patch2", patch_vba("patch2", "a2", "c2", "h1+t1+h2+t2"))
        H("coax", cyl("diel", "coax", "PTFE", "ro", "ri", "-tg-Lc", "0") + "\n" +
          cyl("shield", "coax", "PEC", "ro+tsh", "ro", "-tg-Lc", "-tg") + "\n" +
          cyl("pin", "coax", "PEC", "ri", "0", "-tg-Lc", "h1+t1") + "\n" +
          'Solid.Insert "pcb:board1", "coax:pin"')
        H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
                        '.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n'
                        '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
        H("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
                  '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
                  '.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "True"\n'
                  '.ClipPickedPortToBound "False"\n.Xrange "xp-ro-tsh", "xp+ro+tsh"\n'
                  '.Yrange "-ro-tsh", "ro+tsh"\n.Zrange "-tg-Lc", "-tg-Lc"\n.Create\nEnd With')
        H("freq", 'Solver.FrequencyRange "fmin", "fmax"')
        H("farfields", "\n".join(
            'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
            '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With'
            % (f, f) for f in FF))
        # зонды дальнего поля - широкополосные E_theta/E_phi в зените и по кольцу theta = 45
        pr = []
        for k, (t, p) in enumerate(PROBES):
            pr.append('With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efarfield"\n.Orientation "all"\n'
                      '.SetCoordinateSystemType "spherical"\n.SetPosition1 "%g"\n.SetPosition2 "%g"\n'
                      '.SetPosition3 "1000"\n.Create\nEnd With' % (k, t, p))
        H("probes", "\n".join(pr))
        H("mesh " + self.mesh, mesh_vba(self.mesh))
        self.V('  ChangeSolverType "HF Time Domain"\n'
               '  With Solver\n    .Method "Hexahedral"\n    .CalculationType "TD-S"\n'
               '    .StimulationPort "All"\n    .StimulationMode "All"\n    .SteadyStateLimit "-40"\n'
               '    .MeshAdaption "False"\n    .AutoNormImpedance "False"\n    .NormingImpedance "50"\n'
               '    .CalculateModesOnly "False"\n    .SParaSymmetry "False"\n'
               '    .StoreTDResultsInCache "False"\n    .FullDeembedding "False"\n'
               '    .UseParallelization "True"\n    .MaximumNumberOfThreads "1024"\n'
               '    .UseDistributedComputing "False"\n  End With\n'
               '  UseDistributedComputingForParameters "False"')
        self.prj.save()

    # ------------------------------------------------------------------ расчёт
    def solve(self, P, retries=3):
        """Пишет полный набор параметров, перестраивает, считает. True - успех."""
        self.P = dict(P0)
        self.P.update(P)
        chk = self.tmp / "chk.txt"
        for k in range(retries):
            try:
                t0 = time.time()
                self.store(self.P)
                self.V('  Rebuild\n  Mesh.Update\n  Dim f As Integer\n  f = FreeFile\n'
                       '  Open "%s" For Output As #f\n  Print #f, "cells=" & Mesh.GetNumberOfMeshCells\n'
                       '  Print #f, "shapes=" & Solid.GetNumberOfShapes\n  Close #f' % chk, 1800)
                info = chk.read_text().strip().replace("\n", " ")
                self.V("  Dim ok As Boolean\n  ok = Solver.Start\n  If Not ok Then Err.Raise 1001", 3600)
                self.prj.save()
                self.dt = time.time() - t0
                self.info = info
                return True
            except Exception as e:
                log("  сбой расчёта (%d): %s" % (k + 1, str(e)[:300]), self.logf)
                time.sleep(60 * (k + 1))
        return False

    def s11(self):
        m3 = cr.ProjectFile(str(self.path), allow_interactive=True).get_3d()
        tp = [n for n in m3.get_tree_items() if n.startswith("1D Results\\S-Parameters\\")
              and n.split("\\")[-1] in ("S1,1", "S1(1),1(1)")][0]
        it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
        return np.array(it.get_xdata(), float), np.array(it.get_ydata(), complex)

    def farfield(self, f, th=TH, ph=PH, cp_check=False):
        """Комплексные E_theta, E_phi (1 м) на сетке th x ph и калибровка в реализованное усиление."""
        fn = self.tmp / ("ff_%g.txt" % f)
        cf = self.tmp / ("cal_%g.txt" % f)
        for p in (fn, cf):
            if p.exists():
                p.unlink()
        nt, npp = len(th), len(ph)
        ths = ", ".join("%g" % t for t in th)
        phs = ", ".join("%g" % p for p in ph)
        extra = ""
        if cp_check:
            extra = ('\n  Dim cl, crr, ar, h2 As Integer\n  On Error Resume Next\n'
                     '  cl = FarfieldPlot.GetList("Spherical circular left abs")\n'
                     '  crr = FarfieldPlot.GetList("Spherical circular right abs")\n'
                     '  ar = FarfieldPlot.GetList("Spherical circular axialratio")\n'
                     '  h2 = FreeFile\n  Open "%s" For Output As #h2\n'
                     '  For i = 0 To UBound(cl)\n    Print #h2, cl(i) & " " & crr(i) & " " & ar(i)\n  Next i\n'
                     '  Close #h2\n  On Error GoTo 0' % (self.tmp / ("cp_%g.txt" % f)))
        self.V('  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n'
               '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear "True"\n'
               '  Dim T, Q, i As Long, j As Long, h As Integer\n'
               '  T = Array(%s)\n  Q = Array(%s)\n'
               '  For i = 0 To UBound(T)\n    For j = 0 To UBound(Q)\n'
               '      FarfieldPlot.AddListEvaluationPoint T(i), Q(j), 0, "spherical", "frequency", %g\n'
               '    Next j\n  Next i\n'
               '  FarfieldPlot.CalculateList ""\n'
               '  Dim a, b, c, e\n'
               '  a = FarfieldPlot.GetList("Spherical linear theta re")\n'
               '  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
               '  c = FarfieldPlot.GetList("Spherical linear phi re")\n'
               '  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
               '  h = FreeFile\n  Open "%s" For Output As #h\n'
               '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i)\n  Next i\n'
               '  Close #h%s\n'
               '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
               '  FarfieldPlot.SetScaleLinear "True"\n'
               '  Dim g As Double, g2 As Double\n'
               '  g = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")\n'
               '  FarfieldPlot.SetPlotMode "efield"\n'
               '  g2 = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")\n'
               '  h = FreeFile\n  Open "%s" For Output As #h\n  Print #h, g & " " & g2\n  Close #h'
               % (f, ths, phs, f, fn, extra, cf), 900)
        arr = np.array([[float(x.replace(",", ".")) for x in line.split()] for line in open(fn)])
        Et = (arr[:, 0] + 1j * arr[:, 1]).reshape(nt, npp)
        Ep = (arr[:, 2] + 1j * arr[:, 3]).reshape(nt, npp)
        g, eabs = [float(x.replace(",", ".")) for x in open(cf).read().split()]
        cal = g / eabs ** 2                   # реализованное усиление (лин.) на |E|^2
        cp = None
        if cp_check and (self.tmp / ("cp_%g.txt" % f)).exists():
            try:
                cp = np.array([[float(x.replace(",", ".")) for x in line.split()]
                               for line in open(self.tmp / ("cp_%g.txt" % f)) if line.strip()])
            except Exception:
                cp = None
        return Et, Ep, cal, cp

    def probes(self):
        """Широкополосные E_theta, E_phi зондов: (f, Et[k, nf], Ep[k, nf]) в порядке PROBES."""
        m3 = cr.ProjectFile(str(self.path), allow_interactive=True).get_3d()
        Et, Ep, f = [], [], None
        for t, p in PROBES:
            row = []
            for comp in ("Theta", "Phi"):
                n = "1D Results\\Probes\\E-Farfield\\E_Field (Farfield) (Spherical) (%g %g 1000)(%s) [1]" % (t, p, comp)
                it = m3.get_result_item(n, run_id=max(m3.get_run_ids(n)))
                f = np.array(it.get_xdata(), float)
                row.append(np.array(it.get_ydata(), complex))
            Et.append(row[0])
            Ep.append(row[1])
        return f, np.array(Et), np.array(Ep)

    def evaluate(self, P, save_npz=None, cp_check=False, th=TH, ph=PH):
        if not self.solve(P):
            return None
        f, s = self.s11()
        ffs = {}
        for fq in FF:
            ffs[fq] = self.farfield(fq, th, ph, cp_check=cp_check)
        m = metrics(f, s, ffs, th, ph)
        try:
            fp, pt, pp = self.probes()
            ER, EL = cp_parts(pt, pp)
            r = (np.abs(ER) - np.abs(EL)) / (np.abs(ER) + np.abs(EL) + 1e-30)
            b = (fp >= 2.4 - 1e-9) & (fp <= 2.5 + 1e-9)
            m["rp_min"] = float(r[:, b].min())             # плотная проверка в полосе по 9 зондам
            m["rp0_min"] = float(r[0, b].min())
            sel = np.arange(0, len(fp), 10)
            m["probe"] = dict(f=[round(float(x), 4) for x in fp[sel]], r0=[round(float(x), 3) for x in r[0, sel]],
                              r45=[round(float(x), 3) for x in r[1:, sel].min(axis=0)],
                              g0=[round(float(x), 3) for x in np.abs(ER[0, sel])])
        except Exception as e:
            log("  зонды не прочитаны: %s" % e, self.logf)
        m["info"] = self.info
        m["dt"] = round(self.dt, 1)
        if save_npz:
            try:
                fp, pt, pp = self.probes()
            except Exception:
                fp, pt, pp = np.zeros(1), np.zeros((1, 1)), np.zeros((1, 1))
            np.savez(save_npz, f=f, s11=s, theta=th, phi=ph, freqs=np.array(FF),
                     Et=np.array([ffs[q][0] for q in FF]), Ep=np.array([ffs[q][1] for q in FF]),
                     cal=np.array([ffs[q][2] for q in FF]), params=json.dumps(self.P),
                     fp=fp, pEt=pt, pEp=pp, probes=np.array(PROBES))
        if cp_check:
            m["_cp"] = {q: ffs[q][3] for q in FF}
            m["_ff"] = ffs
        return m

    def kill(self):
        """Аварийно - только свой экземпляр по pid."""
        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.pid)], capture_output=True)
        except Exception:
            pass


# ---------------------------------------------------------------------- метрики
def cp_parts(Et, Ep):
    ER = (Et + 1j * Ep) / np.sqrt(2)
    EL = (Et - 1j * Ep) / np.sqrt(2)
    return ER, EL


def hpbw(g_db_pos, g_db_neg, th):
    """Ширина по -3 дБ: g_db_pos(th) - полуплоскость phi, g_db_neg - phi+180; th от 0 до 90."""
    ang = np.concatenate([-th[::-1], th[1:]])
    g = np.concatenate([g_db_neg[::-1], g_db_pos[1:]])
    k0 = int(np.argmax(g))
    lvl = g[k0] - 3.0
    # вправо
    right = np.nan
    for k in range(k0, len(g) - 1):
        if g[k] >= lvl > g[k + 1]:
            right = ang[k] + (g[k] - lvl) / (g[k] - g[k + 1]) * (ang[k + 1] - ang[k])
            break
    left = np.nan
    for k in range(k0, 0, -1):
        if g[k] >= lvl > g[k - 1]:
            left = ang[k] - (g[k] - lvl) / (g[k] - g[k - 1]) * (ang[k] - ang[k - 1])
            break
    if np.isnan(right):
        right = 90.0      # не спадает до -3 дБ до горизонта
    if np.isnan(left):
        left = -90.0
    return float(right - left), float(ang[k0])


def metrics(f, s, ffs, th=TH, ph=PH):
    band = (f >= 2.4 - 1e-9) & (f <= 2.5 + 1e-9)
    g = np.abs(s[band])
    vswr = (1 + g) / (1 - g)
    z = ZC * (1 + s) / (1 - s)
    g50 = np.abs((z - 50) / (z + 50))[band]
    vswr50 = (1 + g50) / (1 - g50)
    cone = th <= 45 + 1e-9
    out = dict(vswr_max=float(vswr.max()), vswr50_max=float(vswr50.max()),
               f_vswr_max=float(f[band][np.argmax(vswr)]), r_min=1.0, per_f={})
    worst = None
    for fq in FF:
        Et, Ep, cal, _ = ffs[fq]
        ER, EL = cp_parts(Et, Ep)
        aR, aL = np.abs(ER), np.abs(EL)
        r = (aR - aL) / (aR + aL + 1e-30)
        rc = r[cone]
        k = np.unravel_index(np.argmin(rc), rc.shape)
        gR = cal * aR ** 2
        gRdb = 10 * np.log10(gR + 1e-30)
        bw = {}
        for p in (0, 45, 90, 135):
            ip = int(np.argmin(np.abs(ph - p)))
            im = int(np.argmin(np.abs(ph - (p + 180))))
            bw[p] = hpbw(gRdb[:, ip], gRdb[:, im], th)[0]
        # ослабление правой при theta = 45 относительно зенита (худшее по phi)
        i45 = int(np.argmin(np.abs(th - 45)))
        d = dict(r_min=float(rc.min()), r_broad=float(r[0].mean()),
                 worst=(float(th[cone][k[0]]), float(ph[k[1]])),
                 gR0=float(gRdb[0].mean()), gL0=float(10 * np.log10(cal * np.mean(aL[0] ** 2) + 1e-30)),
                 bw=bw, drop45=float(gRdb[0].mean() - gRdb[i45].min()))
        out["per_f"][fq] = d
        if d["r_min"] < out["r_min"]:
            out["r_min"] = d["r_min"]
            worst = (fq,) + d["worst"]
    out["worst"] = worst
    out["bw_min"] = float(min(min(d["bw"][0], d["bw"][90]) for d in out["per_f"].values()))
    return out


def cost(m):
    """Минимакс по нормированным запасам: 1.0 - на границе (КСВН 1,4 / r = 0,6)."""
    if m is None:
        return 50.0
    uv = (max(m["vswr_max"], m["vswr50_max"]) - 1.0) / 0.4
    ur = (1.0 - min(m["r_min"], m.get("rp_min", 1.0))) / 0.4
    return float(max(uv, ur) + 0.25 * (uv + ur))


def brief(m):
    if m is None:
        return "СБОЙ"
    s = "КСВН %.3f (50 Ом %.3f, при %.3f) | r_min %.3f %s | " % (
        m["vswr_max"], m["vswr50_max"], m["f_vswr_max"], m["r_min"], m["worst"])
    s += " ".join("%.3f:%.2f/%.2f" % (q, d["r_min"], d["r_broad"]) for q, d in m["per_f"].items())
    d = m["per_f"][2.45]
    s += " | G %.1f дБи, ШДН %.0f/%.0f, %s, %.0f с" % (d["gR0"], d["bw"][0], d["bw"][90], m.get("info", ""),
                                                     m.get("dt", 0))
    if "probe" in m:
        pr = m["probe"]
        f = np.array(pr["f"])
        r0 = np.array(pr["r0"])
        k = int(np.argmax(r0))
        good = f[r0 >= 0.7]
        s += " | зонды: r_min(полоса) %.2f, зенит max %.2f при %.3f, r0>=0.7: %s" % (
            m["rp_min"], r0[k], f[k], ("%.3f-%.3f" % (good.min(), good.max())) if len(good) else "нет")
    return s
