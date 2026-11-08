"""Печатный «клевер» RHCP: скрещённые диполи-лепестки с кольцом задержки 270° на FR-4 1,5 мм,
коаксиал 0.086" (RG405) по оси, отражатель на расстоянии hr. CST 2024, Python 3.9.
Вся геометрия — выражения от параметров CST (модель параметрическая, её можно оптимизировать в самом CST).

Лепестки: X-диполь (верх +x / низ -x) питается напрямую, Y-диполь (верх +y / низ -y) — через кольцо 270°
(«пустая четверть» между X и Y) -> Y отстаёт на ~90° -> RHCP в +z (отражатель снизу).
Весь крест повёрнут на rot (45° — плечи по диагоналям квадратной ячейки)."""
import sys, os, math, time, json
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst, cst.interface, cst.results

ROOT = os.environ.get("CLOVER4_ROOT", os.path.dirname(os.path.abspath(__file__)))   # рабочая папка: проекты CST, runs/, final/
NS = 28          # точек по длине лепестка
NARC = 48        # точек на дуге кольца

# --- 4 антенны: полоса, расчётный диапазон, начальные размеры ---------------------------
ANT = {
    1: dict(f1=1.150, f2=1.300, fmin=0.90, fmax=1.60, epsr=4.55, tand=0.022),
    2: dict(f1=1.550, f2=1.610, fmin=1.25, fmax=1.90, epsr=4.55, tand=0.022),
    3: dict(f1=2.300, f2=2.500, fmin=1.90, fmax=2.90, epsr=4.50, tand=0.020),
    4: dict(f1=5.000, f2=5.200, fmin=4.30, fmax=5.90, epsr=4.40, tand=0.020),
    5: dict(f1=1.150, f2=1.610, fmin=0.90, fmax=2.00, epsr=4.55, tand=0.022),   # А1+А2 одной антенной
}


def base_params(k):
    """Начальное приближение: масштаб от антенны 1 (1,225 ГГц) по частоте."""
    a = ANT[k]
    f0 = 0.5 * (a["f1"] + a["f2"])
    s = 1.225 / f0
    p = {
        "Lx": 45.0 * s, "Wx": 22.0 * s, "Ly": 45.0 * s, "Wy": 22.0 * s,
        "rr": max(8.0 * s, 2.6), "wr": max(1.5 * s, 0.6), "w0": max(2.0 * s, 0.8), "wf": max(1.5 * s, 0.8),
        "kap": 0.0, "rot": 45.0, "hw": 0.0, "bal": 0.0, "db": 4.0, "wfb": 1.0, "rbal": 1.1, "abal": 240.0,
        "hr": 55.0 * s,
        "Lb": 100.0, "Lr": 100.0, "tsub": 1.5, "tcu": 0.035, "trf": 1.0, "Lc": 30.0, "bx": 0.0, "by": 0.0, "trs": 0.0, "lpw": 20.0, "tsf": 1.0, "pxr": 1.6, "ssl": -40.0, "mref": 2.0,
        "epsr": a["epsr"], "tand": a["tand"],
        # коаксиал RG405 (0.086"): жила 0,51, PTFE 1,68, оплётка-трубка 2,2
        "rpin": 0.255, "rd": 0.84, "ro": 1.10, "rpad": 1.45, "rtop": 0.6,
    }
    return p


# ---------------------------------------------------------------------------------------
def _f(x):
    return f"{x:.6f}"


def leaf_points(L, W, w0):
    """Контур лепестка в локальной системе (ось вдоль u), точки — выражения CST.
    s — доля длины; полуширина hw(s) = w0/2*(1-s) + W/2*sqrt(1-(2s-1)^2); изгиб — поворот на kap*s^2 (град)."""
    ss = [(1 - math.cos(math.pi * i / NS)) / 2 for i in range(NS + 1)]
    up, lo = [], []
    for i, s in enumerate(ss):
        e = math.sqrt(max(0.0, 1 - (2 * s - 1) ** 2))
        hw = f"({w0}/2*{_f(1 - s)}+{W}/2*{_f(e)})"
        b = f"(kap*pi/180*{_f(s * s)})"
        R = f"(rr+{L}*{_f(s)})"
        def pt(sign):
            return (f"{R}*cos({b})-({sign}{hw})*sin({b})", f"{R}*sin({b})+({sign}{hw})*cos({b})")
        up.append(pt("+"))
        if i < NS:                    # кончик (s=1, hw=0) только один раз
            lo.append(pt("-"))
    return up + lo[::-1]


def extrude_vba(name, comp, mat, pts, ang, z0, hgt):
    """Плоская фигура по списку точек (выражения) в системе, повёрнутой на ang (выражение, град)."""
    lines = [f'With Extrude\n.Reset\n.Name "{name}"\n.Component "{comp}"\n.Material "{mat}"',
             '.Mode "Pointlist"', f'.Height "{hgt}"', '.Twist "0.0"', '.Taper "0.0"',
             f'.Origin "0.0", "0.0", "{z0}"',
             f'.Uvector "cos(({ang})*pi/180)", "sin(({ang})*pi/180)", "0.0"',
             f'.Vvector "-sin(({ang})*pi/180)", "cos(({ang})*pi/180)", "0.0"',
             f'.Point "{pts[0][0]}", "{pts[0][1]}"']
    lines += [f'.LineTo "{x}", "{y}"' for x, y in pts[1:]]
    lines += [f'.LineTo "{pts[0][0]}", "{pts[0][1]}"', '.Create\nEnd With']
    return "\n".join(lines)


def arc_points(a1, a2):
    """Кольцо (дуга) радиуса rr шириной wr от угла a1 до a2 (град, числа; a2 > a1)."""
    n = NARC
    th = [a1 + (a2 - a1) * i / n for i in range(n + 1)]
    out = [(f"(rr+wr/2)*{_f(math.cos(math.radians(t)))}", f"(rr+wr/2)*{_f(math.sin(math.radians(t)))}") for t in th]
    inn = [(f"(rr-wr/2)*{_f(math.cos(math.radians(t)))}", f"(rr-wr/2)*{_f(math.sin(math.radians(t)))}") for t in th]
    return out + inn[::-1]


def cyl(name, comp, mat, ro, ri, z1, z2):
    return (f'With Cylinder\n.Reset\n.Name "{name}"\n.Component "{comp}"\n.Material "{mat}"\n'
            f'.OuterRadius "{ro}"\n.InnerRadius "{ri}"\n.Axis "z"\n.Zrange "{z1}", "{z2}"\n'
            f'.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With')


def brick(name, comp, mat, x1, x2, y1, y2, z1, z2):
    return (f'With Brick\n.Reset\n.Name "{name}"\n.Component "{comp}"\n.Material "{mat}"\n'
            f'.Xrange "{x1}", "{x2}"\n.Yrange "{y1}", "{y2}"\n.Zrange "{z1}", "{z2}"\n.Create\nEnd With')


def build(prj, k, P, path, ff=True):
    a = ANT[k]
    m = prj.model3d
    n = [0]

    def h(name, vba):
        n[0] += 1
        m.add_to_history(f"{n[0]:03d} {name}", vba)

    h("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    h("params", "\n".join(f'MakeSureParameterExists "{kk}", "{v}"' for kk, v in P.items()))
    h("materials", f'''With Material
.Reset
.Name "FR4"
.FrqType "all"
.Type "Normal"
.Epsilon "epsr"
.Mu "1"
.TanD "tand"
.TanDFreq "{0.5 * (a["f1"] + a["f2"]):.3f}"
.TanDGiven "True"
.TanDModel "ConstTanD"
.Colour "0.45", "0.65", "0.35"
.Create
End With
With Material
.Reset
.Name "PTFE"
.FrqType "all"
.Type "Normal"
.Epsilon "2.1"
.Mu "1"
.TanD "0.0003"
.TanDFreq "{0.5 * (a["f1"] + a["f2"]):.3f}"
.TanDGiven "True"
.TanDModel "ConstTanD"
.Colour "0.9", "0.9", "0.9"
.Create
End With''')
    zt, zb = "tsub", "-tcu"
    # подложка
    h("substrate", brick("fr4", "board", "FR4", "-Lb/2+bx", "Lb/2+bx", "-Lb/2+by", "Lb/2+by", "0", "tsub"))
    # верхний слой: лепестки +x (0°) и +y (90°), кольцо 90..360 (пустая четверть 0..90), полоска 0..rr по 0°, площадка жилы
    top = []
    top.append(extrude_vba("armXt", "top", "PEC", leaf_points("Lx", "Wx", "w0"), "rot", zt, "tcu"))
    top.append(extrude_vba("armYt", "top", "PEC", leaf_points("Ly", "Wy", "w0"), "rot+90", zt, "tcu"))
    top.append(extrude_vba("ringt", "top", "PEC", arc_points(90.0, 363.0), "rot", zt, "tcu"))
    # торец полоски — «домик» с углами на средней линии кольца: медь целиком внутри кольца, без микровыступов
    xe = "((rr)^2-(wf/2)^2)^0.5"
    top.append(extrude_vba("feedt", "top", "PEC",
                           [("0", "-wf/2"), (xe, "-wf/2"), ("rr+wr/4", "0"), (xe, "wf/2"), ("0", "wf/2")], "rot", zt, "tcu"))
    top.append(cyl("padt", "top", "PEC", "rtop", "0", "tsub", "tsub+tcu"))
    h("top layer", "\n".join(top))
    h("top union", '\n'.join(f'Solid.Add "top:armXt", "top:{s}"' for s in ("armYt", "ringt", "feedt", "padt")))
    # нижний слой: лепестки -x (180°) и -y (270°), кольцо 270..540 (пустая четверть 180..270), полоска по 180°, площадка оплётки
    bot = []
    bot.append(extrude_vba("armXb", "bot", "PEC", leaf_points("Lx", "Wx", "w0"), "rot+180", zb, "tcu"))
    bot.append(extrude_vba("armYb", "bot", "PEC", leaf_points("Ly", "Wy", "w0"), "rot+270", zb, "tcu"))
    bot.append(extrude_vba("ringb", "bot", "PEC", arc_points(270.0, 543.0), "rot", zb, "tcu"))
    bot.append(extrude_vba("feedb", "bot", "PEC",
                           [("rd+0.1", "-wf/2"), (xe, "-wf/2"), ("rr+wr/4", "0"), (xe, "wf/2"), ("rd+0.1", "wf/2")],
                           "rot+180", zb, "tcu"))
    bot.append(cyl("padb", "bot", "PEC", "rpad", "rd", "-tcu", "0"))
    h("bottom layer", "\n".join(bot))
    h("bottom union", '\n'.join(f'Solid.Add "bot:armXb", "bot:{s}"' for s in ("armYb", "ringb", "feedb", "padb")))
    # коаксиал: жила до верхней меди, PTFE до платы, трубка-оплётка до платы; отражатель с пайкой оплётки
    noref = float(P.get("noref", 0)) > 0   # без экрана: одна плата, SMA (отрезок коаксиала Lc) сзади, дискретный порт
    zp = "-Lc" if noref else "-hr-trf-trs-Lc"
    rsub = []
    if not noref and float(P.get("trs", 0)) > 0:   # плата-экран: медь сверху (trf) на FR-4 толщиной trs
        rsub = [brick("rsub", "refl", "FR4", "-Lr/2+bx", "Lr/2+bx", "-Lr/2+by", "Lr/2+by", "-hr-trf-trs", "-hr-trf"),
                'Solid.Insert "refl:rsub", "coax:ptfe"', 'Solid.Insert "refl:rsub", "coax:tube"']
    if noref and float(P.get("sma", 0)) > 0:
        # у конца кабеля — корпус SMA 6 мм (жила r0.64, PTFE r2.1, 50 Ом) + шайба к экрану RG405; порт на зазоре 1,46 мм
        z2 = "-Lc+6"
        h("coax", "\n".join([
            cyl("pin", "coax", "PEC", "rpin", "0", z2, "tsub+tcu"),
            cyl("ptfe", "coax", "PTFE", "rd", "0", z2, "-tcu"),
            cyl("tube", "coax", "PEC", "ro", "rd", z2, "0"),
            cyl("pins", "coax", "PEC", "0.64", "0", zp, z2),
            cyl("ptfes", "coax", "PTFE", "2.1", "0.64", zp, z2),
            cyl("tubes", "coax", "PEC", "2.6", "2.1", zp, z2),
            cyl("washer", "coax", "PEC", "2.6", "rd", z2, "-Lc+6.5"),
            'Solid.Insert "coax:ptfe", "coax:pin"',
            'Solid.Insert "board:fr4", "coax:pin"',
            'Solid.Add "coax:tube", "coax:washer"',
            'Solid.Add "coax:tube", "coax:tubes"',
            'Solid.Add "coax:pin", "coax:pins"',
            'Solid.Add "bot:armXb", "coax:tube"',
            'Solid.Add "top:armXt", "coax:pin"',
        ]))
    elif noref:
        h("coax", "\n".join([
            cyl("pin", "coax", "PEC", "rpin", "0", zp, "tsub+tcu"),
            cyl("ptfe", "coax", "PTFE", "rd", "0", zp, "-tcu"),
            cyl("tube", "coax", "PEC", "ro", "rd", zp, "0"),
            'Solid.Insert "coax:ptfe", "coax:pin"',
            'Solid.Insert "board:fr4", "coax:pin"',
            'Solid.Add "bot:armXb", "coax:tube"',
            'Solid.Add "top:armXt", "coax:pin"',
        ]))
    else:
      h("coax", "\n".join([
        cyl("pin", "coax", "PEC", "rpin", "0", zp, "tsub+tcu"),
        cyl("ptfe", "coax", "PTFE", "rd", "0", zp, "-tcu"),
        cyl("tube", "coax", "PEC", "ro", "rd", zp, "0"),
        brick("refl", "refl", "PEC", "-Lr/2+bx", "Lr/2+bx", "-Lr/2+by", "Lr/2+by", "-hr-trf", "-hr"),
    ] + rsub + [
        'Solid.Insert "coax:ptfe", "coax:pin"',
        'Solid.Insert "board:fr4", "coax:pin"',
        'Solid.Insert "refl:refl", "coax:ptfe"',
        'Solid.Add "refl:refl", "coax:tube"',
        'Solid.Add "bot:armXb", "refl:refl"',
        'Solid.Add "top:armXt", "coax:pin"',
    ]))
    if not noref and float(P.get("hw", 0)) > 0:   # бортик чаши по периметру отражателя (толщина trf, высота hw от отражателя вверх)
        h("rim", "\n".join([
            brick("rimo", "refl", "PEC", "-Lr/2", "Lr/2", "-Lr/2", "Lr/2", "-hr", "-hr+hw"),
            brick("rimi", "refl", "PEC", "-Lr/2+trf", "Lr/2-trf", "-Lr/2+trf", "Lr/2-trf", "-hr", "-hr+hw"),
            'Solid.Subtract "refl:rimo", "refl:rimi"',
            'Solid.Add "bot:armXb", "refl:rimo"',
        ]))
    if not noref and float(P.get("bal", 0)) > 0:   # симметрирующий стержень: отражатель -> верхний слой (в пустой четверти нижнего кольца, 240°)
        ang = "(rot+abal)*pi/180"
        h("balun rod", "\n".join([
            f'With Cylinder\n.Reset\n.Name "rod"\n.Component "bal"\n.Material "PEC"\n.OuterRadius "rbal"\n.InnerRadius "0"\n'
            f'.Axis "z"\n.Zrange "-hr", "tsub+tcu"\n.Xcenter "db*cos({ang})"\n.Ycenter "db*sin({ang})"\n'
            f'.Segments "0"\n.Create\nEnd With',
            extrude_vba("rodstrip", "bal", "PEC", [("0", "-wfb/2"), ("db", "-wfb/2"), ("db", "wfb/2"), ("0", "wfb/2")],
                        "rot+abal", "tsub", "tcu"),
            'Solid.Insert "board:fr4", "bal:rod"',
            'Solid.Add "bal:rod", "bal:rodstrip"',
            'Solid.Add "top:armXt", "bal:rod"',
            'Solid.Add "bot:armXb", "top:armXt"',
        ]))
    if noref and float(P.get("dport", 0)) > 0:
        p1, p2 = ("0.64", "2.1") if float(P.get("sma", 0)) > 0 else ("rpin", "rd")
        h("port", f'''With DiscretePort
.Reset
.PortNumber "1"
.Type "SParameter"
.Label ""
.Impedance "50.0"
.VoltagePortImpedance "0.0"
.Voltage "1.0"
.Current "1.0"
.SetP1 "False", "{p1}", "0", "-Lc"
.SetP2 "False", "{p2}", "0", "-Lc"
.InvertDirection "False"
.LocalCoordinates "False"
.Monitor "True"
.Radius "0.0"
.Wire ""
.Position "end1"
.Create
End With''')
    else:
      h("port", f'''With Port
.Reset
.PortNumber "1"
.Label ""
.NumberOfModes "1"
.AdjustPolarization "False"
.PolarizationAngle "0.0"
.ReferencePlaneDistance "0"
.TextSize "50"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "True"
.ClipPickedPortToBound "False"
.Xrange "-pxr", "pxr"
.Yrange "-pxr", "pxr"
.Zrange "{zp}", "{zp}"
.Shield "PEC"
.SingleEnded "False"
.Create
End With''')
    h("frequency", f'Solver.FrequencyRange "{a["fmin"]}", "{a["fmax"]}"')
    h("background", 'With Background\n.Type "Normal"\n.Epsilon "1"\n.Mu "1"\n'
      '.XminSpace "0"\n.XmaxSpace "0"\n.YminSpace "0"\n.YmaxSpace "0"\n.ZminSpace "0"\n.ZmaxSpace "0"\nEnd With')
    zmin_b = "expanded open" if (noref and float(P.get("dport", 0)) > 0) else "open"
    h("boundary", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n'
      f'.Ymax "expanded open"\n.Zmin "{zmin_b}"\n.Zmax "expanded open"\n.ApplyInAllDirections "False"\nEnd With')
    fc = 0.5 * (a["f1"] + a["f2"])
    for f in ((a["f1"], fc, a["f2"]) if ff else ()):
        h(f"ff {f:g}", f'With Monitor\n.Reset\n.Name "ff_{f:g}"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          f'.Frequency "{f:g}"\n.Create\nEnd With')
    # широкополосный зонд дальнего поля в зените (theta=0, phi=0)
    h("probe", '''With Probe
.Reset
.ID 0
.AutoLabel 1
.Field "efarfield"
.Orientation "All"
.SetCoordinateSystemType "spherical"
.SetPosition1 "0"
.SetPosition2 "0"
.SetPosition3 "10000"
.Origin "zero"
.Create
End With''')
    h("mesh", '''With Mesh
.MeshType "PBA"
.SetCreator "High Frequency"
.AutomeshRefineAtPecLines "True", "mref"
.UseRatioLimit "True"
.RatioLimit "20"
.LinesPerWavelength "lpw"
.MinimumStepNumber "10"
.Automesh "True"
End With''')
    if P.get("msw", 0) > 0:   # Mesh.LinesPerWavelength в CST 2024 сетку не меняет — шаги на волну задаются тут
        h("mesh settings", f'With MeshSettings\n.SetMeshType "Hex"\n.Set "StepsPerWaveNear", "{P["msw"]:g}"\n'
          f'.Set "StepsPerWaveFar", "{P["msw"]:g}"\nEnd With')
    h("solver", '''With Solver
.Method "Hexahedral"
.CalculationType "TD-S"
.StimulationPort "All"
.StimulationMode "All"
.SteadyStateLimit "ssl"
.MeshAdaption "False"
.AutoNormImpedance "True"
.NormingImpedance "50"
.SParaSymmetry "False"
.StoreTDResultsInCache "False"
.TimeStepStabilityFactor "tsf"
End With''' + ('\nWith Solver\n.AdaptivePortMeshing "False"\nEnd With' if float(P.get("apm", 1)) == 0 else "")
      + ('\nWith Solver\n.UseVariablePMLLayerSizeStandard "True"\nEnd With' if float(P.get("vpml", 0)) > 0 else "")
      + ('\nWith Solver\n.HardwareAcceleration "True"\n.MaximumNumberOfGPUs "1"\nEnd With' if float(P.get("gpu", 0)) > 0 else ""))
    prj.save(path, allow_overwrite=True)


def new_project(k, P=None, de=None, tag="", ff=True):
    P = P or base_params(k)
    de = de or cst.interface.DesignEnvironment.new()
    de.set_quiet_mode(True)
    prj = de.new_mws()
    path = os.path.join(ROOT, f"clover_A{k}{tag}.cst")
    build(prj, k, P, path, ff)
    return de, prj, path


if __name__ == "__main__":
    k = int(sys.argv[1])
    de, prj, path = new_project(k)
    print("built", path, flush=True)
