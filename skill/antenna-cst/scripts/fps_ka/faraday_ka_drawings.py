# -*- coding: utf-8 -*-
"""Чертежи ЕСКД элемента проходной ФАР Ka (A3, библиотека gostlib/eskd.py из репозитория antenna-cst).
Геометрия — из results_faraday_ka/cell/params_cell.json (финальная модель ячейки) и params.json.
  Лист 1 — МГТУ.464657.160СБ «Элемент проходной ФАР. Сборочный чертёж», 4:1, сечения А–А, Б–Б 10:1, состав, ТТ.
  Лист 2 — МГТУ.468795.161СБ «Стержень ферритовый в сборе», 4:1, выносной элемент В 10:1.
  Лист 3 — МГТУ.715111.162 «Излучатель. Детали перехода», 5:1 / 10:1.
Выход: <out>/Чертежи_элемент_ФАР_Ka.pdf, Лист1_Сборка.png/.dxf, Лист2_Стержень_в_сборе.png/.dxf, Лист3_Детали.png/.dxf.
Каждый лист проверяется sh.check() (наезды) — список проблем печатается; должен быть пуст."""
import json
import os
import sys

import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\Users\koste\HFSS\HFSS-CST.microwaveModeling\skill\antenna-cst\scripts\gostlib")
import eskd as E  # noqa: E402

ROOT = r"C:\Users\koste\HFSS\results_faraday_ka"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "drawings")
os.makedirs(OUT, exist_ok=True)
P = json.load(open(os.path.join(ROOT, "params.json")))
_pf = os.path.join(ROOT, "cell", "params_final.json")
C = json.load(open(_pf if os.path.exists(_pf) else os.path.join(ROOT, "cell", "params_cell.json")))
g = lambda x: ("%g" % round(x, 2)).replace(".", ",")
s, Lb, Lf = P["s"], P["Lb"], P["Lf"]
Lp, gap, Lb2 = C["Lp"], C["gap"], C["Lb2"]
Dnk, Lnk, Dst, Lst, Dr, Lwg = C["D_nk"], C["L_nk"], C["D_st"], C["L_st"], C["D_r"], C["L_wg"]
rD, Lc, Lk, Dt = C["rod_D"], C["L_cyl"], C["L_cone"], C["D_tip"]
ins_L, ins_eps = C.get("ins_L", 0.0), C.get("ins_eps", 7.0)
a_cell = C["a"]
fl_D, fl_L = C.get("fl_D", 0.0), C.get("fl_L", 0.0)
Lwg_e = Lwg - fl_L                      # длина заполнения Ø Dr (часть волновода занимает ступень у фланца)
Labs, Rabs = C["L_abs"], C["R_abs"]
G = dict(gap=0.05, t_coil=0.3, t_yoke=0.6, c_yoke=0.3)
hs = s / 2
HM, HD = "////", "xx"           # штриховка: металл 45°, неметалл — сетка (ГОСТ 2.306)

# ---------------------------------------------------------------- продольные координаты (z от острия приёмного ВДИ)
z = 0.0
Z = {}
Z["rx_cone"] = (z, z + Lk); z += Lk
if ins_L > 0:
    Z["rx_ins"] = (z, z + ins_L); z += ins_L
Z["rx_collar"] = (z, z + Lc); z += Lc
Z["h0"] = z                                   # фланец приёмной стороны
if fl_L > 0:
    Z["rx_fl"] = (z, z + fl_L); z += fl_L
Z["rx_wg"] = (z, z + Lwg_e); z += Lwg_e
Z["rx_step"] = (z, z + Lst); z += Lst
Z["rx_neck"] = (z, z + Lnk); z += Lnk
Z["buf1"] = (z, z + Lb); z += Lb
Z["fv"] = (z, z + Lf); z += Lf
Z["gap"] = (z, z + gap); z += gap
Z["pol"] = (z, z + Lp); z += Lp
Z["buf2"] = (z, z + Lb2); z += Lb2
Z["tx_neck"] = (z, z + Lnk); z += Lnk
Z["tx_step"] = (z, z + Lst); z += Lst
Z["tx_wg"] = (z, z + Lwg_e); z += Lwg_e
if fl_L > 0:
    Z["tx_fl"] = (z, z + fl_L); z += fl_L
Z["h1"] = z
Z["tx_collar"] = (z, z + Lc); z += Lc
if ins_L > 0:
    Z["tx_ins"] = (z, z + ins_L); z += ins_L
Z["tx_cone"] = (z, z + Lk); z += Lk
Z["tip"] = z
L_total, L_house = z, Z["h1"] - Z["h0"]


def rod_section(v, dz, zc=None):
    """Продольное сечение всей сборки в виде v (модельные мм, ось z вправо, x вверх), dz — смещение по z."""
    r = lambda z0, z1, h0, h1, hatch: v.rect(z0 + dz, h0, z1 + dz, h1, E.LW_MAIN, hatch)
    # корпус (металл): всё сечение ячейки за вычетом отверстий
    bore = {"rx_wg": Dr, "rx_step": Dst, "rx_neck": Dnk, "buf1": s, "fv": s, "gap": s, "pol": s, "buf2": s,
            "tx_neck": Dnk, "tx_step": Dst, "tx_wg": Dr}
    if fl_L > 0:
        bore.update(rx_fl=fl_D, tx_fl=fl_D)
    for k, d in bore.items():
        z0, z1 = Z[k]
        r(z0, z1, d / 2, a_cell / 2, HM); r(z0, z1, -a_cell / 2, -d / 2, HM)
    # диэлектрики
    for k in ("rx_wg", "rx_step", "tx_step", "tx_wg") + (("rx_fl", "tx_fl") if fl_L > 0 else ()):
        z0, z1 = Z[k]; d = bore[k]; r(z0, z1, -d / 2, d / 2, HD)
    for k in ("rx_neck", "tx_neck", "buf1", "gap", "buf2"):
        z0, z1 = Z[k]; d = bore[k]; r(z0, z1, -d / 2, d / 2, HD)
    for k in ("fv", "pol"):
        z0, z1 = Z[k]; r(z0, z1, -hs, hs, "++")
    # излучатели
    for side, cone, col in (("rx", "rx_cone", "rx_collar"), ("tx", "tx_cone", "tx_collar")):
        z0, z1 = Z[cone]
        if side == "rx":
            v.poly([(z0 + dz, -Dt / 2), (z1 + dz, -rD / 2), (z1 + dz, rD / 2), (z0 + dz, Dt / 2)], E.LW_MAIN, HD)
        else:
            v.poly([(z0 + dz, -rD / 2), (z1 + dz, -Dt / 2), (z1 + dz, Dt / 2), (z0 + dz, rD / 2)], E.LW_MAIN, HD)
        z0, z1 = Z[col]; r(z0, z1, -rD / 2, rD / 2, HD)
        if ins_L > 0:
            z0, z1 = Z[side + "_ins"]; r(z0, z1, -rD / 2, rD / 2, "..")
    # металлизация стержня (толстая линия), обмотка и скобы в пределах корпуса — показаны штриховой (скрыты в корпусе)
    z0, z1 = Z["buf1"][0], Z["buf2"][1]
    v.line((z0 + dz, hs), (z1 + dz, hs), 1.0); v.line((z0 + dz, -hs), (z1 + dz, -hs), 1.0)
    # поглощающая пластина — в плоскости, видна как линия по оси
    zc0 = Z["tx_wg"][0] + (Lwg_e - Labs) / 2
    v.line((zc0 + dz, 0), (zc0 + Labs + dz, 0), 0.7)
    v.center((-2 + dz, 0), (L_total + 2 + dz, 0))


def sheet1(pdf):
    import matplotlib.patches as mp
    sh = E.Sheet("A3", "Элемент проходной ФАР\nСборочный чертёж", "МГТУ.464657.160СБ", "", "4:1", "", "1", "3")
    k = 4.0
    ox, oy = 26.0, 150.0
    v = E.V(sh, ox, oy, k)
    rod_section(v, 0.0)
    top, bot = a_cell / 2, -a_cell / 2
    # --- длины: цепочка над видом (уровни 12 / 24 / 36 мм листа)
    v.dim((0, top), (L_total, top), 36, g(L_total) + "*")
    v.dim((Z["h0"], top), (Z["h1"], top), 24, g(L_house))
    v.dim((0, top), (Z["h0"], top), 12, g(Z["h0"]))
    v.dim((Z["h1"], top), (L_total, top), 12, g(L_total - Z["h1"]))
    v.dim((Z["fv"][0], top), (Z["fv"][1], top), 12, g(Lf))
    v.dim((Z["pol"][0], top), (Z["pol"][1], top), 12, g(Lp))
    # --- состав и позиции (ГОСТ 2.109): полки под видом на двух уровнях, без пересечений
    items = [("1", "МГТУ.731143.163", "Корпус (фрагмент плиты решётки)", "1", "металл"),
             ("2", "МГТУ.468795.161СБ", "Стержень ферритовый в сборе", "1", "лист 2"),
             ("3", "МГТУ.715111.162", "Излучатель диэлектрический", "2", "керамика ε 10, лист 3"),
             ("4", "МГТУ.741121.164", "Заполнение Ø%s×%s" % (g(Dr), g(Lwg_e)), "2", "керамика ε 10, лист 3"),
             ("5", "МГТУ.741121.165", "Ступень Ø%s×%s" % (g(Dst), g(Lst)), "2", "керамика ε 10, лист 3"),
             ("6", "МГТУ.741121.166", "Шейка Ø%s×%s" % (g(Dnk), g(Lnk)), "2", "керамика ε 15, лист 3"),
             ("7", "МГТУ.741314.167", "Пластина поглощающая", "1", "кварц + Cr %g Ом/кв, лист 3" % Rabs),
             ("8", "", "Магниты КФПП, экран", "компл.", "не показаны, ТТ п. 4")]
    pos_pts = [("3", (Lk * 0.6, 0)), ("1", (Z["h0"] + 1.5, bot + 0.3)), ("4", (Z["rx_wg"][0] + Lwg_e * 0.4, 0)),
               ("5", (Z["rx_step"][0] + Lst / 2, 0)), ("6", (Z["rx_neck"][0] + Lnk / 2, 0)),
               ("2", ((Z["fv"][0] + Z["fv"][1]) / 2, 0)), ("7", (Z["tx_wg"][0] + Lwg_e / 2, 0)),
               ("3", (Z["tx_cone"][0] + Lk * 0.4, 0))]
    if fl_L > 0:
        items.insert(7, ("10", "МГТУ.741121.172", "Ступень у фланца Ø%s×%s" % (g(fl_D), g(fl_L)), "2", "керамика ε 10, лист 3"))
        pos_pts.insert(3, ("10", (Z["rx_fl"][0] + fl_L / 2, 0)))
    if ins_L > 0:
        items.insert(3, ("9", "МГТУ.741121.168", "Вставка Ø%s×%s" % (g(rD), g(ins_L)), "2", "керамика ε %g, лист 3" % ins_eps))
        pos_pts.insert(1, ("9", (Z["rx_ins"][0] + ins_L / 2, 0)))
    # нумерация по ходу тракта (ГОСТ 2.109): 1 корпус, 2 стержень, 3 излучатель, далее детали перехода, пластина, магниты
    ren = {"10": "4", "4": "5", "5": "6", "6": "7", "7": "8", "8": "9"} if fl_L > 0 else {}
    items = sorted([(ren.get(i[0], i[0]),) + tuple(i[1:]) for i in items], key=lambda t: int(t[0]) if t[0].isdigit() else 99)
    pos_pts = [(ren.get(l, l), q) for l, q in pos_pts]
    P_PL = ren.get("7", "7")
    last = -1e9
    for lab, (zz, xx) in pos_pts:
        tip = v.p(zz, xx)
        px = max(tip[0], last + 14)
        last = px
        sh.leader(tip, (px, oy - 30), lab, ha="left", size=E.S50, arrow=False, dot=True)
    sh.text(ox + k * L_total / 2, oy - 44,
            "вход — круговая поляризация (от облучателя) слева,  выход — линейная поляризация справа", size=E.S25)
    # --- сечения А–А и Б–Б (10:1) — левая верхняя часть листа
    zA = (Z["fv"][0] + Z["fv"][1]) / 2
    zB = Z["tx_wg"][0] + Lwg_e / 2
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
    w.rect(-a2, -a2, a2, a2, E.LW_MAIN)
    w.rect(-a_out, -a_out, a_out, a_out, E.LW_MAIN, HM)                 # обмотка (медь)
    sh.ax.add_patch(mp.Rectangle(w.p(-a_in, -a_in), 2 * a_in * k2, 2 * a_in * k2, fc="w", ec="k",
                                 lw=E.LW_MAIN * E.PT, zorder=2))
    sh.ax.add_patch(mp.Rectangle(w.p(-hs, -hs), s * k2, s * k2, fc="w", ec="k", hatch="++",
                                 lw=E.LW_MAIN * E.PT, zorder=3))         # феррит
    for sg in (1, -1):
        w.rect(min(sg * x1, sg * x2), -hs, max(sg * x1, sg * x2), hs, E.LW_MAIN, "++")
    w.dim((-hs, -hs), (hs, -hs), -(a2 - hs) * k2 - 7, g(s))
    w.dim((-a2, -a2), (a2, -a2), -15, "□" + g(a_cell) + "*")
    w.dim((x2, -hs), (x2, hs), (a2 - x2) * k2 + 6, g(s), "v")
    sh.leader(w.p(0, a_in + G["t_coil"] / 2), (cx - 34, cy + 20), "обмотка", ha="right", size=E.S25)
    sh.leader(w.p(-hs * 0.3, hs * 0.3), (cx - 34, cy + 4), "феррит", ha="right", size=E.S25)
    sh.leader(w.p(-(x1 + x2) / 2, -hs * 0.5), (cx - 34, cy - 12), "скоба (2)", ha="right", size=E.S25)
    cx2 = 190.0
    E.view_label(sh, cx2, cy + 32, "Б–Б", "10:1")
    u = E.V(sh, cx2, cy, k2)
    u.poly([(-a2, -a2), (a2, -a2), (a2, a2), (-a2, a2)], E.LW_MAIN, HM)
    sh.ax.add_patch(mp.Circle(u.p(0, 0), Dr / 2 * k2, fc="w", ec="k", lw=E.LW_MAIN * E.PT, zorder=3, hatch=HD))
    d = np.array([1, 1]) / np.sqrt(2) if C["sheet_dir"] == "d1" else np.array([1, -1]) / np.sqrt(2)
    rr = Dr / 2 * 0.98
    p1, p2 = u.p(-rr * d[0], -rr * d[1]), u.p(rr * d[0], rr * d[1])
    sh.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="k", lw=1.2 * E.PT, zorder=4)
    sh.leader(u.p(rr * d[0] * 0.5, rr * d[1] * 0.5), (cx2 + 30, cy - 30), "пластина " + P_PL, ha="left", size=E.S25)
    # --- таблица состава (правый верх)
    sh.table(226, 289, ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], [list(i) for i in items],
             [9, 34, 58, 11, 77], h=6, size=E.S25)
    # --- ТТ (левый низ)
    sh.tnotes(["*Размеры для справок. Шаг решётки %s мм (0,55 λ0); корпус поз. 1 — фрагмент общей металлической плиты." % g(a_cell),
               "Стержень поз. 2 ориентировать по сечению А–А; ось x стержня совпадает с полем магнитов КФПП.",
               "Пластину поз. " + P_PL + " ставить плоскостью ⊥ вектору E выходной волны (по диагонали %s сечения)." % ("x+y" if C["sheet_dir"] == "d1" else "x−y"),
               "Магниты КФПП (NdFeB, Bm 1,2 Тл, квадруполь на участке %s мм) и экран из пермаллоя — по конструкции решётки, не показаны." % g(Lp),
               "Детали поз. 3–" + P_PL + " вклеивать в каналы корпуса без воздушного зазора (клей ε ≈ 3, слой ≤ 0,02)."],
              x=24, y=12, width=195, size=E.S25)
    bad = sh.check()
    print("Лист 1: наезды:", bad)
    sh.to_dxf(os.path.join(OUT, "Лист1_Сборка.dxf"))
    sh.save(pdf, os.path.join(OUT, "Лист1_Сборка.png"))


def sheet2(pdf):
    import matplotlib.patches as mp
    sh = E.Sheet("A3", "Стержень ферритовый в сборе\nСборочный чертёж", "МГТУ.468795.161СБ", "", "4:1", "", "2", "3",
                 form="2a")
    k = 4.0
    ox, oy = 40.0, 200.0
    v = E.V(sh, ox, oy, k)
    z0 = Z["buf1"][0]
    dz = -z0
    a_in = hs + G["gap"]; a_out = a_in + G["t_coil"]; x1 = a_out + G["gap"]; x2 = x1 + G["t_yoke"]
    zf0, zf1 = Z["fv"][0] + dz, Z["fv"][1] + dz
    c = G["c_yoke"]
    yl0, yl1 = zf0 - Lb + c, zf0 - c                    # левая ножка — на буфере
    yr0, yr1 = zf1 + 0.2, zf1 + gap - 0.2               # правая ножка — на зазоре перед КФПП
    Lrod = Z["buf2"][1] - z0
    # стержень
    for key, hatch in (("buf1", HD), ("fv", "++"), ("gap", HD), ("pol", "++"), ("buf2", HD)):
        a, b = Z[key]; v.rect(a + dz, -hs, b + dz, hs, E.LW_MAIN, hatch)
    v.line((0, hs), (Lrod, hs), 1.0); v.line((0, -hs), (Lrod, -hs), 1.0)
    # обмотка и скобы (разрез по оси)
    for sg in (1, -1):
        v.rect(zf0, min(sg * a_in, sg * a_out), zf1, max(sg * a_in, sg * a_out), E.LW_MAIN, HM)
        v.rect(yl0, min(sg * x1, sg * x2), yr1, max(sg * x1, sg * x2), E.LW_MAIN, "..")
        v.rect(yl0, min(sg * hs, sg * x1), yl1, max(sg * hs, sg * x1), E.LW_MAIN, "..")
        v.rect(yr0, min(sg * hs, sg * x1), yr1, max(sg * hs, sg * x1), E.LW_MAIN, "..")
    v.center((-3, 0), (Lrod + 3, 0))
    # размеры по длине — над видом, три уровня
    v.dim((0, x2), (Lrod, x2), 34, g(Lrod) + "*")
    v.dim((0, x2), (Z["buf1"][1] + dz, x2), 12, g(Lb))
    v.dim((zf0, x2), (zf1, x2), 12, g(Lf))
    v.dim((zf1, x2), (Z["gap"][1] + dz, x2), 22, g(gap))
    v.dim((Z["pol"][0] + dz, x2), (Z["pol"][1] + dz, x2), 12, g(Lp))
    v.dim((Z["buf2"][0] + dz, x2), (Lrod, x2), 22, g(Lb2))
    # под видом — скоба
    v.dim((yl0, -x2), (yr1, -x2), -12, g(yr1 - yl0))
    v.dim((Lrod, -hs), (Lrod, hs), 12, g(s), "v")
    v.dim((Lrod, -x2), (Lrod, x2), 26, g(2 * x2), "v")
    sh.leader(v.p((zf0 + zf1) / 2, a_in + G["t_coil"] / 2), (ox + k * (zf0 + zf1) / 2 + 30, oy - 30), "3", ha="left",
              size=E.S50, arrow=False, dot=True)
    sh.leader(v.p((zf0 + zf1) / 2 - 6, -(x1 + x2) / 2), (ox + k * ((zf0 + zf1) / 2 - 6) + 6, oy - 30), "2", ha="left",
              size=E.S50, arrow=False, dot=True)
    sh.leader(v.p(Z["pol"][0] + dz + 3, 0), (ox + k * (Z["pol"][0] + dz + 3) + 6, oy - 30), "1", ha="left",
              size=E.S50, arrow=False, dot=True)
    # секущие плоскости
    zA = (zf0 + zf1) / 2 + 4
    zB = (yl0 + yl1) / 2
    for zz, let in ((zA, "А"), (zB, "Б")):
        x = ox + k * zz
        E.cutmark(sh, (x, oy + 64), (0, -1), let, (1, 0))
        E.cutmark(sh, (x, oy - 52), (0, 1), let, (1, 0))
    # --- сечения 10:1
    k2 = 10.0
    cy = 105.0
    for cx, let, through_coil in ((95.0, "А", True), (210.0, "Б", False)):
        E.view_label(sh, cx, cy + 34, "%s–%s" % (let, let), "10:1")
        w = E.V(sh, cx, cy, k2)
        if through_coil:
            w.rect(-a_out, -a_out, a_out, a_out, E.LW_MAIN, HM)
            sh.ax.add_patch(mp.Rectangle(w.p(-a_in, -a_in), 2 * a_in * k2, 2 * a_in * k2, fc="w", ec="k",
                                         lw=E.LW_MAIN * E.PT, zorder=2))
        sh.ax.add_patch(mp.Rectangle(w.p(-hs, -hs), s * k2, s * k2, fc="w", ec="k", hatch="++",
                                     lw=E.LW_MAIN * E.PT, zorder=3))
        for sg in (1, -1):
            w.rect(min(sg * x1, sg * x2), -hs, max(sg * x1, sg * x2), hs, E.LW_MAIN, "..")
            if not through_coil:
                w.rect(min(sg * hs, sg * x1), -hs, max(sg * hs, sg * x1), hs, E.LW_MAIN, "..")
        w.dim((-hs, -hs), (hs, -hs), -(a_out - hs) * k2 - 8, g(s))
        w.dim((-x2, -hs), (x2, -hs), -(a_out - hs) * k2 - 18, g(2 * x2))
        w.dim((x2, -hs), (x2, hs), 10, g(s), "v")
        if through_coil:
            w.dim((-a_out, a_in), (-a_out, a_out), -10, g(G["t_coil"]), "v")
            w.dim((x1, hs), (x2, hs), (a_out - hs) * k2 + 8, g(G["t_yoke"]))
            sh.leader(w.p(-hs * 0.4, -hs * 0.4), (cx - 40, cy - 22), "1", ha="right", size=E.S50, arrow=False, dot=True)
        else:
            sh.leader(w.p(-(hs + x1) / 2, 0), (cx - 40, cy - 22), "2", ha="right", size=E.S50, arrow=False, dot=True)
    items = [("1", "МГТУ.715111.169", "Стержень ферритовый %s×%s×%s" % (g(s), g(s), g(Lrod)), "1", "Li-феррит, покрытие Cu 3 мкм"),
             ("2", "МГТУ.741121.170", "Скоба %s×%s×%s" % (g(G["t_yoke"]), g(s), g(yr1 - yl0)), "2", "LiZn-феррит, 4πMs ≥ 4000 Гс"),
             ("3", "МГТУ.685611.171", "Обмотка намагничивания", "1", "ПЭВ-2 0,1, 40 вит.")]
    sh.table(226, 289, ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], [list(i) for i in items],
             [9, 34, 66, 11, 69], h=6, size=E.S25)
    sh.tnotes(["*Размер для справок. Участки стержня: буфер %s — фазовращатель %s (M ∥ ±z, остаточная) — зазор %s — КФПП %s (H ∥ x, 2 кЭ) — буфер %s." % (g(Lb), g(Lf), g(gap), g(Lp), g(Lb2)),
               "Боковые грани стержня металлизировать Cu 3 мкм на всей длине; торцы без покрытия.",
               "Обмотку поз. 3 наматывать поверх изоляции 0,05 на участке фазовращателя; скобы поз. 2 приклеивать: левую ножку — на буфер, правую — на зазор перед КФПП; зазор в стыках ≤ 0,02.",
               "Управление: сброс −24 А·вит (−0,6 А), затем рабочий импульс 0…16 А·вит (0…0,4 А) по таблице «импульс–фаза»; фаза 0…360° во всей полосе 32–36 ГГц (5 бит). Скобы из LiZn-феррита поднимают остаточную M стержня до 1,08 Mr."],
              x=24, y=12, width=195, size=E.S25)
    bad = sh.check()
    print("Лист 2: наезды:", bad)
    sh.to_dxf(os.path.join(OUT, "Лист2_Стержень_в_сборе.dxf"))
    sh.save(pdf, os.path.join(OUT, "Лист2_Стержень_в_сборе.png"))


def sheet3(pdf):
    sh = E.Sheet("A3", "Излучатель\nДетали перехода", "МГТУ.715111.162", "", "5:1", "", "3", "3", form="2a")
    k = 5.0
    # излучатель: конус + вставка + воротник (остриём влево), ось горизонтальна
    ox, oy = 40.0, 215.0
    v = E.V(sh, ox, oy, k)
    Lr = Lk + ins_L + Lc
    v.poly([(0, -Dt / 2), (Lk, -rD / 2), (Lk, rD / 2), (0, Dt / 2)], E.LW_MAIN, HD)
    if ins_L > 0:
        v.rect(Lk, -rD / 2, Lk + ins_L, rD / 2, E.LW_MAIN, "..")
    v.rect(Lk + ins_L, -rD / 2, Lr, rD / 2, E.LW_MAIN, HD)
    v.center((-3, 0), (Lr + 3, 0))
    v.dim((0, rD / 2), (Lr, rD / 2), 30, g(Lr))
    v.dim((0, rD / 2), (Lk, rD / 2), 10, g(Lk))
    if ins_L > 0:
        v.dim((Lk, rD / 2), (Lk + ins_L, rD / 2), 10, g(ins_L))
    v.dim((Lk + ins_L, rD / 2), (Lr, rD / 2), 20, g(Lc))
    v.dim((0, -Dt / 2), (0, Dt / 2), -10, "Ø" + g(Dt), "v")
    v.dim((Lr, -rD / 2), (Lr, rD / 2), 16, "Ø" + g(rD), "v")
    E.rough(sh, (ox + k * Lk * 0.45, oy - k * rD / 2 - 14), "Ra 0,8",
            tip=(ox + k * Lk * 0.45, oy - k * (Dt / 2 + (rD - Dt) * 0.45 / 2)))
    sh.text(30, oy - 32, "Излучатель МГТУ.715111.162 (2 шт.): керамика ε 10, tgδ ≤ 5·10⁻⁴" +
            (", вставка ε %g" % ins_eps if ins_L > 0 else ""), ha="left", size=E.S35)
    # детали перехода в ряд (10:1): заполнение Ø2×6, ступень, шейка
    k2 = 10.0
    oy2 = 120.0
    x = 40.0
    for nm, D, L, hatch, code, mat in ((" Заполнение", Dr, Lwg_e, HD, "МГТУ.741121.164", "керамика ε 10"),
                                      ("Ступень", Dst, Lst, HD, "МГТУ.741121.165", "керамика ε 10"),
                                      ("Ступень у фланца", fl_D, fl_L, HD, "МГТУ.741121.172", "керамика ε 10"),
                                      ("Шейка", Dnk, Lnk, HD, "МГТУ.741121.166", "керамика ε 15")):
        w = E.V(sh, x, oy2, k2)
        w.rect(0, -D / 2, L, D / 2, E.LW_MAIN, hatch)
        w.center((-1, 0), (L + 1, 0))
        w.dim((0, D / 2), (L, D / 2), 10, g(L))
        w.dim((L, -D / 2), (L, D / 2), 10, "Ø" + g(D), "v")
        sh.text(x + k2 * L / 2, oy2 - k2 * D / 2 - 10, "%s %s" % (nm.strip(), code), size=E.S25)
        sh.text(x + k2 * L / 2, oy2 - k2 * D / 2 - 15, mat, size=E.S25)
        x += max(k2 * L, 48) + 14
    # пластина поглощающая (10:1)
    xpl = max(x, 300.0)
    w = E.V(sh, xpl, oy2, k2)
    wp, Lpl = Dr * 0.98, Labs
    w.rect(0, -wp / 2, Lpl, wp / 2, E.LW_MAIN)
    w.dim((0, wp / 2), (Lpl, wp / 2), 10, g(Lpl))
    w.dim((Lpl, -wp / 2), (Lpl, wp / 2), 10, g(wp), "v")
    sh.text(xpl + k2 * Lpl / 2, oy2 - k2 * wp / 2 - 10, "Пластина МГТУ.741314.167", size=E.S25)
    sh.text(xpl + k2 * Lpl / 2, oy2 - k2 * wp / 2 - 15, "кварц 0,1, плёнка Cr %g Ом/кв" % Rabs, size=E.S25)
    sh.tnotes(["Материал излучателя, заполнения и ступени — керамика ε 10 ± 0,2 (tgδ ≤ 5·10⁻⁴); шейки — керамика ε 15 ± 0,3.",
               "Неуказанные предельные отклонения размеров ±0,02; диаметры каналов корпуса — H7.",
               "Детали перехода склеивать в стержень-вставку по оси без зазоров (клей ε ≈ 3, слой ≤ 0,02) и вклеивать в канал корпуса.",
               "Пластину поглощающую устанавливать в прорезь заполнения выходного волновода по центру длины, плоскостью ⊥ E."],
              x=24, y=12, width=195, size=E.S25)
    bad = sh.check()
    print("Лист 3: наезды:", bad)
    sh.to_dxf(os.path.join(OUT, "Лист3_Детали.dxf"))
    sh.save(pdf, os.path.join(OUT, "Лист3_Детали.png"))


if __name__ == "__main__":
    with PdfPages(os.path.join(OUT, "Чертежи_элемент_ФАР_Ka.pdf")) as pdf:
        sheet1(pdf); sheet2(pdf); sheet3(pdf)
    print("готово:", OUT, "L =", g(L_total))
