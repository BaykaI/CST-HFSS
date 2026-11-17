# -*- coding: utf-8 -*-
"""Наглядный чертёж (не ГОСТ) антенны Вивальди L, вариант 20: 2 листа A3 (общий вид и состав; раскрыв и узел питания).
Геометрия - geom20 (как в файлах фотошаблонов), характеристики - из runs\\f20_fdx\\metrics.json.
  python simple_viv20.py [выходная папка]   (по умолчанию 03_Чертежи пакета)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\viv20\pkg")
sys.path.insert(0, r"C:\WORK\gostlib")
import numpy as np                                   # noqa: E402
import geom20 as g                                   # noqa: E402
import libpath                                       # noqa: E402
import simple as S                                   # noqa: E402
from simple import fm                                # noqa: E402

NAME = "Вивальди_экспоненциальная_FR4_160x223_1.20-1.78ГГц_1.5ГГц"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else libpath.pkg_dir(NAME) / "03_Чертежи"
OUT.mkdir(parents=True, exist_ok=True)
M = json.loads(Path(r"C:\WORK\viv20\runs\f20_fdx\metrics.json").read_text(encoding="utf-8"))   # КУ, КПД
MF = json.loads(Path(r"C:\WORK\viv20\runs\f20_fill_fdx\metrics.json").read_text(encoding="utf-8"))  # K_стU
CU, CUE = S.COLORS["медь"]
FR, FRE = S.COLORS["FR4"]
W, L = g.B, g.LB
XA = W / 2
TOP = g.to_board(g.top_poly())
BOT = g.to_board(g.bot_poly(fab=True))
XLB, XEB = g.XL + XA, g.XE + XA
GK = sorted(M["gmax_dbi"].items())
KU_IN = [v for k, v in GK if 1.312 <= float(k) <= 1.688]
EF_IN = [v[0] for k, v in sorted(M["eff"].items()) if 1.312 <= float(k) <= 1.688]
HEAD = "Антенна Вивальди L-диапазона, вариант 20 (МГТУ.464656.521)"
FOOT = ("Координаты: X от левой кромки платы, Y от нижнего торца (вход), вид со стороны верхнего слоя. "
        "Комплект ЕСКД - Чертежи_ЕСКД_МГТУ.464656.521.pdf, файлы фотошаблонов - 01_Gerber_Rezonit.")
nbad = 0
Sh = S.Simple(HEAD, 2)
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
pdf = PdfPages(OUT / "Наглядный_чертёж.pdf")

# ============================================================== лист 1
fig, ax = Sh.new_sheet(1, "Общий вид, состав и характеристики", FOOT)
v = S.View(22.0, 26.0, 1.0)
S.fill(ax, v.pts(S.rect(0, 0, W, L)), FR, FRE, lw=0.8, z=2)
S.fill(ax, v.pts(TOP), CU, CUE, lw=0.5, z=3)
S.axis_line(ax, v.p(XA, -4), v.p(XA, L + 4))
S.txt(ax, *v.p(W / 2, L + 22), "Вид сверху (верхний слой, М 1:1 на A3)", fs=9, ha="center", weight="bold")
S.hdim(ax, v.p(0, 0)[0], v.p(W, 0)[0], v.p(0, -8)[1], "160", yf=(v.p(0, 0)[1], v.p(0, 0)[1]))
S.vdim(ax, v.p(0, 0)[1], v.p(0, L)[1], v.p(-6, 0)[0], "223,1", xf=(v.p(0, 0)[0], v.p(0, 0)[0]))
S.hdim(ax, v.p(XA - g.WA / 2, 0)[0], v.p(XA + g.WA / 2, 0)[0], v.p(0, L + 8)[1], "раскрыв 148,3 у верхнего края",
       yf=(v.p(0, L)[1], v.p(0, L)[1]))
S.lead(ax, v.p(XA + 0.3, 120), v.p(XA + 22, 140), "щель 0,53 мм", fs=7.5)
S.lead(ax, v.p(XA + g.RC * 0.7, g.YC - g.RC * 0.7), v.p(XA + 28, 12), "круглый резонатор ⌀19,3 мм", fs=7.5)
S.lead(ax, v.p(XA - 4, 75), v.p(8, 95), "начало раскрыва\nY = 60 мм", fs=7.5)
S.lead(ax, v.p(30, 180), v.p(12, 205), "медь 35 мкм\n(верхний слой)", fs=7.5)
S.txt(ax, *v.p(XA, 212), "излучение вдоль платы ↑", fs=7.5, ha="center")
# нижний слой
vb = S.View(193.0, 104.0, 0.62)
S.fill(ax, vb.pts(S.rect(0, 0, W, L)), FR, FRE, lw=0.8, z=2)
S.fill(ax, vb.pts(TOP), "none", "#7a4512", lw=0.4, z=3, ls=(0, (3, 2)))
S.fill(ax, vb.pts(BOT), CU, CUE, lw=0.5, z=4)
S.fill(ax, vb.pts(S.rect(XLB - 4.75, -6, XLB + 4.75, 0)), "#d4a94a", "#7a5a12", lw=0.6, z=4)
S.txt(ax, *vb.p(W / 2, L + 14), "Нижний слой (вид сверху сквозь плату)", fs=9, ha="center", weight="bold")
S.txt(ax, *vb.p(W / 2, L + 6), "пунктир - вырез верхнего слоя", fs=7, ha="center", color="#555555")
S.lead(ax, vb.p(XLB, -6), vb.p(XLB + 40, -26), "разъём SMA, вход 50 Ом", fs=7.5)
S.lead(ax, vb.p(XLB, 20), vb.p(-2, 30), "линия 50 Ом\nи согласующая\nцепь", fs=7.5, ha="right")
S.lead(ax, vb.p(XEB + 8, g.YX), vb.p(XEB + 22, 100), "радиальный шлейф\nR 13 мм, угол 101°", fs=7.5)
S.lead(ax, vb.p(XLB - 1, g.YX + 1), vb.p(-2, 85), "поворот\nсо срезом 45°", fs=7.5, ha="right")
# правая колонка
x0 = 300.0
S.txt(ax, x0, 268, "Состав", fs=10, weight="bold", va="top")
y = S.table(ax, x0, 262, [8, 41, 50, 15],
            [["№", "Что", "Из чего", "Сколько"],
             ["1", "Плата антенны 160 × 223,1 мм", "FR4, диэлектрик 1,5 мм, медь 35 мкм с двух сторон, без маски", "1"],
             ["2", "Разъём SMA торцевой (розетка)", "покупной, 50 Ом, под плату 1,5 мм", "1"]], fs=7.5)
y = S.block(ax, x0, y - 6, [
    "Заказать плату по файлам 01_Gerber_Rezonit (FR4, диэлектрик 1,5 мм, 2 слоя, без отверстий и без маски).",
    "Припаять разъём к нижнему торцу по оси линии (X = 55): центральный контакт к полоске снизу, корпус к меди "
    "сверху. Лапки снизу не паять.",
    "Подключить ВАЦ и измерить $K_{\\mathrm{стU}}$: должно быть не более 1,7 в 1312,5-1687,5 МГц.",
    "Ставить вдали от металла. Излучение вдоль платы в сторону раскрыва, поляризация линейная, "
    "вектор E в плоскости платы поперёк щели."], 113, fs=7.5, title="Как собрать и проверить", num="1.")
y = S.block(ax, x0, y - 4, [
    "Полоса ТЗ 1312,5-1687,5 МГц (25 % при f₀ = 1,5 ГГц).",
    "$K_{\\mathrm{стU}}$ в полосе ТЗ не более 1,385 (ТЗ: 1,7).",
    "$K_{\\mathrm{стU}}$ ≤ 1,7 в %s-%s МГц." % (fm(MF["band17"][0] * 1000, 0), fm(MF["band17"][1] * 1000, 0)),
    "КУ %s-%s дБи в полосе ТЗ." % (fm(min(KU_IN), 1), fm(max(KU_IN), 1)),
    "КПД излучения %s-%s %% (потери в FR4)." % (fm(100 * min(EF_IN), 0), fm(100 * max(EF_IN), 0)),
    "2θ₀,₅р: плоскость E 90-69°, плоскость H 94-75°.",
    "Расчёт CST (частотный решатель), образец не измерялся. $K_{\\mathrm{стU}}$ - для изготавливаемой геометрии, КУ, КПД и ДН - по модели до заполнения стыка."], 113, fs=7.5,
    title="Главные характеристики (расчёт)", num="-")
S.swatch_legend(ax, x0, 22, [(CU, CUE, "медь"), (FR, FRE, "FR4"), ("#d4a94a", "#7a5a12", "разъём (условно)")], fs=7.5)
nbad += S.check(fig, ax, "лист 1")
Sh.save(pdf, fig, OUT / "Наглядный_лист1.png")

# ============================================================== лист 2
fig, ax = Sh.new_sheet(2, "Раскрыв (параметрическое описание) и узел питания", FOOT)
y = S.block(ax, 14, 268, [
    "Медь одного лепестка раскрыва (правого) описана поверхностью с параметрами u (вдоль оси) и v (поперёк):",
    "x(u, v) = (1 − v)·(c₁·e^(R·u) + c₂) + v·B/2",
    "y(u, v) = y₀ + u",
    "z(u, v) = h,     0 ≤ u ≤ Lт,  0 ≤ v ≤ 1",
    "Левый лепесток - зеркально (x → −x). При v = 0 получаем кромку раскрыва, при v = 1 - боковую кромку платы.",
    "Здесь x отсчитан от оси щели (на плате X = x + 80), y от нижнего торца.",
    "c₁ = (Wa/2 − s/2)/(e^(R·Lт) − 1),   c₂ = s/2 − c₁ (кромка проходит через x = s/2 при u = 0 и x = Wa/2 при u = Lт)."],
    190, fs=8.5, title="Параметрическое описание раскрыва", gap=1.6)
rows = [["Величина", "Значение", "Смысл"],
        ["R", "0,0544 1/мм", "темп раскрыва"],
        ["y₀", "60 мм", "начало раскрыва"],
        ["Lт", fm(g.LT, 3) + " мм", "длина раскрыва"],
        ["s", fm(g.S, 4) + " мм", "ширина щели"],
        ["Wa", fm(g.WA, 3) + " мм", "ширина у края"],
        ["B", "160 мм", "ширина платы"],
        ["h", "1,5 мм", "толщина диэлектрика"],
        ["c₁", fm(g.C1, 6) + " мм", ""],
        ["c₂", fm(g.C2, 6) + " мм", ""]]
yt = S.table(ax, 14, y - 4, [22, 34, 40], rows, fs=7.5)
S.block(ax, 14, yt - 4, ["На плате кромка - ломаная по 60 точкам этой кривой (таблица вершин на листе 2 ЕСКД), "
                         "отличие от гладкой экспоненты по нормали около 0,05 мм."], 96, fs=7.5)
axp = S.axes_mm(fig, 125, 32, 80, 150)
yy = np.linspace(g.Y0, L, 400)
xx = g.C1 * np.exp(g.RR * (yy - g.Y0)) + g.C2
axp.fill_betweenx(yy, xx, W / 2, color=CU, alpha=0.9, lw=0)
axp.plot(xx, yy, color=CUE, lw=1.2, label="кромка v = 0")
axp.plot(g.XS_T, g.YS, "o", ms=2.2, color="k", label="вершины (60)")
axp.set_xlim(0, W / 2)
axp.set_ylim(g.Y0 - 5, L + 3)
axp.set_xlabel("x, мм (от оси щели)", fontsize=8)
axp.set_ylabel("y, мм", fontsize=8)
axp.tick_params(labelsize=7)
axp.grid(alpha=0.3)
axp.legend(fontsize=7, loc="lower right")
S.commas(axp)
S.txt(ax, 165, 186, "правый лепесток (медь)", fs=8, ha="center", weight="bold")
# узел питания 2:1 (вид сверху сквозь плату)
k = 2.0
X0, Y0w = 44.0, -6.0
vf = S.View(225.0 - k * X0, 40.0 - k * Y0w, k)
S.fill(ax, vf.pts(S.rect(X0, 0, 108, 68)), FR, FRE, lw=0.0, z=2)
S.line(ax, [vf.p(X0, 0), vf.p(108, 0)], lw=0.8)
slot = [(XA - g.S / 2, g.Y_INT), (XA - g.S / 2, 68), (XA + g.S / 2, 68), (XA + g.S / 2, g.Y_INT)]
t = np.linspace(0, 2 * np.pi, 200)
S.fill(ax, vf.pts(np.column_stack([XA + g.RC * np.cos(t), g.YC + g.RC * np.sin(t)])), "none", "#7a4512", lw=0.6, z=3,
       ls=(0, (3, 2)))
S.line(ax, vf.pts(slot), color="#7a4512", lw=0.6, ls=(0, (3, 2)), z=3)
S.fill(ax, vf.pts(BOT), CU, CUE, lw=0.6, z=4)
S.fill(ax, vf.pts(S.rect(XLB - 4.75, -6, XLB + 4.75, 0)), "#d4a94a", "#7a5a12", lw=0.6, z=4)
S.axis_line(ax, vf.p(XA, -6), vf.p(XA, 70))
S.txt(ax, *vf.p(76, 74), "Узел питания, нижний слой (вид сверху сквозь плату, М 2:1)", fs=9, ha="center",
      weight="bold")
hw = g.W / 2
S.hdim(ax, vf.p(XLB, 0)[0], vf.p(XA, 0)[0], vf.p(0, -10)[1], "25", yf=(vf.p(0, 0)[1], vf.p(0, 0)[1]), fs=7)
S.hdim(ax, vf.p(XA, 0)[0], vf.p(XEB, 0)[0], vf.p(0, 66)[1], "7,15", yf=(vf.p(0, 62)[1], vf.p(0, g.YX)[1]), fs=7)
S.vdim(ax, vf.p(0, 0)[1], vf.p(0, g.LP)[1], vf.p(XLB - 8, 0)[0], "", xf=(vf.p(XLB - hw, 0)[0], vf.p(XLB - hw, 0)[0]),
       small=True, fs=7)
S.txt(ax, vf.p(XLB - 9.5, 0)[0], vf.p(0, -3.2)[1], "3", fs=7, ha="right")
S.vdim(ax, vf.p(0, g.LP)[1], vf.p(0, g.LP + g.L2)[1], vf.p(XLB - 8, 0)[0], "33,49",
       xf=(vf.p(XLB - g.W2 / 2, 0)[0], vf.p(XLB - g.W2 / 2, 0)[0]), fs=7)
S.vdim(ax, vf.p(0, g.LP + g.L2)[1], vf.p(0, g.YS0)[1], vf.p(XLB - 8, 0)[0], "8,47",
       xf=(vf.p(XLB - g.W1 / 2, 0)[0], vf.p(XLB - g.W1 / 2, 0)[0]), fs=7)
S.vdim(ax, vf.p(0, 0)[1], vf.p(0, g.YX)[1], vf.p(X0 + 1, 0)[0], "53,54 (ось)", xf=(None, vf.p(XLB - hw, 0)[0]), fs=7)
S.lead(ax, vf.p(XLB + g.W2 / 2, 20), vf.p(XLB + 8, 14), "секция 3,24 мм", fs=7)
S.lead(ax, vf.p(XLB + g.W1 / 2, 40), vf.p(XLB + 8, 33), "секция 5,5 мм", fs=7)
S.lead(ax, vf.p(XLB + hw, 1.5), vf.p(XLB + 8, 5), "линия 2,85 мм (50 Ом)", fs=7)
S.lead(ax, vf.p(XEB + g.RS * 0.98, g.YX - 2), vf.p(103, 30), "шлейф R 12,99 мм,\nугол 101,1°", fs=7)
S.lead(ax, vf.p(XA + g.RC * 0.5, g.YC - g.RC * 0.86), vf.p(96, 12), "резонатор ⌀19,28\n(верхний слой)", fs=7)
S.lead(ax, vf.p(XA + 0.3, 62), vf.p(95, 64), "щель 0,53 (верх)", fs=7)
S.lead(ax, vf.p(XLB - hw + 1, g.YX + hw - 0.5), vf.p(XLB - 2, 63), "срез 2,565 × 45°", fs=7, ha="right")
S.lead(ax, vf.p(XLB + 3, -3), vf.p(XLB + 8, -4), "разъём SMA", fs=7)
S.block(ax, 225, 30, [
    "Полоска идёт по нижней стороне платы, землёй для неё служит медь верхнего слоя с раскрывом. Полоска "
    "пересекает щель на высоте 53,54 мм и заканчивается радиальным шлейфом, который замыкает её по высоким "
    "частотам. Под щелью ток полоски возбуждает щелевую волну, она уходит в раскрыв и излучается.",
    "Стык полоски и вершины шлейфа заполнен медью (в исходной модели была перемычка 0,024 мм, её не изготовить). Итоговая модель CST пересчитана с заполненным стыком."],
    186, fs=7.3)
nbad += S.check(fig, ax, "лист 2")
Sh.save(pdf, fig, OUT / "Наглядный_лист2.png")
pdf.close()
print("наглядный: замечаний check", nbad, OUT)
