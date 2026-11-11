# -*- coding: utf-8 -*-
"""Компактная ВВ-Вивальди 0,5-5 ГГц под генератор Megaimpulse PPM0731 (6-7 кВ, фронт < 150 пс, ПШПВ < 400 пс,
до 10 кГц, однополярный, выход N). Модель - из C:\\WORK\\viv12kv (vivlib + vivfeed: кабель RG-213 по оси, латунная
трубка-балун с прямым вырезом, ферриты, вкладыш ПЭ в горловине), расчёты - в C:\\WORK\\viv7kv\\runs.

shape(W, L, ...) - параметры лап по ширине раскрыва W и длине L (подобие G8: R*L, Q*yd, xc/xg, yd/L сохранены).
ppm_pulse(t) - импульс PPM0731 по рис. 1 паспорта (фото от пользователя 14.10.2026)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V  # noqa: E402
import vivfeed as F  # noqa: E402

ROOT = Path(r"C:\WORK\viv7kv")
V.ROOT = ROOT
V.FF = (0.5, 0.65, 0.8, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0)
_metrics = V.metrics
V.metrics = lambda f, s, band=(0.5, 5.0): _metrics(f, s, band)

# Только локальный расчёт (14.10.2026, «пока работаем без кластера»): явно выключить распределённый расчёт, раздачу
# матрицы, MPI и GPU в каждом проекте перед Solver.Start (иначе берутся умолчания DE).
ACC_LOCAL = ('With Solver\n.UseDistributedComputing "False"\n.DistributeMatrixCalculation "False"\n'
             '.MPIParallelization "False"\n.AutomaticMPI "False"\n.HardwareAcceleration "False"\nEnd With\n'
             'UseDistributedComputingForParameters "False"')
_solve = V.solve


STALL_S = float(__import__("os").environ.get("V7_STALL", "60"))  # решатель без роста процессорного времени дольше STALL_S - снять (простои 2-10 мин без нагрузки)


def _solver_cpu(dpath):
    """Процессорное время (с) решателей TD, в командной строке которых есть путь расчёта; {pid: cpu}."""
    import subprocess
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='Solver_HF_TD_AMD64.exe'\" | ForEach-Object { "
          "$_.ProcessId.ToString() + ' ' + (($_.KernelModeTime + $_.UserModeTime) / 1e7).ToString() + ' ' + $_.CommandLine }")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                             timeout=30, encoding="utf-8", errors="replace").stdout
    except Exception:
        return {}
    res = {}
    key = str(dpath).lower()
    for ln in out.splitlines():
        a = ln.split(" ", 2)
        if len(a) == 3 and key in a[2].lower():
            try:
                res[int(a[0])] = float(a[1].replace(",", "."))
            except ValueError:
                pass
    return res


def _watchdog(dpath, stop):
    """Снять решатель этого расчёта, если его процессорное время не растёт STALL_S секунд."""
    import subprocess
    import time as _t
    last, since = {}, {}
    while not stop.is_set():
        stop.wait(10.0)
        now = _t.time()
        for pid, cpu in _solver_cpu(dpath).items():
            if pid not in last or cpu > last[pid] + 0.5:
                last[pid], since[pid] = cpu, now
            elif now - since[pid] > STALL_S:
                subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
                with open(ROOT / "logs" / "watchdog.log", "a", encoding="utf-8") as fh:
                    fh.write("%s снят решатель pid %d (%s): %.0f с без нагрузки\n"
                             % (_t.strftime("%H:%M:%S"), pid, dpath, now - since[pid]))
                since[pid] = now


def _solve_local(prj, d, timeout=7200):
    import threading
    prj.model3d.add_to_history("acceleration: local only", ACC_LOCAL)
    stop = threading.Event()
    th = threading.Thread(target=_watchdog, args=(d, stop), daemon=True)
    th.start()
    try:
        return _solve(prj, d, timeout)
    finally:
        stop.set()


V.solve = _solve_local

_xs0 = V.xs_curve


def _xs_mix(y, P):
    """Кривая щели: смесь экспоненты vivlib (вес mix) и степенного закона (y/yh)^pw; mix = 1 - прежняя кривая."""
    base = _xs0(y, P)
    a = float(P.get("mix", 1.0))
    if a >= 1.0:
        return base
    xe, xg, yh = P["xe"], P["xg"], P["yh"]
    yy = np.clip(np.asarray(y, float) / yh, 0.0, None)
    return a * base + (1.0 - a) * (xe + (xg - xe) * yy ** float(P.get("pw", 2.0)))


V.xs_curve = _xs_mix


def corr_mouths(P, n=220):
    """Устья прорезей тыльной кромки (та же логика, что vivlib.corrugate): [((xa, ya), (xb, yb), глубина), ...]."""
    nc = int(P.get("nc", 0))
    if nc <= 0:
        return []
    yy = np.linspace(0, P["yd"], 4000)
    bx, by = V.resample(V.xb_curve(yy, P), yy, n)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(bx), np.diff(by)))])
    s0 = float(np.interp(P.get("cy0", 150.0), by, s))
    cw, cd, cp = P.get("cw", 4.0), P.get("cd", 25.0), P.get("cp", 12.0)
    marg = P.get("cmarg", 10.0)
    pos = lambda u: (float(np.interp(u, s, bx)), float(np.interp(u, s, by)))

    def nrm(u):
        (x1, y1), (x2, y2) = pos(u - 0.5), pos(u + 0.5)
        L_ = np.hypot(x2 - x1, y2 - y1)
        return -(y2 - y1) / L_, (x2 - x1) / L_

    out = []
    for k in range(nc):
        a, b = s0 + k * cp, s0 + k * cp + cw
        if b >= s[-1] - 5:
            break
        nx, ny = nrm(0.5 * (a + b))
        dd = 0.0
        for dpt in np.arange(0.5, cd + 0.01, 0.5):
            for (x0, y0) in (pos(a), pos(b)):
                px, py = x0 + dpt * nx, y0 + dpt * ny
                if py < 0 or px - float(V.xs_curve(np.array([py]), P)[0]) < marg:
                    break
            else:
                dd = dpt
                continue
            break
        if dd >= 3.0:
            out.append((pos(a), pos(b), dd))
    return out


_vbuild = V.build


def build_rc(prj, P):
    """vivlib.build + резисторы Rc (Ом) поперёк устья каждой прорези тыльной кромки (правая лапа; левая - симметрия)."""
    _vbuild(prj, P)
    Rc = float(P.get("Rc", 0.0))
    if Rc <= 0:
        return
    H = prj.model3d.add_to_history
    for i, ((xa_, ya_), (xb_, yb_), _) in enumerate(corr_mouths(P)):
        H("R%d" % i, 'With LumpedElement\n.Reset\n.SetName "R%d"\n.Folder ""\n.SetType "RLCSerial"\n.SetR "%g"\n.SetL "0"\n'
          '.SetC "0"\n.SetMonitor "False"\n.SetRadius "0.0"\n.SetP1 "False", "%.4f", "%.4f", "0"\n'
          '.SetP2 "False", "%.4f", "%.4f", "0"\n.SetInvert "False"\n.Wire ""\n.Position "end1"\n.Create\nEnd With'
          % (i, Rc, xa_, ya_, xb_, yb_))


V.build = build_rc

VP = 7000.0
# Рис. 1 паспорта PPM0731 «Typical output pulse waveform» (оцифровка по фото, t нс, U кВ; пик 6,4 кВ при 1,52 нс):
# предымпульс 0,2-0,5 кВ, фронт ~150 пс (паспорт: 120 пс тип., < 200), ПШПВ ~370 пс (паспорт: 350 тип., < 500), хвост до 3 нс
FIG1 = [(0.0, 0.0), (0.5, 0.02), (0.8, 0.12), (1.0, 0.22), (1.2, 0.33), (1.28, 0.45), (1.32, 0.8), (1.36, 1.6),
        (1.40, 2.9), (1.44, 4.4), (1.48, 5.7), (1.52, 6.4), (1.56, 6.1), (1.60, 5.5), (1.65, 4.85), (1.70, 4.25),
        (1.75, 3.8), (1.80, 3.4), (1.85, 3.1), (1.90, 2.8), (2.0, 2.3), (2.1, 1.95), (2.2, 1.65), (2.3, 1.38),
        (2.4, 1.13), (2.5, 0.9), (2.6, 0.68), (2.7, 0.48), (2.8, 0.3), (2.9, 0.14), (3.0, 0.04), (3.1, 0.0)]


KR, KF = 0.66, 0.85     # сжатие времени фронта / спада относительно рис. 1 (подбираются под паспортные 120 / 350 пс)


def ppm_pulse(t, vp=VP, kr=None, kf=None):
    """Импульс PPM0731 по рис. 1 паспорта, пик vp (В) в t = 0; фронт (t < 0) и спад сжаты в kr, kf раз по времени;
    сглаживание гауссианой 10 пс."""
    kr = KR if kr is None else kr
    kf = KF if kf is None else kf
    a = np.array(FIG1)
    tt, uu = (a[:, 0] - 1.52) * 1e-9, a[:, 1] / 6.4
    tt = np.where(tt < 0, tt * kr, tt * kf)
    v = np.interp(t, tt, uu, left=0.0, right=0.0)
    dt = float(t[1] - t[0])
    k = np.arange(-60, 61) * dt
    g = np.exp(-0.5 * (k / 10e-12) ** 2)
    v = np.convolve(v, g / g.sum(), mode="same")
    return vp * v / v.max()


def pulse_params(kr, kf):
    dt = 1e-12
    t = (np.arange(2 ** 14) - 2 ** 12) * dt
    v = ppm_pulse(t, 1.0, kr, kf)
    i = int(np.argmax(v))
    a = np.where(v[:i] < 0.1)[0][-1]
    b = np.where(v[:i] < 0.9)[0][-1]
    h = np.where(v > 0.5)[0]
    return (b - a) * dt, (h[-1] - h[0]) * dt


_build_feed = F.build_feed


def build_v7(prj, P):
    """vivfeed + рамка (комбинированная антенна): полоса ширины wl из того же листа t от заднего угла правой лапы
    (xc, yd) вниз до y = -hl, поперёк за вводом (кабель проходит через полосу, оплётка с ней соединена) и вверх к левой
    лапе. Вся антенна - одна деталь. Рамка - магнитный диполь, улучшает согласование внизу (Кошелев)."""
    _build_feed(prj, P)
    wl = float(P.get("wl", 0.0))
    if wl <= 0:
        return
    H = prj.model3d.add_to_history
    xo, hl, ytop = float(P["xc"]), float(P["hl"]), float(P["yd"]) + float(P.get("wtop", 6.0))
    pts = [(-xo, -hl - wl), (xo, -hl - wl), (xo, ytop), (xo - wl, ytop), (xo - wl, -hl), (-xo + wl, -hl),
           (-xo + wl, ytop), (-xo, ytop), (-xo, -hl - wl)]
    H("frame", V.extrude_pts("frame", "PEC", pts, "-t/2", "t"))
    H("frame hole", 'With Cylinder\n.Reset\n.Name "fhole"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "%g"\n'
      '.InnerRadius "0"\n.Axis "y"\n.Yrange "%g", "%g"\n.Xcenter "0"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With\n'
      'Solid.Subtract "ant:frame", "ant:fhole"' % (P["ro"], -hl - wl - 1, -hl + 1))
    Rf = float(P.get("Rf", 0.0))
    if Rf > 0:                             # резисторы в боковых стойках рамки: разрез gr на высоте yr, R поперёк
        yr, gr = float(P.get("yr", 0.5 * (ytop - hl))), float(P.get("gr", 2.0))
        for sgn, nm in ((1, "R"), (-1, "L")):
            x1, x2 = sorted((sgn * xo, sgn * (xo - wl)))
            H("frame cut " + nm, 'With Brick\n.Reset\n.Name "fcut%s"\n.Component "ant"\n.Material "PEC"\n'
              '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "-t", "t"\n.Create\nEnd With\n'
              'Solid.Subtract "ant:frame", "ant:fcut%s"' % (nm, x1 - 1, x2 + 1, yr - gr / 2, yr + gr / 2, nm))
            xm = sgn * (xo - wl / 2)
            H("Rf " + nm, 'With LumpedElement\n.Reset\n.SetName "Rf%s"\n.Folder ""\n.SetType "RLCSerial"\n.SetR "%g"\n'
              '.SetL "0"\n.SetC "0"\n.SetMonitor "False"\n.SetRadius "0.0"\n.SetP1 "False", "%.4f", "%.4f", "0"\n'
              '.SetP2 "False", "%.4f", "%.4f", "0"\n.SetInvert "False"\n.Wire ""\n.Position "end1"\n.Create\nEnd With'
              % (nm, Rf, xm, yr - gr / 2, xm, yr + gr / 2))
    if "cdc" in P and "dcy" in P:          # разрыв в левой боковой стойке рамки на высоте dcy, прорезь dcg,
        yb_, g = float(P["dcy"]), float(P.get("dcg", 1.5))             # поперёк - чип-конденсатор cdc пФ (ESL ldc нГн)
        H("dc cut", 'With Brick\n.Reset\n.Name "dccut"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
          '.Yrange "%g", "%g"\n.Zrange "-t", "t"\n.Create\nEnd With\nSolid.Subtract "ant:frame", "ant:dccut"'
          % (-xo - 1, -xo + wl + 1, yb_ - g / 2, yb_ + g / 2))
        if float(P["cdc"]) > 0:
            xm = -xo + wl / 2
            H("Cdc", 'With LumpedElement\n.Reset\n.SetName "Cdc"\n.Folder ""\n.SetType "RLCSerial"\n.SetR "0"\n'
              '.SetL "%g"\n.SetC "%g"\n.SetMonitor "True"\n.SetRadius "0.0"\n.SetP1 "False", "%.4f", "%.4f", "0"\n'
              '.SetP2 "False", "%.4f", "%.4f", "0"\n.SetInvert "False"\n.Wire ""\n.Position "end1"\n.Create\nEnd With'
              % (float(P.get("ldc", 0.0)) * 1e-9, float(P["cdc"]) * 1e-12, xm, yb_ - g / 2, xm, yb_ + g / 2))
    elif "hs" in P:                        # развязка «полухомутик»: левая перекладина кончается латунным полухомутом на
        ro = float(P["ro"])                # трубке через плёнку фторопласта df (в модели dfm, eps пересчитана) - ёмкость
        df, dfm, ts, Lh = float(P.get("df", 0.25)), float(P.get("dfm", 0.5)), float(P.get("ts", 0.8)), float(P["hs"])
        yc = -hl - wl / 2
        r1, r2 = ro + dfm, ro + dfm + ts
        H("material FILM", 'With Material\n.Reset\n.Name "FILM"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
          '.Epsilon "%g"\n.Mu "1"\n.TanD "0.0003"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
          '.Colour "0.6", "0.9", "0.6"\n.Create\nEnd With' % (2.1 * dfm / df))
        H("hs cut", 'With Brick\n.Reset\n.Name "hscut"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
          '.Yrange "%g", "%g"\n.Zrange "-t", "t"\n.Create\nEnd With\nSolid.Subtract "ant:frame", "ant:hscut"'
          % (-r2 + 0.3, 0.0, -hl - wl - 1, -hl + 1))
        cyl = ('With Cylinder\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n.OuterRadius "%g"\n.InnerRadius "%g"\n'
               '.Axis "y"\n.Yrange "%g", "%g"\n.Xcenter "0"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With')
        H("hs sleeve", cyl % ("hsl", "PEC", r2, r1, yc - Lh / 2, yc + Lh / 2) + "\n" +
          cyl % ("hfilm", "FILM", r1, ro, yc - Lh / 2 - 1.0, yc + Lh / 2 + 1.0) + "\n" +
          'With Brick\n.Reset\n.Name "hsr"\n.Component "ant"\n.Material "PEC"\n.Xrange "-1.2", "%g"\n.Yrange "%g", "%g"\n'
          '.Zrange "%g", "%g"\n.Create\nEnd With\nSolid.Subtract "ant:hsl", "ant:hsr"\n'
          'With Brick\n.Reset\n.Name "hfr"\n.Component "ant"\n.Material "PEC"\n.Xrange "-0.2", "%g"\n.Yrange "%g", "%g"\n'
          '.Zrange "%g", "%g"\n.Create\nEnd With\nSolid.Subtract "ant:hfilm", "ant:hfr"\nSolid.Add "ant:frame", "ant:hsl"\n'
          'Solid.Insert "ant:block", "ant:hfilm"'
          % (r2 + 1, yc - Lh, yc + Lh, -r2 - 1, r2 + 1, r2 + 1, yc - Lh, yc + Lh, -r2 - 1, r2 + 1))
    elif "cdc" in P:                       # разрыв по постоянному току: прорезь dcg в левой половине перекладины на
        xb, g = float(P.get("dcx", 30.0)), float(P.get("dcg", 3.0))     # расстоянии dcx от оси, поперёк - ёмкость cdc, пФ
        yc = -hl - wl / 2
        H("dc cut", 'With Brick\n.Reset\n.Name "dccut"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
          '.Yrange "%g", "%g"\n.Zrange "-t", "t"\n.Create\nEnd With\nSolid.Subtract "ant:frame", "ant:dccut"'
          % (-xb - g / 2, -xb + g / 2, -hl - wl - 1, -hl + 1))
        if float(P["cdc"]) > 0:
            H("Cdc", 'With LumpedElement\n.Reset\n.SetName "Cdc"\n.Folder ""\n.SetType "RLCSerial"\n.SetR "0"\n'
              '.SetL "%g"\n.SetC "%g"\n.SetMonitor "True"\n.SetRadius "0.0"\n.SetP1 "False", "%.4f", "%.4f", "0"\n'
              '.SetP2 "False", "%.4f", "%.4f", "0"\n.SetInvert "False"\n.Wire ""\n.Position "end1"\n.Create\nEnd With'
              % (float(P.get("ldc", 0.0)) * 1e-9, float(P["cdc"]) * 1e-12, -xb - g / 2, yc, -xb + g / 2, yc))
    if "dcf" in P:                         # разрыв рамки с плёночным конденсатором «сэндвич» в ПЭ-корпусе
        dc_film(H, P, hl, wl)
    H("frame merge", 'Solid.Add "ant:armR", "ant:frame"\nSolid.Add "ant:armR", "ant:armL"')


def _brick(name, mat, x0, x1, y0, y1, z0, z1):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n'
            '.Zrange "%g", "%g"\n.Create\nEnd With' % (name, mat, x0, x1, y0, y1, z0, z1))


def dc_film(H, P, hl, wl):
    """Узел развязки по постоянному току в левой половине перекладины рамки (центр прорези x = -dcx, прорезь dcg):
    левая лопатка dcw x dch (продолжение левой рамки), правая лопатка 8 x dch (к трубке), латунные накладки tc сверху и
    снизу привинчены к правой лопатке и через плёнку фторопласта df перекрывают левую - конденсатор на две стороны.
    В модели плёнка толщиной dfm с eps, пересчитанной на ту же ёмкость (2,1 * dfm / df). Всё в ПЭ-корпусе (поз. корпус)."""
    t, h = float(P["t"]), float(P["t"]) / 2
    xg, g = -float(P.get("dcx", 30.0)), float(P.get("dcg", 3.0))
    Wl, Hp, Wr = float(P.get("dcw", 22.0)), float(P.get("dch", 22.0)), 8.0
    df, dfm, tc = float(P.get("df", 0.25)), float(P.get("dfm", 1.0)), float(P.get("tc", 1.0))
    yb = -hl - wl
    xl0, xl1, xr0, xr1 = xg - g / 2 - Wl, xg - g / 2, xg + g / 2, xg + g / 2 + Wr
    H("material FILM", 'With Material\n.Reset\n.Name "FILM"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n'
      '.Epsilon "%g"\n.Mu "1"\n.TanD "0.0003"\n.TanDFreq "2"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n'
      '.Colour "0.6", "0.9", "0.6"\n.Create\nEnd With' % (2.1 * dfm / df))
    H("dc paddles", _brick("padL", "PEC", xl0, xl1, yb, yb + Hp, -h, h) + "\n" +
      _brick("padR", "PEC", xr0, xr1, yb, yb + Hp, -h, h) +
      '\nSolid.Add "ant:frame", "ant:padL"\nSolid.Add "ant:frame", "ant:padR"\n' +
      _brick("dccut", "PEC", xl1, xr0, yb - 1, yb + Hp + 1, -t, t) + '\nSolid.Subtract "ant:frame", "ant:dccut"')
    H("dc film", _brick("filmT", "FILM", xl0 - 2, xr0, yb - 2, yb + Hp + 2, h, h + dfm) + "\n" +
      _brick("filmB", "FILM", xl0 - 2, xr0, yb - 2, yb + Hp + 2, -h - dfm, -h))
    yp0, yp1 = yb + 1.5, yb + Hp - 1.5
    H("dc plates", _brick("plT", "PEC", xl0 + 1.5, xr1, yp0, yp1, h + dfm, h + dfm + tc) + "\n" +
      _brick("plB", "PEC", xl0 + 1.5, xr1, yp0, yp1, -h - dfm - tc, -h - dfm) + "\n" +
      _brick("shT", "PEC", xr0, xr1, yp0, yp1, h, h + dfm) + "\n" + _brick("shB", "PEC", xr0, xr1, yp0, yp1, -h - dfm, -h) +
      '\nSolid.Add "ant:frame", "ant:plT"\nSolid.Add "ant:frame", "ant:plB"\nSolid.Add "ant:frame", "ant:shT"\n'
      'Solid.Add "ant:frame", "ant:shB"')
    zb = max(h + dfm + tc + 3.0, float(P["Tb"]))       # корпус узла = продолжение вкладыша влево (та же толщина)
    H("dc box", _brick("dcbox", "BLK", xl0 - 5, max(xr1 + 5, -float(P["Wb"])), min(yb - 5, -float(P["Lbk"])),
                       yb + Hp + 5, -zb, zb) +
      '\nSolid.Insert "ant:dcbox", "ant:frame"\nSolid.Insert "ant:dcbox", "ant:filmT"\nSolid.Insert "ant:dcbox", "ant:filmB"')


def res_strip_pts(P):
    """Резистивная полоса ширины ws снаружи по внешнему контуру правой лапы: тыльная кромка от y = ys0 до угла и
    торцевая кромка до кончика (по контуру vivlib.arm_outline, со скруглениями)."""
    Q = dict(P)
    Q["Lext"] = 0.0
    pr = np.array(V.arm_outline(Q))[:-1]
    ws, ys0 = float(P["ws"]), float(P.get("ys0", 0.3 * P["yd"]))
    # внешний контур: точки, не лежащие на кромке щели и на нижнем торце y = 0
    xs_ = V.xs_curve(pr[:, 1], P)
    outer = (pr[:, 0] > xs_ + 3.0) & (pr[:, 1] >= ys0)
    idx = np.where(outer)[0]
    # контур против часовой: тыльная кромка снизу вверх, затем торец к кончику - берём непрерывный отрезок
    seg = pr[idx[0]:idx[-1] + 1]
    seg = seg[np.r_[True, np.hypot(*np.diff(seg, axis=0).T) > 0.2]]
    tx, ty = np.gradient(seg[:, 0]), np.gradient(seg[:, 1])
    L_ = np.hypot(tx, ty)
    nx, ny = ty / L_, -tx / L_                        # наружу (контур против часовой -> правая нормаль)
    off = np.c_[seg[:, 0] + ws * nx, seg[:, 1] + ws * ny]
    poly = [tuple(p) for p in seg] + [tuple(p) for p in off[::-1]] + [tuple(seg[0])]
    return poly


def tongue_pts(P, n=60):
    """Язык вкладыша ПЭ вдоль щели от y = Lb до ytg: заполняет щель и закрывает кромки на (rsl - t/2) в сторону лап."""
    dl = float(P.get("rsl", 3.5)) - P["t"] / 2
    yy = np.linspace(P["Lb"] - 1.0, P["ytg"], n)
    xx = V.xs_curve(yy, P) + P["t"] / 2 + dl
    return [(float(x), float(y)) for x, y in zip(xx, yy)] + [(float(-x), float(y)) for x, y in zip(xx[::-1], yy[::-1])] + \
        [(float(xx[0]), float(yy[0]))]


def build_v7r(prj, P):
    """build_v7 + язык вкладыша ПЭ вдоль щели (ytg) + резистивная полоса (не применяется: резисторы запрещены)."""
    build_v7(prj, P)
    if float(P.get("ytg", 0.0)) > float(P["Lb"]) + 2:
        H = prj.model3d.add_to_history
        tz = float(P.get("tzg", P.get("rsl", 3.5)))
        H("tongue", V.extrude_pts("tongue", "BLK", tongue_pts(P), "%g" % (-tz), "%g" % (2 * tz)))
        tgt = "armR" if float(P.get("wl", 0.0)) > 0 else None
        H("tongue insert", 'Solid.Insert "ant:tongue", "ant:armR"' + ('' if tgt else '\nSolid.Insert "ant:tongue", "ant:armL"'))
    if float(P.get("nconn", 0.0)) > 0:     # розетка N на конце кабеля под вкладышем: фланец 25x25x2,5 + корпус Ø16
        H3 = prj.model3d.add_to_history
        yf = -float(P["Lbk"])                # фланец прижат к нижней грани вкладыша
        H3("nconn", 'With Brick\n.Reset\n.Name "nflange"\n.Component "ant"\n.Material "PEC"\n.Xrange "-12.5", "12.5"\n'
           '.Yrange "%g", "%g"\n.Zrange "-12.5", "12.5"\n.Create\nEnd With\n'
           'With Cylinder\n.Reset\n.Name "nbody"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "8"\n.InnerRadius "ro"\n'
           '.Axis "y"\n.Yrange "%g", "%g"\n.Xcenter "0"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With\n'
           'With Cylinder\n.Reset\n.Name "nhole"\n.Component "ant"\n.Material "PEC"\n.OuterRadius "%g"\n.InnerRadius "0"\n'
           '.Axis "y"\n.Yrange "%g", "%g"\n.Xcenter "0"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With\n'
           'Solid.Subtract "ant:nflange", "ant:nhole"\nSolid.Add "ant:armR", "ant:nflange"\nSolid.Add "ant:armR", "ant:nbody"'
           % (yf - 2.5, yf, yf - 26.0, yf - 2.5, float(P["rd"]), yf - 3.0, yf + 1.0))
    gp = float(P.get("gp", 0.0))
    if gp > 0:      # стенка генератора gp x gp (PEC) на конце кабеля в 10 мм от порта: оплётка с ней соединена,
        H2 = prj.model3d.add_to_history     # синфазный ток по оплётке отражается, а не уходит в границу
        yg = -float(P["Lext"]) + 10.0
        H2("gen plate", 'With Brick\n.Reset\n.Name "gplate"\n.Component "ant"\n.Material "PEC"\n.Xrange "%g", "%g"\n'
           '.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\nWith Cylinder\n.Reset\n.Name "ghole"\n'
           '.Component "ant"\n.Material "PEC"\n.OuterRadius "%g"\n.InnerRadius "0"\n.Axis "y"\n.Yrange "%g", "%g"\n'
           '.Xcenter "0"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With\nSolid.Subtract "ant:gplate", "ant:ghole"'
           % (-gp / 2, gp / 2, yg - 2.0, yg, -gp / 2, gp / 2, P["rd"], yg - 3.0, yg + 1.0))
    if float(P.get("ws", 0.0)) <= 0:
        return
    H = prj.model3d.add_to_history
    sig = 1.0 / (float(P["Rs"]) * float(P["t"]) * 1e-3)        # См/м: Rs (Ом/кв) = 1/(sig*t)
    H("material RES", 'With Material\n.Reset\n.Name "RES"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n.Epsilon "1"\n'
      '.Mu "1"\n.Kappa "%g"\n.Colour "0.2", "0.2", "0.2"\n.Create\nEnd With' % sig)
    pr = res_strip_pts(P)
    pl = [(-x, y) for x, y in pr][::-1]
    H("res R", V.extrude_pts("resR", "RES", pr, "-t/2", "t"))
    H("res L", V.extrude_pts("resL", "RES", pl, "-t/2", "t"))
    if float(P.get("wl", 0.0)) > 0:          # лапы и рамка - одно тело armR
        H("res insert", 'Solid.Insert "ant:resR", "ant:armR"\nSolid.Insert "ant:resL", "ant:armR"')
    else:
        H("res insert", 'Solid.Insert "ant:resR", "ant:armR"\nSolid.Insert "ant:resL", "ant:armL"')


F.build_feed = build_v7r


COMMON = dict(xe=1.5, rb=1.5, redge=1, t=3.0, rsl=0.0, eps_b=2.3, tand_b=0.0003, Wb=15.0, Tb=8.0, Lb=100.0,
              Lbk=110.0, nfer=3, cut_p=1.0, Lbal=80.0, fmin=0.1, fmax=5.5, Lext=250.0)


def shape(W, L, **kw):
    xg, yh = W / 2.0, float(L)
    yd = 0.48 * yh
    P = dict(COMMON)
    P.update(xg=xg, yh=yh, R=6.576 / yh, xc=0.9 * xg, yd=yd, Q=3.36 / yd, xa=12.0,
             fc=60.0 * xg / 321.0, ft=40.0 * xg / 321.0, yre=0.8 * yh)
    P.update(kw)
    return P


def run(tag, P):
    import json
    de = V.start_de()
    try:
        m = F.run_feed(de, P, tag)
    finally:
        de.close()
    print(json.dumps({k: v for k, v in m.items() if k != "params"}, ensure_ascii=False), flush=True)
    return m


if __name__ == "__main__":
    import json
    tag = sys.argv[1]
    P = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    if "W" in P:
        P = shape(P.pop("W"), P.pop("L"), **P)
    run(tag, P)
