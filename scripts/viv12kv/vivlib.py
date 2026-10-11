# -*- coding: utf-8 -*-
"""Высоковольтная копланарная Вивальди 642x480 (Pantoja et al., Preprints 2026) и её улучшения — модель CST.

Оси: антенна в плоскости xy, толщина по z (лапы z = -t/2..t/2), излучение вдоль +y, питание снизу (y = 0).
Правая лапа x > 0, левая — зеркальная. Щель (между лапами) у питания шириной 2*xe.

Кривые (восстановлены по рис. 3; в формулах статьи перепутаны оси и опечатка в E2/F2):
  кромка щели   x_s(y) = xe + (xg-xe) * (exp(R*y)-1)/(exp(R*yh)-1),  y = 0..yh     (R ~ 0,0182 1/мм по рисунку)
  тыльная кромка x_b(y) = xa + (xc-xa) * (exp(Q*y)-1)/(exp(Q*yd)-1),  y = 0..yd     (Q ~ 0,0233 1/мм)
  торец лапы — прямая (xc,yd) -> (xg,yh).
PLA: заполняет щель от y = 0 до y = ypla, по z от -hp/2 до hp/2 (выступает над лапами).

Порт: продолжение лап вниз (двухпроводная линия) до y = -Lext, волноводный порт на ymin; симметрия x = 0 электрическая
(нечётный режим), z = 0 магнитная — четверть модели. S11 пересчитывается в плоскость y = 0 и к 50 Ом (sparam_y0).
"""
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\viv12kv")
BASE = dict(
    xe=1.0, xa=10.0, xc=285.0, yd=324.0, xg=321.0, yh=480.0,   # табл. 3
    R=0.01824, Q=0.02331,                                        # оцифровка рис. 3
    t=3.0,                                                       # толщина лапы (Al 0,5 + полиэстер 2 + Al 0,5)
    ypla=240.0, hp=6.0, eps_pla=2.75, tand_pla=0.01, pla=1.0,    # вставка PLA (y3 = 240, z2 = 6)
    Lext=150.0,                                                  # подводящая линия до порта
    sp=200.0,                                                    # зазор до открытой границы
    fmin=0.15, fmax=5.0, nwn=15, nwf=10, rlim=15,
    pw=40.0, pz=30.0,                                            # полуразмеры порта по x и z
    blk=0.0, eps_b=3.2, tand_b=0.003, Wb=20.0, Tb=6.5, Lb=240.0,  # изолирующий блок горла: |x|<=Wb, |z|<=Tb, y=-Lext..Lb
    ffmode=1.0,                                                  # 1 — полные разрезы ДН, 0 — только усиление по оси
)
FF = (0.3, 0.4, 0.5, 0.65, 0.8, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5)
TH = list(range(0, 181, 2))


def xs_curve(y, P):
    R, xe, xg, yh = P["R"], P["xe"], P["xg"], P["yh"]
    return xe + (xg - xe) * np.expm1(R * y) / np.expm1(R * yh)


def xb_curve(y, P):
    Q, xa, xc, yd = P["Q"], P["xa"], P["xc"], P["yd"]
    return xa + (xc - xa) * np.expm1(Q * y) / np.expm1(Q * yd)


def resample(x, y, n):
    """Равномерно по длине дуги n точек."""
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    u = np.linspace(0, s[-1], n)
    return np.interp(u, s, x), np.interp(u, s, y)


def corrugate(bx, by, P):
    """Гофры на тыльной кромке: nc прорезей ширины cw, глубины cd по внутренней нормали, шаг cp,
    начиная с координаты y = cy0 (по дуге). Возвращает новый полилинейный контур."""
    nc = int(P.get("nc", 0))
    if nc <= 0:
        return bx, by
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(by)))])
    s0 = float(np.interp(P.get("cy0", 150.0), by, s))
    cw, cd, cp = P.get("cw", 4.0), P.get("cd", 25.0), P.get("cp", 12.0)
    cuts = [(s0 + k * cp, s0 + k * cp + cw) for k in range(nc) if s0 + k * cp + cw < s[-1] - 5]
    ox, oy = [], []
    pos = lambda u: (float(np.interp(u, s, bx)), float(np.interp(u, s, by)))

    def nrm(u):
        x1, y1 = pos(u - 0.5)
        x2, y2 = pos(u + 0.5)
        tx, ty = x2 - x1, y2 - y1
        L = np.hypot(tx, ty)
        return -ty / L, tx / L                    # внутрь лапы (контур против часовой)
    i = 0
    marg = P.get("cmarg", 10.0)

    def depth_ok(x0, y0, nx, ny):
        # не ближе marg к кромке щели x_s(y): ищем допустимую глубину по нормали
        dd = 0.0
        for d in np.arange(0.5, cd + 0.01, 0.5):
            px, py = x0 + d * nx, y0 + d * ny
            if py < 0 or px - xs_curve(py, P) < marg:
                break
            dd = d
        return dd
    for (a, b) in cuts:
        while i < len(s) and s[i] < a:
            ox.append(bx[i]); oy.append(by[i]); i += 1
        nx, ny = nrm(0.5 * (a + b))
        xa_, ya_ = pos(a)
        xb_, yb_ = pos(b)
        dk = min(depth_ok(xa_, ya_, nx, ny), depth_ok(xb_, yb_, nx, ny))
        if dk >= 3.0:
            ox += [xa_, xa_ + dk * nx, xb_ + dk * nx, xb_]
            oy += [ya_, ya_ + dk * ny, yb_ + dk * ny, yb_]
        else:
            ox += [xa_, xb_]
            oy += [ya_, yb_]
        while i < len(s) and s[i] <= b:
            i += 1
    ox += list(bx[i:]); oy += list(by[i:])
    return np.array(ox), np.array(oy)


def rim_radius(P, y):
    """Радиус скругления кромки щели: rb (шина) до y = Lr1, линейно до t/2 к y = Lr2, далее t/2."""
    r0, rb = P["t"] / 2 + 0.02, P.get("rb", P["t"] / 2 + 0.02)      # +0,02: без касания граней листа
    L1, L2 = P.get("Lr1", 0.0), P.get("Lr2", 0.0)
    y = np.asarray(y, float)
    r = np.full_like(y, r0) if rb <= r0 + 1e-6 else np.interp(y, [L1, max(L2, L1 + 1e-3)], [rb, r0])
    return np.where(y <= P.get("yre", 330.0), r, 0.0)       # скругление только до y = yre (дальше поле слабое)


def slot_rim_center(P, sx, sy):
    """Линия центров скругления кромки щели: сдвиг на r(y) по нормали внутрь лапы (правая лапа)."""
    r = rim_radius(P, sy)
    tx, ty = np.gradient(sx), np.gradient(sy)
    L = np.hypot(tx, ty)
    return sx + r * ty / L, sy - r * tx / L


def rim_polyline(P, nseg=40):
    yy = np.linspace(0, min(P["yh"], P.get("yre", 330.0)), 6000)
    sx, sy = resample(xs_curve(yy, P), yy, 4000)
    cx, cy = slot_rim_center(P, sx, sy)
    rr = rim_radius(P, sy)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(cx), np.diff(cy)))])
    # чаще у горла и в зоне блока: равномерно по дуге с сгущением к началу
    u = (np.linspace(0, 1, nseg + 1) ** 1.3) * s[-1]
    return list(zip(np.interp(u, s, cx), np.maximum(np.interp(u, s, cy), 0.0), np.interp(u, s, rr)))


def tube_polyline(H, name, pts, r, mat, comp="ant"):
    """Труба вдоль ломаной в плоскости z = 0 (усечённые конусы + сферы в узлах), объединённая в одно тело.
    pts — (x, y) или (x, y, r_узла); r — радиус по умолчанию."""
    pts = [(p[0], p[1], p[2] if len(p) > 2 else r) for p in pts]
    names = []
    for i in range(len(pts) - 1):
        (x1, y1, r1), (x2, y2, r2) = pts[i], pts[i + 1]
        Ls = float(np.hypot(x2 - x1, y2 - y1))
        if Ls < 1e-3:
            continue
        H("wcs %s%d" % (name, i), 'WCS.ActivateWCS "local"\nWCS.SetOrigin "%.4f", "%.4f", "0"\nWCS.SetNormal "%.6f", "%.6f", "0"\n'
          'WCS.SetUVector "0", "0", "1"' % (x1, y1, (x2 - x1) / Ls, (y2 - y1) / Ls))
        if abs(r1 - r2) < 1e-4:
            H("cyl %s%d" % (name, i), 'With Cylinder\n.Reset\n.Name "%s%d"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%g"\n'
              '.InnerRadius "0"\n.Axis "z"\n.Zrange "0", "%.4f"\n.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With'
              % (name, i, comp, mat, r1, Ls))
        else:
            H("cone %s%d" % (name, i), 'With Cone\n.Reset\n.Name "%s%d"\n.Component "%s"\n.Material "%s"\n.BottomRadius "%.4f"\n'
              '.TopRadius "%.4f"\n.Axis "z"\n.Zrange "0", "%.4f"\n.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With'
              % (name, i, comp, mat, r1, r2, Ls))
        names.append("%s%d" % (name, i))
    H("wcs glob %s" % name, 'WCS.ActivateWCS "global"')
    for i in range(0, len(pts) - 1):
        H("sph %s%d" % (name, i), 'With Sphere\n.Reset\n.Name "%ss%d"\n.Component "%s"\n.Material "%s"\n.Axis "z"\n'
          '.CenterRadius "%.4f"\n.TopRadius "0"\n.BottomRadius "0"\n.Center "%.4f", "%.4f", "0"\n.Segments "0"\n.Create\nEnd With'
          % (name, i, comp, mat, pts[i][2] * 1.01, pts[i][0], pts[i][1]))   # +1 %: без касания поверхностей
        names.append("%ss%d" % (name, i))
    # объединение по ходу трубы: цилиндр i, сфера i+1, цилиндр i+1 ... (каждый новый кусок перекрывается по объёму)
    cyls = [n for n in names if "s" not in n[len(name):]]
    sphs = {int(n[len(name) + 1:]): n for n in names if n[len(name):].startswith("s")}
    order = [sphs[0]] if 0 in sphs else []
    for n in cyls:
        i = int(n[len(name):])
        order.append(n)
        if i + 1 in sphs:
            order.append(sphs[i + 1])
    H("union %s" % name, "\n".join('Solid.Add "%s:%s", "%s:%s"' % (comp, order[0], comp, n) for n in order[1:]))
    return order[0]


def arm_outline(P, n=220):
    """Контур правой лапы (против часовой), включая продолжение-фидер до y = -Lext."""
    yy = np.linspace(0, P["yd"], 4000)
    bx, by = resample(xb_curve(yy, P), yy, n)            # тыльная кромка снизу вверх
    bx, by = corrugate(bx, by, P)
    yy = np.linspace(0, P["yh"], 6000)
    sx, sy = resample(xs_curve(yy, P), yy, n + 80)       # кромка щели снизу вверх
    if P.get("redge", 0) > 0:                            # под скругление R = t/2: кромку щели внутрь лапы на r
        sx, sy = slot_rim_center(P, sx, sy)
        sy = np.maximum(sy, 0.0)
        sy[0] = 0.0
    pts = [(float(sx[0]), -P["Lext"]), (P["xa"], -P["Lext"])]
    pts += list(zip(bx, by))                             # (xa,0) ... (xc,yd)
    pts += list(zip(sx[::-1], sy[::-1]))                 # (xg,yh) ... (xe,0)
    pts.append(pts[0])
    # скругление внешних углов: задний угол (xc, yd) и кончик (xg, yh) — квадратичная кривая Безье через вершину
    for key, dkey in (((P["xc"], P["yd"]), "fc"), ((P["xg"], P["yh"]), "ft")):
        dd = float(P.get(dkey, 0.0))
        if dd <= 0:
            continue
        arr = np.array(pts)
        k = int(np.argmin(np.hypot(arr[:, 0] - key[0], arr[:, 1] - key[1])))
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(arr[:, 0]), np.diff(arr[:, 1])))])
        sa, sb = s[k] - dd, s[k] + dd
        if sa <= 0 or sb >= s[-1]:
            continue
        A = (np.interp(sa, s, arr[:, 0]), np.interp(sa, s, arr[:, 1]))
        B = (np.interp(sb, s, arr[:, 0]), np.interp(sb, s, arr[:, 1]))
        u = np.linspace(0, 1, 30)
        bx = (1 - u) ** 2 * A[0] + 2 * (1 - u) * u * arr[k, 0] + u ** 2 * B[0]
        by = (1 - u) ** 2 * A[1] + 2 * (1 - u) * u * arr[k, 1] + u ** 2 * B[1]
        keep_a = [tuple(p) for p, sv in zip(arr, s) if sv < sa]
        keep_b = [tuple(p) for p, sv in zip(arr, s) if sv > sb]
        pts = keep_a + list(zip(bx, by)) + keep_b
    out = [pts[0]]
    for p in pts[1:]:                                    # без повторяющихся точек
        if np.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-3:
            out.append(p)
    if np.hypot(out[-1][0] - out[0][0], out[-1][1] - out[0][1]) > 1e-3:
        out.append(out[0])
    return out


def slot_outline(P, y1, n=120):
    yy = np.linspace(0, y1, 3000)
    sx, sy = resample(xs_curve(yy, P), yy, n)
    return list(zip(sx, sy)) + list(zip(-sx[::-1], sy[::-1])) + [(sx[0], sy[0])]


def extrude_pts(name, mat, pts, z0, h, comp="ant"):
    s = ['With Extrude', '.Reset', '.Name "%s"' % name, '.Component "%s"' % comp, '.Material "%s"' % mat,
         '.Mode "Pointlist"', '.Height "%s"' % h, '.Twist "0.0"', '.Taper "0.0"', '.Origin "0.0", "0.0", "%s"' % z0,
         '.Uvector "1.0", "0.0", "0.0"', '.Vvector "0.0", "1.0", "0.0"']
    x0, y0 = pts[0]
    s.append('.Point "%.4f", "%.4f"' % (x0, y0))
    for x, y in pts[1:]:
        s.append('.LineTo "%.4f", "%.4f"' % (x, y))
    s += ['.Create', 'End With']
    return "\n".join(s)


def build(prj, P):
    H = prj.model3d.add_to_history
    V = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=600)
    H("units", 'With Units\n.SetUnit "Length", "mm"\n.SetUnit "Frequency", "GHz"\n.SetUnit "Time", "ns"\nEnd With')
    for k in ("t", "hp", "eps_pla", "tand_pla", "Lext", "fmin", "fmax"):
        V('StoreParameter "%s", "%r"' % (k, float(P[k])))
    V("RebuildOnParametricChange False, False")
    H("material PLA",
      'With Material\n.Reset\n.Name "PLA"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
      '.Epsilon "eps_pla"\n.Mu "1"\n.TanD "tand_pla"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.2", "0.4", "1"\n.Create\nEnd With')
    H("component", 'Component.New "ant"')
    pr = arm_outline(P)
    pl = [(-x, y) for x, y in pr][::-1]
    H("arm R", extrude_pts("armR", "PEC", pr, "-t/2", "t"))
    H("arm L", extrude_pts("armL", "PEC", pl, "-t/2", "t"))
    if float(P["pla"]) > 0 and P["ypla"] > 1:
        H("pla", extrude_pts("pla", "PLA", slot_outline(P, P["ypla"]), "-hp/2", "hp"))
    if float(P["blk"]) > 0:
        for k in ("eps_b", "tand_b", "Wb", "Tb", "Lb"):
            V('StoreParameter "%s", "%r"' % (k, float(P[k])))
        V("RebuildOnParametricChange False, False")
        H("material BLK",
          'With Material\n.Reset\n.Name "BLK"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
          '.Epsilon "eps_b"\n.Mu "1"\n.TanD "tand_b"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
          '.Colour "0.9", "0.75", "0.3"\n.Create\nEnd With')
        H("block", 'With Brick\n.Reset\n.Name "block"\n.Component "ant"\n.Material "BLK"\n'
          '.Xrange "-Wb", "Wb"\n.Yrange "-Lext", "Lb"\n.Zrange "-Tb", "Tb"\n.Create\nEnd With')
        H("block insert", 'Solid.Insert "ant:block", "ant:armR"\nSolid.Insert "ant:block", "ant:armL"')
    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
      '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "ymin"\n'
      '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
      '.Xrange "-%g", "%g"\n.Yrange "-Lext", "-Lext"\n.Zrange "-%g", "%g"\n.Create\nEnd With'
      % (P["pw"], P["pw"], P["pz"], P["pz"]))
    sp = P["sp"]
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
      '.XminSpace "%g"\n.XmaxSpace "%g"\n.YminSpace "0"\n.YmaxSpace "%g"\n.ZminSpace "%g"\n.ZmaxSpace "%g"\n'
      '.ApplyInAllDirections "False"\nEnd With' % (sp, sp, sp, sp, sp))
    H("boundaries",
      'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "open"\n.Zmax "open"\n'
      '.Xsymmetry "electric"\n.Ysymmetry "none"\n.Zsymmetry "magnetic"\n.ApplyInAllDirections "False"\nEnd With')
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    for f in FF:
        H("ff %g" % f, 'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f))
    # зонды дальнего поля (импульс): направление +y = theta 90, phi 90 (глоб.), E вдоль x = -E_phi
    pr_list = [(90, 90), (90, 75), (90, 60), (75, 90), (60, 90)]
    for i, (th, ph) in enumerate(pr_list):
        H("probe %d" % i, 'With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efarfield"\n'
          '.SetCoordinateSystemType "Spherical"\n.SetPosition1 "%g"\n.SetPosition2 "%g"\n.SetPosition3 "1000"\n'
          '.Orientation "all"\n.Origin "zero"\n.Create\nEnd With' % (i, th, ph))
    H("mesh",
      'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "WavelengthRefinementSameAsNear", "0"\n'
      '.Set "StepsPerBoxNear", "10"\n.Set "StepsPerBoxFar", "1"\n.Set "RatioLimitGeometry", "%d"\n'
      '.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With' % (int(P["nwn"]), int(P["nwf"]), int(P["rlim"])))
    H("solver",
      'ChangeSolverType "HF Time Domain"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
      '.StimulationPort "1"\n.StimulationMode "1"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n'
      '.AutoNormImpedance "False"\n.StoreTDResultsInCache "False"\n.FullDeembedding "False"\nEnd With')


def solve(prj, d, timeout=7200):
    t0 = time.time()
    f = d / "solver.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = Solver.Start\n  Dim h As Integer\n  h = FreeFile\n'
        '  Open "%s" For Output As #h\n  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n'
        '  Close #h\nEnd Sub\n' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def _item(m3, tp):
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])


def read_raw(path):
    """S11 в плоскости порта (нормирован к линии), волновое сопротивление и постоянная распространения порта."""
    import cst.results as cr
    m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
    items = m3.get_tree_items()
    f, s11 = _item(m3, "1D Results\\S-Parameters\\S1,1")
    zi = [t for t in items if "Port Information" in t and "Line Impedance" in t]
    ei = [t for t in items if "Port Information" in t and "Effective Dielectric Constant" in t]
    fz, z = _item(m3, zi[0])
    fe, ee = _item(m3, ei[0])
    beta = 2 * np.pi * fe * 1e9 * np.sqrt(np.abs(ee.real)) / 299792458.0      # 1/м (f в ГГц)
    return dict(f=f, s11=s11, fz=fz, z=z, fb=fe, beta=beta + 0j, eeff=ee, items=items)


def sparam_y0(raw, L, z0=50.0):
    """Перенос S11 из плоскости порта (y = -L) в плоскость y = 0 по однородной линии и пересчёт к z0."""
    f = raw["f"]
    zl = np.interp(f, raw["fz"], raw["z"].real)
    beta = np.interp(f, raw["fb"], raw["beta"].real)          # 1/м
    g = raw["s11"] * np.exp(2j * beta * L * 1e-3)             # сдвиг опорной плоскости к нагрузке
    zin = zl * (1 + g) / (1 - g)
    return f, (zin - z0) / (zin + z0), zin, zl


def farfield_axis(prj, d):
    """Только реализованное усиление по оси (+y) и КПД на частотах FF — быстро, для оптимизации."""
    fn = d / "ffa.txt"
    code = ['  Dim h As Integer, a', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in FF:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % fr, '  FarfieldPlot.Reset',
                 '  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart 1, 0, 0', '  FarfieldPlot.Thetastart 0, 1, 0',
                 '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear False', '  FarfieldPlot.Plot',
                 '  FarfieldPlot.SetScaleLinear True',
                 '  Print #h, "E %g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr,
                 '  FarfieldPlot.Reset', '  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart 1, 0, 0',
                 '  FarfieldPlot.Thetastart 0, 1, 0', '  FarfieldPlot.SetPlotMode "realized gain"',
                 '  FarfieldPlot.SetScaleLinear False',
                 '  FarfieldPlot.AddListEvaluationPoint 0, 0, 0, "spherical", "frequency", %g' % fr,
                 '  FarfieldPlot.CalculateList ""', '  a = FarfieldPlot.GetList("Spherical abs")',
                 '  Print #h, "G %g " & a(0)' % fr]
    code.append('  Close #h')
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(code) + "\nEnd Sub\n", timeout=3600)
    eff, g0 = {}, {}
    for line in open(fn):
        a = line.replace(",", ".").split()
        if a[0] == "E":
            eff[a[1]] = (float(a[2]), float(a[3]))
        elif a[0] == "G":
            g0[a[1]] = float(a[2])
    return eff, g0


def farfield(prj, d):
    """Реализованное усиление в Е-плоскости (xy, phi_user=0) и Н-плоскости (yz, phi_user=90), ось theta = +y."""
    fn = d / "ff.txt"
    code = ['  Dim h As Integer, a, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn]
    for fr in FF:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % fr, '  FarfieldPlot.Reset',
                 '  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart 1, 0, 0', '  FarfieldPlot.Thetastart 0, 1, 0',
                 '  FarfieldPlot.SetPlotMode "realized gain"', '  FarfieldPlot.SetScaleLinear False', '  FarfieldPlot.Plot',
                 '  FarfieldPlot.SetScaleLinear True',
                 '  Print #h, "E %g " & FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency' % fr]
        for ph in (0, 90):
            code += ['  FarfieldPlot.Reset', '  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart 1, 0, 0',
                     '  FarfieldPlot.Thetastart 0, 1, 0', '  FarfieldPlot.SetPlotMode "realized gain"',
                     '  FarfieldPlot.SetScaleLinear False']
            code += ['  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, ph, fr) for t in TH]
            code += ['  FarfieldPlot.CalculateList ""', '  a = FarfieldPlot.GetList("Spherical abs")',
                     '  Print #h, "P %g %d";' % (fr, ph), '  For i = 0 To UBound(a)', '    Print #h, " " & a(i);', '  Next i',
                     '  Print #h, ""']
    code.append('  Close #h')
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(code) + "\nEnd Sub\n", timeout=3600)
    eff, pat = {}, {}
    for line in open(fn):
        a = line.replace(",", ".").split()
        if a[0] == "E":
            eff[a[1]] = (float(a[2]), float(a[3]))
        elif a[0] == "P":
            pat["%s_%s" % (a[1], a[2])] = [float(x) for x in a[3:]]
    return eff, pat


def vswr(g):
    g = np.abs(g)
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def metrics(f, s, band=(0.34, 4.2)):
    v = vswr(s)
    sel = (f >= band[0]) & (f <= band[1])
    mins = [(float(f[i]), float(v[i])) for i in range(1, len(v) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1]]
    # полоса КСВН <= 2 от нижнего края: первая частота, после которой КСВН <= 2 до band[1]
    ok = v <= 2.0
    return dict(vswr_max=float(v[sel].max()), vswr_mean=float(v[sel].mean()),
                f_at_max=float(f[sel][np.argmax(v[sel])]),
                frac_le2=float(ok[sel].mean()), frac_le15=float((v <= 1.5)[sel].mean()), mins=mins)


def post(prj, path, d, full, st="", dt=0.0, ff=True):
    raw = read_raw(path)
    f, s50, zin, zl = sparam_y0(raw, full["Lext"])
    res = dict(f=f, s50=s50, zin=zin, zl=zl, s11raw=raw["s11"])
    m = metrics(f, s50)
    if ff and float(full.get("ffmode", 1)) > 0:
        eff, pat = farfield(prj, d)
        prj.save()
        m["G0"] = {k.split("_")[0]: v[0] for k, v in pat.items() if k.endswith("_0")}
        m["eff"] = eff
        res.update({"p" + k.replace(".", "_"): np.array(v) for k, v in pat.items()})
    elif ff:
        eff, g0 = farfield_axis(prj, d)
        prj.save()
        m["G0"], m["eff"] = g0, eff
    if "G0" in m:
        gv = np.array([m["G0"]["%g" % x] for x in FF])
        sel = np.array([0.34 <= x <= 4.2 for x in FF])
        m["Gmin_band"] = float(gv[sel].min())
    m.update(solver=st, t_min=dt / 60, params=full, zl_mid=float(np.interp(2.0, f, zl.real)))
    np.savez(d / "res.npz", **res)
    (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "tree.txt").write_text("\n".join(raw["items"]), encoding="utf-8")
    return m


def run_design(de, P, tag, ff=True):
    d = ROOT / "runs" / tag
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    full = dict(BASE)
    full.update(P)
    prj = de.new_mws()
    path = d / (tag + ".cst")
    try:
        prj.save(str(path), allow_overwrite=True)
        build(prj, full)
        prj.save()
        st, dt = solve(prj, d)
        prj.save()
        if "ok=True" not in st:
            raise RuntimeError("solver: " + st)
        return post(prj, path, d, full, st, dt, ff)
    finally:
        try:
            prj.close()
        except Exception:
            pass


def repost(de, tag, P=None, ff=True):
    """Обработка уже посчитанного проекта runs/<tag>/<tag>.cst."""
    d = ROOT / "runs" / tag
    path = d / (tag + ".cst")
    for lk in d.rglob("*.lok"):
        lk.unlink()
    full = dict(BASE)
    full.update(P or {})
    st = (d / "solver.txt").read_text(errors="replace").strip() if (d / "solver.txt").exists() else ""
    prj = de.open_project(str(path))
    try:
        return post(prj, path, d, full, st, 0.0, ff)
    finally:
        try:
            prj.close()
        except Exception:
            pass


def start_de():
    import atexit
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de


if __name__ == "__main__":
    import sys
    tag = sys.argv[1] if len(sys.argv) > 1 else "base"
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    de = start_de()
    print("pid DE:", de.pid() if hasattr(de, "pid") else "?", flush=True)
    try:
        if len(sys.argv) > 3 and sys.argv[3] == "repost":
            m = repost(de, tag, P)
        else:
            m = run_design(de, P, tag)
        print(json.dumps({k: v for k, v in m.items() if k != "params"}, ensure_ascii=False), flush=True)
    finally:
        de.close()
