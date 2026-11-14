# -*- coding: utf-8 -*-
"""ЕСКД-чертежи спиральной антенны 1,5-1,8 ГГц (реверс, семейство gnss_helix, блок 301-319, ПРАВИЛА_КД.md)
на C:\\WORK\\gostlib\\eskd.py (вспомогательные линии/размеры - из C:\\WORK\\rod143\\rod_eskd.py).
  МГТУ.464658.301СБ - Антенна спиральная 1,5-1,8 ГГц. Сборочный чертёж (A3, 1:1)
  МГТУ.715141.302   - Каркас (A3, 2:1)
  МГТУ.741314.303   - Экран (A3, 1:1)
Запуск (CST-питон): python gnss_eskd.py <папка 03_Чертежи>"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\rod143")
sys.path.insert(0, r"C:\WORK\gnss_helix")
import eskd as E          # noqa: E402
import rod_eskd as RE     # noqa: E402
import glib               # noqa: E402

LW, LT = E.LW_MAIN, E.LW_THIN
fm = RE.fm
f1 = lambda x: ("%.1f" % x).replace(".", ",")
fa = lambda x: "%d" % round(x)
D_ANT, D_FOR, D_PL, D_RAD = "МГТУ.464658.301", "МГТУ.715141.302", "МГТУ.741314.303", "МГТУ.468584.304"
P = glib.full(json.load(open(glib.RUNS / "final2" / "params.json", encoding="utf-8")))
C = json.load(open(Path(__file__).with_name("cad") / "cad.json", encoding="utf-8"))
R, rw, rf = P["R"], P["rw"], P["rf"]
HL, HA, Z1, NT, PITCH, ZEND = C["hl"], C["ha"], C["Z1"], P["nt"], P["pitch"], C["ZEND"]
PH0, PHS = C["PH0"], C["PHS"]
RO, TW, HF, TFL, RH = C["RF_OUT"], C["TW"], C["HF"], C["TFL"], C["RH"]
GR, TP = P["gR"], P["tp"]
HATCH_M, HATCH_N = "////", "xxxx"           # металл / неметалл (ГОСТ 2.306, упрощённо)
MASS = dict(plate=C["vol"]["plate"] * 2.66e-3 / 1000, former=C["vol"]["former"] * 1.24e-3 / 1000,
            wire=C["vol"]["wire"] * 8.9e-3 / 1000, radome=C["vol"]["radome"] * 1.05e-3 / 1000)
kg = lambda m: ("%.3f" % m).replace(".", ",")


def cutmark(sh, p, d, letter, arrow_dir):
    """eskd.cutmark (штрих 8 мм, стрелка в 2 мм от внешнего конца), буква чуть дальше от хвоста стрелки - иначе
    касается его (наезд по check()). Общая eskd.py не меняется."""
    p, d, a = np.array(p, float), np.array(d, float), np.array(arrow_dir, float)
    sh.line(tuple(p), tuple(p + d * 8), 1.0)
    q = p + d * 2.0
    sh.line(tuple(q - a * 9), tuple(q), LT)
    sh.arrow(tuple(q), a, L=3.5, Wd=1.3)
    sh.text(*(q - a * 14.0), letter, size=E.S50)


def wall_poly(Q, sg, notches=()):
    """Стенка с дном каркаса в разрезе (сторона sg = ±1). notches - высоты осей паза на наружной поверхности:
    паз показан полукруглым вырезом R = RG основной линией (вместо тонких окружностей поверх штриховки)."""
    pts = [Q(sg * RO, 0)]
    for zc in sorted(notches):
        for a in np.linspace(-90, 90, 13):
            pts.append(Q(sg * (RO - C["RG"] * math.cos(math.radians(a))), zc + C["RG"] * math.sin(math.radians(a))))
    pts += [Q(sg * RO, HF), Q(sg * (RO - TW), HF), Q(sg * (RO - TW), TFL), Q(sg * RH, TFL), Q(sg * RH, 0)]
    return pts


def former_edges(sh, Q, lw=LW):
    """Видимые рёбра каркаса за секущей плоскостью (замечание 13.11, п. 7): верхняя кромка стенки, кромка дна у стенки
    и центрального отверстия, нижняя кромка центрального отверстия."""
    sh.line(Q(-(RO - TW), HF), Q(RO - TW, HF), lw)
    sh.line(Q(-(RO - TW), TFL), Q(RO - TW, TFL), lw)
    sh.line(Q(-RH, 0), Q(RH, 0), lw)


def wire_z_at(ang):
    """Высоты оси провода, где он проходит угол ang (град, по модулю 360): участок ввода, первый виток, витки 2..4."""
    out = []
    segs = [(PH0, -P["dlow"], HA, HL), (PHS, -360.0, HL, Z1), (PHS - 360.0, -360.0 * NT, Z1, ZEND)]
    for a0, da, za, zb in segs:
        for k in range(-6, 7):
            t = ((ang + 360 * k) - a0) / da
            if 0 <= t <= 1:
                out.append(za + (zb - za) * t)
    return sorted(set(round(z, 3) for z in out))


# ============================================================================================ лист 1: сборка
def sheet_asm():
    sh = E.Sheet("A3", "Антенна спиральная\n1,5–1,8 ГГц\nСборочный чертёж", D_ANT + "СБ", "", "1:1",
                 kg(sum(MASS.values()) + 0.030), "", "1")
    X0, Y0 = 100, 196                        # ось антенны, верх экрана (разрез плоскостью через ось и жилу ввода)
    Q = lambda x, z: (X0 + x, Y0 + z)
    # экран (разрез), отверстие ввода слева (x = -rf)
    sh.poly([Q(-GR, -TP), Q(-rf - 3.5, -TP), Q(-rf - 3.5, 0), Q(-GR, 0)], LW, hatch=HATCH_M)
    sh.poly([Q(-rf + 3.5, -TP), Q(GR, -TP), Q(GR, 0), Q(-rf + 3.5, 0)], LW, hatch=HATCH_M)
    for zz in (0.0, -TP):        # видимые рёбра отверстия ⌀7 за секущей плоскостью (провод - перед ними)
        sh.line(Q(-rf - 3.5, zz), Q(-rf - rw, zz), LW)
        sh.line(Q(-rf + rw, zz), Q(-rf + 3.5, zz), LW)
    # розетка N (покупная) - упрощённо: фланец 25,4 и корпус ⌀16 под экраном, тонкими линиями контура
    sh.rect(X0 - rf - 12.7, Y0 - TP - 2.5, 25.4, 2.5, LT)
    sh.rect(X0 - rf - 8, Y0 - TP - 22, 16, 19.5, LT)
    sh.line(Q(-rf, -TP - 22), Q(-rf, -TP - 2.5), LT)
    sh.center(Q(-rf, -TP - 26), Q(-rf, HA + 4))
    # каркас (разрез): стенки и дно
    for sg in (1, -1):
        sh.poly(wall_poly(Q, sg), LW, hatch=HATCH_N)
    former_edges(sh, Q)
    # провод - сечения в плоскости разреза (слева - угол 180°, справа - 0°) и вертикальный вывод от жилы
    for ang, sx in ((180.0, -1), (0.0, 1)):
        for z in wire_z_at(ang):
            sh.circle(Q(sx * R, z), rw, LW)
    sh.line(Q(-rf - rw, -TP), Q(-rf - rw, HA), LW)      # провод от жилы розетки через отверстие экрана
    sh.line(Q(-rf + rw, -TP), Q(-rf + rw, HA), LW)
    sh.line(Q(-rf, HA + rw), Q(-R, HA + rw), LW)
    # обтекатель (разрез): оболочка с фланцем - одна деталь, общий контур без линии стыка
    pts = glib.radome_profile(P)
    tfr = P["tfr"]
    r_t = P["Rb"] * (1 - (tfr / P["Hr"]) ** P["kr"])                 # наружный радиус оболочки на высоте фланца
    nout = len(pts) // 2                                              # первые nout точек - наружная кривая
    prof = [(GR, 0.0), (GR, tfr), (r_t, tfr)] + [q for i, q in enumerate(pts) if i >= nout or q[1] > tfr]
    for sg in (1, -1):
        sh.poly([Q(sg * a, b) for a, b in prof], LW, hatch=HATCH_N)
    sh.center(Q(0, -TP - 6), Q(0, P["Hr"] + 5))
    # размеры
    RE.vdim(sh, X0 + GR, Y0 - TP, X0 + GR, Y0, X0 + GR + 8, fm(TP))
    RE.vdim(sh, X0 + GR, Y0 + P["tfr"], X0, Y0 + P["Hr"], X0 + GR + 22, fm(P["Hr"]) + "*")
    sh.dim(Q(-GR, -TP), Q(GR, -TP), -40, "⌀" + fm(2 * GR))
    sh.dim(Q(-rf, -TP - 22), Q(0, -TP - 22), -6, fm(rf))
    # направление взгляда вида А
    ya = Y0 + P["Hr"] + 2
    sh.line((X0 + 40, ya + 10), (X0 + 40, ya + 3), LT)
    sh.arrow((X0 + 40, ya), (0, -1), L=3.0, Wd=1.2)
    sh.text(X0 + 45, ya + 8, "А", size=E.S50 / E.S35)
    zt = wire_z_at(0.0)[-1]
    RE.vdim(sh, X0 + R + rw, Y0 + zt, X0 + RO, Y0, X0 + RO + 8, fm(ZEND) + "*")
    # позиции
    RE.pos(sh, Q(-GR + 6, -TP / 2), (X0 - GR - 14, Y0 + 14), 1)
    RE.pos(sh, Q(-RO + 1.5, 20), (X0 - GR - 14, Y0 + 30), 2)
    RE.pos(sh, Q(-R, wire_z_at(180.0)[2]), (X0 - GR - 14, Y0 + 46), 3)
    RE.pos(sh, Q(-30, 50), (X0 - GR - 14, Y0 + 62), 4)
    RE.pos(sh, Q(-rf - 8, -TP - 14), (X0 - GR - 14, Y0 - 24), 5)
    RE.pos(sh, Q(-rf + 2, HA + 1.2), (X0 - GR - 14, Y0 + 2), 6)
    # вид А (сверху, обтекатель условно снят): ввод, дуга до нижнего винта, направление навивки
    E.view_label(sh, 100, 141, "А", scale=None)
    Xa, Ya = 100, 82
    A = lambda r, a: (Xa + r * math.cos(math.radians(a)), Ya + r * math.sin(math.radians(a)))
    sh.circle((Xa, Ya), GR, LW)
    sh.circle((Xa, Ya), RO, LW)
    sh.circle((Xa, Ya), RO - TW, LT)
    sh.circle(A(rf, PH0), 3.5, LW)
    sh.cross(A(rf, PH0), 3.5)
    a_arc = np.linspace(PH0, PHS, 30)
    for a1, a2 in zip(a_arc[:-1], a_arc[1:]):
        sh.line(A(R, a1), A(R, a2), 1.0)
    sh.line(A(rf, PH0), A(R, PH0), 1.0)
    sh.circle(A(R, PHS), 1.6, LW)
    sh.center((Xa - GR - 4, Ya), (Xa + GR + 4, Ya))
    sh.center((Xa, Ya - GR - 4), (Xa, Ya + GR + 4))
    sh.line((Xa, Ya), A(GR - 6, PHS), LT)
    sh.arc((Xa, Ya), 40, PHS, PH0, LT)
    sh.text(*A(44, (PH0 + PHS) / 2), "%s°" % fa(P["dlow"]), ha="center")
    sh.leader(A(rf, PH0 - 7), (Xa - GR - 22, Ya - GR - 9), "Жила розетки поз. 5", ha="left")
    sh.leader(A(R + 1.6, PHS - 3), (Xa + GR - 6, Ya + GR + 2), "Нижний винт", ha="left")
    sh.parts = None
    RE.parts_table(sh, [
        ["1", D_PL, "Экран", "1", ""],
        ["2", D_FOR, "Каркас", "1", "печать"],
        ["3", "", "Провод ПЭТВ-2 ⌀1,25", "1", "L = %d мм" % (round(C["L_wire"] / 10) * 10 + 10)],
        ["4", D_RAD, "Обтекатель", "1", "по образцу"],
        ["5", "", "Соединитель коаксиальный типа N", "1", "розетка, фланец"],
        ["6", "", "Герметик силиконовый", "", "по месту"],
        ["7", "", "Винт М3 (крепление поз. 2)", "3", ""],
        ["8", "", "Винт М2 (крепление поз. 3)", "2", ""],
    ])
    sh.tnotes([
        "Провод поз. 3 уложить в паз каркаса поз. 2 с натягом. Навивка левая: при подъёме провод идёт по часовой "
        "стрелке при виде сверху; 4 витка от нижнего винта до верхнего.",
        "Начало провода припаять к жиле розетки поз. 5, вывести вверх на %s мм, отвести к каркасу и проложить вдоль "
        "его основания на высоте %s±0,2 мм над экраном (по оси провода) по дуге до нижнего винта (вид А)."
        % (f1(HA), f1(HL)),
        "Участок ввода от жилы до нижнего винта покрыть герметиком поз. 6 валиком шириной 5 мм, провод утопить "
        "в герметик полностью.",
        "Концы провода закрепить винтами поз. 8 на каркасе.",
        "КСВН антенны в полосе 1,5–1,8 ГГц не более 1,6. При превышении - подогнать высоту провода на участке "
        "ввода до нанесения герметика.",
        "Вид А - обтекатель поз. 4 условно не показан.",
        "* Размеры для справок.",
        "Остальные ТТ по ОСТ 4ГО.070.014.",
    ], title=None)
    return sh


# ============================================================================================ лист 2: каркас
def sheet_former():
    k = 2.0
    sh = E.Sheet("A3", "Каркас", D_FOR, "Пластик PLA (εr 2,7), печать", E.scale_str(k), kg(MASS["former"]), "", "1")
    E.gen_rough(sh, "Ra 12,5")
    X0, Y0 = 120, 172
    Q = lambda x, z: (X0 + x * k, Y0 + z * k)
    # паз - полукруглые вырезы на наружной стенке в плоскости разреза (180° слева, 0° справа)
    for ang, sx in ((180.0, -1), (0.0, 1)):
        sh.poly(wall_poly(Q, sx, [z for z in wire_z_at(ang) if z > 0.7]), LW, hatch=HATCH_N)
    former_edges(sh, Q)
    # радиальные отверстия под винты провода - на дальней стенке (φ между 0 и 180°), видны через полость
    ca, sa = math.cos(math.radians(PHS)), abs(math.sin(math.radians(PHS)))
    for zc, dh in ((C["Z_SCREW_B"], 1.8), (C["Z_SCREW_T"], 2.2)):
        t = np.linspace(0, 2 * math.pi, 49)
        xe, ze = (RO - TW) * ca + dh / 2 * sa * np.cos(t), zc + dh / 2 * np.sin(t)
        ok = ze >= TFL - 1e-9                    # ниже верха дна отверстие закрыто дном - видна только дуга над ним
        sh.poly([Q(x, z) for x, z, o in zip(xe, ze, ok) if o], LW, closed=bool(ok.all()))
    sh.center(Q(0, -5), Q(0, HF + 5))
    sh.dim(Q(-RO, HF), Q(RO, HF), 14, "⌀" + fm(2 * RO) + "±0,2")
    sh.dim(Q(-(RO - TW), HF), Q(RO - TW, HF), 7, "⌀" + fm(2 * (RO - TW)))
    sh.dim(Q(-RH, 0), Q(RH, 0), -10, "⌀" + fm(2 * RH))
    RE.vdim(sh, X0 + RO * k, Y0, X0 + RO * k, Y0 + HF * k, X0 + RO * k + 22, fm(HF) + "±0,2")
    RE.vdim(sh, X0 + RH * k, Y0, X0 + RH * k, Y0 + TFL * k, X0 + RH * k + 10, fm(TFL), where="start")
    sh.leader(Q(-R, wire_z_at(180.0)[1]), (X0 - RO * k - 28, Y0 + 62), "Паз R%s" % fm(C["RG"]), ha="left")
    # вид сверху: отверстия в дне и радиальные отверстия под винты провода
    E.view_label(sh, 120, 140, "Вид сверху", scale=None)
    Xa, Ya = 120, 78
    A = lambda r, a: (Xa + r * k * math.cos(math.radians(a)), Ya + r * k * math.sin(math.radians(a)))
    sh.circle((Xa, Ya), RO * k, LW)
    sh.circle((Xa, Ya), (RO - TW) * k, LW)
    sh.circle((Xa, Ya), RH * k, LW)
    for a in C["A_FSCREW"]:
        sh.circle(A(C["R_FSCREW"], a), 1.7 * k, LW)
        sh.cross(A(C["R_FSCREW"], a), 1.7 * k, ext=1.5)
    sh.circle((Xa, Ya), C["R_FSCREW"] * k, LT, ls=(0, (6, 2, 1, 2)))
    sh.center((Xa - RO * k - 4, Ya), (Xa + RO * k + 4, Ya))
    sh.center((Xa, Ya - RO * k - 4), (Xa, Ya + RO * k + 4))
    sh.line((Xa, Ya), A(RO + 4, PHS), LT)
    sh.leader(A(C["R_FSCREW"], C["A_FSCREW"][0]), (Xa + RO * k + 6, Ya + 46), "3 отв. ⌀3,4 на ⌀%s" % fm(2 * C["R_FSCREW"]),
              ha="left")
    sh.leader(A(RO, PHS), (Xa - RO * k - 34, Ya + 50), "2 отв. ⌀1,8 / ⌀2,2", ha="left")
    ra = (RO - TW - 4) * k
    sh.arc((Xa, Ya), ra, PHS, 180.0, LT)
    sh.arrow((Xa - ra, Ya), (0, 1), L=3.0, Wd=0.9)
    sh.text(Xa + (ra + 6) * math.cos(math.radians((PHS + 180) / 2)),
            Ya + (ra + 6) * math.sin(math.radians((PHS + 180) / 2)) - 6, "%s°" % fa(180 - PHS), size=1.0)
    # таблица положения оси паза
    rows = [["Нижний винт (начало)", fa(PHS) + "°", f1(HL)]]
    for n in range(1, int(NT) + 2):
        zz = Z1 + (n - 1) * PITCH
        rows.append(["Конец витка %d" % n + (" (верхний винт)" if n == int(NT) + 1 else ""), fa(PHS) + "°", f1(zz)])
    sh.table(sh.W - 5 - 185, sh.H - 34, ["Ось паза", "Угол φ", "Высота z"], rows, [95, 45, 45], h=8,
             title=None)
    sh.tnotes([
        "Паз винтовой левый (при подъёме - по часовой стрелке, вид сверху), сечение - полуокружность, ось паза - "
        "на наружной поверхности. Высота оси паза изменяется равномерно по углу между точками таблицы.",
        "Угол φ - от оси X против часовой стрелки при виде сверху; ось отверстия под жилу ввода в экране - на "
        "φ = 180° (сборочный чертёж, вид А); витки идут в сторону убывания φ.",
        "Изготовление - 3D-печать послойным наплавлением, заполнение 100 %, ось вертикально.",
        "Отверстия ⌀1,8 (z = %s) и ⌀2,2 (z = %s) радиальные, под винты крепления провода, на угле φ = %s°."
        % (f1(C["Z_SCREW_B"]), f1(C["Z_SCREW_T"]), fa(PHS)),
        "Остальные ТТ по ОСТ 4ГО.070.014.",
    ], title=None)
    return sh


# ============================================================================================ лист 3: экран
def sheet_plate():
    sh = E.Sheet("A3", "Экран", D_PL, "Сплав АМг6 (лист 5)", "1:1", kg(MASS["plate"]), "", "1")
    E.gen_rough(sh, "Ra 3,2")
    Xa, Ya = 105, 165
    A = lambda r, a: (Xa + r * math.cos(math.radians(a)), Ya + r * math.sin(math.radians(a)))
    sh.circle((Xa, Ya), GR, LW)
    xf, yf = A(rf, PH0)
    sh.circle((xf, yf), 3.5, LW)
    sh.cross((xf, yf), 3.5)
    for dx, dy in ((9.15, 9.15), (-9.15, 9.15), (9.15, -9.15), (-9.15, -9.15)):
        sh.circle((xf + dx, yf + dy), 1.5, LT, ls=(0, (6, 3)))             # со стороны розетки (снизу) - невидимые
        sh.cross((xf + dx, yf + dy), 1.5, ext=1.2)
    for a in C["A_FSCREW"]:
        sh.circle(A(C["R_FSCREW"], a), 1.5, LW)
        sh.cross(A(C["R_FSCREW"], a), 1.5, ext=1.2)
    sh.circle((Xa, Ya), C["R_FSCREW"], LT, ls=(0, (6, 2, 1, 2)))
    sh.center((Xa - GR - 5, Ya), (Xa + GR + 5, Ya))
    sh.center((Xa, Ya - GR - 5), (Xa, Ya + GR + 5))
    sh.dim((xf, yf), (Xa, Ya), -62, fm(rf))
    # 18,3 - номинальное расположение отверстий с позиционным допуском: в рамке, без отклонений (ГОСТ 2.308)
    sh.dim((xf - 9.15, yf - 9.15), (xf + 9.15, yf - 9.15), -14, fm(18.3))
    yd, wd = yf - 9.15 - 14, E.cw(E.S35) * 4 + 1.6
    sh.poly([(xf - wd / 2, yd + 0.4), (xf + wd / 2, yd + 0.4), (xf + wd / 2, yd + 4.9), (xf - wd / 2, yd + 4.9)], LT,
            track=False)
    # 4 отв. М3 - позиционный допуск рамкой под полкой выноски (вместо пункта ТТ о соосности), база А - ось ⌀7 (Б–Б)
    p4 = (xf - 9.5, yf + 40)
    sh.leader((xf - 9.15 - 0.3, yf + 9.15 + 1.5), p4, "4 отв. М3-7Н ↧4", ha="right")
    w4 = E.cw(E.S35) * len("4 отв. М3-7Н ↧4") + 2
    E.fcf(sh, p4[0] - w4, p4[1] - 7.0, ["pos", "⌀0,2", "А"])
    sh.leader(A(C["R_FSCREW"] + 1.2, C["A_FSCREW"][1] + 4), (Xa + 22, Ya - GR - 12), "3 отв. М3-7Н ↧3 на ⌀%s"
              % fm(2 * C["R_FSCREW"]), ha="left")
    # разрез Б-Б: толщина
    E.view_label(sh, 300, 262, "Б–Б", scale=None)
    yb = 236
    Xa = 300
    xs = Xa - rf
    sh.poly([(Xa - GR, yb), (xs - 3.5, yb), (xs - 3.5, yb + TP), (Xa - GR, yb + TP)], LW, hatch=HATCH_M)
    sh.poly([(xs + 3.5, yb), (Xa + GR, yb), (Xa + GR, yb + TP), (xs + 3.5, yb + TP)], LW, hatch=HATCH_M)
    sh.center((xs, yb - 4), (xs, yb + TP + 4))
    for yy in (yb, yb + TP):        # видимые рёбра отверстия ⌀7 за секущей плоскостью (замечание 13.11, п. 7)
        sh.line((xs - 3.5, yy), (xs + 3.5, yy), LW)
    sh.dim((xs - 3.5, yb + TP), (xs + 3.5, yb + TP), 9, "⌀7")                  # отверстие под розетку - база А
    E.datum(sh, (xs - 3.5, yb + TP + 9), (-1, 0), "А", 9)
    RE.vdim(sh, Xa + GR, yb, Xa + GR, yb + TP, Xa + GR + 10, fm(TP) + "±0,1", where="end")
    sh.dim((Xa - GR, yb), (Xa + GR, yb), -12, "⌀" + fm(2 * GR) + "±0,1")
    Xa = 105
    cutmark(sh, (Xa - GR - 6, Ya), (1, 0), "Б", (0, -1))
    cutmark(sh, (Xa + GR + 6, Ya), (-1, 0), "Б", (0, -1))
    sh.tnotes([
        "Отверстие ⌀7 - под тыльную часть розетки N (по розетке); 4 отв. М3-7Н - под её фланец, со стороны розетки.",
        "Отверстия крепления обтекателя и кронштейна - по образцу (ответные детали заказчика).",
        "Покрытие - Ан.Окс.нхр.",
        "Остальные ТТ по ОСТ 4ГО.070.014.",
    ], title=None)
    return sh


def main(out):
    out = Path(out)
    sheets = [("Лист1_Сборка", sheet_asm(), D_ANT + "СБ «Антенна спиральная 1,5–1,8 ГГц. Сборочный чертёж», A3, 1:1"),
              ("Лист2_Каркас", sheet_former(), D_FOR + " «Каркас» (печать, винтовой паз под провод), A3, 2:1"),
              ("Лист3_Экран", sheet_plate(), D_PL + " «Экран», A3, 1:1")]
    RE.README = ("{pkg} - чертежи ЕСКД.\n{pdf} - все листы ({n}).\n{rows}\n"
                 "Наглядный_чертёж.pdf - простой лист-пояснение (не ГОСТ).\n{dxf11}\n")
    return RE.write_sheets(out, "Чертежи_спираль_1.5-1.8GHz.pdf", sheets, "Антенна спиральная 1,5-1,8 ГГц", "", None)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("замечаний:", main(sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\gnss_helix\pkg\draw"))
