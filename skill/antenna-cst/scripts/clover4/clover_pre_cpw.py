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
        "rpin": 0.255, "rd": 0.84, "ro": 1.10, "rpad": 1.45, "rtop": 0.6, "dcab": 70.71, "pg": 0.6, "lsx": 0.0,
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


CA = "((rot+180)*pi/180)"          # направление кабеля — вдоль нижнего лепестка X-
CX, CY = f"dcab*cos({CA})", f"dcab*sin({CA})"   # точка, где кабель уходит с платы вниз (угол ячейки)
ZC = "(-tcu-ro)"                   # ось кабеля, лежащего под нижней медью


CABROT = [None]   # численное направление кабеля (rot+180, град) для цилиндров вдоль осей


def _circ_extrude(name, comp, mat, r, s0, L, n=24):
    A = CABROT[0]
    if A is not None:
        c, sn = math.cos(math.radians(A)), math.sin(math.radians(A))
        if abs(abs(c) - 1) < 1e-9 or abs(abs(sn) - 1) < 1e-9:   # кабель вдоль оси x или y — обычный цилиндр
            ax = "x" if abs(abs(c) - 1) < 1e-9 else "y"
            sg = round(c if ax == "x" else sn)
            a1, a2 = (f"({s0})", f"({s0})+({L})") if sg > 0 else (f"-(({s0})+({L}))", f"-({s0})")
            o1, o2 = ("Ycenter", "Zcenter") if ax == "x" else ("Xcenter", "Zcenter")
            return (f'With Cylinder\n.Reset\n.Name "{name}"\n.Component "{comp}"\n.Material "{mat}"\n'
                    f'.OuterRadius "{r}"\n.InnerRadius "0"\n.Axis "{ax}"\n.{ax.upper()}range "{a1}", "{a2}"\n'
                    f'.{o1} "0"\n.{o2} "{ZC}"\n.Segments "0"\n.Create\nEnd With')
    return _circ_extrude_poly(name, comp, mat, r, s0, L, n)


def _circ_extrude_poly(name, comp, mat, r, s0, L, n=24):
    """Горизонтальный круговой цилиндр радиуса r вдоль направления кабеля CA от s0 на длину L (многоугольник n)."""
    pts = [(f"({r})*{_f(math.cos(2 * math.pi * i / n))}", f"({r})*{_f(math.sin(2 * math.pi * i / n))}") for i in range(n)]
    lines = [f'With Extrude\n.Reset\n.Name "{name}"\n.Component "{comp}"\n.Material "{mat}"', '.Mode "Pointlist"',
             f'.Height "{L}"', '.Twist "0.0"', '.Taper "0.0"',
             f'.Origin "({s0})*cos({CA})", "({s0})*sin({CA})", "{ZC}"',
             f'.Uvector "-sin({CA})", "cos({CA})", "0.0"', '.Vvector "0.0", "0.0", "1.0"',
             f'.Point "{pts[0][0]}", "{pts[0][1]}"']
    lines += [f'.LineTo "{x}", "{y}"' for x, y in pts[1:]]
    lines += [f'.LineTo "{pts[0][0]}", "{pts[0][1]}"', '.Create\nEnd With']
    return "\n".join(lines)


def _sphere(name, comp, mat, r, x, y, z):
    return (f'With Sphere\n.Reset\n.Name "{name}"\n.Component "{comp}"\n.Material "{mat}"\n.Axis "z"\n'
            f'.CenterRadius "{r}"\n.TopRadius "0"\n.BottomRadius "0"\n.Center "{x}", "{y}", "{z}"\n.Segments "0"\n'
            f'.Create\nEnd With')


def _vcyl(name, comp, mat, r, x, y, z1, z2, ri="0"):
    return (f'With Cylinder\n.Reset\n.Name "{name}"\n.Component "{comp}"\n.Material "{mat}"\n'
            f'.OuterRadius "{r}"\n.InnerRadius "{ri}"\n.Axis "z"\n.Zrange "{z1}", "{z2}"\n'
            f'.Xcenter "{x}"\n.Ycenter "{y}"\n.Segments "0"\n.Create\nEnd With')


def cable_rod(P):
    """cab=2: внешняя поверхность RG405 — сплошной пруток ro (внутренность кабеля — линия 50 Ом, её не моделируем):
    от центра под нижним лепестком X- (пайка полосой 1 мм до 0,9 длины лепестка), до угла ячейки (dcab), вниз на Lc
    в открытую границу. Жила — короткий штырь сквозь плату; порт — сосредоточенный, в отверстии нижней площадки
    (от жилы до края площадки rd). cab=4: оплётка срезана на rd+0.4+lsx от центра, порт на срезе (зазор pg)."""
    sc0 = "(rd+0.4+lsx)" if float(P.get("cab", 0)) >= 4 else "(rd+0.4)"
    L = [
        _circ_extrude("rodh", "coax", "PEC", "ro", sc0, f"dcab-{sc0}"),
        _sphere("rods0", "coax", "PEC", "ro", CX, CY, ZC),
        _vcyl("rodv", "coax", "PEC", "ro", CX, CY, "-Lc", ZC),
        'Solid.Add "coax:rodh", "coax:rods0"', 'Solid.Add "coax:rodh", "coax:rodv"',
        extrude_vba("solder", "coax", "PEC", [(sc0, "-0.5"), ("(rr+0.9*Lx)", "-0.5"), ("(rr+0.9*Lx)", "0.5"), (sc0, "0.5")],
                    "rot+180", "-tcu-0.3", "0.3"),
        'Solid.Add "coax:rodh", "coax:solder"',
    ]
    if float(P.get("cab", 0)) >= 4:
        # cab=4: жила от среза оплётки (sc0) по оси кабеля к центру, изгиб, вверх сквозь плату — весь открытый
        # отрезок жилы в модели; порт — на срезе кабеля, от торца жилы (sc0-0.3) до торца прутка (sc0), вдоль оси кабеля
        L += [_circ_extrude("pin", "coax", "PEC", "rpin", "0", f"{sc0}-pg"),
              _sphere("pinc", "coax", "PEC", "rpin", "0", "0", ZC),
              _vcyl("pinup", "coax", "PEC", "rpin", "0", "0", ZC, "tsub+tcu"),
              'Solid.Add "coax:pin", "coax:pinc"', 'Solid.Add "coax:pin", "coax:pinup"']
    else:
        L += [_vcyl("pin", "coax", "PEC", "rpin", "0", "0", "-tcu", "tsub+tcu")]
    L += ['Solid.Insert "board:fr4", "coax:pin"',
          'Solid.Add "bot:armXb", "coax:rodh"', 'Solid.Add "top:armXt", "coax:pin"']
    return "\n".join(L)


def port4_points(x0="0", y0="0", suf=""):
    """cab=4: точки сосредоточенного порта на срезе кабеля (выражения; x0/y0 — центр антенны, suf — суффикс _k)."""
    ca = f"((rot{suf}+180)*pi/180)"
    s1, s2 = f"(rd{suf}+0.4+lsx{suf}-pg{suf})", f"(rd{suf}+0.4+lsx{suf})"
    zc = f"(-tcu-ro{suf})"
    p1 = (f"{x0}+{s1}*cos({ca})", f"{y0}+{s1}*sin({ca})", zc)
    p2 = (f"{x0}+{s2}*cos({ca})", f"{y0}+{s2}*sin({ca})", zc)
    return p1, p2


SP3 = "(rd+0.4+5)"   # cab=3: плоскость внутреннего волноводного порта — 5 мм коаксиала от среза оплётки


def cable_port(P):
    """cab=3: кабель вдоль нижнего лепестка X-, как cab=1, но настоящий коаксиал (жила/PTFE/оплётка) только на первых
    5 мм от среза оплётки; там внутренний волноводный порт, за ним кабель — сплошной пруток ro (внутренность — линия
    50 Ом, на КСВН не влияет), до угла ячейки dcab и вниз на Lc в открытую границу. Порт окружён металлом:
    медь нижнего слоя сверху и пластинка 0,2 мм за плоскостью порта (на стороне прутка)."""
    sc0 = "(rd+0.4)"
    w = "(ro+0.4)"
    L = [
        _circ_extrude("tube3", "coax", "PEC", "ro", sc0, "5"),
        _circ_extrude("ptfe3", "coax", "PTFE", "rd", "0", SP3),
        _circ_extrude("pin3", "coax", "PEC", "rpin", "0", SP3),
        _sphere("pinc", "coax", "PEC", "rpin", "0", "0", ZC),
        _vcyl("pinup", "coax", "PEC", "rpin", "0", "0", ZC, "tsub+tcu"),
        'Solid.Add "coax:pin3", "coax:pinc"', 'Solid.Add "coax:pin3", "coax:pinup"',
        'Solid.Insert "coax:tube3", "coax:ptfe3"', 'Solid.Insert "coax:ptfe3", "coax:pin3"',
        'Solid.Insert "board:fr4", "coax:pin3"',
        _circ_extrude("rodh", "coax", "PEC", "ro", SP3, f"dcab-{SP3}"),
        _sphere("rods0", "coax", "PEC", "ro", CX, CY, ZC),
        _vcyl("rodv", "coax", "PEC", "ro", CX, CY, "-Lc", ZC),
        'Solid.Add "coax:rodh", "coax:rods0"', 'Solid.Add "coax:rodh", "coax:rodv"',
        extrude_vba("flange", "coax", "PEC", [(SP3, f"-{w}"), (f"{SP3}+0.2", f"-{w}"), (f"{SP3}+0.2", w), (SP3, w)],
                    "rot+180", f"{ZC}-{w}", f"ro+{w}"),
        'Solid.Add "coax:rodh", "coax:flange"',
        extrude_vba("solder", "coax", "PEC", [(sc0, "-0.5"), ("(rr+0.9*Lx)", "-0.5"), ("(rr+0.9*Lx)", "0.5"), (sc0, "0.5")],
                    "rot+180", "-tcu-0.3", "0.3"),
        'Solid.Add "coax:rodh", "coax:solder"', 'Solid.Add "coax:rodh", "coax:tube3"',
        'Solid.Add "bot:armXb", "coax:rodh"', 'Solid.Add "top:armXt", "coax:pin3"',
    ]
    return "\n".join(L)


def port3_vba(num, x0="0", y0="0", label=""):
    """Внутренний волноводный порт cab=3 (кабель вдоль оси x или y; x0/y0 — центр антенны в глобальных осях)."""
    A = CABROT[0]
    c, sn = math.cos(math.radians(A)), math.sin(math.radians(A))
    ax = "x" if abs(abs(c) - 1) < 1e-9 else "y"
    sg = round(c if ax == "x" else sn)
    q = f"({'' if sg > 0 else '-'}{SP3})"
    lat = ("-(ro+0.2)", "(ro+0.2)")
    if ax == "x":
        xr, yr = (f"{x0}+{q}", f"{x0}+{q}"), (f"{y0}+{lat[0]}", f"{y0}+{lat[1]}")
    else:
        xr, yr = (f"{x0}+{lat[0]}", f"{x0}+{lat[1]}"), (f"{y0}+{q}", f"{y0}+{q}")
    orient = ax + ("max" if sg > 0 else "min")
    return f'''With Port
.Reset
.PortNumber "{num}"
.Label "{label}"
.NumberOfModes "1"
.AdjustPolarization "False"
.PolarizationAngle "0.0"
.ReferencePlaneDistance "0"
.TextSize "50"
.Coordinates "Free"
.Orientation "{orient}"
.PortOnBound "False"
.ClipPickedPortToBound "False"
.Xrange "{xr[0]}", "{xr[1]}"
.Yrange "{yr[0]}", "{yr[1]}"
.Zrange "{ZC}-ro-0.2", "-tcu"
.Shield "PEC"
.SingleEnded "False"
.Create
End With'''


def cable_along_arm(P):
    """cab=1: RG405 от центра лежит под нижним лепестком X- (оплётка припаяна полосой wsol на длине lsol),
    доходит до угла ячейки (dcab от центра) и уходит вниз на Lc в открытую границу (корпус SMA на конце, если sma=1).
    Жила у центра изгибается вверх и проходит плату. Оплётка снята на sc0 = rd+0.4 от центра."""
    sc0 = "(rd+0.4)"
    zb2 = "-Lc+6" if float(P.get("sma", 0)) > 0 else "-Lc"
    L = [
        # оплётка (сплошные тела, потом из них вырезается PTFE)
        _circ_extrude("tubeh", "coax", "PEC", "ro", sc0, f"dcab-{sc0}"),
        _sphere("tubes0", "coax", "PEC", "ro", CX, CY, ZC),
        _vcyl("tubev", "coax", "PEC", "ro", CX, CY, zb2, ZC),
        'Solid.Add "coax:tubeh", "coax:tubes0"', 'Solid.Add "coax:tubeh", "coax:tubev"',
        # PTFE
        _circ_extrude("ptfeh", "coax", "PTFE", "rd", "0", "dcab"),
        _sphere("ptfes0", "coax", "PTFE", "rd", CX, CY, ZC),
        _vcyl("ptfev", "coax", "PTFE", "rd", CX, CY, zb2, ZC),
        'Solid.Add "coax:ptfeh", "coax:ptfes0"', 'Solid.Add "coax:ptfeh", "coax:ptfev"',
        # жила: по кабелю, изгиб в центре вверх сквозь плату
        _circ_extrude("pinh", "coax", "PEC", "rpin", "0", "dcab"),
        _sphere("pins0", "coax", "PEC", "rpin", CX, CY, ZC),
        _vcyl("pinv", "coax", "PEC", "rpin", CX, CY, zb2, ZC),
        _sphere("pinc", "coax", "PEC", "rpin", "0", "0", ZC),
        _vcyl("pinup", "coax", "PEC", "rpin", "0", "0", ZC, "tsub+tcu"),
        'Solid.Add "coax:pinh", "coax:pins0"', 'Solid.Add "coax:pinh", "coax:pinv"',
        'Solid.Add "coax:pinh", "coax:pinc"', 'Solid.Add "coax:pinh", "coax:pinup"',
        'Solid.Insert "coax:tubeh", "coax:ptfeh"',
        'Solid.Insert "coax:ptfeh", "coax:pinh"',
        'Solid.Insert "board:fr4", "coax:pinh"',
        # пайка оплётки к нижнему лепестку: полоса wsol x hsol на длине lsol
        extrude_vba("solder", "coax", "PEC", [(sc0, "-0.5"), ("(rr+0.9*Lx)", "-0.5"), ("(rr+0.9*Lx)", "0.5"), (sc0, "0.5")],
                    "rot+180", "-tcu-0.3", "0.3"),
        'Solid.Add "coax:tubeh", "coax:solder"',
    ]
    if float(P.get("sma", 0)) > 0:
        L += [_vcyl("pinsma", "coax", "PEC", "0.64", CX, CY, "-Lc", zb2),
              _vcyl("tubesma", "coax", "PEC", "2.6", CX, CY, "-Lc", zb2),
              _vcyl("ptfesma", "coax", "PTFE", "2.1", CX, CY, "-Lc", zb2),
              'Solid.Insert "coax:tubesma", "coax:ptfesma"', 'Solid.Insert "coax:ptfesma", "coax:pinsma"',
              _vcyl("washer", "coax", "PEC", "2.6", CX, CY, zb2, "-Lc+6.5", ri="rd"),
              'Solid.Add "coax:tubeh", "coax:washer"', 'Solid.Add "coax:tubeh", "coax:tubesma"',
              'Solid.Add "coax:pinh", "coax:pinsma"']
    L += ['Solid.Add "bot:armXb", "coax:tubeh"', 'Solid.Add "top:armXt", "coax:pinh"']
    return "\n".join(L)


def fix_dcab(P):
    """dtip>0: кабель уходит вниз у кончика лепестка X- (rr+Lx+dtip), а не в углу ячейки."""
    if float(P.get("dtip", 0)) > 0:
        P["dcab"] = round(float(P["rr"]) + float(P["Lx"]) + float(P["dtip"]), 4)
    return P


def build(prj, k, P, path, ff=True):
    fix_dcab(P)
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
    if float(P.get("brot", 0)) != 0:   # плата повёрнута на brot (сетка идёт вдоль лепестков и кабеля)
        cxr = "(bx*cos(brot*pi/180)+by*sin(brot*pi/180))"
        cyr = "(-bx*sin(brot*pi/180)+by*cos(brot*pi/180))"
        sq = [(f"{cxr}-Lb/2", f"{cyr}-Lb/2"), (f"{cxr}+Lb/2", f"{cyr}-Lb/2"), (f"{cxr}+Lb/2", f"{cyr}+Lb/2"),
              (f"{cxr}-Lb/2", f"{cyr}+Lb/2")]
        h("substrate", extrude_vba("fr4", "board", "FR4", sq, "brot", "0", "tsub"))
    else:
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
    cab = float(P.get("cab", 0)) if noref else 0.0
    CABROT[0] = float(P["rot"]) + 180.0
    if cab == 3:
        h("coax", cable_port(P))
    elif cab >= 2:
        h("coax", cable_rod(P))
    elif cab > 0:
        h("coax", cable_along_arm(P))
    elif noref and float(P.get("sma", 0)) > 0:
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
    if cab == 3:
        h("port", port3_vba(1))
    elif cab >= 2 or (noref and float(P.get("dport", 0)) > 0):
        p1, p2 = ("0.64", "2.1") if float(P.get("sma", 0)) > 0 else ("rpin", "rd")
        q1, q2 = (p1, "0", "-Lc"), (p2, "0", "-Lc")
        if cab >= 4:
            q1, q2 = port4_points()
        elif cab >= 2:
            q1, q2 = ("rpin", "0", "-tcu"), ("rd", "0", "-tcu")
        h("port", f'''With DiscretePort
.Reset
.PortNumber "1"
.Type "SParameter"
.Label ""
.Impedance "50.0"
.VoltagePortImpedance "0.0"
.Voltage "1.0"
.Current "1.0"
.SetP1 "False", "{q1[0]}", "{q1[1]}", "{q1[2]}"
.SetP2 "False", "{q2[0]}", "{q2[1]}", "{q2[2]}"
.InvertDirection "False"
.LocalCoordinates "False"
.Monitor "True"
.Radius "0.0"
.Wire ""
.Position "end1"
.Create
End With''')
    else:
      px0, py0 = (CX, CY) if (noref and float(P.get("cab", 0)) > 0) else ("0", "0")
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
.Xrange "{px0}-pxr", "{px0}+pxr"
.Yrange "{py0}-pxr", "{py0}+pxr"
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
    if float(P.get("fd", 0)) > 0:   # эталон: частотный решатель, тетраэдры с адаптацией по S (f1, fc, f2)
        cpw = int(P.get("cpw", 6))
        h("fd solver", f'''With Mesh
.MeshType "Tetrahedral"
End With
With MeshSettings
.SetMeshType "Tet"
.Set "Version", 1%
.Set "StepsPerWaveNear", "{cpw}"
.Set "StepsPerWaveFar", "{cpw}"
.Set "StepsPerBoxNear", "10"
.Set "StepsPerBoxFar", "1"
End With
With MeshAdaption3D
.SetType "HighFrequencyTet"
.SetAdaptionStrategy "Energy"
.MinPasses "3"
.MaxPasses "{int(P.get("maxp", 12))}"
.MaxDeltaS "{float(P.get("fdds", 0.01)):g}"
.NumberOfDeltaSChecks "1"
.MultiFrequencyRefinement "True"
End With
ChangeSolverType "HF Frequency Domain"
With FDSolver
.SetMethod "Tetrahedral", "General purpose"
.Stimulation "All", "1"
.MeshAdaptionTet "True"
.AutoNormImpedance "True"
.NormingImpedance "50"
.AddMonitorSamples "True"
.ExtrudeOpenBC "True"
.ResetSampleIntervals "all"
.AddSampleInterval "{a["f1"]:g}", "{a["f2"]:g}", "3", "Equidistant", "True"
.AddSampleInterval "", "", "", "Automatic", "False"
.SetNumberOfResultDataSamples "1001"
End With''')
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
