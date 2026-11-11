# -*- coding: utf-8 -*-
"""Комплект КД по ЕСКД: антенна Вивальди ВВ 7 кВ компактная (N200P2_8ba9c5d3, 0,5-5 ГГц), обозначения МГТУ (блок 481-499).

Геометрия: STEP деталей итогового варианта (C:\\WORK\\viv7kv\\parts\\step, построены build_parts.py по geom_N200P2_8ba9c5d3.json)
-> виды и сечения через cadview.py (OCP: удаление невидимых линий, сечения плоскостью); числа размеров - из parts/geom json.
Оформление: C:\\WORK\\gostlib\\eskd.py (не изменяется) + vv12lib.py (форма 2, штриховка, позиции, DXF).
Выход: C:\\WORK\\viv7kv\\pkg\\out\\03\\ (PDF, PNG и DXF каждого листа, DXF_1-1, README.txt).
Система координат модели: x - поперёк щели, y - к раскрыву (излучение), z - по толщине (z > 0 - крышка вкладыша);
О (0, 0, 0) - середина горла щели в плоскости нижних торцов лап.
python drawings_gost7.py [ключ листа ...]"""
import datetime
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, str(Path(__file__).parent))
import eskd as E          # noqa: E402
import vv12lib as X       # noqa: E402
import cadview as C       # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
PK = Path(__file__).parent
OUT = PK / "out" / "03"
DXF11 = OUT / "DXF_1-1"
CACHE = PK / "_cache"
CACHE.mkdir(exist_ok=True)
G = json.loads(Path(r"C:\WORK\viv7kv\parts\geom_N200P2_8ba9c5d3.json").read_text(encoding="utf-8"))
PJ = json.loads((Path(__file__).parent / "parts7.json").read_text(encoding="utf-8"))   # build_parts7.py
P, Q = G["P"], PJ["_P"]
YS, XS = np.array(G["ys"]), np.array(G["xs"])

# ============================================================================================ параметры N200P2
T = P["t"]                                  # 3 - лист лап
XE = P["xe"]                                # 1,299 - полузазор горла (зазор 2,6)
RO, RD, RI, RTI = P["ro"], P["rd"], 1.13, Q["RTI"]   # трубка 9 / ПЭ кабеля 7,24 / жила 2,26 / трубка внутр. 7,4
YT = -P["yj"]                               # -3 - верхний торец трубки
LT = Q["Lt"]                                # 59 - длина трубки
CUT = PJ["p3_trubka"]["cut"]                # плоскость среза трубки
WB, TB, LB, LBK = P["Wb"], P["Tb"], P["Lb"], P["Lbk"]
ZP, TS = Q["ZP"], 13.5                      # разъём корпус/крышка z = 5; стакан под розетку z ±13,5
YTG, YSL, RSL = P["ytg"], P["ysl"], P["rsl"]
HS = Q["hs"]                                # полухомут: Lh 20, r1 6, r2 7, yc, yb, pin
YB, WL, HL = HS["yb"], P["wl"], P["hl"]     # перекладина рамки y = -44,91...-38,91
XC = P["xc"]                                # 94,77 - наружная кромка стойки рамки
YFT = P["yd"] + P["wtop"]                   # 80,13 - верх стойки рамки
YF = Q["ncon"]["yf"]                        # -80 - торец стакана (фланец розетки N)
FL = Q["ncon"]["flange"]
SCR = Q["screws"]
YRE = Q["yre"]                              # 122,83 - конец скругления кромки щели
YJK = Q["yjk"]                              # -64 - конец оболочки кабеля
RHO = dict(al=2.66e-3, br=8.5e-3, pp=1.27e-3)    # г/мм³ (АМг3, Л63, печатный пластик PETG; ABS 1,05)

# обозначения ГОСТ 2.201: МГТУ + код классификатора ЕСКД + номер из блока 481-499 (ПРАВИЛА_КД.md)
C_ASM = "МГТУ.464656.481"
C_ARMR = "МГТУ.741314.482"
C_ARML = "МГТУ.741314.483"
C_TUBE = "МГТУ.715141.484"
C_BODY = "МГТУ.731146.485"
C_LID = "МГТУ.731143.486"
C_KANT = "МГТУ.715111.487"
C_HALF = "МГТУ.715141.488"
C_BUSH = "МГТУ.713141.489"
MAT_PP = "PETG (допуск. ABS), печать 100 %"
GOST_AL = "Лист АМг3 3 ГОСТ 21631-2019"
OT_M = "Общие допуски по ГОСТ 30893.1-m."
OT_C = "Общие допуски по ГОСТ 30893.1-c."
FIT = 'Первую деталь напечатать пробной и проверить контрольные размеры: канал трубки ⌀9 +0,1...+0,2, паз (гнездо) под лист лапы 3 +0,1, межосевые расстояния отв. ⌀4,2: 15±0,1 и 20±0,1, отв. М3 18,3±0,1%s. По результатам скорректировать масштаб и компенсацию отверстий в программе печати; в модели гнёзда без зазора.'
WEDGE = 'Клиновидные кромки толщиной менее 0,3 мм у плоскости z = 0 (у скруглённых кромок лап%s) допускается притупить до 0,3 мм; образовавшиеся зазоры заполняются смазкой при сборке.'
PP_TT = ("Материал: PETG (допускается ABS), εr 2,6...2,8, без наполнителей (нить для 3D-печати); печать 100 % "
         "заполнения без пор. Усадку PETG (около 0,3-0,5 %) компенсировать масштабом в программе печати; "
         "коробление плоскостей не более 0,2 мм. PLA и PP не применять.")


def vol(name):
    return C.load(name).Volume()


def mass(name, rho):
    return vol(name) * rho / 1000.0       # кг


def fm(x, nd=2):
    return X.fm(x, nd)


# ============================================================================================ кэш видов
def _ck(*a):
    return CACHE / ("%s.pkl" % abs(hash(repr(a)) % 10 ** 12))


def hlr(names, n, xdir, hidden=False):
    key = ("hlr", tuple(names), tuple(n), tuple(xdir), hidden)
    fn = CACHE / ("h_%s.pkl" % "_".join(str(abs(hash(repr(key))) % 10 ** 10) for _ in [0]))
    fn = CACHE / ("hlr_%s_%s_%s_%d.pkl" % ("-".join(names), "".join("%+d" % v for v in n),
                                           "".join("%+d" % v for v in xdir), hidden))
    if fn.exists():
        return pickle.loads(fn.read_bytes())
    shp = C.compound(list(names)) if len(names) > 1 else C.load(names[0])
    r = C.hlr(shp, n, xdir, hidden=hidden)
    fn.write_bytes(pickle.dumps(r))
    return r


def hlr_clip(name, box, n, xdir):
    """Вид оставшейся части детали (за секущей плоскостью): box = (x0, x1, y0, y1, z0, z1)."""
    fn = CACHE / ("hlrc_%s_%s_%s_%s.pkl" % (name, "_".join("%g" % v for v in box), "".join("%+d" % v for v in n),
                                             "".join("%+d" % v for v in xdir)))
    if fn.exists():
        return pickle.loads(fn.read_bytes())
    r = C.hlr(C.clip(C.load(name), *box), n, xdir)
    fn.write_bytes(pickle.dumps(r))
    return r


def sect_clip(name, box, o, n, xdir):
    fn = CACHE / ("secc_%s_%s_%s_%s_%s.pkl" % (name, "_".join("%g" % v for v in box), "_".join("%g" % v for v in o),
                                               "".join("%+d" % v for v in n), "".join("%+d" % v for v in xdir)))
    if fn.exists():
        return pickle.loads(fn.read_bytes())
    r = C.section(C.clip(C.load(name), *box), o, n, xdir)
    fn.write_bytes(pickle.dumps(r))
    return r


def sect(name, o, n, xdir):
    fn = CACHE / ("sec_%s_%s_%s_%s.pkl" % (name, "_".join("%g" % v for v in o), "".join("%+d" % v for v in n),
                                           "".join("%+d" % v for v in xdir)))
    if fn.exists():
        return pickle.loads(fn.read_bytes())
    r = C.section(C.load(name), o, n, xdir)
    fn.write_bytes(pickle.dumps(r))
    return r


def draw_lines(sh, v, lines, w=E.LW_MAIN, ls="-", track=True):
    for L in lines:
        if len(L) >= 2:
            X.polyline(sh, v.pts(L), w, ls, track=track)


def draw_sec(sh, v, loops, spec, w=E.LW_MAIN):
    """Сечение детали: белая заливка (перекрывает линии вида), штриховка, контур."""
    Ls = [v.pts(L) for L in loops if len(L) >= 3]
    if not Ls:
        return
    X.fill_white(sh, Ls, z=1.4)
    X.hatch(sh, Ls, spec)
    for L in Ls:
        X.polyline(sh, np.vstack([L, L[:1]]), w, z=2.6)


def cutmark(sh, p, d, letter, arrow_dir, inner=False):
    """Как eskd.cutmark (штрих 8 мм, стрелка в 2 мм от внешнего конца), буква на 1 мм дальше от хвоста стрелки."""
    p, d = np.array(p, float), np.array(d, float)
    if inner:
        p, d = p + d * 8, -d
    sh.line(tuple(p), tuple(p + d * 8), 1.0)
    a = np.array(arrow_dir, float)
    q = p + d * 2.0
    sh.line(tuple(q - a * 9), tuple(q), E.LW_THIN)
    sh.arrow(tuple(q), a, L=3.5, Wd=1.3)
    sh.text(*(q - a * 14.0), letter, size=E.S50)


def sheet_out(name, sh, pdf, results):
    bad = sh.check()
    for b in bad:
        print("  [%s] %s" % (name, b))
    sh.to_dxf(OUT / (name + ".dxf"))
    sh.save(pdf, OUT / (name + ".png"), dpi=110)
    results.append((name, len(bad)))


# ============================================================================================ ЛАПЫ
def arm_outline(name):
    """Контур лапы в плоскости z = 0 (по STEP): внешний + отверстия."""
    loops = sect(name, (0, 0, 0), (0, 0, 1), (1, 0, 0))
    loops = sorted(loops, key=lambda L: -X.poly_area(L))
    return loops


def slot_table(sgn):
    rows = []
    for y in (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, YRE):
        rows.append([fm(y, 1), fm(sgn * float(np.interp(y, YS, XS)), 2)])
    return rows


def outer_table(loop, sgn):
    """Точки наружного контура лапы (кроме кромки щели, корня и рамки) в порядке обхода, шаг около 10 мм."""
    L = np.asarray(loop)
    x, y = sgn * L[:, 0], L[:, 1]
    on_edge = (y >= -0.01) & (np.abs(x - np.interp(np.maximum(y, 0), YS, XS)) < 0.6)
    on_frame = ((x >= XC - WL - 0.05) & (y <= YFT + 0.05)) | (y <= 0.01)
    free = ~(on_edge | on_frame)
    runs, cur = [], []
    for i in range(len(L)):
        if free[i]:
            cur.append((x[i], y[i]))
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    out = []
    for r in runs:
        r = np.array(r)
        if len(r) < 3:
            continue
        s_ = X.arclen(r)
        n = max(2, int(round(s_[-1] / 10.0)) + 1)
        for st in np.linspace(0, s_[-1], n):
            out.append((float(np.interp(st, s_, r[:, 0])), float(np.interp(st, s_, r[:, 1]))))
    return out


def sheet_arm(left=False, nsheet="", nsheets="1"):
    name = "p2_lapa_lev" if left else "p1_lapa_prav"
    code = C_ARML if left else C_ARMR
    sg = -1 if left else 1
    m = mass(name, RHO["al"])
    sh = E.Sheet("A3", "Лапа %s" % ("левая" if left else "правая"), code, GOST_AL,
                 E.scale_str(1), X.kg(m), nsheet, nsheets)
    E.gen_rough(sh, "Ra 3,2")
    ox = 62.0 if not left else 160.0
    oy = 78.0
    v = X.RV(sh, ox, oy, 1.0)
    vis, _ = hlr([name], (0, 0, 1), (1, 0, 0))
    draw_lines(sh, v, vis)
    loops = arm_outline(name)
    YTOP, XMAX = 136.44, 96.68
    sh.center(v.p(0, -52), v.p(0, YTOP + 6))
    sh.ax.plot(*v.p(0, 0), "o", ms=2.2, color="k")
    sh.text(v.p(-sg * 4.0, 0)[0], v.p(0, 4.5)[1], "О", size=E.S35)
    # горизонтальные размеры (от оси антенны)
    sh.dim(v.p(0, -44.91), v.p(sg * XC, -44.91), -16, fm(XC, 2))
    sh.dim(v.p(0, YTOP), v.p(sg * XMAX, YTOP), 8, fm(XMAX, 2) + "*")
    sh.dim(v.p(sg * (XC - WL), YFT), v.p(sg * XC, YFT), 6, fm(WL, 0))
    # вертикальные размеры (справа от рамки)
    xr = sg * XC
    sh.dim(v.p(xr, -44.91), v.p(xr, -38.91), sg * 8, fm(WL, 0), "v")
    sh.dim(v.p(xr, -44.91), v.p(xr, 0), sg * 20, fm(44.91, 2), "v")
    sh.dim(v.p(xr, 0), v.p(xr, YFT), sg * 20, fm(YFT, 2), "v")
    sh.dim(v.p(xr, 0), v.p(xr, YTOP), sg * 32, fm(YTOP, 2) + "*", "v")
    if not left:
        sh.leader(v.p(RO + 0.3, -40.4), (v.p(0, 0)[0] + 24, v.p(0, -30)[1]), "Торец R4,5 по трубке")
        sh.dim(v.p(0, -44.91), v.p(RO, -44.91), -8, fm(RO, 1))
        fx0, fx1, fy0, fy1 = G["foot"]
        sh.leader(v.p((fx0 + fx1) / 2, -1.5), (v.p(0, 0)[0] + 22, v.p(0, -16)[1]), "Ножка %s×3" % fm(fx1 - fx0, 1))
    else:
        px, py = HS["pin"]
        sh.dim(v.p(0, -38.91), v.p(-HS["r2"], -38.91), 8, fm(HS["r2"], 0))
        sh.leader(v.p(-HS["r2"] - 0.2, -40.4), (v.p(0, 0)[0] - 30, v.p(0, -22)[1]), "Торец R7 по полухомуту",
                  ha="right")
        sh.leader(v.p(px - 1.06, py + 1.06), (v.p(px, py)[0] - 14, v.p(0, -30)[1]), "⌀3 по оси перекладины",
                  ha="right")
        sh.dim(v.p(0, -44.91), v.p(px, -44.91), -8, fm(-px, 0))
        tx0, tx1, ty0, ty1 = G["tab"]
        sh.leader(v.p((tx0 + tx1) / 2, -1.5), (v.p(0, 0)[0] - 26, v.p(0, -12)[1]), "Перемычка %s×3" % fm(tx1 - tx0, 1),
                  ha="right")
    # конец скругления кромки
    xre = sg * float(np.interp(YRE, YS, XS))
    sh.leader(v.p(xre, YRE), (v.p(sg * 8, 0)[0], v.p(0, YTOP + 20)[1]),
              "Конец R1,5 (Y %s)" % fm(YRE, 1), ha="left" if sg > 0 else "right")
    # сечение А-А через кромку щели (5:1), Y = 60
    yA = 60.0
    cutmark(sh, v.p(-sg * 10, yA), (-sg, 0), "А", (0, -1), inner=True)
    cutmark(sh, v.p(sg * (XC + 2), yA), (sg, 0), "А", (0, -1), inner=True)
    k5 = 5.0
    cxA, cyA = (165.0, 255.0) if not left else (115.0, 255.0)
    w = X.RV(sh, cxA, cyA, k5, M=((sg, 0), (0, 1)))
    r = T / 2
    th = np.linspace(math.pi / 2, 3 * math.pi / 2, 40)
    prof = [(r + r * math.cos(t), r * math.sin(t)) for t in th] + [(9.0, -r), (9.0, r)]
    Pp = w.pts(prof)
    X.polyline(sh, Pp[:-1], E.LW_MAIN)
    X.hatch(sh, [Pp], X.HM(1.2))
    X.wavy(sh, w.p(9.0, -r - 0.4), w.p(9.0, r + 0.4))
    E.view_label(sh, cxA + sg * 22, cyA + 17, "А–А", E.scale_str(k5))
    sh.dim(w.p(9.0, -r), w.p(9.0, r), sg * 8, fm(T, 0), "v")
    sh.leader(w.p(r - r * 0.707, r * 0.707), (cxA - sg * 14, cyA + 12), "R1,5", ha="right" if sg > 0 else "left")
    # таблицы координат (от точки О)
    tx = 236.0
    ty = 258.0
    sh.text(tx + 30, ty + 5, "Таблица 1. Кромка щели", size=E.S35)
    yb1 = X.table_rows(sh, tx, ty, ["Y", "X"], slot_table(sg), [28, 28], h=5.0, hh=7.0)
    sh.keepout.append((tx, yb1, tx + 56, ty))
    tl = outer_table(loops[0], sg)
    tx2 = tx + 66
    sh.text(tx2 + 30, ty + 5, "Таблица 2. Наружный контур", size=E.S35)
    rows = [[fm(p[1], 1), fm(sg * p[0], 1)] for p in tl]
    yb2 = X.table_rows(sh, tx2, ty, ["Y", "X"], rows, [28, 28], h=5.0, hh=7.0)
    sh.keepout.append((tx2, yb2, tx2 + 56, ty))
    tt = [
        "* Размеры для справок.",
        "Контур по табл. 1, 2 (координаты от точки О: ось антенны в плоскости нижнего торца) и файлу "
        "DXF_1-1\\%s_%s.dxf." % (code, "Лапа_левая" if left else "Лапа_правая"),
        "Кромку щели от Y 0 до Y %s скруглить полностью R1,5 (сечение А-А); остальные кромки притупить R0,5."
        % fm(YRE, 1),
        "Торец перекладины у %s выполнить по R%s от оси О (место пайки, без зазора). Допускается плоский торец на "
        "%s от оси; зазор до %s мм у граней заполняется припоем." % (
            "трубки" if not left else "полухомута", "4,5" if not left else "7", "4,5" if not left else "7",
            "0,26" if not left else "0,16"),
        "Неплоскостность не более 0,3 мм. Заусенцы на кромке щели не допускаются.",
        "Покрытие: %s Хим.Н6.О-Ви(99)9, остальное Хим.Окс." % ("ножка и торец перекладины у трубки" if not left else
                                                                 "перемычка и торец перекладины"),
        OT_M,
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ ТРУБКА БАЛУНА
def tube_geo():
    yb, yt = YT - LT, YT
    xtop = CUT["x_top"]
    slope = (xtop + RO + 1.0) / P["Lbal"]
    y_exit = yt - (xtop + RO) / slope
    return yb, yt, xtop, slope, y_exit


def sheet_tube(nsheet="", nsheets="1"):
    code = C_TUBE
    m = mass("p3_trubka", RHO["br"])
    sh = E.Sheet("A3", "Трубка балуна", code, "Труба Л63 9×0,8 ГОСТ 494-2014", E.scale_str(4), X.kg(m), nsheet, nsheets)
    E.gen_rough(sh, "Ra 3,2")
    k = 4.0
    yb, yt, xtop, slope, y_exit = tube_geo()
    s = lambda y: y - yb
    cutx = lambda y: xtop - slope * (yt - y)
    ox, oy = 45.0, 225.0
    v = X.RV(sh, ox, oy, k)                         # главный вид вдоль z: s вправо, x вверх
    yy = np.linspace(y_exit, yt, 50)
    out = [(0, -RO), (s(y_exit), -RO)] + [(s(y), cutx(y)) for y in yy[1:]] + [(LT, xtop), (LT, RO), (0, RO)]
    v.poly(out)
    v.hidden((0, RTI), (LT, RTI))
    y_in = yt - (xtop + RTI) / slope
    v.hidden((0, -RTI), (s(y_in), -RTI))
    sh.center(v.p(-4, 0), v.p(LT + 4, 0))
    v.line((8.0, -RO), (8.0, RO), E.LW_THIN)
    v.dim((0, RO), (LT, RO), 16, fm(LT, 0))
    v.dim((0, RO), (8, RO), 7, "8")
    v.dim((s(y_exit), -RO), (LT, -RO), -12, fm(yt - y_exit, 1) + "*")
    v.dim((LT, 0), (LT, xtop), 10, fm(xtop, 1), "v")
    v.dim((0, -RO), (0, RO), -10, "⌀9", "v")
    ang = math.degrees(math.atan(slope))
    c0 = v.p(LT, xtop)
    X.ang_dim(sh, c0, 52, 180.0, 180.0 + ang, "")
    sh.line(c0, (c0[0] - 60, c0[1]), E.LW_THIN)
    sh.leader((c0[0] - 52 * math.cos(math.radians(ang / 2)), c0[1] - 52 * math.sin(math.radians(ang / 2))),
              (c0[0] - 75, c0[1] - 30), "%d°%02d'*" % (int(ang), round((ang - int(ang)) * 60)), ha="right")
    sh.text(v.p(4, 0)[0], oy - RO * k - 6, "Б", size=E.S35)
    sh.text(v.p(LT, 0)[0] + 5, oy - RO * k - 6, "В", size=E.S35)
    # вид Г (со стороны среза, от -x): s вправо, z вверх
    gy = 140.0
    w = X.RV(sh, ox, gy, k)
    w.rect(0, -RO, LT, RO)
    yo = np.linspace(y_exit, yt, 160)
    co = np.array([cutx(y) for y in yo])
    zo = np.sqrt(np.maximum(RO ** 2 - co ** 2, 0))
    X.polyline(sh, w.pts(np.column_stack([s(yo), zo])), E.LW_MAIN)
    X.polyline(sh, w.pts(np.column_stack([s(yo), -zo])), E.LW_MAIN)
    sel = co > -RTI
    zi = np.sqrt(np.maximum(RTI ** 2 - co[sel] ** 2, 0))
    X.polyline(sh, w.pts(np.column_stack([s(yo[sel]), zi])), E.LW_MAIN)
    X.polyline(sh, w.pts(np.column_stack([s(yo[sel]), -zi])), E.LW_MAIN)
    sh.center(w.p(-4, 0), w.p(LT + 4, 0))
    E.view_label(sh, w.p(LT / 2, 0)[0], gy + RO * k + 10, "Г")
    w.dim((LT, -zo[-1]), (LT, zo[-1]), 10, fm(2 * zo[-1], 2) + "*", "v")
    xa_ = v.p(18, 0)[0]
    sh.line((xa_, oy - RO * k - 16), (xa_, oy - RO * k - 4), E.LW_THIN)
    sh.arrow((xa_, oy - RO * k - 4), (0, 1), L=3.5, Wd=1.3)
    sh.text(xa_ + 5, oy - RO * k - 12, "Г", size=E.S50)
    # сечение А-А (5:1) в зоне среза
    yA = yt - 15.0
    cutmark(sh, v.p(s(yA), RO + 3), (0, 1), "А", (1, 0), inner=True)
    cutmark(sh, v.p(s(yA), -RO - 3), (0, -1), "А", (1, 0), inner=True)
    k5 = 5.0
    cx, cy = 345.0, 222.0
    loops = sect("p3_trubka", (0, yA, 0), (0, -1, 0), (1, 0, 0))
    z5 = X.RV(sh, cx, cy, k5, M=((0, 1), (1, 0)))
    for L in loops:
        Pp = np.array([z5.p(a, b) for a, b in L])
        X.polyline(sh, np.vstack([Pp, Pp[:1]]), E.LW_MAIN)
        X.hatch(sh, [Pp], X.HM(1.2))
    sh.center((cx - RO * k5 - 4, cy), (cx + RO * k5 + 4, cy))
    sh.center((cx, cy - RO * k5 - 4), (cx, cy + RO * k5 + 4))
    E.view_label(sh, cx, cy + RO * k5 + 12, "А–А", E.scale_str(k5))
    xc_ = cutx(yA)
    sh.dim((cx + RO * k5 + 2, cy), (cx + RO * k5 + 2, cy + xc_ * k5), 8, fm(abs(xc_), 2) + "*", "v")
    sh.diam((cx, cy), RTI * k5, 210, "⌀7,4*")
    tt = [
        "* Размеры для справок.",
        "Срез плоскостью, перпендикулярной плоскости главного вида: у торца В в %s мм от оси, под углом %s° к оси, "
        "выход из трубки в %s мм от торца В (лазер, электроэрозия или фреза в оправке)." % (fm(xtop, 1), fm(ang, 1),
                                                                                          fm(yt - y_exit, 1)),
        "Внутренний ⌀7,4 по сортаменту трубы; зазор по ПЭ кабеля RG-213 (⌀7,24) до 0,16 на диаметр заполняется "
        "смазкой при сборке. Трубу другого сортамента допускается расточить до ⌀7,3...7,4.",
        "Кромки среза и торцов притупить R0,3; заусенцы внутрь трубки не допускаются.",
        "Поясок Б (8 мм) под пайку оплётки кабеля, полосу у торца В и наружную поверхность против перекладины под "
        "пайку к лапе %s облудить ПОС-61." % C_ARMR,
        OT_M,
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ КОРПУС / КРЫШКА ВКЛАДЫША
SPEC_P = X.HN(2.0)


def leaf_phantom(sh, z, u1=7.0):
    """Смежная деталь (лист лапы со скруглённой кромкой) тонкой штрихпунктирной с двумя точками."""
    r = T / 2
    th = np.linspace(math.pi / 2, 3 * math.pi / 2, 30)
    pts = [(u1, r)] + [(r + r * math.cos(t), r * math.sin(t)) for t in th] + [(u1, -r)]
    X.polyline(sh, z.pts(pts), E.LW_THIN, ls=E.LS_PHANTOM, track=False)


def sheet_body(nsheet="", nsheets="1"):
    code = C_BODY
    m = mass("p5_korpus", RHO["pp"])
    k = 2.5
    sh = E.Sheet("A2", "Корпус вкладыша", code, MAT_PP, E.scale_str(k), X.kg(m), nsheet, nsheets)
    E.gen_rough(sh, "Ra 6,3")
    (s1, y1), (s2, y2) = sorted({(abs(x), y) for x, y in SCR}, key=lambda t: t[1])
    # ---------------- вид сверху (со стороны плоскости разъёма, z+): u = y, v = -x
    ox, oy = 262.0, 330.0
    v = X.RV(sh, ox, oy, k)
    vis, _ = hlr(["p5_korpus"], (0, 0, 1), (0, 1, 0))
    draw_lines(sh, v, vis)
    sh.center(v.p(-84, 0), v.p(81, 0))
    for (x, y) in SCR:
        sh.cross(v.p(y, -x), 2.1 * k, 2.0)
    yT = 77.77
    v.dim((-80, WB), (yT, WB), 28, fm(80 + yT, 2) + "*")
    v.dim((-80, WB), (LB, WB), 18, fm(80 + LB, 1))
    v.dim((-80, -WB), (y1, -WB), -18, fm(y1 + 80, 0))
    v.dim((y1, -WB), (y2, -WB), -18, fm(y2 - y1, 0) + "±0,1")
    px, py = HS["pin"]
    v.dim((-80, -WB), (py, -WB), -30, fm(py + 80, 2))
    sh.leader(v.p(y2 + 1.48, 10 + 1.48), (v.p(y2, 0)[0] + 18, oy + WB * k + 40), "4 отв. ⌀4,2 на ±10 от оси",
              ha="left")
    sh.leader(v.p(py - 1.0, -px - 1.0), (v.p(py, 0)[0] + 2, oy - WB * k - 46),
              "Штифт ⌀2,9 на %s±0,1 от оси, над разъёмом 1,25" % fm(-px, 0), ha="right")
    cutmark(sh, v.p(-41.91, -WB - 2), (0, -1), "А", (1, 0), inner=True)
    cutmark(sh, v.p(-41.91, WB + 2), (0, 1), "А", (1, 0), inner=True)
    cutmark(sh, v.p(-70.0, -WB - 2), (0, -1), "Б", (1, 0), inner=True)
    cutmark(sh, v.p(-70.0, WB + 2), (0, 1), "Б", (1, 0), inner=True)
    cutmark(sh, v.p(12.0, -WB - 2), (0, -1), "В", (1, 0), inner=True)
    cutmark(sh, v.p(12.0, WB + 2), (0, 1), "В", (1, 0), inner=True)
    cutmark(sh, v.p(-84, 0), (-1, 0), "Г", (0, 1), inner=True)
    cutmark(sh, v.p(81, 0), (1, 0), "Г", (0, 1), inner=True)
    xa = v.p(-80, 0)[0]
    # ---------------- разрез Г-Г (x = 0, вид от +x): u = y, v = z
    gy = 215.0
    w = X.RV(sh, ox, gy, k)
    hv, _ = hlr_clip("p5_korpus", (-500, 0, -500, 500, -500, 500), (1, 0, 0), (0, 1, 0))
    draw_lines(sh, w, hv)
    draw_sec(sh, w, sect("p5_korpus", (0, 0, 0), (1, 0, 0), (0, 1, 0)), SPEC_P)
    sh.center(w.p(-84, 0), w.p(81, 0))
    E.view_label(sh, ox, gy + 8 * k + 16, "Г–Г")
    w.dim((-80, -TS), (-50, -TS), -10, "30")
    w.dim((-80, -TS), (-80, ZP), -12, fm(TS + ZP, 1), "v")
    # ---------------- сечения А-А, Б-Б, В-В (вид по +y): u = x, v = z
    for i, (lab, yc) in enumerate((("А", -41.91), ("Б", -70.0), ("В", 12.0))):
        cx, cy = 85.0 + i * 125.0, 100.0
        z = X.RV(sh, cx, cy, k)
        draw_sec(sh, z, sect("p5_korpus", (0, yc, 0), (0, -1, 0), (1, 0, 0)), SPEC_P)
        zb = -TS if lab == "Б" else -TB
        sh.center(z.p(0, zb - 1.0), z.p(0, 9.5))
        E.view_label(sh, cx, cy + 9 * k + 14, "%s–%s" % (lab, lab))
        z.dim((-WB, zb), (WB, zb), -9, "30")
        if lab == "А":
            sh.leader(z.p(-7.0 * 0.94, -7.0 * 0.34), (cx - 30, cy + 26), "R7", ha="right")
            sh.leader(z.p(4.5 * 0.94, -4.5 * 0.34), (cx + 26, cy + 26), "R4,5", ha="left")
            z.dim((WB, -TB), (WB, ZP), 9, fm(TB + ZP, 0), "v")
        if lab == "Б":
            z.dim((WB, -TS), (WB, ZP), 9, fm(TS + ZP, 1), "v")
            sh.leader(z.p(8.0 * 0.64, -8.0 * 0.77), (cx + 44, cy + 34), "R8 по хвосту розетки", ha="left")
        if lab == "В":
            z.dim((WB, -TB), (WB, ZP), 9, fm(TB + ZP, 0), "v")
    # ---------------- вид Д на торец стакана (от -y): u = x, v = z
    cx, cy = 515.0, 330.0
    z = X.RV(sh, cx, cy, k)
    hv2, _ = hlr(["p5_korpus"], (0, -1, 0), (1, 0, 0))
    draw_lines(sh, z, hv2)
    sh.center(z.p(-17, 0), z.p(17, 0))
    sh.center(z.p(0, -15), z.p(0, 7))
    E.view_label(sh, cx, cy + 8 * k + 16, "Д")
    for (x, zz) in FL:
        if zz <= 0:
            sh.cross(z.p(x, zz), 1.25 * k, 2.0)
    z.dim((-9.15, -9.15), (9.15, -9.15), -22, fm(18.3, 1))
    z.dim((9.15, 0), (9.15, -9.15), 26, fm(9.15, 2), "v")
    sh.leader(z.p(-9.15 - 0.9, -9.15 - 0.9), (cx - 22, cy - 52), "2 отв. М3-7Н ↓8", ha="right")
    sh.line((xa - 20, oy + 22), (xa - 6, oy + 22), E.LW_THIN)
    sh.arrow((xa - 6, oy + 22), (1, 0), L=3.5, Wd=1.3)
    sh.text(xa - 16, oy + 28, "Д", size=E.S50)
    tt = [
        "* Размеры для справок.",
        "Гнёзда под лапы (со скруглённой кромкой), трубку с косым срезом (ответный выступ), полухомут и полувтулку, кабель "
        "и хвост розетки N, язык в щели до Y %s и остальные элементы, не показанные размерами, выполнять по электронной модели "
        "%s (формат STEP, 01_STEP), без зазора. Координаты от точки О (ось антенны в плоскости нижних торцов лап); "
        "торец стакана Д на Y -80." % (fm(YTG, 2), code),
        PP_TT,
        "Печать сплошная: заполнение 100 %, не менее 4 периметров, слой 0,1-0,15 мм; плоскостью разъёма на стол, "
        "поддержки только снаружи. PLA не применять.",
        "Пустоты, расслоения и поры в зоне горла и языка не допускаются (проверка на просвет); масса не менее 97 % "
        "от указанной.",
        FIT % ", штифт 12±0,1 от оси",
        WEDGE % ", у канала трубки",
        "Подгонка гнёзд по месту допускается; зазоры заполняются смазкой при сборке. Отверстия ⌀4,2 и резьбу М3 "
        "выполнять после печати, совместно с крышкой %s." % C_LID,
        OT_C,
    ]
    sh.tnotes(tt)
    return sh


def sheet_lid(nsheet="", nsheets="1"):
    code = C_LID
    m = mass("p6_kryshka", RHO["pp"])
    k = 2.5
    sh = E.Sheet("A3", "Крышка вкладыша", code, MAT_PP, E.scale_str(k), X.kg(m), nsheet, nsheets)
    E.gen_rough(sh, "Ra 6,3")
    (s1, y1), (s2, y2) = sorted({(abs(x), y) for x, y in SCR}, key=lambda t: t[1])
    ox, oy = 252.0, 219.0
    v = X.RV(sh, ox, oy, k)                      # вид снизу (со стороны выступов): u = y, v = x
    vis, _ = hlr(["p6_kryshka"], (0, 0, -1), (0, 1, 0))
    draw_lines(sh, v, vis)
    sh.center(v.p(-84, 0), v.p(24, 0))
    for (x, y) in SCR:
        sh.cross(v.p(y, x), 2.1 * k, 2.0)
    v.dim((-80, WB), (LB, WB), 16, fm(80 + LB, 1))
    v.dim((-80, -WB), (-50, -WB), -24, "30")
    v.dim((-50, -WB), (y1, -WB), -24, fm(y1 + 50, 0))
    v.dim((y1, -WB), (y2, -WB), -24, fm(y2 - y1, 0) + "±0,1")
    sh.leader(v.p(y2 + 1.48, 10 + 1.48), (318.0, 262.0), "4 отв. ⌀4,2 на ±10 от оси", ha="left")
    px, py = HS["pin"]
    sh.leader(v.p(py, px), (v.p(py, 0)[0] + 50, oy + WB * k + 6), "⌀3,1 ↓4,85 под штифт", ha="left")
    cutmark(sh, v.p(-41.91, WB + 2), (0, 1), "А", (1, 0), inner=True)
    cutmark(sh, v.p(-41.91, -WB - 2), (0, -1), "А", (1, 0), inner=True)
    cutmark(sh, v.p(-70.0, WB + 2), (0, 1), "Б", (1, 0), inner=True)
    cutmark(sh, v.p(-70.0, -WB - 2), (0, -1), "Б", (1, 0), inner=True)
    cutmark(sh, v.p(-84, 0), (-1, 0), "В", (0, -1), inner=True)
    cutmark(sh, v.p(27, 0), (1, 0), "В", (0, -1), inner=True)
    xa = v.p(-80, 0)[0]
    sh.line((xa - 20, oy - 22), (xa - 6, oy - 22), E.LW_THIN)
    sh.arrow((xa - 6, oy - 22), (1, 0), L=3.5, Wd=1.3)
    sh.text(xa - 16, oy - 16, "Д", size=E.S50)
    # разрез В-В (x = 0, вид от +x): u = y, v = z
    gy = 116.0
    w = X.RV(sh, ox, gy, k)
    hv, _ = hlr_clip("p6_kryshka", (-500, 0, -500, 500, -500, 500), (1, 0, 0), (0, 1, 0))
    draw_lines(sh, w, hv)
    draw_sec(sh, w, sect("p6_kryshka", (0, 0, 0), (1, 0, 0), (0, 1, 0)), SPEC_P)
    E.view_label(sh, ox, gy + TS * k + 12, "В–В")
    w.dim((LB, ZP), (LB, TB), 10, "3", "v")
    w.dim((-80, 0), (-80, TS), -10, fm(TS, 1), "v")
    w.dim((LB, 0), (LB, ZP), 22, fm(ZP, 0), "v")
    for i, (lab, yc) in enumerate((("А", -41.91), ("Б", -70.0))):
        cx, cy = 374.0, 210.0 - i * 62.0
        z = X.RV(sh, cx, cy, k)
        draw_sec(sh, z, sect("p6_kryshka", (0, yc, 0), (0, -1, 0), (1, 0, 0)), SPEC_P)
        sh.center(z.p(0, -1.0), z.p(0, TS + 1.5))
        E.view_label(sh, cx, cy + TS * k + 10, "%s–%s" % (lab, lab))
        z.dim((-WB, 0), (WB, 0), -10, "30")
    # вид Д на торец полустакана (от -y): u = x, v = z
    cx, cy = 130.0, 38.0
    z = X.RV(sh, cx, cy, k)
    hv2, _ = hlr(["p6_kryshka"], (0, -1, 0), (1, 0, 0))
    draw_lines(sh, z, hv2)
    sh.center(z.p(-17, 0), z.p(17, 0))
    sh.center(z.p(0, -2), z.p(0, 15))
    E.view_label(sh, cx, cy + TS * k + 10, "Д")
    for (x, zz) in FL:
        if zz > 0:
            sh.cross(z.p(x, zz), 1.25 * k, 2.0)
    z.dim((-9.15, 9.15), (9.15, 9.15), 0.001, "") if False else None
    z.dim((9.15, 0), (9.15, 9.15), 24, fm(9.15, 2), "v")
    z.dim((-9.15, 0), (9.15, 0), -10, fm(18.3, 1))
    sh.leader(z.p(-9.15 - 0.9, 9.15 + 0.9), (cx - 50, cy + 30), "2 отв. М3-7Н ↓8", ha="right")
    tt = [
        "Выступы, отверстие под штифт и элементы, не показанные размерами, по модели %s (STEP, 01_STEP), без "
        "зазора." % code,
        "Материал, печать, пробная печать и контрольные размеры как у корпуса %s; отверстия ⌀4,2 и резьбу М3 "
        "выполнять совместно с ним." % C_BODY,
        WEDGE % ", у канала трубки",
        OT_C,
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ КАНТ
def sheet_kant(nsheet="", nsheets="1"):
    code = C_KANT
    m = mass("p7_kant_prav", RHO["pp"])
    k = 2.5
    sh = E.Sheet("A3", "Кант", code, MAT_PP, E.scale_str(k), X.kg(m), nsheet, nsheets)
    E.gen_rough(sh, "Ra 6,3")
    ox, oy = 75.0, 45.0 - 22.8 * k
    v = X.RV(sh, ox, oy, k)
    vis, _ = hlr(["p7_kant_prav"], (0, 0, 1), (1, 0, 0))
    draw_lines(sh, v, vis)
    YK1 = 106.25
    v.dim((2.08, 22.8), (2.08, YTG), -26, fm(YTG - 22.8, 1) + "*", "v")
    v.dim((2.08, YTG), (2.08, YK1), -26, fm(YK1 - YTG, 1) + "*", "v")
    v.dim((2.08, 22.8), (2.08, YK1), -38, fm(YK1 - 22.8, 1) + "*", "v")
    for lab, yc in (("А", 95.0), ("Б", 45.0)):
        xs_ = float(np.interp(yc, YS, XS))
        cutmark(sh, v.p(xs_ - RSL - 3, yc), (-1, 0), lab, (0, 1), inner=True)
        cutmark(sh, v.p(xs_ + 2 * RSL + 4, yc), (1, 0), lab, (0, 1), inner=True)
    xs1 = float(np.interp(60, YS, XS))
    sh.leader(v.p(xs1 + 3.0, 60), (v.p(xs1, 60)[0] + 40, v.p(0, 60)[1]), "Полка (верхняя половина)", ha="left")
    xs2 = float(np.interp(88, YS, XS))
    sh.leader(v.p(xs2 + 5.5, 88), (v.p(xs2, 88)[0] + 45, v.p(0, 88)[1] - 5), "U-профиль", ha="left")
    k5 = 5.0
    for i, (lab, yc) in enumerate((("А", 95.0), ("Б", 45.0))):
        cx, cy = 250.0 + i * 95.0, 215.0
        xc = float(np.interp(yc, YS, XS))
        z = X.RV(sh, cx, cy, k5)
        loops = sect("p7_kant_prav", (0, yc, 0), (0, -1, 0), (1, 0, 0))
        loops = [np.column_stack([L[:, 0] - xc, L[:, 1]]) for L in loops]
        draw_sec(sh, z, loops, SPEC_P)
        leaf_phantom(sh, z, 7.5)
        E.view_label(sh, cx + 5, cy + RSL * k5 + 14, "%s–%s" % (lab, lab), E.scale_str(k5))
        if lab == "А":
            z.dim((-RSL + 1.5, -RSL), (RSL + 1.5, -RSL), -8, fm(2 * RSL, 0))
            z.dim((7.5, -T / 2), (7.5, T / 2), 9, fm(T, 0), "v")
    tt = [
        "* Размеры для справок.",
        "Форма по электронной модели %s (формат STEP, 01_STEP): U-профиль ⌀7 с пазом 3 и дном R1,5 на кромке щели "
        "(Y %s...%s), полка в виде верхней половины над кромкой (Y 22,8...%s). Лист лапы показан условно." % (
            code, fm(YTG, 1), fm(YK1, 1), fm(YTG, 1)),
        "Печать сразу по форме кривой кромки, заполнение 100 %, слой 0,1, не менее 3 периметров; торцы скруглить R1.",
        "%s-01: зеркальное исполнение (левый кант)." % code,
        "Кромка листа доходит до дна паза, кант сидит без зазора и не проворачивается. Контроль: паз под лист 3 +0,1 "
        "по пробной печати.",
        WEDGE % "",
        PP_TT,
        OT_C,
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ ПОЛУХОМУТ, ПОЛУВТУЛКА
def half_sheet(kind, nsheet="", nsheets="1"):
    if kind == "half":
        code, name, mat, r1, r2, L, cutx = C_HALF, "Полухомут", "Труба Л63 14×1 ГОСТ 494-2014", HS["r1"], HS["r2"], HS["Lh"], 1.2
        m = mass("p10_polukhomut", RHO["br"])
    else:
        code, name, mat, r1, r2, L, cutx = C_BUSH, "Полувтулка", MAT_PP, RO, HS["r1"], HS["Lh"] + 2, 0.2
        m = mass("p13_plenka_hs", RHO["pp"])
    sh = E.Sheet("A4", name, code, mat, E.scale_str(4), X.kg(m), nsheet, nsheets)
    E.gen_rough(sh, "Ra 3,2" if kind == "half" else "Ra 6,3")
    k = 4.0
    # вид по оси (торец): дуга от chord до chord
    cx, cy = 105.0, 238.0
    a_o = math.degrees(math.acos(cutx / r2))
    a_i = math.degrees(math.acos(cutx / r1))
    outer = X.arc_pts((0, 0), r2, 90 + (90 - a_o) * 0 + (180 - a_o) - 90, 270 - (180 - a_o) + 90, 120) if False else None
    ao = np.linspace(math.radians(180 - a_o) + 0, math.radians(180 + a_o) - 0, 2)
    # дуги: от угла (180 - (180 - a)) ... проще: точки x = -sqrt(r² - z²)
    zo = math.sqrt(r2 ** 2 - cutx ** 2)
    zi = math.sqrt(r1 ** 2 - cutx ** 2)
    tho = np.linspace(math.atan2(zo, -cutx), math.atan2(-zo, -cutx) + 2 * math.pi, 120)
    thi = np.linspace(math.atan2(-zi, -cutx) + 2 * math.pi, math.atan2(zi, -cutx), 120)
    # в листе: u = -x (вправо - от оси наружу), v = z
    po = [(-r2 * math.cos(t), r2 * math.sin(t)) for t in tho]
    pi_ = [(-r1 * math.cos(t), r1 * math.sin(t)) for t in thi]
    loop = np.array(po + pi_)
    Pp = np.array([(cx + k * a, cy + k * b) for a, b in loop])
    X.polyline(sh, np.vstack([Pp, Pp[:1]]), E.LW_MAIN)
    sh.center((cx - 6, cy), (cx + r2 * k + 6, cy))
    sh.center((cx, cy - r2 * k - 6), (cx, cy + r2 * k + 6))
    sh.dim((cx + cutx * k, cy - zo * k), (cx + r2 * k, cy - zo * k), -10 - (r2 - zo) * k, fm(r2 - cutx, 1))
    sh.leader((cx + r2 * k * 0.707, cy + r2 * k * 0.707), (cx + r2 * k + 8, cy + r2 * k + 6), "R%s" % fm(r2, 1))
    sh.leader((cx + r1 * k * 0.6, cy - r1 * k * 0.8), (cx + r1 * k + 30, cy - r2 * k - 18), "R%s" % fm(r1, 1))
    sh.dim((cx, cy + r2 * k), (cx + cutx * k, cy + r2 * k), 8 + (0 if True else 0), fm(cutx, 1)) if cutx > 0.5 else None
    # вид сбоку (вдоль оси - длина)
    sx, sy = 60.0, 150.0
    sh.rect(sx, sy - zo * k, L * k, 2 * zo * k)
    sh.line((sx, sy - zi * k), (sx + L * k, sy - zi * k), E.LW_THIN, ls=E.LS_HIDDEN)
    sh.line((sx, sy + zi * k), (sx + L * k, sy + zi * k), E.LW_THIN, ls=E.LS_HIDDEN)
    sh.center((sx - 5, sy), (sx + L * k + 5, sy))
    sh.dim((sx, sy + zo * k), (sx + L * k, sy + zo * k), 10, fm(L, 0))
    sh.dim((sx + L * k, sy - zo * k), (sx + L * k, sy + zo * k), 10, fm(2 * zo, 1) + "*", "v")
    if kind == "half":
        tt = ["* Размер для справок.",
              "Из трубы 14×1 (внутр. ⌀12) длиной 20: разрезать вдоль, плоскость реза в %s мм от оси; кромки притупить R0,5."
              % fm(cutx, 1),
              "Наружную поверхность в середине облудить ПОС-61 под пайку к торцу перекладины лапы %s." % C_ARML,
              "Внутреннюю поверхность не лудить; заусенцы и наплывы припоя внутри не допускаются.",
              OT_M]
    else:
        tt = ["* Размер для справок.",
              "Материал: PETG (допускается ABS), εr 2,6...2,8, как вкладыш. Печать: заполнение 100 % без пор, не менее "
              "3 периметров, слой 0,1. PLA и PP не применять.",
              "Стенка 1,5 служит изоляцией развязки по постоянному току: проколы, пустоты и утонения стенки не допускаются.",
              "Посадка на трубку ⌀9 и в полухомут ⌀12 по месту, зазор не более 0,1 на диаметр (заполняется смазкой).",
              "Края выступают за полухомут %s на 1 мм с каждой стороны." % C_HALF,
              OT_C]
    sh.tnotes(tt, x=25, y=sh.stamp_top + 5, width=180)
    return sh


# ============================================================================================ СБОРОЧНЫЙ ЧЕРТЁЖ
ASM = ["p1_lapa_prav", "p2_lapa_lev", "p5_korpus", "p6_kryshka", "p7_kant_prav", "p7_kant_lev", "p3_trubka",
       "p10_polukhomut", "p13_plenka_hs", "p17_razem_N", "p9_vint", "p9c_vint_flanec", "p4_pe", "p4_core",
       "p4_braid_asm", "p4_jacket"]
METAL = {"p1_lapa_prav": X.HM(1.4, 45), "p2_lapa_lev": X.HM(1.4, 135), "p3_trubka": X.HM(0.9, 45),
         "p10_polukhomut": X.HM(0.9, 135), "p4_core": X.HS(), "p17_razem_N": X.HM(1.6, 45), "p4_braid_asm": X.HS()}
NONMET = {"p5_korpus": X.HN(2.2), "p6_kryshka": X.HN(2.2, 1.1), "p13_plenka_hs": X.HN(1.0), "p4_pe": X.HN(1.2),
          "p4_jacket": X.HN(1.2), "p7_kant_prav": X.HN(1.6), "p7_kant_lev": X.HN(1.6), "p9_vint": X.HN(1.4),
          "p9c_vint_flanec": X.HN(1.4)}
POS = {"p1_lapa_prav": 1, "p2_lapa_lev": 2, "p3_trubka": 3, "p5_korpus": 4, "p6_kryshka": 5, "p7_kant_prav": 6,
       "p7_kant_lev": 7, "p10_polukhomut": 8, "p13_plenka_hs": 9, "p17_razem_N": 10, "p4_pe": 11, "p9_vint": 12,
       "p9c_vint_flanec": 14}


def asm_mass():
    m = 2 * mass("p1_lapa_prav", RHO["al"]) + mass("p3_trubka", RHO["br"]) + mass("p5_korpus", RHO["pp"]) + \
        mass("p6_kryshka", RHO["pp"]) + 2 * mass("p7_kant_prav", RHO["pp"]) + mass("p10_polukhomut", RHO["br"]) + \
        mass("p13_plenka_hs", RHO["pp"])
    return m, m + 0.030 + 0.020 + 0.0025          # розетка N около 30 г, отрезок RG-213 около 20 г, винты около 2,5 г


def sheet_sb(nsheet="", nsheets="1"):
    m0, m = asm_mass()
    sh = E.Sheet("A2", "Антенна Вивальди ВВ 7 кВ\nСборочный чертёж", C_ASM + "СБ", "", E.scale_str(1), X.kg(m),
                 nsheet, nsheets)
    # ---------------- главный вид (со стороны крышки, z+), 1:1
    ox, oy = 150.0, 200.0
    v = X.RV(sh, ox, oy, 1.0)
    vis, _ = hlr(ASM, (0, 0, 1), (1, 0, 0))
    draw_lines(sh, v, vis)
    sh.center(v.p(0, -108), v.p(0, 145))
    v.dim((-96.68, 136.44), (96.68, 136.44), 4, fm(2 * 96.68, 1) + "*", tpos=0.3)
    v.dim((XC, -44.91), (XC, 136.44), 30, fm(136.44 + 44.91, 1) + "*", "v")
    v.dim((-12.7, -99.5), (-12.7, 136.44), -110, fm(136.44 + 99.5, 1) + "*", "v")
    v.dim((-XE, 4), (XE, 4), 0.001, "", "h") if False else None
    # позиции на главном виде
    X.pos(sh, v.p(60, 60), (v.p(60, 60)[0] + 40, v.p(0, 168)[1]), 1)
    X.pos(sh, v.p(-60, 60), (v.p(-60, 60)[0] - 40, v.p(0, 168)[1]), 2, side="left")
    X.pos(sh, v.p(-10, 60), (v.p(0, 0)[0] - 55, v.p(0, 158)[1]), 7, side="left")
    X.pos(sh, v.p(10, 60), (v.p(0, 0)[0] + 55, v.p(0, 158)[1]), 6)
    X.pos(sh, v.p(-12, -60), (v.p(0, 0)[0] - 70, v.p(0, -70)[1]), 5, side="left")
    X.pos(sh, v.p(0, -92), (v.p(0, 0)[0] + 60, v.p(0, -100)[1]), 10)
    X.pos(sh, v.p(9.15, -82.5), (v.p(0, 0)[0] + 60, v.p(0, -88)[1]), 14)
    # ---------------- вид слева (от -x): u = z, v = y, 1:1
    lx = 285.0
    w = X.RV(sh, lx, oy, 1.0)
    lv, _ = hlr(ASM, (-1, 0, 0), (0, 0, 1))
    draw_lines(sh, w, lv)
    sh.center(w.p(0, -108), w.p(0, 145))
    w.dim((-TS, -99.5), (TS, -99.5), -8, fm(2 * TS, 0) + "*")
    w.dim((-1.5, 136.44), (1.5, 136.44), 8, fm(T, 0))
    X.pos(sh, w.p(9.4, -12), (lx + 30, w.p(0, -2)[1]), 12)
    X.pos(sh, w.p(-9.6, -30), (lx - 30, w.p(0, -40)[1]), 13, side="left")
    cutmark(sh, w.p(0, -104), (0, -1), "Б", (-1, 0), inner=True) if False else None
    # ---------------- разрез Б-Б (плоскость x = 0, вид от -x), 2:1: u = z, v = y
    k2 = 2.0
    YC = 22.0
    bx, by = 362.0, 218.0
    b = X.RV(sh, bx, by, k2)
    for nm in ("p5_korpus", "p6_kryshka", "p3_trubka", "p4_pe", "p4_core", "p4_jacket", "p4_braid_asm", "p17_razem_N"):
        loops = sect_clip(nm, (-500, 500, -500, YC, -500, 500), (0, 0, 0), (-1, 0, 0), (0, 0, 1))
        draw_sec(sh, b, loops, METAL.get(nm) or NONMET.get(nm))
    X.wavy(sh, b.p(-15, YC), b.p(15, YC))
    sh.center(b.p(0, -104), b.p(0, YC + 3))
    E.view_label(sh, bx, b.p(0, YC)[1] + 12, "Б–Б", E.scale_str(k2))
    cutmark(sh, v.p(0, 152), (0, 1), "Б", (1, 0), inner=True)
    cutmark(sh, v.p(0, -104), (0, -1), "Б", (1, 0), inner=True)
    X.pos(sh, b.p(0, -10), (bx + 45, b.p(0, -4)[1]), 11)
    X.pos(sh, b.p(-4.05, -25), (bx - 45, b.p(0, -25)[1]), 3, side="left")
    X.pos(sh, b.p(-5.2, -66), (bx - 45, b.p(0, -66)[1]), 11, side="left") if False else None
    X.pos(sh, b.p(-4, -88), (bx - 45, b.p(0, -88)[1]), 10, side="left")
    X.pos(sh, b.p(-6, 10), (bx - 45, b.p(0, 10)[1]), 4, side="left")
    X.pos(sh, b.p(6.5, 10), (bx + 45, b.p(0, 10)[1]), 5)
    b.dim((-4.5, YT - LT), (4.5, YT - LT), 0.001, "") if False else None
    # ---------------- сечение А-А (y = -41,91: развязка по постоянному току), 4:1: u = x, v = z (вид снизу вверх)
    k4 = 4.0
    ax_, ay_ = 498.0, 330.0
    a = X.RV(sh, ax_, ay_, k4)
    XC4 = 18.0
    for nm in ("p6_kryshka", "p1_lapa_prav", "p2_lapa_lev", "p3_trubka", "p10_polukhomut", "p13_plenka_hs",
               "p4_pe", "p4_core", "p5_korpus"):
        loops = sect_clip(nm, (-XC4, XC4, -500, 500, -500, 500), (0, HS["yc"], 0), (0, -1, 0), (1, 0, 0))
        draw_sec(sh, a, loops, METAL.get(nm) or NONMET.get(nm))
    pxx = HS["pin"][0]
    pin_r = [(pxx - 1.45, -T / 2), (pxx + 1.45, -T / 2), (pxx + 1.45, ZP + 2.5), (pxx - 1.45, ZP + 2.5)]
    draw_sec(sh, a, [np.array(pin_r)], NONMET["p5_korpus"])          # штифт корпуса (при отсечении теряется)
    for sg_ in (-1, 1):
        X.wavy(sh, a.p(sg_ * XC4, -T / 2 - 0.6), a.p(sg_ * XC4, T / 2 + 0.6))
    sh.center(a.p(-17, 0), a.p(17, 0))
    sh.center(a.p(0, -10), a.p(0, 10))
    E.view_label(sh, ax_, ay_ + 10 * k4 + 14, "А–А", E.scale_str(k4))
    cutmark(sh, v.p(-WB - 4, HS["yc"]), (-1, 0), "А", (0, 1), inner=True)
    cutmark(sh, v.p(WB + 4, HS["yc"]), (1, 0), "А", (0, 1), inner=True)
    X.pos(sh, a.p(-6.5, 3.0), (ax_ - 80, ay_ + 30), 8, side="left")
    X.pos(sh, a.p(-5.2, -2.0), (ax_ - 80, ay_ - 30), 9, side="left")
    X.pos(sh, a.p(3.9, 2.3), (ax_ + 78, ay_ + 30), 3)
    X.pos(sh, a.p(14, 0), (ax_ + 78, ay_ + 12), 1)
    X.pos(sh, a.p(-14, 0), (ax_ - 80, ay_ + 12), 2, side="left")
    X.pos(sh, a.p(12, -5), (ax_ + 78, ay_ - 30), 4)
    X.pos(sh, a.p(12, 6.5), (ax_ + 78, ay_ + 45), 5)
    X.pos(sh, a.p(1.8, 1.0), (ax_ + 78, ay_ - 12), 11)
    # ---------------- ТТ
    tt = [
        "* Размеры для справок.",
        "Ширина щели в горле (Y 0...5) 2,6±0,05 по щупу, лапы поз. 1, 2 в одной плоскости.",
        "Пайка ПОС-61 с флюсом ЛТИ-120, остатки флюса удалить. Порядок: трубку поз. 3 без кабеля припаять к лапе поз. 1 "
        "(торец перекладины R4,5 и ножка); полухомут поз. 8 к торцу перекладины лапы поз. 2 (R7); после остывания "
        "вдвинуть ПЭ кабеля поз. 11 в трубку на смазке до совпадения торцов, оплётку пропаять на пояске трубки с "
        "теплоотводом; уложить полувтулку поз. 9 и лапу поз. 2; жилу припаять к перемычке лапы поз. 2 встык с галтелью, "
        "не более 3 с, с теплоотводом. Перекрытие жилы с перемычкой около 0,6 мм: галтель по всему торцу жилы, "
        "контроль под лупой. Полухомут к трубке не паять.",
        "Сопротивление изоляции между центральным контактом и корпусом розетки поз. 10 не менее 100 МОм (мегаомметр 1000 В) до и после "
        "установки крышки.",
        "Гнёзда корпуса поз. 4 и крышки поз. 5 повторяют детали без зазора, в том числе ответный выступ под косой срез "
        "трубки и гнездо полухомута. Все стыки металла с пластиком и пластика с пластиком, канал трубки (зазор до ПЭ кабеля) "
        "и отверстия штифта заполнить смазкой силиконовой диэлектрической; воздушные включения в горле и у полухомута "
        "не допускаются. Канты поз. 6, 7 ставить на смазке.",
        "Узел ввода (жила, перемычка лапы поз. 2 и вкладыш вокруг них) - место наибольшего поля в пластике: корпус и "
        "крышку в этой зоне печатать без пор, зазоры в узле заполнить смазкой, острые наплывы припоя не допускаются.",
        "Винты поз. 12 затягивать крест-накрест без перетяга; фланец розетки поз. 10 крепить винтами поз. 14 в резьбу корпуса "
        "и крышки. При затяжке вилки N кабеля держать корпус розетки ключом.",
        "Металлический крепёж ближе 30 мм от щели не применять.",
        "Проверка: КСВН в диапазоне 0,5...5 ГГц не более 2,0 (свободное пространство не менее 1 м вокруг); испытание "
        "импульсами ступенями 3, 5, 7 кВ по 10 мин без пробоев, свечения и треска.",
        "К генератору подключать кабелем RG-213 с вилками N на обоих концах длиной не менее 0,5 м.",
    ]
    sh.tnotes(tt, x=409.0, y=sh.stamp_top + 6, width=178)
    return sh


# ============================================================================================ СПЕЦИФИКАЦИЯ
SPEC = [
    ("Документация", "", "A2", C_ASM + "СБ", "Сборочный чертёж", "", ""),
    ("Детали", 1, "A3", C_ARMR, "Лапа правая", 1, ""),
    ("Детали", 2, "A3", C_ARML, "Лапа левая", 1, ""),
    ("Детали", 3, "A3", C_TUBE, "Трубка балуна", 1, ""),
    ("Детали", 4, "A2", C_BODY, "Корпус вкладыша", 1, ""),
    ("Детали", 5, "A3", C_LID, "Крышка вкладыша", 1, ""),
    ("Детали", 6, "A3", C_KANT, "Кант правый", 1, ""),
    ("Детали", 7, "A3", C_KANT + "-01", "Кант левый", 1, ""),
    ("Детали", 8, "A4", C_HALF, "Полухомут", 1, ""),
    ("Детали", 9, "A4", C_BUSH, "Полувтулка", 1, ""),
    ("Прочие изделия", 10, "", "", "Розетка N фланцевая\nна кабель RG-213,\nфланец 25,4, 4 отв.", 1, "*"),
    ("Прочие изделия", 11, "", "", "Кабель RG-213/U", 1, "L=104 мм*"),
    ("Прочие изделия", 12, "", "", "Винт М4×20 полиамидный", 4, ""),
    ("Прочие изделия", 13, "", "", "Гайка М4 полиамидная", 4, ""),
    ("Прочие изделия", 14, "", "", "Винт М3×10 полиамидный", 4, ""),
    ("Материалы", 15, "", "", "Припой ПОС-61\nГОСТ 21931-76", "", "5 г"),
    ("Материалы", 16, "", "", "Флюс ЛТИ-120", "", "2 г"),
    ("Материалы", 17, "", "", "Смазка силиконовая\nдиэлектрическая", "", "5 г"),
]
SPEC_W = [6, 6, 8, 70, 63, 10, 22]


def spec_rows():
    rows = [("", "", "", "", "", "", "", False)]
    last = None
    for sec, pos_, fmt, code, name, qty, note in SPEC:
        if sec != last:
            if last is not None:
                rows += [("", "", "", "", "", "", "", False)]
            rows.append(("", "", "", "", sec, "", "", True))
            rows.append(("", "", "", "", "", "", "", False))
            last = sec
        for k_, nm in enumerate(name.split("\n")):
            if k_ == 0:
                rows.append((fmt, "", str(pos_), code, nm, str(qty), note, False))
            else:
                rows.append(("", "", "", "", "  " + nm, "", "", False))
    rows += [("", "", "", "", "", "", "", False), ("", "", "", "", "* Уточнить при заказе", "", "", False)]
    return rows


def sheet_spec(page=1, npages=2):
    code = C_ASM
    if page == 1:
        sh = X.Sheet2("A4", "Антенна Вивальди\nВВ 7 кВ", code, form="2", sheet=str(page), sheets=str(npages))
        ybot = 45.0
    else:
        sh = X.Sheet2("A4", "", code, form="2a", sheet=str(page))
        ybot = 20.0
    x0, ytop = 20.0, 292.0 - 14.0
    hh, rh = 15.0, 8.0
    W = sum(SPEC_W)
    L = lambda p, q, w: sh.line(p, q, w, track=False)
    L((x0, ytop), (x0 + W, ytop), E.LW_S)
    rows_all = spec_rows()
    n1 = int((ytop - hh - 45.0) // rh)
    rows = rows_all[:n1] if page == 1 else rows_all[n1:]
    nmax = int((ytop - hh - ybot) // rh)
    yb = ybot
    L((x0, ytop - hh), (x0 + W, ytop - hh), E.LW_S)
    xx = x0
    for wcol in SPEC_W[:-1]:
        xx += wcol
        L((xx, ytop), (xx, yb), E.LW_S)
    for i in range(1, nmax + 1):
        if ytop - hh - i * rh - yb < rh - 1e-6:
            break
        L((x0, ytop - hh - i * rh), (x0 + W, ytop - hh - i * rh), E.LW_THIN)
    if page == 2:
        L((x0, yb), (x0 + W, yb), E.LW_S)
    heads = ["Формат", "Зона", "Поз.", "Обозначение", "Наименование", "Кол.", "Приме-\nчание"]
    xx = x0
    for wcol, hd in zip(SPEC_W, heads):
        cxh = xx + wcol / 2
        if wcol <= 10:
            sh.text(cxh, ytop - hh / 2, hd, size=E.S25 if wcol > 6 else 0.6, rot=90, track=False)
        else:
            lines = hd.split("\n")
            for k_, s_ in enumerate(lines):
                sh.text(cxh, ytop - hh / 2 + (len(lines) - 1) * 2.0 - 4.0 * k_, s_, size=E.S35, track=False)
        xx += wcol
    for r, row in enumerate(rows):
        yc = ytop - hh - r * rh - rh / 2
        fmt, zone, pos_, cd, name, qty, note, head = row
        cells = [fmt, zone, pos_, cd, name, qty, note]
        xx = x0
        for c_, (wcol, s_) in enumerate(zip(SPEC_W, cells)):
            if s_:
                if c_ in (3, 4) and not head:
                    sz = min(E.S35, (wcol - 3) / (E.cw(1.0) * max(len(s_), 1)))
                    sh.text(xx + 1.5, yc, s_, ha="left", size=sz, track=False)
                else:
                    sz = min(E.S35, (wcol - 1.5) / (E.cw(1.0) * max(len(s_), 1)))
                    sh.text(xx + wcol / 2, yc, s_, size=sz, track=False)
                    if head:
                        wt = E.cw(E.S35) * len(s_)
                        sh.line((xx + wcol / 2 - wt / 2, yc - 2.2), (xx + wcol / 2 + wt / 2, yc - 2.2), E.LW_THIN,
                                track=False)
            xx += wcol
    return sh


def n_spec_pages():
    rows = spec_rows()
    n1 = int((278.0 - 15.0 - 45.0) // 8.0)
    return 1 if len(rows) <= n1 else 2


# ============================================================================================ DXF 1:1
def export_dxf11():
    files = []
    for name, code, nm in (("p1_lapa_prav", C_ARMR, "Лапа_правая"), ("p2_lapa_lev", C_ARML, "Лапа_левая")):
        loops = arm_outline(name)
        circ, cont = [], []
        for L in loops:
            L = np.asarray(L)
            c = (L.min(0) + L.max(0)) / 2
            r = np.hypot(*(L - c).T)
            if len(L) > 8 and r.std() < 0.05 and r.mean() < 3:
                circ.append(("HOLES", tuple(round(float(v), 3) for v in c), round(float(r.mean()), 2)))
            else:
                cont.append(np.vstack([L, L[:1]]))
        yy = np.linspace(0, YRE, 200)
        sg = -1 if "lev" in name else 1
        rimline = np.column_stack([sg * (np.interp(yy, YS, XS) + T / 2), yy])
        fn = DXF11 / ("%s_%s.dxf" % (code, nm))
        X.write_dxf(fn, {"CONTOUR": cont, "AXIS": [np.array([(0, -50), (0, 140)])], "NOTES": [rimline]},
                    texts=[("NOTES", (sg * 20 - (60 if sg < 0 else 0), -60), 3.5,
                            "%s %s, лист АМг3 3, 1:1, мм. О(0,0): ось антенны в плоскости нижнего торца лапы." % (code, nm)),
                           ("NOTES", (sg * 20 - (60 if sg < 0 else 0), -66), 2.5,
                            "NOTES: граница полного скругления R1,5 кромки щели (Y 0...%s)." % fm(YRE, 1))],
                    circles=circ)
        files.append(fn)
    yb, yt, xtop, slope, y_exit = tube_geo()
    s = lambda y: y - yb
    yy = np.linspace(y_exit, yt, 100)
    prof = [(0, -RO), (s(y_exit), -RO)] + [(s(y), xtop - slope * (yt - y)) for y in yy[1:]] + [(LT, RO), (0, RO)]
    fn = DXF11 / ("%s_Трубка_срез_проекция.dxf" % C_TUBE)
    X.write_dxf(fn, {"CONTOUR": [np.vstack([prof, prof[:1]])], "CUT": [np.array([(s(y_exit), -RO), (LT, xtop)])],
                     "AXIS": [np.array([(-3, 0), (LT + 3, 0)])]},
                texts=[("NOTES", (0, -RO - 6), 2.5, "%s Трубка балуна, проекция вдоль Z, 1:1: CUT - след плоскости "
                        "среза. X от нижнего торца, Y от оси трубки." % C_TUBE)])
    files.append(fn)
    return files


# ============================================================================================ README
README = """АНТЕННА ВИВАЛЬДИ ВВ 7 кВ КОМПАКТНАЯ (вариант N200P2_8ba9c5d3, 0,5-5 ГГц) - КОМПЛЕКТ КД ПО ЕСКД,
обозначения МГТУ (блок 481-499 по C:\\WORK\\gostlib\\ПРАВИЛА_КД.md). Сформировано {date} скриптом
C:\\WORK\\viv7kv\\pkg\\drawings_gost7.py: виды и сечения - из STEP деталей итогового варианта (01_STEP), оформление -
C:\\WORK\\gostlib\\eskd.py + vv12lib.py.

СОСТАВ (Чертежи_Вивальди_7кВ_{asm}.pdf, PNG и DXF каждого листа)
{sheets}

ОБОЗНАЧЕНИЯ
  {asm}      антенна (спецификация, СБ)          {armr}  лапа правая (с ножкой)
  {arml}  лапа левая (с перемычкой)              {tube}  трубка балуна
  {body}  корпус вкладыша                        {lid}  крышка вкладыша
  {kant}  кант (-01 зеркальный)                  {half}  полухомут развязки
  {bush}  полувтулка развязки
Коды классификатора: 464656 антенна плоскостная, 741314 деталь плоская криволинейная, 715141 трубка, 731146/731143
корпусные, 715111 кант (стержень), 713141 втулка. Полухомут (половина трубки) отнесён к 715141 условно, вид по
ОК 012-93 не проверен.

DXF 1:1 ДЛЯ СТАНКА (папка DXF_1-1, мм). Слои: CONTOUR - контур детали; HOLES - отверстие ⌀3 под штифт (только у
левой лапы); NOTES - надписи и граница полного скругления кромки щели; CUT - след плоскости среза трубки; AXIS - ось.
{dxf}
Начало координат лап: точка О (ось антенны в плоскости нижнего торца лап).

ПРИМЕНЁННЫЕ СТАНДАРТЫ
ГОСТ 2.104 (основные надписи ф.1, ф.2, ф.2а), ГОСТ 2.106 (спецификация), ГОСТ 2.109 (сборочный чертёж),
ГОСТ 2.301-2.307 (форматы, масштабы, линии, шрифт, виды и разрезы, штриховка, размеры), ГОСТ 2.309 (шероховатость),
ГОСТ 2.316 (ТТ), ГОСТ 9.306 (покрытия), ГОСТ 30893.1 (общие допуски: m для металла, c для печатных деталей),
ГОСТ 21631-2019 (лист АМг3), ГОСТ 494-2014 (трубы Л63). Графы «Разраб./Пров./...», литера и организация пустые.

ГЕОМЕТРИЯ ВКЛАДЫША (STEP пакета построены C:\\WORK\\viv7kv\\pkg\\build_parts7.py, копией parts\\build_parts.py с правками
по независимой проверке 10.11.2026)
- Корпус и крышка = огибающая минус все вставленные детали: гнёзда лап по реальному телу со скруглённой кромкой,
  ответный выступ под косой срез трубки, гнездо полухомута и полувтулки по их форме, стакан по хвосту розетки N и
  кабелю. Над z = 0 в следах лап, рамки, трубки, полухомута, кабеля и хвоста розетки - крышка, ниже - корпус:
  детали укладываются в корпус сверху и закрываются крышкой без поднутрений.
- Булева проверка сборки (check_asm.py): каждая деталь в STEP одним телом; попарные пересечения всех 16 тел 0 мм³;
  сдвиг по направлению сборки (крышка вверх, паяный узел из корпуса вверх на 0,1...10 мм) без пересечений
  (не более 0,004 мм³, погрешность булевых операций на касательных поверхностях). Полости внутри вкладыша по
  балансу объёмов: зазоры винтов М4 в отв. ⌀4,2 (4 × 20,6 мм³), зазоры штифта в отв. ⌀3 лапы и ⌀3,1 крышки (5,9),
  донышки отв. под винты М3 (4 × 4,9), зазор ПЭ кабеля в трубке ⌀7,4 и карман канала ⌀9 под полувтулкой у
  выступа под срез трубки (112,6 вместе, заполняются смазкой), полость хвоста розетки N ниже кабеля (около 1000,
  внутри покупной розетки, форма условная). В горле и у полухомута воздушных полостей нет.
- Штифт корпуса ⌀2,9 выступает над плоскостью разъёма на 1,25; отверстие крышки ⌀3,1 на 0,1 глубже штифта.

ДОПУЩЕНИЯ И ОТКРЫТЫЕ ВОПРОСЫ
1. Материал вкладыша, кантов и полувтулки - PETG (допускается ABS), εr 2,6...2,8, печать 100 % без пор; так
   же, как в расчёте CST (eps 2,7, tg 0,01; полувтулка eps 2,7, tg 0,0003). Пластик PP (εr 2,25) проверен
   расчётом N200P2_PP: КСВН до 1,89, поле в узле ввода 3,30 кВ/мм; без переподбора не рекомендуется.
2. В модели CST розетка N стоит снаружи вкладыша (y -106...-80), блок вкладыша по толщине ±8 мм; стакан с хвостом
   розетки внутри (y -80...-65, ⌀16) и утолщение до ±13,5 мм в расчёте не было.
3. Массы печатных деталей - по плотности PETG 1,27 г/см³ (ABS 1,05); розетка N (около 30 г) и отрезок кабеля (около 20 г) - оценка.
4. Тип розетки N (фланец 25,4, 4 отв. ⌀3,2 на 18,3, под RG-213) и длина отрезка кабеля 104 мм - уточнить по
   инструкции конкретной розетки (разделка: оболочка снята на 61 мм от верхнего торца, оплётка на пояске трубки).
5. Резьба М3 под фланец - в стакане корпуса и крышки: в модели гладкие отверстия ⌀2,5 глубиной 8 (под метчик М3).
6. Трубка балуна - труба Л63 9×0,8 (внутр. ⌀7,4) вместо 9×0,85 исходного документа (нет в сортаменте); зазор по
   ПЭ кабеля до 0,16 на диаметр заполняется смазкой.
7. Ферритовые кольца в модели не учитывались (на КСВН не влияют); при необходимости надеваются на внешний кабель.
8. Покрытия лап (Хим.Н6.О-Ви(99)9 зон пайки, Хим.Окс остальное) - по исходному документу изготовления.
9. Код классификатора полухомута (715141) выбран условно.

МАССЫ (кг): лапа {m_arm} ×2, трубка {m_tube}, корпус {m_body}, крышка {m_lid}, кант {m_kant} ×2, полухомут {m_half},
полувтулка {m_bush}; антенна в сборе около {m_tot} кг (с розеткой и кабелем, оценка).

НАГЛЯДНЫЙ ЧЕРТЁЖ (не ГОСТ, дополнение): Наглядный_чертёж.pdf + Наглядный_лист1..4_*.png - общий вид и состав,
устройство и сборка, высокое напряжение, характеристики.
"""


def write_readme(results, dxf_files):
    m0, mt = asm_mass()
    fmt = {k[0]: k[1] for k in SHEET_FMT}
    sheets = "\n".join("  %-46s наездов (check): %d" % (n, b) for n, b in results)
    txt = README.format(date=datetime.date.today().strftime("%d.%m.%Y"), asm=C_ASM, armr=C_ARMR, arml=C_ARML, tube=C_TUBE,
                        body=C_BODY, lid=C_LID, kant=C_KANT, half=C_HALF, bush=C_BUSH, sheets=sheets,
                        dxf="\n".join("  " + Path(f).name for f in dxf_files),
                        m_arm=X.kg(mass("p1_lapa_prav", RHO["al"])), m_tube=X.kg(mass("p3_trubka", RHO["br"])),
                        m_body=X.kg(mass("p5_korpus", RHO["pp"])), m_lid=X.kg(mass("p6_kryshka", RHO["pp"])),
                        m_kant=X.kg(mass("p7_kant_prav", RHO["pp"])), m_half=X.kg(mass("p10_polukhomut", RHO["br"])),
                        m_bush=X.kg(mass("p13_plenka_hs", RHO["pp"])), m_tot=X.kg(mt))
    (OUT / "README.txt").write_text(txt, encoding="utf-8")


# ============================================================================================ main
SHEET_FMT = []
SHEETS = {
    "spec1": ("00_%s_Спецификация_л1" % C_ASM, lambda: sheet_spec(1, n_spec_pages())),
    "spec2": ("01_%s_Спецификация_л2" % C_ASM, lambda: sheet_spec(2, 2)),
    "sb": ("02_%s_СБ" % C_ASM, sheet_sb),
    "armr": ("03_%s_Лапа_правая" % C_ARMR, lambda: sheet_arm(False)),
    "arml": ("04_%s_Лапа_левая" % C_ARML, lambda: sheet_arm(True)),
    "tube": ("05_%s_Трубка_балуна" % C_TUBE, sheet_tube),
    "body": ("06_%s_Корпус_вкладыша" % C_BODY, sheet_body),
    "lid": ("07_%s_Крышка_вкладыша" % C_LID, sheet_lid),
    "kant": ("08_%s_Кант" % C_KANT, sheet_kant),
    "half": ("09_%s_Полухомут" % C_HALF, lambda: half_sheet("half")),
    "bush": ("10_%s_Полувтулка" % C_BUSH, lambda: half_sheet("bush")),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DXF11.mkdir(exist_ok=True)
    want = sys.argv[1:] or list(SHEETS)
    if n_spec_pages() == 1 and "spec2" in want:
        want.remove("spec2")
    full = not sys.argv[1:]
    results = []
    with PdfPages(OUT / ("Чертежи_Вивальди_7кВ_%s.pdf" % C_ASM if full else "_preview.pdf")) as pdf:
        for key in SHEETS:
            if key not in want:
                continue
            name, fn = SHEETS[key]
            sh = fn()
            sheet_out(name, sh, pdf, results)
    for n, b in results:
        print("%-46s наездов: %d" % (n, b))
    if full:
        files = export_dxf11()
        write_readme(results, files)
        prev = OUT / "_preview.pdf"
        if prev.exists():
            prev.unlink()
        print("DXF 1:1:", len(files))


if __name__ == "__main__":
    main()
