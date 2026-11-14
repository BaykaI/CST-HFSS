# -*- coding: utf-8 -*-
"""Патч круговой поляризации 2,4-2,5 ГГц с ЁМКОСТНЫМ питанием зондом (ветка capfeed).

Конструкция (всё параметрически, геометрия только через History List):
  - металлическая земля Lg x Lg (толщина t_g), z = -t_g..0;
  - воздушный зазор h (стойки-проставки не моделируются);
  - плата FR4 Lb x Lb толщиной t_b, z = h..h+t_b; на верхней стороне - квадратный патч a x a
    со срезанными углами (катет c) на одной диагонали; медь t_cu;
  - питание: коаксиал SMA (жила 1,27 мм, PTFE 4,1 мм) снизу сквозь землю в точке (x_f, 0);
    жила продолжается штырём радиуса r_p вверх и заканчивается диском радиуса r_d, напечатанным
    на НИЖНЕЙ стороне платы (g_d = 0) или висящим в воздухе на g_d ниже платы.
    Ёмкость диск-патч (через FR4) компенсирует индуктивность длинного зонда.
  - sense = +1 -> срезаны углы (+a/2,-a/2) и (-a/2,+a/2) при питании на +x: правая КП (RHCP) в +z;
    sense = -1 -> зеркало по y (срезы на другой диагонали): левая КП. Больше ничего менять не надо.
Порт - волноводный на торце коаксиала на границе Zmin ("open").

Режимы (запуск встроенным Python CST, лог - в stdout):
  capfeed.py one   <метка> [k=v ...]                  - один расчёт, метрики
  capfeed.py sweep <метка> var=v1,v2,.. [k=v ...]      - перебор одного параметра
  capfeed.py opt   <метка> X=a,c,x_f,r_d [maxfev=40] [k=v ...] - Нелдер-Мид
  capfeed.py final <метка> mesh=std|fine [k=v ...]     - полная выгрузка ДН (npz + json)
"""
import atexit
import glob
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

import cst.interface as ci
import cst.results as cr

W = Path(r"C:\WORK\patch24\capfeed")
FREQS = [2.4, 2.425, 2.45, 2.475, 2.5]
F_LO, F_HI = 2.4, 2.5

# ----------------------------------------------------------------- параметры по умолчанию
BASE = dict(
    # земля и коаксиал SMA (50 Ом по заданию: жила 1,27, PTFE 4,1)
    Lg=100.0, t_g=1.0, r_i=0.635, r_o=2.05, t_sh=0.5, L_cx=20.0,
    # воздушный зазор, плата FR4
    h=11.0, t_b=0.8, Lb=100.0, t_cu=0.035, eps_fr4=4.4, tand_fr4=0.02,
    # патч со срезанными углами
    a=45.0, c=12.0, sense=1.0,
    # ёмкостное питание: смещение, радиус штыря, радиус диска, воздушный зазор диск-плата
    x_f=12.0, r_p=0.635, r_d=3.0, g_d=0.0,
    # металлическая стойка патч-земля (гасит монопольное излучение зонда); r_s = 0 - нет стойки
    # (наличие стойки задаётся при постройке, в переборе r_s > 0 менять можно, 0 <-> >0 - нет)
    r_s=0.0, x_s=0.0,
    # вариант ufeed=1: СИММЕТРИРОВАННАЯ П-петля вместо диска (гасит монопольную составляющую m=0):
    # штырь вверх в x_f до z_w, перемычка длиной L_u (ширина w_u, толщина t_u) к x_f-L_u,
    # обратная ножка вниз к диску r_g, висящему на зазоре g_r над землёй (последовательная ёмкость)
    ufeed=0.0, z_w=6.0, L_u=22.0, w_u=2.0, t_u=0.5, r_g=2.0, g_r=0.5,
    # последовательный конденсатор у основания ножки питания (при ufeed=1 и r_c>0): две площадки
    # радиуса r_c на круглой шайбе FR4 толщиной t_c, нижняя на высоте z1 над землёй
    r_c=0.0, z1=1.0, t_c=0.8,
    # форма земли и платы: gshape = 0 - квадрат Lg x Lg, 1 - диск диаметра Lg (плата - квадрат Lb x Lb)
    gshape=0.0,
    # диапазон расчёта, ГГц
    f_min=1.9, f_max=3.0,
)

# уровни сетки (TD, hex/PBA): число ячеек на длину волны и на ребро габарита
MESH = {"coarse": (15, 15), "std": (20, 20), "fine": (32, 40)}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def clean_lok():
    """Удалить *.lok только в своей папке (после сбоев они вешают open)."""
    for f in glob.glob(str(W / "**" / "*.lok"), recursive=True):
        try:
            os.remove(f)
        except OSError:
            pass


# ----------------------------------------------------------------- геометрия (VBA для истории)
def cyl(name, r_out, r_in, z1, z2, xc="x_f", yc="0", mat="PEC"):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n'
            '.OuterRadius "%s"\n.InnerRadius "%s"\n.Axis "z"\n.Zrange "%s", "%s"\n'
            '.Xcenter "%s"\n.Ycenter "%s"\n.Segments "0"\n.Create\nEnd With\n'
            % (name, mat, r_out, r_in, z1, z2, xc, yc))


def brick(name, x1, x2, y1, y2, z1, z2, mat="PEC"):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n'
            % (name, mat, x1, x2, y1, y2, z1, z2))


def mesh_vba(level):
    nw, nb = MESH[level]
    return ('With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
            'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
            '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
            '.Set "WavelengthRefinementSameAsNear", "1"\n'
            '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\nEnd With\n' % (nw, nw, nb))


def build(prj, P, level):
    """Построить модель с нуля в пустом проекте MWS."""
    V = lambda c, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
    V("\n".join('  StoreParameter "%s", "%.6g"' % (k, v) for k, v in P.items()))
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\nEnd With')
    H("materials",
      'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps_fr4"\n.Mue "1"\n'
      '.TanD "tand_fr4"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.2", "0.6", "0.2"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n'
      '.TanD "0.0002"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.9", "0.9", "0.9"\n.Create\nEnd With')
    # земля с отверстием под коаксиал
    gnd = (cyl("Gnd", "Lg/2", "0", "-t_g", "0", xc="0") if P.get("gshape", 0) > 0 else
           brick("Gnd", "-Lg/2", "Lg/2", "-Lg/2", "Lg/2", "-t_g", "0"))
    H("ground", gnd +
      cyl("GndHole", "r_o", "0", "-t_g", "0") + 'Solid.Subtract "ant:Gnd", "ant:GndHole"')
    # коаксиал: PTFE до верхней грани земли, оплётка ниже земли, жила до z=0
    H("coax", cyl("Diel", "r_o", "r_i", "-L_cx", "0", mat="PTFE") +
      cyl("Shield", "r_o+t_sh", "r_o", "-L_cx", "-t_g") +
      cyl("Pin", "r_i", "0", "-L_cx", "0"))
    if P.get("ufeed", 0) > 0:
        # П-петля: ножка питания, перемычка, обратная ножка, диск-конденсатор над землёй
        if P.get("r_c", 0) > 0:
            zc = "(z1+2*t_cu+t_c)"
            H("feedcap", cyl("Probe0", "r_p", "0", "0", "z1") +
              cyl("C1", "r_c", "0", "z1", "z1+t_cu") +
              cyl("Wafer", "r_c+0.5", "0", "z1+t_cu", "z1+t_cu+t_c", mat="FR4") +
              cyl("C2", "r_c", "0", "z1+t_cu+t_c", zc))
            leg0 = zc
        else:
            leg0 = "0"
        H("loop", cyl("Probe", "r_p", "0", leg0, "z_w-t_u") +
          brick("Bridge", "x_f-L_u-w_u/2", "x_f+w_u/2", "-w_u/2", "w_u/2", "z_w-t_u", "z_w") +
          cyl("Ret", "r_p", "0", "g_r+t_u", "z_w-t_u", xc="x_f-L_u") +
          cyl("RDisc", "r_g", "0", "g_r", "g_r+t_u", xc="x_f-L_u"))
    else:
        # штырь и диск связи (диск под платой; g_d - воздушный зазор диск-плата)
        H("probe", cyl("Probe", "r_p", "0", "0", "h-g_d-t_cu") +
          cyl("Disc", "r_d", "0", "h-g_d-t_cu", "h-g_d"))
    H("board", brick("Board", "-Lb/2", "Lb/2", "-Lb/2", "Lb/2", "h", "h+t_b", mat="FR4"))
    if P.get("r_s", 0) > 0:
        # стойка сквозь плату: от земли до нижней грани меди патча; из платы вырезается (Insert)
        H("post", cyl("Post", "r_s", "0", "0", "h+t_b", xc="x_s") + 'Solid.Insert "ant:Board", "ant:Post"')
    # патч: квадрат a со срезами c; y умножен на sense -> зеркало RHCP/LHCP одним параметром
    H("patch", 'With Extrude\n.Reset\n.Name "Patch"\n.Component "ant"\n.Material "PEC"\n'
               '.Mode "Pointlist"\n.Height "t_cu"\n.Twist "0.0"\n.Taper "0.0"\n'
               '.Origin "0.0", "0.0", "h+t_b"\n.Uvector "1.0", "0.0", "0.0"\n.Vvector "0.0", "1.0", "0.0"\n'
               '.Point "-a/2", "-sense*a/2"\n'
               '.LineTo "a/2-c", "-sense*a/2"\n'
               '.LineTo "a/2", "sense*(-a/2+c)"\n'
               '.LineTo "a/2", "sense*a/2"\n'
               '.LineTo "-a/2+c", "sense*a/2"\n'
               '.LineTo "-a/2", "sense*(a/2-c)"\n'
               '.Create\nEnd With')
    H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
                    '.Ymin "expanded open"\n.Ymax "expanded open"\n'
                    '.Zmin "open"\n.Zmax "expanded open"\n'
                    '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n'
              '.AdjustPolarization "False"\n.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n'
              '.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "True"\n'
              '.ClipPickedPortToBound "False"\n'
              '.Xrange "x_f-r_o-t_sh", "x_f+r_o+t_sh"\n.Yrange "-r_o-t_sh", "r_o+t_sh"\n'
              '.Zrange "-L_cx", "-L_cx"\n.Create\nEnd With')
    H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
    H("farfields", "\n".join(
        'With Monitor\n.Reset\n.Name "farfield (f=%s)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
        '.MonitorValue "%s"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With'
        % (f, f) for f in FREQS))
    H("mesh settings", mesh_vba(level))
    V('  ChangeSolverType "HF Time Domain"\n'
      '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "1"\n    .StimulationMode "All"\n'
      '    .SteadyStateLimit "-40"\n    .MeshAdaption "False"\n    .SParaSymmetry "False"\n  End With')


# ----------------------------------------------------------------- сессия CST
class Session:
    def __init__(self, tag, P, level="std"):
        clean_lok()
        self.tag, self.level = tag, level
        self.path = W / "work" / (tag + ".cst")
        self.path.parent.mkdir(exist_ok=True)
        self.tmp = W / "work" / (tag + "_tmp")
        self.tmp.mkdir(exist_ok=True)
        self.de = ci.DesignEnvironment()
        self.pid = self.de.pid()
        (W / "work" / (tag + ".pid")).write_text(str(self.pid))
        atexit.register(self.close)
        self.de.set_quiet_mode(True)
        log("CST pid", self.pid)
        self.prj = self.de.new_mws()
        self.prj.save(str(self.path), allow_overwrite=True)
        self.P = dict(BASE)
        self.P.update(P)
        build(self.prj, self.P, level)
        self.prj.save()

    def V(self, code, t=900):
        return self.prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

    def close(self):
        try:
            if self.de.is_connected():
                self.de.close()
        except Exception:
            pass

    def kill(self):
        """Убить ТОЛЬКО свой экземпляр по pid (при зависании)."""
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.pid)], capture_output=True)

    def solve(self, P):
        """Полный набор параметров -> перестроение -> сетка -> решатель."""
        self.P = dict(BASE)
        self.P.update(P)
        t0 = time.time()
        fn = self.tmp / "solve.txt"
        if fn.exists():
            fn.unlink()
        try:
            self.V("\n".join('  StoreParameter "%s", "%.6g"' % (k, v) for k, v in self.P.items()) +
                   '\n  RebuildOnParametricChange False, False\n' + mesh_vba(self.level).replace("\n", "\n  ") +
                   '\n  Dim ok As Boolean\n  ok = Solver.Start\n'
                   '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
                   '  Print #h, "ok=" & ok\n  Close #h' % fn, 5400)
        except Exception as e:
            log("  СБОЙ перестроения/решателя:", str(e).strip().splitlines()[-1][:150])
            return False
        self.prj.save()
        ok = fn.exists() and "True" in fn.read_text(errors="replace")
        log("  решено за %.1f мин (ok=%s)" % ((time.time() - t0) / 60, ok))
        return ok

    def s11(self):
        m3 = cr.ProjectFile(str(self.path), allow_interactive=True).get_3d()
        tp = "1D Results\\S-Parameters\\S1,1"
        it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
        f = np.array(it.get_xdata(), float)
        s = np.array(it.get_ydata(), complex)
        zp = None
        for n in m3.get_tree_items():
            if "Line Impedance" in n or "Impedance" in n and "Port" in n:
                try:
                    ii = m3.get_result_item(n, run_id=max(m3.get_run_ids(n)))
                    y = np.array(ii.get_ydata())
                    zp = float(np.real(y).mean())
                    break
                except Exception:
                    pass
        return f, s, zp

    def export_ff(self, pts, fq, name):
        """Комплексные E_theta, E_phi в точках pts=[(theta, phi)] на частоте fq."""
        fn = self.tmp / (name + ".txt")
        if fn.exists():
            fn.unlink()
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g'
                        % (t, p, fq) for t, p in pts)
        self.V('  If Not SelectTreeItem("Farfields\\farfield (f=%g) [1]") Then Exit Sub\n'
               '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n%s\n'
               '  FarfieldPlot.CalculateList ""\n'
               '  Dim a, b, c, e, i As Long, h As Integer\n'
               '  a = FarfieldPlot.GetList("Spherical linear theta re")\n'
               '  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
               '  c = FarfieldPlot.GetList("Spherical linear phi re")\n'
               '  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
               '  h = FreeFile\n  Open "%s" For Output As #h\n'
               '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i)\n  Next i\n'
               '  Close #h' % (fq, add, fn), 1800)
        arr = np.array([[float(x.replace(",", ".")) for x in ln.split()] for ln in open(fn) if ln.strip()])
        return arr[:, 0] + 1j * arr[:, 1], arr[:, 2] + 1j * arr[:, 3]

    def ff_scalars(self, fq, extra=False):
        """Реализованное усиление в зените (лин.), КПД; при extra - круговые компоненты CST."""
        fn = self.tmp / ("cal%g.txt" % fq)
        if fn.exists():
            fn.unlink()
        more = ""
        if extra:
            names = ["spherical circular right abs", "spherical circular left abs",
                     "spherical circular right re", "spherical circular right im",
                     "spherical circular left re", "spherical circular left im",
                     "spherical linear theta re", "spherical linear theta im",
                     "spherical linear phi re", "spherical linear phi im",
                     "spherical axial ratio", "spherical axial ratio abs", "axial ratio"]
            more = "\n".join('  v = -999\n  v = FarfieldPlot.CalculatePoint(0, 0, "%s", "")\n'
                             '  Print #h, "%s=" & v' % (n, n) for n in names)
            more = ('  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n'
                    + more)
        self.V('  If Not SelectTreeItem("Farfields\\farfield (f=%g) [1]") Then Exit Sub\n'
               '  Dim g As Double, v As Double, h As Integer\n'
               '  h = FreeFile\n  Open "%s" For Output As #h\n'
               '  On Error Resume Next\n'
               '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
               '  g = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")\n'
               '  Print #h, "rgain=" & g\n'
               '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n'
               '  v = -999\n  v = FarfieldPlot.GetTotalEfficiency\n  Print #h, "toteff=" & v\n'
               '  v = -999\n  v = FarfieldPlot.GetRadiationEfficiency\n  Print #h, "radeff=" & v\n'
               '%s\n  Close #h' % (fq, fn, more), 900)
        out = {}
        for ln in open(fn, errors="replace"):
            if "=" in ln:
                k, v = ln.strip().split("=", 1)
                try:
                    out[k] = float(v.replace(",", "."))
                except ValueError:
                    out[k] = v
        return out


# ----------------------------------------------------------------- метрики
def pts_grid(fine):
    if fine:
        g = [(t, p) for t in np.arange(0, 90.01, 2.5) for p in range(0, 360, 5)]
        cuts = [(t, p) for p in range(0, 360, 45) for t in range(0, 91, 1)]
    else:
        g = [(t, p) for t in range(0, 51, 5) for p in range(0, 360, 15)]
        cuts = [(t, p) for p in (0, 45, 90, 135, 180, 225, 270, 315) for t in range(0, 91, 2)]
    return g, cuts


def circ(Et, Ep):
    """Круговые компоненты при e^{+jwt}: E_R = (Et + jEp)/sqrt2, E_L = (Et - jEp)/sqrt2."""
    ER = (Et + 1j * Ep) / np.sqrt(2)
    EL = (Et - 1j * Ep) / np.sqrt(2)
    return ER, EL


def ellip(Et, Ep):
    ER, EL = circ(Et, Ep)
    a, b = np.abs(ER), np.abs(EL)
    return (a - b) / (a + b + 1e-300)


def hpbw(ang, gdb):
    """Ширина по -3 дБ от максимума (ang по возрастанию, градусы)."""
    k = int(np.argmax(gdb))
    lvl = gdb[k] - 3.0
    lo = hi = None
    for i in range(k, 0, -1):
        if gdb[i - 1] < lvl <= gdb[i]:
            lo = ang[i - 1] + (lvl - gdb[i - 1]) / (gdb[i] - gdb[i - 1]) * (ang[i] - ang[i - 1])
            break
    for i in range(k, len(ang) - 1):
        if gdb[i + 1] < lvl <= gdb[i]:
            hi = ang[i] + (gdb[i] - lvl) / (gdb[i] - gdb[i + 1]) * (ang[i + 1] - ang[i])
            break
    if lo is None or hi is None:
        return float("nan")
    return float(hi - lo)


def vswr_of(s):
    g = np.abs(s)
    return (1 + g) / (1 - g)


def evaluate(S, P, fine=False, cp_check=False):
    """Расчёт + все метрики. Возвращает dict."""
    ok = S.solve(P)
    if not ok:
        return None
    f, s, zp = S.s11()
    zref = zp if zp else 48.52
    zin = zref * (1 + s) / (1 - s)
    s50 = (zin - 50) / (zin + 50)
    band = (f >= F_LO - 1e-9) & (f <= F_HI + 1e-9)
    wide = (f >= F_LO - 0.01) & (f <= F_HI + 0.01)
    vs_p = vswr_of(s[band]).max()
    vs_50 = vswr_of(s50[band]).max()
    R = dict(vswr_port=float(vs_p), vswr_50=float(vs_50), zport=zref,
             vswr_max=float(max(vs_p, vs_50)), vswr_wide=float(max(vswr_of(s[wide]).max(), vswr_of(s50[wide]).max())))
    # резонанс: минимум |S11| в полосе расчёта
    k = int(np.argmin(np.abs(s)))
    R["f_s11min"] = float(f[k])
    R["s11min_db"] = float(20 * np.log10(abs(s[k])))
    # полоса КСВН<=1.4 вокруг 2.45
    v = np.maximum(vswr_of(s), vswr_of(s50))
    ok14 = v <= 1.4
    k0 = int(np.argmin(np.abs(f - 2.45)))
    if ok14[k0]:
        i = k0
        while i > 0 and ok14[i - 1]:
            i -= 1
        j = k0
        while j < len(f) - 1 and ok14[j + 1]:
            j += 1
        R["bw14"] = [float(f[i]), float(f[j])]
    else:
        R["bw14"] = None
    g, cuts = pts_grid(fine)
    pts = g + cuts
    th = np.array([t for t, _ in pts], float)
    ph = np.array([p for _, p in pts], float)
    ng = len(g)
    R["ff"] = {}
    ffdata = {}
    for fq in FREQS:
        Et, Ep = S.export_ff(pts, fq, "ff%g" % fq)
        sc = S.ff_scalars(fq, extra=cp_check and abs(fq - 2.45) < 1e-6)
        k0 = pts.index((0, 0))
        cal = sc.get("rgain", float("nan")) / (abs(Et[k0]) ** 2 + abs(Ep[k0]) ** 2)
        ER, EL = circ(Et, Ep)
        r = ellip(Et, Ep)
        grhcp = cal * np.abs(ER) ** 2
        cone = (th[:ng] <= 45.0 + 1e-9)
        rc = r[:ng][cone]
        kk = int(np.argmin(rc))
        d = dict(r_min=float(rc.min()), r_bs=float(r[k0]),
                 worst=(float(th[:ng][cone][kk]), float(ph[:ng][cone][kk])),
                 g_rhcp_bs_dbi=float(10 * np.log10(grhcp[k0])),
                 g_lhcp_bs_dbi=float(10 * np.log10(cal * abs(EL[k0]) ** 2 + 1e-30)),
                 toteff=sc.get("toteff"), radeff=sc.get("radeff"))
        # сечения phi0/phi0+180 -> угол от -90 до 90
        bw = {}
        for p0 in (0, 45, 90, 135):
            a1 = [(i, t) for i, (t, p) in enumerate(pts) if i >= ng and p == p0]
            a2 = [(i, t) for i, (t, p) in enumerate(pts) if i >= ng and p == p0 + 180]
            ang = np.array([-t for _, t in a2[::-1]] + [t for _, t in a1[1:]], float)
            idx = [i for i, _ in a2[::-1]] + [i for i, _ in a1[1:]]
            gd = 10 * np.log10(grhcp[idx] + 1e-30)
            bw[p0] = hpbw(ang, gd)
        d["hpbw"] = bw
        # азимутальная гармоника m=0 поля E_theta на theta=45 (монопольное излучение зонда) / |E_R(0)|
        i45 = [i for i in range(ng) if abs(th[i] - 45) < 1e-6]
        pp = np.radians(ph[i45])
        d["m0_45"] = float(abs(np.mean(Et[i45])) / abs(ER[k0]))
        d["mm1L_45"] = float(abs(np.mean(EL[i45] * np.exp(1j * pp))) / abs(ER[k0]))
        if cp_check and abs(fq - 2.45) < 1e-6:
            d["cst_point"] = sc
            d["py_bs"] = dict(ER_abs=float(abs(ER[k0])), EL_abs=float(abs(EL[k0])),
                              Et=[float(Et[k0].real), float(Et[k0].imag)],
                              Ep=[float(Ep[k0].real), float(Ep[k0].imag)])
        R["ff"]["%g" % fq] = d
        ffdata["%g" % fq] = (Et, Ep, cal)
    R["r_min"] = float(min(R["ff"][k]["r_min"] for k in R["ff"]))
    R["hpbw_min"] = float(np.nanmin([min(R["ff"][k]["hpbw"][0], R["ff"][k]["hpbw"][90]) for k in R["ff"]]))
    R["_raw"] = dict(f=f, s=s, s50=s50, th=th, ph=ph, ng=ng, ff=ffdata)
    return R


def cost_of(R):
    if R is None:
        return 99.0
    g1 = (R["vswr_max"] - 1.30) / 0.10
    g2 = (0.75 - R["r_min"]) / 0.10
    return float(max(g1, 0) + max(g2, 0) + 0.05 * (g1 + g2))


def brief(R):
    if R is None:
        return "СБОЙ"
    rs = " ".join("%.3f" % R["ff"][k]["r_min"] for k in R["ff"])
    bs = " ".join("%.2f" % R["ff"][k]["r_bs"] for k in R["ff"])
    bw = R["ff"]["2.45"]["hpbw"]
    return ("КСВН %.3f (порт %.3f / 50 Ом %.3f), |S11|min %.1f дБ @ %.3f; r_min %.3f [%s] (зенит %s); "
            "G_R %.2f дБи; ДН 0/90 %.0f/%.0f; m0 %.3f" %
            (R["vswr_max"], R["vswr_port"], R["vswr_50"], R["s11min_db"], R["f_s11min"], R["r_min"], rs, bs,
             R["ff"]["2.45"]["g_rhcp_bs_dbi"], bw[0], bw[90], R["ff"]["2.45"]["m0_45"]))


def clean(R):
    return {k: v for k, v in R.items() if not k.startswith("_")} if R else None


def save_npz(R, fn):
    raw = R["_raw"]
    d = dict(f=raw["f"], s11=raw["s"], s11_50=raw["s50"], theta=raw["th"], phi=raw["ph"], n_grid=raw["ng"],
             freqs=np.array(FREQS))
    for k, (Et, Ep, cal) in raw["ff"].items():
        d["Et_" + k] = Et
        d["Ep_" + k] = Ep
        d["cal_" + k] = cal
    np.savez(fn, **d)


# ----------------------------------------------------------------- режимы
def parse(argv):
    O = {}
    for a in argv:
        k, v = a.split("=", 1)
        O[k] = v
    return O


def main():
    mode, tag = sys.argv[1], sys.argv[2]
    O = parse(sys.argv[3:])
    level = O.pop("mesh", "std")
    var = O.pop("var", None)
    X = O.pop("X", None)
    maxfev = int(O.pop("maxfev", 40))
    start = O.pop("start", None)
    P = {k: float(v) for k, v in O.items() if k in BASE}
    if start:  # стартовая точка из json предыдущего прогона (лучшее)
        js = json.loads(Path(start).read_text(encoding="utf-8"))
        P0 = js.get("best", js).get("params", {})
        P0.update(P)
        P = {k: float(v) for k, v in P0.items() if k in BASE}
    S = Session(tag, P, level)
    out = W / "out"
    out.mkdir(exist_ok=True)
    hist = []

    def run(Pv, fine=False, cp=False):
        t0 = time.time()
        R = evaluate(S, Pv, fine=fine, cp_check=cp)
        c = cost_of(R)
        hist.append(dict(params={k: Pv.get(k, BASE[k]) for k in BASE}, cost=c, R=clean(R)))
        if R and not fine:
            (out / "runs").mkdir(exist_ok=True)
            save_npz(R, out / "runs" / ("%s_%03d.npz" % (tag, len(hist))))
        log("#%d %s -> %s | цель %.3f (%.1f мин)" %
            (len(hist), " ".join("%s=%.3f" % (k, v) for k, v in Pv.items() if BASE.get(k) != v),
             brief(R), c, (time.time() - t0) / 60))
        (out / (tag + ".json")).write_text(json.dumps(dict(mode=mode, level=level, hist=hist,
                                                           best=min(hist, key=lambda h: h["cost"])),
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
        return R, c

    if mode == "one":
        R, c = run(P, cp=True)
        if R:
            save_npz(R, out / (tag + ".npz"))
    elif mode == "sweep":
        # var=имя:v1,v2[;имя2:w1,w2] - полный перебор по сетке
        axes = [(s.split(":")[0], [float(x) for x in s.split(":")[1].split(",")]) for s in var.split(";")]
        import itertools
        for combo in itertools.product(*[v for _, v in axes]):
            Pv = dict(P)
            Pv.update({n: x for (n, _), x in zip(axes, combo)})
            run(Pv)
    elif mode == "list":
        # вар=файл.json со списком словарей параметров (поверх базовых из командной строки)
        for dv in json.loads(Path(var).read_text(encoding="utf-8")):
            Pv = dict(P)
            Pv.update({k: float(v) for k, v in dv.items()})
            run(Pv)
    elif mode == "opt":
        from scipy.optimize import minimize
        Xn = X.split(",")
        STEP = dict(a=1.0, c=1.0, x_f=1.5, r_d=0.5, h=1.0, g_d=0.3, r_p=0.2, Lg=5.0, Lb=5.0,
                    z_w=1.0, L_u=3.0, w_u=1.0, r_g=0.4, g_r=0.15, r_c=0.2)
        LO = dict(a=30, c=3, x_f=2, r_d=0.8, h=5, g_d=0, r_p=0.4, Lg=60, Lb=50,
                  z_w=2.0, L_u=6.0, w_u=1.3, r_g=0.8, g_r=0.1, r_c=0.8)
        HI = dict(a=60, c=20, x_f=22, r_d=8, h=16, g_d=3, r_p=1.4, Lg=100, Lb=100,
                  z_w=14.0, L_u=40.0, w_u=8.0, r_g=6.0, g_r=2.0, r_c=4.0)
        x0 = np.array([P.get(k, BASE[k]) for k in Xn])

        def fobj(x):
            x = np.clip(x, [LO[k] for k in Xn], [HI[k] for k in Xn])
            Pv = dict(BASE)
            Pv.update(P)
            Pv.update(dict(zip(Xn, [float(v) for v in x])))
            if Pv["r_p"] >= Pv["r_o"] - 0.3 or Pv["r_d"] < Pv["r_p"]:
                return 50.0
            if Pv.get("ufeed", 0) > 0 and (Pv["z_w"] > Pv["h"] - 0.5 or Pv["w_u"] < 2 * Pv["r_p"]
                                          or Pv["r_g"] < Pv["r_p"] or Pv["z_w"] < Pv["g_r"] + 2 * Pv["t_u"] + 1.0
                                          or Pv["x_f"] - Pv["L_u"] < -Pv["a"] / 2):
                return 50.0
            _, c = run(Pv)
            return c

        simplex = np.vstack([x0] + [x0 + np.eye(len(Xn))[i] * STEP[k] for i, k in enumerate(Xn)])
        minimize(fobj, x0, method="Nelder-Mead",
                 options=dict(maxfev=maxfev, xatol=0.05, fatol=0.02, initial_simplex=simplex))
    elif mode == "final":
        R, c = run(P, fine=True, cp=True)
        if R:
            save_npz(R, out / (tag + ".npz"))
    best = min(hist, key=lambda h: h["cost"])
    log("ЛУЧШЕЕ: цель %.3f" % best["cost"], json.dumps(best["params"]))
    S.prj.save()
    S.close()
    log("DONE")


if __name__ == "__main__":
    main()
