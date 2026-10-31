# -*- coding: utf-8 -*-
"""Чертежи ЕСКД ТЕХНОЛОГИЧНОГО исполнения элемента проходной ФАР Ka (электрически = финальная модель ячейки).
Отличия от расчётного исполнения (faraday_ka_drawings.py):
  * керамические детали металлизированы по боковой поверхности (вжигание серебра) — стенку волновода образует
    металлизация, поэтому каналы корпуса — гладкие круглые отверстия с зазором (посадка не влияет на СВЧ);
  * на сторону: штифт-излучатель (конус + воротник + ступень у фланца, одна точёная деталь) + вкладыш
    (заполнение + ступень, одна деталь) + шейка; на выходе вкладыш из двух половин с резистивной плёнкой между ними
    (вместо пластины в пропиле);
  * корпус — три плиты (лицевая, средняя, апертурная) только с круглыми сквозными/ступенчатыми отверстиями.
  Лист 1 — МГТУ.464657.180СБ сборочный, 4:1, сечения А–А, Б–Б 10:1.
  Лист 2 — МГТУ.468795.161СБ стержень ферритовый в сборе (без изменений — из faraday_ka_drawings.py).
  Лист 3 — МГТУ.715111.182 детали: штифт-излучатель, вкладыш -01/-02, шейка, плиты.
Выход: results_faraday_ka/drawings_tech/."""
import os
import sys

import matplotlib.patches as mp
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

sys.argv = sys.argv[:1]
sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
import faraday_ka_drawings as D  # noqa: E402  (геометрия Z, параметры, лист 2)

E, Z, HM, HD = D.E, D.Z, D.HM, D.HD
g = lambda x: ("%g" % round(x, 2)).replace(".", ",")
D.g = g
OUT = os.path.join(D.ROOT, "drawings_tech")
os.makedirs(OUT, exist_ok=True)
s, hs, a_cell = D.s, D.hs, D.a_cell
Dr, Dst, Lst, Dnk, Lnk = D.Dr, D.Dst, D.Lst, D.Dnk, D.Lnk
fl_D, fl_L, Lwg_e, rD, Lc, Lk, Dt = D.fl_D, D.fl_L, D.Lwg_e, D.rD, D.Lc, D.Lk, D.Dt
Labs, Rabs = D.Labs, D.Rabs
G = D.G
# отверстия плит (с зазором: металлизация деталей — стенка волновода)
DP = fl_D + 0.05          # под штифт и вкладыш
DN = Dnk + 0.06           # под шейку
DM = 3.8                  # под стержень с обмоткой и скобами (габарит 3,45×2,15 вписан в Ø3,74)
T1 = fl_L + Lwg_e + Lst + Lnk                    # толщина лицевой и апертурной плит
T2 = Z["buf2"][1] - Z["buf1"][0]                 # толщина средней плиты = длина стержня
L_ins = Lwg_e + Lst                              # вкладыш: заполнение + ступень
L_pin = Lk + Lc + fl_L                           # штифт-излучатель
z_abs0 = Z["tx_wg"][0] + (Lwg_e - Labs) / 2      # плёнка (по модели — по центру заполнения)
MET = 1.1                                        # толщина линии металлизации, мм листа


def section(v):
    r = lambda z0, z1, h0, h1, hatch: v.rect(z0, h0, z1, h1, E.LW_MAIN, hatch)
    a2 = a_cell / 2
    zf0, zf1 = Z["h0"], Z["h1"]
    zp1, zp2 = Z["rx_neck"][1], Z["tx_neck"][0]               # границы плит
    # плиты: металл вне отверстий
    for z0, z1, d in ((zf0, Z["rx_neck"][0], DP), (Z["rx_neck"][0], zp1, DN), (zp1, zp2, DM),
                      (zp2, Z["tx_neck"][1], DN), (Z["tx_neck"][1], zf1, DP)):
        r(z0, z1, d / 2, a2, HM); r(z0, z1, -a2, -d / 2, HM)
    # штифты-излучатели (конус + воротник + ступень у фланца)
    v.poly([(0, -Dt / 2), (Lk, -rD / 2), (Lk + Lc, -rD / 2), (Lk + Lc, -fl_D / 2), (zf0 + fl_L, -fl_D / 2),
            (zf0 + fl_L, fl_D / 2), (Lk + Lc, fl_D / 2), (Lk + Lc, rD / 2), (Lk, rD / 2), (0, Dt / 2)], E.LW_MAIN, HD)
    zt = Z["tip"]
    v.poly([(zt, -Dt / 2), (zt - Lk, -rD / 2), (zf1, -rD / 2), (zf1, -fl_D / 2), (zf1 - fl_L, -fl_D / 2),
            (zf1 - fl_L, fl_D / 2), (zf1, fl_D / 2), (zf1, rD / 2), (zt - Lk, rD / 2), (zt, Dt / 2)], E.LW_MAIN, HD)
    # вкладыши, шейки, стержень
    for k_wg, k_st in (("rx_wg", "rx_step"), ("tx_wg", "tx_step")):
        r(Z[k_wg][0], Z[k_wg][1], -Dr / 2, Dr / 2, HD); r(Z[k_st][0], Z[k_st][1], -Dst / 2, Dst / 2, HD)
    for k in ("rx_neck", "tx_neck"):
        r(Z[k][0], Z[k][1], -Dnk / 2, Dnk / 2, HD)
    for k, hatch in (("buf1", HD), ("fv", "++"), ("gap", HD), ("pol", "++"), ("buf2", HD)):
        r(Z[k][0], Z[k][1], -hs, hs, hatch)
    # обмотка и скобы в отверстии средней плиты (разрез по оси x)
    a_in = hs + G["gap"]; a_out = a_in + G["t_coil"]; x1 = a_out + G["gap"]; x2 = x1 + G["t_yoke"]
    c = G["c_yoke"]
    yl0, yl1 = Z["fv"][0] - D.Lb + c, Z["fv"][0] - c
    yr0, yr1 = Z["fv"][1] + 0.2, Z["fv"][1] + D.gap - 0.2
    for sg in (1, -1):
        v.rect(Z["fv"][0], min(sg * a_in, sg * a_out), Z["fv"][1], max(sg * a_in, sg * a_out), E.LW_MAIN, HM)
        v.rect(yl0, min(sg * x1, sg * x2), yr1, max(sg * x1, sg * x2), E.LW_MAIN, "..")
        v.rect(yl0, min(sg * hs, sg * x1), yl1, max(sg * hs, sg * x1), E.LW_MAIN, "..")
        v.rect(yr0, min(sg * hs, sg * x1), yr1, max(sg * hs, sg * x1), E.LW_MAIN, "..")
    # металлизация (утолщённая линия): ступень у фланца, вкладыш, шейка, стержень — боковые поверхности и уступы
    for sg in (1, -1):
        for z0, z1 in ((zf0, zf0 + fl_L), (zf1 - fl_L, zf1)):
            v.line((z0, sg * fl_D / 2), (z1, sg * fl_D / 2), MET)
        for k_wg, k_st in (("rx_wg", "rx_step"), ("tx_wg", "tx_step")):
            v.line((Z[k_wg][0], sg * Dr / 2), (Z[k_wg][1], sg * Dr / 2), MET)
            v.line((Z[k_st][0], sg * Dst / 2), (Z[k_st][1], sg * Dst / 2), MET)
        for k in ("rx_neck", "tx_neck"):
            v.line((Z[k][0], sg * Dnk / 2), (Z[k][1], sg * Dnk / 2), MET)
        v.line((Z["buf1"][0], sg * hs), (Z["buf2"][1], sg * hs), MET)
    # стыки плит
    for zz in (zp1, zp2):
        v.line((zz, -a2), (zz, a2), E.LW_MAIN)
    # плёнка поглотителя — в плоскости, видна по оси
    v.line((z_abs0, 0), (z_abs0 + Labs, 0), 0.7)
    v.center((-2, 0), (zt + 2, 0))


def sheet1(pdf):
    sh = E.Sheet("A3", "Элемент проходной ФАР\nСборочный чертёж", "МГТУ.464657.180СБ", "", "4:1", "", "1", "3")
    k = 4.0
    ox, oy = 26.0, 150.0
    v = E.V(sh, ox, oy, k)
    section(v)
    L = Z["tip"]
    top, bot = a_cell / 2, -a_cell / 2
    v.dim((0, top), (L, top), 36, g(L) + "*")
    v.dim((Z["h0"], top), (Z["h1"], top), 24, g(Z["h1"] - Z["h0"]))
    v.dim((0, top), (Z["h0"], top), 12, g(Z["h0"]))
    v.dim((Z["h0"], top), (Z["rx_neck"][1], top), 12, g(T1))
    v.dim((Z["rx_neck"][1], top), (Z["tx_neck"][0], top), 12, g(T2))
    v.dim((Z["tx_neck"][0], top), (Z["h1"], top), 12, g(T1))
    v.dim((Z["h1"], top), (L, top), 12, g(L - Z["h1"]))
    items = [("1", "МГТУ.741124.181", "Плита лицевая", "1", "Д16Т, лист 3"),
             ("2", "МГТУ.741124.183", "Плита средняя", "1", "Д16Т, лист 3"),
             ("3", "МГТУ.741124.181-01", "Плита апертурная", "1", "Д16Т, лист 3"),
             ("4", "МГТУ.468795.161СБ", "Стержень ферритовый в сборе", "1", "лист 2"),
             ("5", "МГТУ.715111.182", "Штифт-излучатель", "2", "керамика ε 10, мет. Ag, лист 3"),
             ("6", "МГТУ.741121.184", "Вкладыш", "1", "керамика ε 10, мет. Ag, лист 3"),
             ("7", "МГТУ.741121.184-01", "Вкладыш с поглотителем", "1", "2 половины, Cr %g Ом/кв" % Rabs),
             ("8", "МГТУ.741121.166", "Шейка", "2", "керамика ε 15, мет. Ag, лист 3"),
             ("9", "", "Магниты КФПП", "4", "NdFeB, не показаны, ТТ п. 6")]
    pos_pts = sorted([("5", (Lk * 0.6, 0)), ("1", (Z["h0"] + 2.5, bot + 0.3)), ("6", (Z["rx_wg"][0] + Lwg_e * 0.5, 0)),
                      ("8", (Z["rx_neck"][0] + Lnk / 2, 0)), ("2", (Z["buf1"][0] + 3, bot + 0.3)),
                      ("4", ((Z["fv"][0] + Z["fv"][1]) / 2, 0)), ("7", (z_abs0 + Labs / 2, 0)),
                      ("3", (Z["h1"] - 3, bot + 0.3)), ("5", (Z["tx_cone"][0] + Lk * 0.4, 0))], key=lambda t: t[1][0])
    last = -1e9
    for lab, (zz, xx) in pos_pts:
        tip = v.p(zz, xx)
        px = max(tip[0], last + 14)
        last = px
        sh.leader(tip, (px, oy - 30), lab, ha="left", size=E.S50, arrow=False, dot=True)
    sh.text(ox + k * L / 2, oy - 44,
            "вход — круговая поляризация (от облучателя) слева,  выход — линейная поляризация справа", size=E.S25)
    # --- сечения 10:1
    zA = (Z["fv"][0] + Z["fv"][1]) / 2
    zB = z_abs0 + Labs / 2
    for zz, let in ((zA, "А"), (zB, "Б")):
        x = ox + k * zz
        E.cutmark(sh, (x, oy + 52), (0, -1), let, (1, 0))
        E.cutmark(sh, (x, oy - 60), (0, 1), let, (1, 0))
    k2 = 10.0
    a2 = a_cell / 2
    cy, cx = 244.0, 115.0
    E.view_label(sh, cx, cy + 32, "А–А", "10:1")
    w = E.V(sh, cx, cy, k2)
    a_in = hs + G["gap"]; a_out = a_in + G["t_coil"]; x1 = a_out + G["gap"]; x2 = x1 + G["t_yoke"]
    w.poly([(-a2, -a2), (a2, -a2), (a2, a2), (-a2, a2)], E.LW_MAIN, HM)
    sh.ax.add_patch(mp.Circle(w.p(0, 0), DM / 2 * k2, fc="w", ec="k", lw=E.LW_MAIN * E.PT, zorder=2))
    sh.ax.add_patch(mp.Rectangle(w.p(-a_out, -a_out), 2 * a_out * k2, 2 * a_out * k2, fc="w", ec="k", hatch=HM,
                                 lw=E.LW_MAIN * E.PT, zorder=3))
    sh.ax.add_patch(mp.Rectangle(w.p(-a_in, -a_in), 2 * a_in * k2, 2 * a_in * k2, fc="w", ec="k",
                                 lw=E.LW_MAIN * E.PT, zorder=4))
    sh.ax.add_patch(mp.Rectangle(w.p(-hs, -hs), s * k2, s * k2, fc="w", ec="k", hatch="++",
                                 lw=E.LW_MAIN * E.PT, zorder=5))
    for sg in (1, -1):
        x_a, x_b = min(sg * x1, sg * x2), max(sg * x1, sg * x2)
        sh.ax.add_patch(mp.Rectangle(w.p(x_a, -hs), (x_b - x_a) * k2, s * k2, fc="w", ec="k", hatch="..",
                                     lw=E.LW_MAIN * E.PT, zorder=5))
    w.dim((-a2, -a2), (a2, -a2), -12, "□" + g(a_cell) + "*")
    sh.leader(w.p(-DM / 2 * 0.71, -DM / 2 * 0.71), (cx - 34, cy - 28), "Ø" + g(DM) + " H9", ha="right", size=E.S35)
    sh.leader(w.p(0, a_in + G["t_coil"] / 2), (cx - 34, cy + 20), "обмотка", ha="right", size=E.S25)
    sh.leader(w.p(-hs * 0.3, hs * 0.3), (cx - 34, cy + 4), "феррит", ha="right", size=E.S25)
    sh.leader(w.p(-(x1 + x2) / 2, -hs * 0.5), (cx - 34, cy - 12), "скоба (2)", ha="right", size=E.S25)
    cx2 = 200.0
    E.view_label(sh, cx2, cy + 32, "Б–Б", "10:1")
    u = E.V(sh, cx2, cy, k2)
    u.poly([(-a2, -a2), (a2, -a2), (a2, a2), (-a2, a2)], E.LW_MAIN, HM)
    sh.ax.add_patch(mp.Circle(u.p(0, 0), DP / 2 * k2, fc="w", ec="k", lw=E.LW_MAIN * E.PT, zorder=2))
    sh.ax.add_patch(mp.Circle(u.p(0, 0), Dr / 2 * k2, fc="w", ec="k", lw=MET * E.PT, zorder=3, hatch=HD))
    d = np.array([1, 1]) / np.sqrt(2) if D.C["sheet_dir"] == "d1" else np.array([1, -1]) / np.sqrt(2)
    rr = Dr / 2
    p1, p2 = u.p(-rr * d[0], -rr * d[1]), u.p(rr * d[0], rr * d[1])
    sh.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="k", lw=1.2 * E.PT, zorder=4)
    sh.leader(u.p(rr * d[0] * 0.5, rr * d[1] * 0.5), (cx2 + 30, cy - 30), "плёнка поз. 7", ha="left", size=E.S25)
    sh.leader(u.p(-DP / 2 * 0.71, DP / 2 * 0.71), (cx2 - 30, cy + 26), "Ø" + g(DP) + " H9", ha="right", size=E.S35)
    sh.leader(u.p(-Dr / 2 * 0.71, -Dr / 2 * 0.71), (cx2 - 30, cy - 26), "металлизация", ha="right", size=E.S25)
    sh.table(226, 289, ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], [list(i) for i in items],
             [9, 36, 50, 11, 82], h=6, size=E.S25)
    sh.tnotes(["Исполнение технологичное; электрически совпадает с расчётной моделью ячейки (Cell_Ka34).",
               "*Размеры для справок. Шаг решётки %s мм; плиты поз. 1–3 общие для всей решётки (показан фрагмент)." % g(a_cell),
               "Стенку волновода образует металлизация деталей поз. 4–8 (утолщённая линия); отверстия плит — с зазором,"
               " зазор на сторону ≤ 0,025; посадка на токопроводящий клей, щель у фланца заполнять обязательно; стыки по торцам ≤ 0,01.",
               "Плиты стягивать винтами М2 по периметру решётки, соосность — двумя штифтами Ø2 h6 в углах.",
               "Плёнку поз. 7 ориентировать ⊥ вектору E выходной волны (по диагонали %s сечения А–А)." % ("x+y" if D.C["sheet_dir"] == "d1" else "x−y"),
               "Магниты КФПП поз. 9 (NdFeB, квадруполь, поле 2 кЭ ∥ x на участке %s мм) вклеивать в углы отверстия Ø%s." % (g(D.Lp), g(DM))],
              x=24, y=12, width=195, size=E.S25)
    print("Лист 1 (техн.): наезды:", sh.check())
    sh.to_dxf(os.path.join(OUT, "Лист1_Сборка_техн.dxf"))
    sh.save(pdf, os.path.join(OUT, "Лист1_Сборка_техн.png"))


def sheet3(pdf):
    sh = E.Sheet("A3", "Штифт-излучатель\nДетали тракта", "МГТУ.715111.182", "", "10:1", "", "3", "3", form="2a")
    # --- штифт-излучатель 10:1 (верхний ряд)
    k = 10.0
    ox, oy = 100.0, 236.0
    v = E.V(sh, ox, oy, k)
    zc = Lk + Lc
    v.poly([(0, -Dt / 2), (Lk, -rD / 2), (zc, -rD / 2), (zc, -fl_D / 2), (L_pin, -fl_D / 2), (L_pin, fl_D / 2),
            (zc, fl_D / 2), (zc, rD / 2), (Lk, rD / 2), (0, Dt / 2)], E.LW_MAIN, HD)
    for sg in (1, -1):
        v.line((zc, sg * fl_D / 2), (L_pin, sg * fl_D / 2), MET)
    v.center((-2, 0), (L_pin + 2, 0))
    v.dim((0, rD / 2), (L_pin, rD / 2), 28, g(L_pin))
    v.dim((0, rD / 2), (Lk, rD / 2), 12, g(Lk))
    v.dim((Lk, rD / 2), (zc, rD / 2), 20, g(Lc))
    v.dim((zc, fl_D / 2), (L_pin, fl_D / 2), 14, g(fl_L))
    v.dim((0, -Dt / 2), (0, Dt / 2), -10, "Ø" + g(Dt), "v")
    v.dim((L_pin, -fl_D / 2), (L_pin, fl_D / 2), 12, "Ø" + g(fl_D) + " h9", "v")
    sh.leader(v.p(Lk + Lc / 2, -rD / 2), (ox + k * Lk - 6, oy - 24), "Ø" + g(rD), ha="right", size=E.S35)
    sh.leader(v.p(L_pin - fl_L / 2, -fl_D / 2), (ox + k * L_pin + 6, oy - 24), "Мет. Ag", ha="left", size=E.S25)
    E.rough(sh, (ox + k * Lk * 0.45, oy - k * rD / 2 - 14), "Ra 0,8",
            tip=(ox + k * Lk * 0.45, oy - k * (Dt / 2 + (rD - Dt) * 0.45 / 2)))
    sh.text(ox, oy - 40, "Штифт-излучатель МГТУ.715111.182 (2 шт.), керамика ε 10", ha="left", size=E.S35)
    # --- вкладыш 10:1
    k2 = 10.0
    ox2, oy2 = 52.0, 150.0
    w = E.V(sh, ox2, oy2, k2)
    w.rect(0, -Dr / 2, Lwg_e, Dr / 2, E.LW_MAIN, HD)
    w.rect(Lwg_e, -Dst / 2, L_ins, Dst / 2, E.LW_MAIN, HD)
    for sg in (1, -1):
        w.line((0, sg * Dr / 2), (Lwg_e, sg * Dr / 2), MET)
        w.line((Lwg_e, sg * Dst / 2), (L_ins, sg * Dst / 2), MET)
    w.line(((Lwg_e - Labs) / 2, 0), ((Lwg_e + Labs) / 2, 0), 0.7)
    w.center((-1.5, 0), (L_ins + 1.5, 0))
    w.dim((0, Dst / 2), (L_ins, Dst / 2), 20, g(L_ins))
    w.dim((Lwg_e, Dst / 2), (L_ins, Dst / 2), 10, g(Lst))
    w.dim((0, -Dr / 2), (0, Dr / 2), -10, "Ø" + g(Dr), "v")
    w.dim((L_ins, -Dst / 2), (L_ins, Dst / 2), 10, "Ø" + g(Dst), "v")
    w.dim(((Lwg_e - Labs) / 2, -Dr / 2), ((Lwg_e + Labs) / 2, -Dr / 2), -10, g(Labs))
    sh.text(ox2, oy2 - 30, "Вкладыш МГТУ.741121.184, керамика ε 10;", ha="left", size=E.S25)
    sh.text(ox2, oy2 - 35, "исп. -01 — из двух половин по оси, плёнка", ha="left", size=E.S25)
    sh.text(ox2, oy2 - 40, "Cr %g Ом/кв на длине %s (показана по оси)" % (Rabs, g(Labs)), ha="left", size=E.S25)
    # --- шейка 10:1
    ox3 = 150.0
    w = E.V(sh, ox3, oy2, k2)
    w.rect(0, -Dnk / 2, Lnk, Dnk / 2, E.LW_MAIN, HD)
    for sg in (1, -1):
        w.line((0, sg * Dnk / 2), (Lnk, sg * Dnk / 2), MET)
    w.center((-1.5, 0), (Lnk + 1.5, 0))
    w.dim((0, Dnk / 2), (Lnk, Dnk / 2), 10, g(Lnk))
    w.dim((Lnk, -Dnk / 2), (Lnk, Dnk / 2), 12, "Ø" + g(Dnk), "v")
    sh.text(ox3 + 5, oy2 - 30, "Шейка МГТУ.741121.166", size=E.S25)
    sh.text(ox3 + 5, oy2 - 35, "керамика ε 15 (2 шт.)", size=E.S25)
    # --- плиты: сечение по осям трёх соседних ячеек, 2,5:1
    kk = 2.5
    a2 = a_cell / 2
    for x0, nm, code, T, holes in ((215.0, "Плита лицевая", "МГТУ.741124.181", T1, ((0, T1 - Lnk, DP), (T1 - Lnk, T1, DN))),
                                   (290.0, "Плита средняя", "МГТУ.741124.183", T2, ((0, T2, DM),))):
        w = E.V(sh, x0, oy2, kk)
        for z0, z1, dd in holes:                  # металл между отверстиями трёх соседних ячеек
            edges = [-1.5 * a_cell] + [yc + sg * dd / 2 for yc in (-a_cell, 0.0, a_cell) for sg in (-1, 1)] + [1.5 * a_cell]
            for y0, y1 in zip(edges[0::2], edges[1::2]):
                w.rect(z0, y0, z1, y1, E.LW_MAIN, HM)
        for yc in (-a_cell, 0.0, a_cell):
            w.center((-1.5, yc), (T + 1.5, yc))
        w.dim((0, 1.5 * a_cell), (T, 1.5 * a_cell), 8, g(T))
        w.dim((T, 0), (T, a_cell), 10, g(a_cell), "v")
        dd = holes[0][2]
        sh.leader(w.p(holes[0][1] * 0.4, -a_cell + dd / 2), (x0 - 6, oy2 - 34), "Ø" + g(dd) + " H9", ha="right", size=E.S25)
        if len(holes) == 2:
            sh.leader(w.p((holes[1][0] + holes[1][1]) / 2, -a_cell - holes[1][2] / 2), (x0 + kk * T + 6, oy2 - 34),
                      "Ø" + g(DN) + " H9", ha="left", size=E.S25)
            w.dim((0, -1.5 * a_cell), (T1 - Lnk, -1.5 * a_cell), -12, g(T1 - Lnk))
        sh.text(x0 + kk * T / 2, oy2 - kk * 1.5 * a_cell - 26, nm, size=E.S25)
        sh.text(x0 + kk * T / 2, oy2 - kk * 1.5 * a_cell - 31, "%s, Д16Т, 2,5:1" % code, size=E.S25)
    sh.tnotes(["Керамика: штифт и вкладыш — ε 10 ± 0,2 (tgδ ≤ 5·10⁻⁴), шейка — ε 15 ± 0,3; неуказанные отклонения ±0,02.",
               "Металлизация «Мет. Ag»: вжигание серебряной пасты 8…12 мкм по боковым поверхностям и кольцевым уступам;"
               " торцы, обращённые к соседним деталям, металлизировать кольцом вне контура соседней детали (трафарет).",
               "Вкладыш -01: две половины (резка по оси), плёнка Cr на одной плоскости, склейка слоем ≤ 0,01, затем металлизация.",
               "Плиты: отверстия сквозные, шаг %s по x и y, сверлить и развёртывать (Ø%s — с лицевой стороны);"
               " показано сечение по осям трёх соседних ячеек; покрытие Ан.Окс." % (g(a_cell), g(DP))],
              x=24, y=12, width=195, size=E.S25)
    print("Лист 3 (техн.): наезды:", sh.check())
    sh.to_dxf(os.path.join(OUT, "Лист3_Детали_техн.dxf"))
    sh.save(pdf, os.path.join(OUT, "Лист3_Детали_техн.png"))


if __name__ == "__main__":
    D.OUT = OUT
    with PdfPages(os.path.join(OUT, "Чертежи_элемент_ФАР_Ka_технологичный.pdf")) as pdf:
        sheet1(pdf)
        D.sheet2(pdf)
        sheet3(pdf)
    print("готово:", OUT, "T1 =", g(T1), "T2 =", g(T2))
