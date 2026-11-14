# -*- coding: utf-8 -*-
"""Патч 2,4 ГГц с круговой поляризацией (RHCP по IEEE): плата FR4, подвешенная над металлической
землёй на воздушном зазоре, срезанные углы, один коаксиальный штырь (SMA, PTFE 2,1, жила 1,27,
диэлектрик 4,1) через зазор к патчу. Волноводный порт на торце коаксиала (Zmin "open").

Модуль: построение модели в CST (вся геометрия через add_to_history, параметрически), расчёт
FD-решателем на тетраэдрах с адаптацией сетки, чтение S11, выгрузка комплексных E_theta/E_phi
дальней зоны и расчёт метрик (эллиптичность в конусе theta <= 45, КСВН, усиление RHCP, ширина ДН).

Система координат: земля z in [-tg, 0], воздушный зазор 0..ha, плата FR4 ha..ha+ts, патч в центре
(0, 0); штырь в точке (0, -yf). Срезаны углы (+x,+y) и (-x,-y) при hs = +1; hs = -1 - зеркало по x
(другое направление вращения). Все размеры в мм, частоты в ГГц.

Структурные ключи (меняют состав тел, требуют новой сборки проекта):
  flip = 0 - медь патча сверху платы (штырь сквозь плату), 1 - медь снизу, лицом к земле;
  rpad > 0 - ёмкостная площадка радиуса rpad на нижней стороне платы под патчем (без переходного
             отверстия; только при flip = 0);
  hw > 0   - бортики по краю земли высотой hw (расширение ДН), толщина tw.
Соглашение о круговой поляризации (e^{+jwt}): E_R = (Et + j Ep)/sqrt2, E_L = (Et - j Ep)/sqrt2."""
import atexit
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

import cst.interface as ci
import cst.results as cr

ROOT = Path(r"C:\WORK\patch24\suspended")
WORK = ROOT / "work"
WORK.mkdir(parents=True, exist_ok=True)
FF_FREQS = [2.40, 2.425, 2.45, 2.475, 2.50]
EXTRA = [2.30, 2.35, 2.55, 2.60]            # вне полосы - только для понимания (где центр КП)
BAND = (2.40, 2.50)

# полный набор параметров (в каждый расчёт пишется ВЕСЬ набор - см. грабли CST)
BASE = dict(
    Lg=100.0,    # сторона квадратной земли (<= 100)
    tg=1.0,      # толщина металлической земли
    ha=8.0,      # воздушный зазор от земли до нижней стороны платы
    ts=0.8,      # толщина FR4
    Wb=100.0,    # сторона платы FR4
    tcu=0.035,   # медь
    Lp=52.0,     # сторона квадратного патча
    ct=12.0,     # катет срезанного угла
    yf=12.0,     # смещение штыря от центра (по -y)
    hs=1.0,      # знак руки: +1 / -1 (зеркало по x)
    rpad=0.0,    # радиус ёмкостной площадки (0 - прямое соединение)
    hw=0.0,      # высота бортиков земли (0 - нет)
    tw=1.0,      # толщина бортиков
    dxy=0.0,     # асимметрия сторон патча: Lx = Lp + dxy/2, Ly = Lp - dxy/2
    Lcx=10.0,    # длина коаксиала под землёй до порта
    ri=0.635, ro=2.05, tsh=0.5,
    fmin=2.2, fmax=2.7,
    flip=0.0,
    rsh=0.0,     # радиус замыкающего штыря в центре патча (0 - нет)
    xsh=0.0, ysh=0.0,
)

# сетка: coarse - для поиска, fine - для проверки сходимости
MESH = dict(
    coarse=dict(cpw=4, cpb=10, minp=3, maxp=8, dS=0.02, adapt=[2.45]),
    fine=dict(cpw=8, cpb=20, minp=4, maxp=12, dS=0.005, adapt=[2.40, 2.45, 2.50]),
)

# точки дальней зоны: сетка theta 0..90 шаг 5 x phi 0..355 шаг 5, затем 8 сечений theta 0..90 шаг 1
GRID = [(t, p) for t in range(0, 91, 5) for p in range(0, 360, 5)]
CUTS = [(t, k * 45) for k in range(8) for t in range(0, 91)]
PTS = GRID + CUTS
TH = np.array([a for a, _ in PTS], float)
PH = np.array([b for _, b in PTS], float)
NG = len(GRID)


def struct_key(P, mesh):
    return (int(P["flip"]), P["rpad"] > 0, P["hw"] > 0, P["rsh"] > 0, mesh)


# ------------------------------------------------------------------ сборка истории
def cyl(name, rout, rin, z1, z2, mat="PEC", yc="-yf"):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "A"\n.Material "%s"\n'
            '.OuterRadius "%s"\n.InnerRadius "%s"\n.Axis "z"\n.Zrange "%s", "%s"\n'
            '.Xcenter "0"\n.Ycenter "%s"\n.Segments "0"\n.Create\nEnd With\n'
            % (name, mat, rout, rin, z1, z2, yc))


def brick(name, x1, x2, y1, y2, z1, z2, mat="PEC"):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "A"\n.Material "%s"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n'
            % (name, mat, x1, x2, y1, y2, z1, z2))


def history(P, mesh):
    flip, cap, wall = int(P["flip"]), P["rpad"] > 0, P["hw"] > 0
    M = MESH[mesh]
    H = []
    H.append(("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With'))
    H.append(("background", 'With Background\n.ResetBackground\n.Type "Normal"\nEnd With'))
    H.append(("materials",
              'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "4.4"\n.Mue "1"\n'
              '.TanD "0.02"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
              '.Colour "0.2", "0.6", "0.2"\n.Create\nEnd With\n'
              'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n'
              '.TanD "0.0002"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
              '.Colour "0.9", "0.9", "0.9"\n.Create\nEnd With'))
    # земля с отверстием под коаксиал
    H.append(("ground", brick("Gnd", "-Lg/2", "Lg/2", "-Lg/2", "Lg/2", "-tg", "0") +
              cyl("Hole", "ro", "0", "-tg", "0") + 'Solid.Subtract "A:Gnd", "A:Hole"'))
    if wall:
        w = (brick("W1", "Lg/2-tw", "Lg/2", "-Lg/2", "Lg/2", "0", "hw") +
             brick("W2", "-Lg/2", "-Lg/2+tw", "-Lg/2", "Lg/2", "0", "hw") +
             brick("W3", "-Lg/2", "Lg/2", "Lg/2-tw", "Lg/2", "0", "hw") +
             brick("W4", "-Lg/2", "Lg/2", "-Lg/2", "-Lg/2+tw", "0", "hw"))
        w += "\n".join('Solid.Add "A:Gnd", "A:W%d"' % i for i in range(1, 5))
        H.append(("walls", w))
    # коаксиал: диэлектрик до верха земли, оплётка под землёй, жила до патча/площадки
    if flip:
        zpatch, ztop = "ha-tcu", "ha"
    else:
        zpatch = "ha+ts"
        ztop = "ha-tcu" if cap else "ha+ts+tcu"
    H.append(("coax", cyl("Diel", "ro", "ri", "-Lcx", "0", "PTFE") +
              cyl("Shield", "ro+tsh", "ro", "-Lcx", "-tg") + 'Solid.Add "A:Gnd", "A:Shield"\n' +
              cyl("Pin", "ri", "0", "-Lcx", ztop)))
    # плата FR4
    b = brick("Board", "-Wb/2", "Wb/2", "-Wb/2", "Wb/2", "ha", "ha+ts", "FR4")
    if not flip and not cap:
        b += 'Solid.Insert "A:Board", "A:Pin"\n'          # переходное отверстие: жила сквозь плату
    H.append(("board", b))
    # патч со срезанными углами (+x,+y) и (-x,-y) при hs=+1
    ax, ay = "(Lp+dxy/2)/2", "(Lp-dxy/2)/2"
    pts = [("-%s" % ax, "-%s+ct" % ay), ("-%s+ct" % ax, "-%s" % ay), (ax, "-%s" % ay),
           (ax, "%s-ct" % ay), ("%s-ct" % ax, ay), ("-%s" % ax, ay)]
    pts = [("hs*(%s)" % x, y) for x, y in pts]
    pl = '.Point "%s", "%s"\n' % pts[0] + "".join('.LineTo "%s", "%s"\n' % p for p in pts[1:])
    H.append(("patch", 'With Extrude\n.Reset\n.Name "Patch"\n.Component "A"\n.Material "PEC"\n'
                       '.Mode "Pointlist"\n.Height "tcu"\n.Twist "0.0"\n.Taper "0.0"\n'
                       '.Origin "0.0", "0.0", "%s"\n.Uvector "1.0", "0.0", "0.0"\n'
                       '.Vvector "0.0", "1.0", "0.0"\n%s.Create\nEnd With' % (zpatch, pl)))
    if P["rsh"] > 0:                                   # замыкающий штырь земля-патч
        zt = "ha" if flip else "ha+ts+tcu"
        sh = cyl("Short", "rsh", "0", "0", zt, yc="ysh").replace('.Xcenter "0"', '.Xcenter "xsh"')
        if not flip:
            sh += 'Solid.Insert "A:Board", "A:Short"\n'
        sh += 'Solid.Add "A:Patch", "A:Short"'
        H.append(("shorting pin", sh))
    if flip or not cap:
        H.append(("join pin", 'Solid.Add "A:Patch", "A:Pin"'))
    else:
        H.append(("pad", cyl("Pad", "rpad", "0", "ha-tcu", "ha") + 'Solid.Add "A:Pad", "A:Pin"'))
    # границы: снизу "open" ровно по торцу коаксиала (волноводный порт), остальное - с запасом
    H.append(("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
                            '.Ymin "expanded open"\n.Ymax "expanded open"\n'
                            '.Zmin "open"\n.Zmax "expanded open"\n'
                            '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With'))
    H.append(("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
                      '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n'
                      '.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n'
                      '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
                      '.Xrange "-(ro+tsh)", "ro+tsh"\n.Yrange "-yf-(ro+tsh)", "-yf+(ro+tsh)"\n'
                      '.Zrange "-Lcx", "-Lcx"\n.Create\nEnd With'))
    H.append(("frequency", 'Solver.FrequencyRange "fmin", "fmax"'))
    H.append(("farfield monitors", "\n".join(
        'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
        '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With'
        % (f, f) for f in FF_FREQS + EXTRA)))
    # сетка и решатель - в истории (иначе Rebuild их сбрасывает)
    if len(M["adapt"]) == 1:
        ad = '.AddSampleInterval "%g", "%g", "1", "Single", "True"\n' % (M["adapt"][0], M["adapt"][0])
    else:
        ad = '.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (
            M["adapt"][0], M["adapt"][-1], len(M["adapt"]))
    H.append(("mesh and solver",
              'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
              'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
              '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
              '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
              '.Set "VolMeshGradation", "1.5"\n.Set "SrfMeshGradation", "1.5"\nEnd With\n'
              'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
              '.MinPasses "%d"\n.MaxPasses "%d"\n.MaxDeltaS "%g"\n.NumberOfDeltaSChecks "1"\n'
              '.MultiFrequencyRefinement "True"\nEnd With\n'
              'ChangeSolverType "HF Frequency Domain"\n'
              'With FDSolver\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "1"\n'
              '.MeshAdaptionTet "True"\n.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
              '.AddMonitorSamples "True"\n.ExtrudeOpenBC "True"\n'
              '.ResetSampleIntervals "all"\n%s'
              '.AddSampleInterval "", "", "", "Automatic", "False"\n'
              '.SetNumberOfResultDataSamples "501"\nEnd With'
              % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"], ad)))
    return H


# ------------------------------------------------------------------ сеанс CST
class Session:
    """Один свой экземпляр CST; проект пересобирается только при смене структуры."""

    def __init__(self, log=print):
        self.de = ci.DesignEnvironment()
        self.de.set_quiet_mode(True)
        self.pid = self.de.pid()
        atexit.register(self.close)
        self.prj = None
        self.key = None
        self.path = None
        self.log = log
        log("CST запущен, pid %s" % self.pid)

    def close(self):
        try:
            if self.de.is_connected():
                self.de.close()
        except Exception:
            pass

    def V(self, code, t=3600):
        return self.prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

    def build(self, P, mesh, name):
        if self.prj is not None:
            try:
                self.prj.close()
            except Exception:
                pass
        self.path = WORK / (name + ".cst")
        for q in (self.path, self.path.with_suffix("")):
            if q.is_dir():
                shutil.rmtree(q, ignore_errors=True)
            elif q.exists():
                q.unlink()
        self.prj = self.de.new_mws()
        self.prj.save(str(self.path), allow_overwrite=True)
        self.V("\n".join('  StoreParameter "%s", "%.6g"' % (k, v) for k, v in P.items()))
        for cap, code in history(P, mesh):
            self.prj.model3d.add_to_history(cap, code)
        self.prj.save()
        self.key = struct_key(P, mesh)
        self.log("проект собран: %s" % self.path.name)

    def solve(self, P, mesh="coarse", name=None, tries=3):
        """Полный набор параметров -> перестроение -> FD-расчёт. Возвращает время, с."""
        P = dict(BASE, **P)
        if self.key != struct_key(P, mesh) or name is not None:
            self.build(P, mesh, name or "cp_%s_%d" % (mesh, int(time.time())))
        chk = self.path.with_name(self.path.stem + "_chk.txt")
        for k in range(tries):
            t0 = time.time()
            self.V("\n".join('  StoreParameter "%s", "%.6g"' % (kk, v) for kk, v in P.items()) +
                   '\n  Rebuild\n  Dim ok As Boolean\n  ok = FDSolver.Start\n'
                   '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
                   '  Print #h, ok\n  Close #h' % chk, 7200)
            ok = chk.read_text(errors="replace").strip().lower() in ("true", "wahr", "-1")
            if ok:
                self.prj.save()
                return time.time() - t0
            self.log("  сбой решателя (попытка %d), жду 60 с" % (k + 1))
            time.sleep(60)
        raise RuntimeError("решатель не стартует")

    # -------------------------------------------------------------- результаты
    def s11(self):
        m3 = cr.ProjectFile(str(self.path), allow_interactive=True).get_3d()
        tp = "1D Results\\S-Parameters\\S1,1"
        it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
        return np.array(it.get_xdata(), float), np.array([complex(z) for z in it.get_ydata()])

    def farfield(self, f, circ_check=False):
        """Комплексные Et, Ep во всех точках PTS + калибровка в реализованное усиление."""
        fn = self.path.with_name(self.path.stem + "_ff.txt")
        cf = self.path.with_name(self.path.stem + "_cal.txt")
        tree = 'Farfields\\farfield (f=%g) [1]' % f
        self.V('  SelectTreeItem "%s"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n'
               '  FarfieldPlot.SetScaleLinear True\n  Dim t As Double, p As Double, k As Integer\n'
               '  For t = 0 To 90 Step 5\n    For p = 0 To 355 Step 5\n'
               '      FarfieldPlot.AddListEvaluationPoint t, p, 0, "spherical", "frequency", %g\n'
               '    Next p\n  Next t\n'
               '  For k = 0 To 7\n    For t = 0 To 90 Step 1\n'
               '      FarfieldPlot.AddListEvaluationPoint t, k*45, 0, "spherical", "frequency", %g\n'
               '    Next t\n  Next k\n'
               '  FarfieldPlot.CalculateList ""\n  Dim a, b, c, e, pt, pp, i As Long, h As Integer\n'
               '  a = FarfieldPlot.GetList("Spherical linear theta re")\n'
               '  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
               '  c = FarfieldPlot.GetList("Spherical linear phi re")\n'
               '  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
               '  pt = FarfieldPlot.GetList("Point_T")\n  pp = FarfieldPlot.GetList("Point_P")\n'
               '  h = FreeFile\n  Open "%s" For Output As #h\n'
               '  For i = 0 To UBound(a)\n'
               '    Print #h, pt(i) & " " & pp(i) & " " & a(i) & " " & b(i) & " " & c(i) & " " & e(i)\n'
               '  Next i\n  Close #h\n'
               '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
               '  FarfieldPlot.SetScaleLinear True\n  Dim g As Double, te As Double, re As Double\n'
               '  g = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")\n'
               '  te = -1\n  re = -1\n  On Error Resume Next\n  FarfieldPlot.Plot\n'
               '  te = FarfieldPlot.GetTotalEfficiency\n  re = FarfieldPlot.GetRadiationEfficiency\n'
               '  On Error GoTo 0\n'
               '  h = FreeFile\n  Open "%s" For Output As #h\n  Print #h, g & " " & te & " " & re\n  Close #h'
               % (tree, f, f, fn, cf))
        arr = np.array([[float(x.replace(",", ".")) for x in ln.split()] for ln in open(fn) if ln.strip()])
        assert len(arr) == len(PTS), "число точек %d != %d" % (len(arr), len(PTS))
        assert np.allclose(arr[:, 0], TH) and np.allclose(arr[:, 1] % 360, PH % 360), "порядок точек"
        Et = arr[:, 2] + 1j * arr[:, 3]
        Ep = arr[:, 4] + 1j * arr[:, 5]
        g, te, re = [float(x.replace(",", ".")) for x in open(cf).read().split()]
        e2 = abs(Et[0]) ** 2 + abs(Ep[0]) ** 2
        out = dict(Et=Et, Ep=Ep, cal=g / e2, eff_tot=te, eff_rad=re)
        if circ_check:
            out["circ"] = self.circ_check(f)
        return out

    def circ_check(self, f):
        """Сверка знака: собственные круговые компоненты CST (left/right, axialratio) в нескольких точках."""
        fn = self.path.with_name(self.path.stem + "_circ.txt")
        pts = [(0, 0), (30, 0), (30, 90), (45, 45), (45, 200)]
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g'
                        % (t, p, f) for t, p in pts)
        names = ["Spherical circular left abs", "Spherical circular right abs",
                 "Spherical circular axialratio", "Spherical linear theta re", "Spherical linear theta im",
                 "Spherical linear phi re", "Spherical linear phi im"]
        code = ('  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n'
                '  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.SetPolarizationType "Circular"\n%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim v, i As Long, h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  On Error Resume Next\n' % (f, add, fn))
        for n in names:
            code += ('  Err.Clear\n  v = FarfieldPlot.GetList("%s")\n'
                     '  If Err.Number = 0 Then\n    Print #h, "%s";\n'
                     '    For i = 0 To UBound(v)\n      Print #h, " " & v(i);\n    Next i\n    Print #h, ""\n'
                     '  Else\n    Print #h, "%s ERR " & Err.Description\n  End If\n' % (n, n.replace(" ", "_"), n.replace(" ", "_")))
        code += '  Close #h'
        self.V(code)
        res = {}
        for ln in open(fn, errors="replace"):
            w = ln.split()
            if len(w) > 1 and w[1] != "ERR":
                res[w[0]] = [float(x.replace(",", ".")) for x in w[1:]]
            elif w:
                res[w[0]] = "ERR"
        res["points"] = pts
        return res


# ------------------------------------------------------------------ метрики
def cp_parts(Et, Ep):
    ER = (Et + 1j * Ep) / np.sqrt(2)
    EL = (Et - 1j * Ep) / np.sqrt(2)
    return ER, EL


def ellipticity(Et, Ep):
    """Знаковая эллиптичность r = (|E_R|-|E_L|)/(|E_R|+|E_L|): >0 - правая."""
    ER, EL = cp_parts(Et, Ep)
    a, b = np.abs(ER), np.abs(EL)
    return (a - b) / (a + b + 1e-300)


def beamwidth(gdb, th, ph, phi0):
    """Ширина по -3 дБ в сечении phi0 (theta -90..90 = phi0+180 слева)."""
    m1 = (ph == phi0) & (np.arange(len(th)) >= NG)
    m2 = (ph == (phi0 + 180) % 360) & (np.arange(len(th)) >= NG)
    t1, g1 = th[m1], gdb[m1]
    t2, g2 = th[m2], gdb[m2]
    tt = np.concatenate([-t2[::-1], t1[1:]])
    gg = np.concatenate([g2[::-1], g1[1:]])
    k = int(np.argmax(gg))
    lvl = gg[k] - 3.0
    left = right = None
    for i in range(k, len(tt) - 1):
        if gg[i + 1] < lvl:
            right = tt[i] + (gg[i] - lvl) / (gg[i] - gg[i + 1]) * (tt[i + 1] - tt[i])
            break
    for i in range(k, 0, -1):
        if gg[i - 1] < lvl:
            left = tt[i] - (gg[i] - lvl) / (gg[i] - gg[i - 1]) * (tt[i] - tt[i - 1])
            break
    if left is None or right is None:
        return None, float(tt[k])
    return float(right - left), float(tt[k])


def harmonics(Et, Ep, t):
    """Гармоники E_L/E_R по phi на кольце theta=t: n0 - разница E/H-плоскостей, n+1 - излучение m=0
    (вертикальные токи: штырь, монопольный режим), n+2 - ошибка КП по нормали."""
    ER, EL = cp_parts(Et, Ep)
    m = (np.arange(len(TH)) < NG) & (TH == t)
    q, pp = EL[m] / ER[m], np.radians(PH[m])
    return [float(abs((q * np.exp(-1j * n * pp)).mean())) for n in (0, 1, 2)]


def metrics(f, s11, ffs, cone=45.0):
    """ffs: {freq: dict(Et, Ep, cal, ...)}. Все числа отчёта."""
    band = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
    g = np.abs(s11)
    vswr = (1 + g) / (1 - g)
    out = dict(vswr_max=float(vswr[band].max()), f_vswr_max=float(f[band][np.argmax(vswr[band])]),
               s11_max_db=float(20 * np.log10(g[band].max())))
    # полоса КСВН <= 1.4 вокруг 2.45
    ok = vswr <= 1.4
    i0 = int(np.argmin(abs(f - 2.45)))
    if ok[i0]:
        lo = i0
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        hi = i0
        while hi < len(f) - 1 and ok[hi + 1]:
            hi += 1
        out["vswr14_band"] = [float(f[lo]), float(f[hi])]
    ell, ellb, gr, bw, worst, harm, ellx = {}, {}, {}, {}, {}, {}, {}
    rmin, wdir = 9, None
    for fq, d in sorted(ffs.items()):
        r = ellipticity(d["Et"], d["Ep"])
        harm["%g" % fq] = [round(x, 3) for x in harmonics(d["Et"], d["Ep"], 45)]
        if not any(abs(fq - q) < 1e-9 for q in FF_FREQS):   # вне полосы - только справочно
            cm = (np.arange(len(TH)) < NG) & (TH <= cone + 1e-9)
            ellx["%g" % fq] = [round(float(r[0]), 3), round(float(np.where(cm, r, 9).min()), 3)]
            continue
        cm = (np.arange(len(TH)) < NG) & (TH <= cone + 1e-9)
        k = int(np.argmin(np.where(cm, r, 9)))
        ell["%g" % fq] = float(r[k])
        worst["%g" % fq] = [float(TH[k]), float(PH[k])]
        ellb["%g" % fq] = float(r[0])
        ER, EL = cp_parts(d["Et"], d["Ep"])
        GR = d["cal"] * np.abs(ER) ** 2
        gdb = 10 * np.log10(GR + 1e-30)
        gr["%g" % fq] = float(gdb[0])
        bw["%g" % fq] = {str(p0): beamwidth(gdb, TH, PH, p0)[0] for p0 in (0, 45, 90, 135)}
        if r[k] < rmin:
            rmin, wdir = float(r[k]), "f=%g GHz theta=%g phi=%g" % (fq, TH[k], PH[k])
    out.update(ellipticity_min=rmin, worst_direction=wdir, ellipticity_by_freq=ell,
               ellipticity_broadside_by_freq=ellb, gain_rhcp_dbi_broadside=gr, beamwidth_deg=bw,
               worst_by_freq=worst, harm45_n0_n1_n2=harm, extra_bs_cone=ellx,
               ar_db_max=float(20 * np.log10((1 + abs(rmin)) / max(abs(rmin), 1e-9))) if rmin > 0 else None)
    return out


def cost(m):
    """Цель: КСВН <= 1.30 и эллиптичность >= 0.75 (запас к 1.4 / 0.7) - минимакс + сумма."""
    pv = (m["vswr_max"] - 1.30) / 0.05
    pr = (0.75 - m["ellipticity_min"]) / 0.05
    return max(pv, pr) + 0.2 * (max(pv, 0) + max(pr, 0))


def evaluate(S, P, mesh="coarse", name=None, circ=False, save_ff=None, log=print):
    """Один расчёт: решение, S11, дальняя зона на всех частотах, метрики."""
    t = S.solve(P, mesh, name)
    f, s = S.s11()
    ffs = {}
    for fq in FF_FREQS + EXTRA:
        ffs[fq] = S.farfield(fq, circ_check=(circ and abs(fq - 2.45) < 1e-9))
    m = metrics(f, s, ffs)
    m["t_solve_s"] = round(t, 1)
    m["eff_tot_2.45"] = ffs[2.45]["eff_tot"]
    m["eff_rad_2.45"] = ffs[2.45]["eff_rad"]
    if circ:
        m["circ_check"] = ffs[2.45].get("circ")
    if save_ff:
        fl = sorted(ffs)
        np.savez(save_ff, f=f, s11=s, freqs=np.array(fl), theta=TH, phi=PH, ngrid=NG,
                 Et=np.array([ffs[q]["Et"] for q in fl]), Ep=np.array([ffs[q]["Ep"] for q in fl]),
                 cal=np.array([ffs[q]["cal"] for q in fl]), params=json.dumps(dict(BASE, **P)))
    return m, f, s, ffs


def short(m):
    return ("КСВН %.3f  эллипт. %.3f (%s)  bs %s  вне %s  G %s  BW %s  %.0f с" %
            (m["vswr_max"], m["ellipticity_min"], m["worst_direction"],
             " ".join("%.2f" % v for v in m["ellipticity_broadside_by_freq"].values()),
             " ".join("%s:%.2f/%.2f" % (k, *v) for k, v in m["extra_bs_cone"].items()),
             "%.1f" % m["gain_rhcp_dbi_broadside"]["2.45"],
             "/".join("%s" % (("%.0f" % v) if v else "-") for v in m["beamwidth_deg"]["2.45"].values()),
             m["t_solve_s"]))
