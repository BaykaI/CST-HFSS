# -*- coding: utf-8 -*-
"""Патч 2,4-2,5 ГГц с круговой поляризацией, ветка "slotted": квадратный патч на воздушном зазоре,
КП создаётся неравным крестообразным вырезом в центре патча (плечо вдоль x длиной sx, вдоль y - sy).
Питание - один коаксиальный ввод (SMA, PTFE) сквозь металлическую землю на диагонали патча; штырь
через воздух доходит до диска (rd > 0) на нижней стороне платы FR4 - ёмкостная связь с патчем сквозь
FR4 компенсирует индуктивность длинного штыря. direct=True - штырь пропаян прямо в патч.

Стек (z вверх, излучение в +z):
  z = -tg..0           металлическая земля Gx x Gy (PEC), отверстие под коаксиал;
  z < -tg              отрезок коаксиала Lcx (жила 1,27, PTFE 4,1 мм), на торце - волноводный порт;
  z = 0..ha            воздух (стойки не моделируются);
  z = ha..ha+tp        плата FR4 Wsub x Wsub, снизу диск связи rd, сверху патч L x Wp с вырезом.

ЛКП (зеркальный вариант): поменять местами sx <-> sy (или xf -> -xf). Все размеры - параметры CST.

Модуль: запуск своего экземпляра CST, построение, расчёт, выгрузка S11 и дальнего поля, метрики."""
import atexit
import shutil
import subprocess
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\patch24\slotted")
FREQS = [2.40, 2.425, 2.45, 2.475, 2.50]

# ---------------------------------------------------------------- параметры по умолчанию
P0 = dict(
    # земля и коаксиал
    Gx=100.0, Gy=100.0, tg=1.0,           # металлическая земля, мм
    ri=0.635, ro=2.05, tsh=0.5, Lcx=20.0,  # коаксиал SMA: жила 1,27, PTFE 4,1, оплётка, длина до порта
    # стек
    ha=8.0, tp=1.6, tc=0.035, Wsub=80.0,  # воздушный зазор, толщина FR4, медь, размер платы
    # патч и вырез
    L=46.0, Wp=46.0,                      # патч по x и по y
    sx=24.0, sy=12.0, ws=2.0,             # плечи креста (до поворота) вдоль x и вдоль y, ширина выреза
    rot=0.0,                              # поворот креста вокруг z, град
    # питание
    xf=7.0, yf=7.0, rd=4.0,               # точка питания (на диагонали), радиус диска связи
    epsfr4=4.4, tdfr4=0.02,
    f_min=1.9, f_max=3.0,
)


def log(*a):
    print(*a, flush=True)


class Cst:
    """Свой экземпляр CST (чужие не трогаем)."""

    def __init__(self, prj_path):
        import cst.interface as ci
        self.ci = ci
        self.prj_path = Path(prj_path)
        self.prj_path.parent.mkdir(parents=True, exist_ok=True)
        for p in self.prj_path.parent.glob("**/*.lok"):
            try:
                p.unlink()
            except Exception:
                pass
        self.de = ci.DesignEnvironment()
        self.de.set_quiet_mode(True)
        self.pid = self.de.pid()
        (self.prj_path.parent / ("cst_pid_%s.txt" % self.prj_path.stem)).write_text(str(self.pid))
        atexit.register(self.close)
        self.prj = None

    def close(self):
        try:
            if self.de.is_connected():
                self.de.close()
        except Exception:
            pass

    def kill(self):
        """Убить только свой экземпляр по pid (с проверкой командной строки на --quiet)."""
        try:
            out = subprocess.run(["powershell", "-NoProfile", "-Command",
                                  "(Get-CimInstance Win32_Process -Filter \"ProcessId=%d\").CommandLine" % self.pid],
                                 capture_output=True, text=True, timeout=60).stdout
            if "quiet" in out.lower():
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.pid)], capture_output=True, timeout=60)
        except Exception as e:
            log("kill:", e)

    def V(self, code, t=3600):
        return self.prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)


# ---------------------------------------------------------------- построение модели
def cyl(name, comp, mat, r_out, r_in, z1, z2, xc="xf", yc="yf"):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%s"\n'
            '.InnerRadius "%s"\n.Axis "z"\n.Zrange "%s", "%s"\n.Xcenter "%s"\n.Ycenter "%s"\n.Segments "0"\n'
            '.Create\nEnd With\n' % (name, comp, mat, r_out, r_in, z1, z2, xc, yc))


def brick(name, comp, mat, x1, x2, y1, y2, z1, z2):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Xrange "%s", "%s"\n'
            '.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n' % (name, comp, mat, x1, x2, y1, y2, z1, z2))


def mesh_vba(nsw=20, near=None, box=10):
    """Настройки сетки TD (гекс). nsw - шагов на длину волны вдали; near - у тел; box - шагов на габарит."""
    near = near or nsw
    return ('  With Mesh\n    .MeshType "PBA"\n  End With\n'
            '  With MeshSettings\n    .SetMeshType "Hex"\n'
            '    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n'
            '    .Set "WavelengthRefinementSameAsNear", "0"\n'
            '    .Set "StepsPerBoxNear", "%d"\n    .Set "StepsPerBoxFar", "3"\n'
            '    .Set "UseRatioLimitGeometry", "1"\n    .Set "RatioLimitGeometry", "20"\n'
            '    .Set "EdgeRefinementOn", "1"\n    .Set "EdgeRefinementRatio", "2"\n  End With\n' % (near, nsw, box))


SOLVER = ('  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "1"\n    .StimulationMode "All"\n'
          '    .SteadyStateLimit "-40"\n    .MeshAdaption "False"\n  End With\n')


def build(c, P, direct=False):
    """Новый проект MWS с полной параметрической историей."""
    pp = c.prj_path
    for p in (pp, pp.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    c.prj = c.de.new_mws()
    c.prj.save(str(pp), allow_overwrite=True)
    c.V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()))
    H = c.prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials", 'With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "epsfr4"\n.Mue "1"\n'
                   '.TanD "tdfr4"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
                   '.Colour "0.2","0.6","0.2"\n.Create\nEnd With\n'
                   'With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "2.1"\n.Mue "1"\n'
                   '.TanD "0.0002"\n.TanDFreq "2.45"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
                   '.Colour "0.9","0.9","0.9"\n.Create\nEnd With')
    # земля с отверстием под коаксиал
    H("ground", brick("Gnd", "GND", "PEC", "-Gx/2", "Gx/2", "-Gy/2", "Gy/2", "-tg", "0") +
      cyl("Hole", "GND", "PEC", "ro", "0", "-tg", "0") + 'Solid.Subtract "GND:Gnd", "GND:Hole"\n')
    # коаксиал: PTFE до верха земли, оплётка под землёй, жила до диска (или до патча)
    ztop = "ha+tp" if direct else "ha-tc"
    H("coax", cyl("Diel", "COAX", "PTFE", "ro", "ri", "-tg-Lcx", "0") +
      cyl("Shield", "COAX", "PEC", "ro+tsh", "ro", "-tg-Lcx", "-tg") +
      cyl("Pin", "COAX", "PEC", "ri", "0", "-tg-Lcx", ztop))
    # плата FR4
    sub = brick("Sub", "PCB", "FR4", "-Wsub/2", "Wsub/2", "-Wsub/2", "Wsub/2", "ha", "ha+tp")
    if direct:
        sub += cyl("PinHole", "PCB", "FR4", "ri", "0", "ha", "ha+tp") + 'Solid.Subtract "PCB:Sub", "PCB:PinHole"\n'
    H("board", sub)
    # патч с неравным крестообразным вырезом
    H("patch", brick("Patch", "PCB", "PEC", "-L/2", "L/2", "-Wp/2", "Wp/2", "ha+tp", "ha+tp+tc") +
      brick("SlotX", "PCB", "PEC", "-sx/2", "sx/2", "-ws/2", "ws/2", "ha+tp", "ha+tp+tc") +
      brick("SlotY", "PCB", "PEC", "-ws/2", "ws/2", "-sy/2", "sy/2", "ha+tp", "ha+tp+tc") +
      'Solid.Add "PCB:SlotX", "PCB:SlotY"\n'
      'With Transform\n.Reset\n.Name "PCB:SlotX"\n.Origin "Free"\n.Center "0", "0", "0"\n.Angle "0", "0", "rot"\n'
      '.MultipleObjects "False"\n.GroupObjects "False"\n.Repetitions "1"\n.MultipleSelection "False"\n'
      '.Transform "Shape", "Rotate"\nEnd With\n'
      'Solid.Subtract "PCB:Patch", "PCB:SlotX"\n')
    if not direct:
        H("disk", cyl("Disk", "PCB", "PEC", "rd", "0", "ha-tc", "ha"))
    H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n'
                    '.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n.Xsymmetry "none"\n'
                    '.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With')
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.Label "coax"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
              '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n'
              '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
              '.Xrange "xf-ro-tsh", "xf+ro+tsh"\n.Yrange "yf-ro-tsh", "yf+ro+tsh"\n'
              '.Zrange "-tg-Lcx", "-tg-Lcx"\n.Create\nEnd With')
    H("frequency", 'Solver.FrequencyRange "f_min", "f_max"')
    mon = ""
    for f in FREQS:
        mon += ('With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
                '.Frequency "%g"\n.Create\nEnd With\n' % (f, f))
    H("monitors", mon)
    H("mesh", mesh_vba(20))
    c.V('  ChangeSolverType "HF Time Domain"\n' + mesh_vba(20) + SOLVER)
    c.prj.save()


# ---------------------------------------------------------------- расчёт одной точки
def solve(c, P, nsw=20, near=None, box=10, t=3600):
    """Записать ПОЛНЫЙ набор параметров, перестроить, задать сетку, решить."""
    fn = c.prj_path.with_suffix(".solve.txt")
    if fn.exists():
        fn.unlink()
    c.V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()) +
        "\n  Rebuild\n" + mesh_vba(nsw, near, box) + SOLVER +
        '  Dim ok As Boolean\n  ok = Solver.Start\n'
        '  Dim h As Integer, nc As Long\n  nc = -1\n  On Error Resume Next\n  nc = Mesh.GetNumberOfMeshCells\n'
        '  On Error GoTo 0\n'
        '  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok & " cells=" & nc\n  Close #h' % fn, t)
    c.prj.save()
    return fn.read_text(errors="replace").strip()


def read_s11(c):
    import cst.results as cr
    m3 = cr.ProjectFile(str(c.prj_path), allow_interactive=True).get_3d()
    tp = "1D Results\\S-Parameters\\S1,1"
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata(), float), np.array(it.get_ydata(), complex)


def ff_points(step_cone=5, cuts=True):
    pts = [(t, p) for t in range(0, 91, step_cone) for p in range(0, 360, 5)]
    if cuts:
        pts += [(t, p) for p in range(0, 360, 45) for t in range(0, 91, 1)]
    return pts


COMPS = ["spherical linear theta re", "spherical linear theta im", "spherical linear phi re",
         "spherical linear phi im", "spherical circular right abs", "spherical circular left abs",
         "spherical circular axialratio"]


def export_ff(c, pts, tag, freqs=None):
    """Комплексные E_theta/E_phi (efield) во всех точках на всех частотах + круговые компоненты и осевое
    отношение по CST (для сверки знака) + калибровка на реализованное усиление в зените."""
    tmp = W / "tmp"
    tmp.mkdir(exist_ok=True)
    res = {}
    for f in (freqs or FREQS):
        fn = tmp / ("%s_%g.txt" % (tag, f))
        cf = tmp / ("%s_%g_cal.txt" % (tag, f))
        L = ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % f,
             '  FarfieldPlot.Reset', '  FarfieldPlot.SetPlotMode "efield"', '  FarfieldPlot.SetScaleLinear True']
        L += ['  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (t, p, f)
              for t, p in pts]
        L += ['  FarfieldPlot.CalculateList ""', '  Dim i As Long, h As Integer']
        for k, cc in enumerate(COMPS):
            L += ['  Dim a%d' % k, '  a%d = FarfieldPlot.GetList("%s")' % (k, cc)]
        L += ['  h = FreeFile', '  Open "%s" For Output As #h' % fn, '  For i = 0 To UBound(a0)',
              '    Print #h, a0(i) & " " & a1(i) & " " & a2(i) & " " & a3(i) & " " & a4(i) & " " & a5(i) & " " & a6(i)',
              '  Next i', '  Close #h']
        L += ['  FarfieldPlot.Reset', '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear True',
              '  Dim g As Double, ge As Double, gd As Double',
              '  g = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")',
              '  FarfieldPlot.Plot',
              '  ge = FarfieldPlot.GetTotalEfficiency', '  gd = FarfieldPlot.GetRadiationEfficiency',
              '  h = FreeFile', '  Open "%s" For Output As #h' % cf, '  Print #h, g & " " & ge & " " & gd', '  Close #h']
        c.V("\n".join(L), 1800)
        arr = np.array([[float(x.replace(",", ".")) for x in line.split()] for line in open(fn)])
        cal = [float(x.replace(",", ".")) for x in open(cf).read().split()]
        res[f] = dict(Et=arr[:, 0] + 1j * arr[:, 1], Ep=arr[:, 2] + 1j * arr[:, 3],
                      cst_R=arr[:, 4], cst_L=arr[:, 5], cst_AR=arr[:, 6], g0=cal[0], eff_tot=cal[1], eff_rad=cal[2])
    return res


# ---------------------------------------------------------------- метрики
def metrics(f, s11, ff, pts, cone=45.0):
    th = np.array([a for a, _ in pts], float)
    ph = np.array([b for _, b in pts], float)
    band = (f >= 2.4 - 1e-9) & (f <= 2.5 + 1e-9)
    a = np.abs(s11[band])
    vswr = (1 + a) / (1 - a)
    out = dict(vswr_max=float(vswr.max()), s11_max_db=float(20 * np.log10(a.max())))
    ell, ell_bs, g_bs, bw, worst, ell_bs_cst = {}, {}, {}, {}, {}, {}
    for fq, d in ff.items():
        Er = (d["Et"] + 1j * d["Ep"]) / np.sqrt(2)
        El = (d["Et"] - 1j * d["Ep"]) / np.sqrt(2)
        r = (np.abs(Er) - np.abs(El)) / (np.abs(Er) + np.abs(El) + 1e-30)
        m = th <= cone + 1e-9
        k = int(np.argmin(np.where(m, r, 9)))
        ell[fq] = float(r[k])
        worst[fq] = (float(th[k]), float(ph[k]))
        k0 = int(np.where((th == 0) & (ph == 0))[0][0])
        ell_bs[fq] = float(r[k0])
        e2 = np.abs(d["Et"]) ** 2 + np.abs(d["Ep"]) ** 2
        cal = d["g0"] / e2[k0]
        gR = cal * np.abs(Er) ** 2
        g_bs[fq] = float(10 * np.log10(gR[k0]))
        # CST: осевое отношение в зените (лин.) -> эллиптичность со знаком по R/L CST
        arc = d["cst_AR"][k0]
        sgn = 1 if d["cst_R"][k0] >= d["cst_L"][k0] else -1
        ell_bs_cst[fq] = float(sgn / arc) if arc > 0 else float("nan")
        # ширина луча по -3 дБ в сечениях phi = 0/45/90/135 (по сетке шагом 1°)
        bws = {}
        for p0 in (0, 45, 90, 135):
            i1 = np.where(ph == p0)[0]
            i2 = np.where(ph == p0 + 180)[0]
            t1, u1 = np.unique(th[i1], return_index=True)
            t2, u2 = np.unique(th[i2], return_index=True)
            if len(t1) < 50:
                continue
            # сечение от -90 (phi+180) до +90 (phi)
            tt = np.concatenate([-t2[::-1], t1[1:]])
            gg = np.concatenate([gR[i2][u2][::-1], gR[i1][u1][1:]])
            gdb = 10 * np.log10(gg + 1e-30)
            lvl = gdb.max() - 3
            i0 = int(np.argmax(gdb))
            il = i0
            while il > 0 and gdb[il] >= lvl:
                il -= 1
            ir = i0
            while ir < len(gdb) - 1 and gdb[ir] >= lvl:
                ir += 1

            def xcross(i, j):
                return tt[i] + (lvl - gdb[i]) * (tt[j] - tt[i]) / (gdb[j] - gdb[i] + 1e-30)
            left = xcross(il, il + 1) if gdb[il] < lvl else tt[il]
            right = xcross(ir - 1, ir) if gdb[ir] < lvl else tt[ir]
            bws[p0] = float(right - left)
        bw[fq] = bws
    out.update(ell_min=float(min(ell.values())), ell=ell, ell_bs=ell_bs, worst=worst, g_bs=g_bs, bw=bw,
               ell_bs_cst=ell_bs_cst,
               eff={fq: [d["eff_tot"], d["eff_rad"]] for fq, d in ff.items()})
    return out


def ar_db(e):
    e = abs(e)
    return float(20 * np.log10(1 / e)) if e > 0 else float("inf")


def summary(m):
    s = "КСВН %.3f | эллипт. мин %.3f | " % (m["vswr_max"], m["ell_min"])
    s += " ".join("%g:%.2f/%.2f" % (f, m["ell"][f], m["ell_bs"][f]) for f in sorted(m["ell"]))
    s += " | G %s" % " ".join("%.1f" % m["g_bs"][f] for f in sorted(m["g_bs"]))
    return s
