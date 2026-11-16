# -*- coding: utf-8 -*-
"""Сборочный чертёж двухъярусной печатной антенны L 1365-1635 МГц (билет 15), A3, ЕСКД (gostlib/eskd.py).
  draw_sb.py params.json -> out\\чертёж\\МГТУ.464656.501 СБ.{pdf,png,dxf}"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\bilet15")
import eskd as E
import dplib as dl

P = dict(dl.DEFAULT)
P.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
OUT = Path(r"C:\WORK\bilet15\out\чертёж")
OUT.mkdir(parents=True, exist_ok=True)
CODE = "МГТУ.464656.501 СБ"
n = E.num


def r2(x):
    return n(round(x, 2))


B = P["Bx"] / 2
hf, h1, h2, tb = P["hf"], P["h1"], P["h2"], P["tb1"]
ys0 = P["yp"] + P["ys"] - P["lt"]                 # начало участка wt
y2 = ys0 - P["l1"] - P["l2"]                      # начало второй ступени
y1 = ys0 - P["l1"]
yst = P["ys"] + P["Lst"]                          # конец шлейфа
SO = 82.0                                         # стойки по углам (±SO, ±SO)

sh = E.Sheet("A3", title="Антенна печатная\nдвухъярусная L-диапазона", code=CODE, scale="1:2",
             material="", mass="")

# ---------------------------------------------------------------- вид сверху 1:2
vt = E.V(sh, 125, 232, 0.5)
vt.rect(-B, -B, B, B)
vt.rect(-P["Wx2"] / 2, -P["Ly2"] / 2, P["Wx2"] / 2, P["Ly2"] / 2)
for a, b in (((-P["Wx1"] / 2, -P["Ly1"] / 2), (P["Wx1"] / 2, -P["Ly1"] / 2)),
             ((P["Wx1"] / 2, -P["Ly1"] / 2), (P["Wx1"] / 2, P["Ly1"] / 2)),
             ((P["Wx1"] / 2, P["Ly1"] / 2), (-P["Wx1"] / 2, P["Ly1"] / 2)),
             ((-P["Wx1"] / 2, P["Ly1"] / 2), (-P["Wx1"] / 2, -P["Ly1"] / 2))):
    vt.hidden(a, b)
for a, b in (((-P["Ls"] / 2, -P["Ws"] / 2), (P["Ls"] / 2, -P["Ws"] / 2)),
             ((-P["Ls"] / 2, P["Ws"] / 2), (P["Ls"] / 2, P["Ws"] / 2))):
    vt.hidden(a, b)
vt.center((-B - 4, 0), (B + 4, 0))
vt.center((0, -B - 4), (0, B + 4))
for sx in (-1, 1):
    for sy in (-1, 1):
        vt.circle(sx * SO, sy * SO, 2.5)
# размеры
vt.dim((-B, -B), (B, -B), -10, "180", tpos=0.72)
vt.dim((-B, -B), (-B, B), -9, "180", orient="v")
vt.dim((-P["Wx2"] / 2, P["Ly2"] / 2), (P["Wx2"] / 2, P["Ly2"] / 2), 8, r2(P["Wx2"]))
vt.dim((P["Wx2"] / 2, -P["Ly2"] / 2), (P["Wx2"] / 2, P["Ly2"] / 2), 8, r2(P["Ly2"]), orient="v")
vt.dim((SO, -SO), (SO, SO), 12, "164", orient="v")
# позиции на виде сверху
sh.leader(vt.p(30, 20), (150, 268), "3", arrow=False, dot=True)
sh.leader(vt.p(SO, -SO), (186, 188), "6", arrow=False, dot=True)
E.cutmark(sh, vt.p(0, B + 6), (0, -1), "А", (1, 0), inner=True)
E.cutmark(sh, vt.p(0, -B - 6), (0, 1), "А", (1, 0), inner=True)

# ---------------------------------------------------------------- разрез А-А 1:1 (y вдоль листа, z вверх)
vs = E.V(sh, 122, 135, 1.0)
E.view_label(sh, 52, 170, "А–А", "1:1")
vs.rect(-B, -0.035 - hf, B, -0.035, hatch="////")                      # плата питания
vs.line((-B, 0), (-P["Ws"] / 2, 0), 0.7)                                # экран (медь)
vs.line((P["Ws"] / 2, 0), (B, 0), 0.7)
vs.line((-B, -0.035 - hf), (yst, -0.035 - hf), 0.7)                     # линия питания (низ платы)
vs.rect(-B, h1 - tb, B, h1, hatch="////")                               # плата нижнего патча
vs.line((-P["Ly1"] / 2, h1), (P["Ly1"] / 2, h1), 0.9)
vs.rect(-B, h1 + h2 - tb, B, h1 + h2, hatch="////")                     # плата верхнего патча
vs.line((-P["Ly2"] / 2, h1 + h2), (P["Ly2"] / 2, h1 + h2), 0.9)
for y in (-SO, SO):                                                    # стойки (вне секущей плоскости - тонко)
    vs.line((y - 2.5, 0), (y - 2.5, h1 - tb), E.LW_THIN, ls=E.LS_PHANTOM)
    vs.line((y + 2.5, 0), (y + 2.5, h1 - tb), E.LW_THIN, ls=E.LS_PHANTOM)
    vs.line((y - 2.5, h1), (y - 2.5, h1 + h2 - tb), E.LW_THIN, ls=E.LS_PHANTOM)
    vs.line((y + 2.5, h1), (y + 2.5, h1 + h2 - tb), E.LW_THIN, ls=E.LS_PHANTOM)
vs.rect(-B - 6, -0.035 - hf - 2.2, -B, -0.035 + 1.4)                   # разъём (условно)
vs.dim((B, 0), (B, h1), 8, n(h1), orient="v")
vs.dim((B, h1), (B, h1 + h2), 8, n(h2), orient="v")
vs.dim((-P["Ly2"] / 2, h1 + h2), (P["Ly2"] / 2, h1 + h2), 5, r2(P["Ly2"]))
vs.dim((-P["Ly1"] / 2, h1), (P["Ly1"] / 2, h1), 5, r2(P["Ly1"]), tpos=0.35)
E.detail_circle(sh, vs.p(0, 1), 5, "Б", vs.p(16, -14))
sh.leader(vs.p(-B - 3, -1.5), (30, 116), "5", arrow=False, dot=True)
sh.leader(vs.p(-70, -0.4), (60, 122), "1", arrow=False, dot=True)
sh.leader(vs.p(60, h1 - 0.4), (175, 151), "2", arrow=False, dot=True)
sh.leader(vs.p(60, h1 + h2 - 0.4), (190, 166), "3", arrow=False, dot=True)
sh.leader(vs.p(SO, 4), (214, 124), "4", arrow=False, dot=True)

# ---------------------------------------------------------------- Б 4:1: слои у щели
vb = E.V(sh, 110, 68, 4.0)
E.view_label(sh, 110, 113, "Б", "4:1")
Y = 9.0
CU = 0.9            # медь на выносном элементе - утолщённая линия (условно)
vb.rect(-Y, -0.035 - hf, Y, -0.035, hatch="////")                  # плата питания
vb.rect(-Y, h1 - tb, Y, h1, hatch="////")                          # плата нижнего патча
T = 0.22           # толщина меди на выносном элементе увеличена условно (35 мкм не изобразить)
for x0, x1, z0 in ((-Y, -P["Ws"] / 2, -0.035), (P["Ws"] / 2, Y, -0.035),      # экран со щелью
                   (-P["w1"] / 2 - 2, Y, -0.035 - hf - T),                    # линия питания
                   (-Y, Y, h1)):                                            # нижний патч
    sh.poly([vb.p(x0, z0), vb.p(x1, z0), vb.p(x1, z0 + T), vb.p(x0, z0 + T)], E.LW_THIN, fill="k")
vb.line((-Y, -1.3), (-Y, h1 + 0.6), E.LW_THIN, ls=(0, (6, 2)))
vb.line((Y, -1.3), (Y, h1 + 0.6), E.LW_THIN, ls=(0, (6, 2)))
vb.dim((-P["Ws"] / 2, 0.2), (P["Ws"] / 2, 0.2), 6, r2(P["Ws"]))
vb.dim((Y, -0.035 - hf), (Y, -0.035), 6, n(hf), orient="v")
vb.dim((Y, h1 - tb), (Y, h1), 6, n(tb), orient="v")
vb.dim((-Y, 0), (-Y, h1 - tb), -6, r2(h1 - tb), orient="v")
sh.text(*vb.p(0, 4.5), "воздух", size=E.S25)
sh.leader(vb.p(6, 0.1), (164, 76), "экран со щелью (медь)", ha="left", size=E.S25)
sh.leader(vb.p(7, -0.95), (164, 58), "линия питания (медь)", ha="left", size=E.S25)
sh.leader(vb.p(6, h1 + 0.12), (164, 104), "нижний патч (медь)", ha="left", size=E.S25)
# ---------------------------------------------------------------- вид В (снизу, плата питания) 1:1, фрагмент
vv = E.V(sh, 330, 212, 1.0)
E.view_label(sh, 330, 278, "В", "1:1")
sh.text(330, 271, "(плата 1 снизу, фрагмент)", size=E.S25)
vv.line((-44, -B), (44, -B), E.LW_MAIN)                                   # край платы у разъёма
for x in (-44, 44):
    vv.line((x, -B), (x, 30), E.LW_THIN, ls=(0, (6, 2)))                  # линия обрыва (условно)
segs = [(P["w"], -B, y2), (P["w2"], y2, y1), (P["w1"], y1, ys0), (P["wt"], ys0, yst)]
for w, a, b in segs:
    vv.rect(-w / 2, a, w / 2, b)
for a, b in (((-P["Ls"] / 2, -P["Ws"] / 2), (P["Ls"] / 2, -P["Ws"] / 2)),
             ((-P["Ls"] / 2, P["Ws"] / 2), (P["Ls"] / 2, P["Ws"] / 2)),
             ((-P["Ls"] / 2, -P["Ws"] / 2), (-P["Ls"] / 2, P["Ws"] / 2)),
             ((P["Ls"] / 2, -P["Ws"] / 2), (P["Ls"] / 2, P["Ws"] / 2))):
    vv.hidden(a, b)
vv.center((0, -B - 3), (0, 34))
vv.center((-48, 0), (48, 0))
# длины по оси y - цепочка справа
xr = 6.0
vv.dim((P["w"] / 2, -B), (P["w"] / 2, y2), xr + 16, r2(y2 + B), orient="v")
vv.dim((P["w2"] / 2, y2), (P["w2"] / 2, y1), xr + 4, r2(P["l2"]), orient="v")
vv.dim((P["w1"] / 2, y1), (P["w1"] / 2, ys0), xr + 2.7, r2(P["l1"]), orient="v")
vv.dim((P["wt"] / 2, ys0), (P["wt"] / 2, 0), xr + 5, r2(P["lt"]), orient="v")
vv.dim((P["wt"] / 2, 0), (P["wt"] / 2, yst), xr + 5, r2(P["Lst"]), orient="v")
vv.dim((-P["Ls"] / 2, P["Ws"] / 2), (P["Ls"] / 2, P["Ws"] / 2), 26, r2(P["Ls"]))
# ширины - выносками
sh.leader(vv.p(-P["w"] / 2, -B + 4), vv.p(-34, -B + 10), "w " + r2(P["w"]), ha="right", size=E.S25)
sh.leader(vv.p(-P["w2"] / 2, (y2 + y1) / 2), vv.p(-34, (y2 + y1) / 2 + 4), "w " + r2(P["w2"]), ha="right", size=E.S25)
sh.leader(vv.p(-P["w1"] / 2, (y1 + ys0) / 2), vv.p(-34, (y1 + ys0) / 2 + 4), "w " + r2(P["w1"]), ha="right", size=E.S25)
sh.leader(vv.p(-P["wt"] / 2, -12), vv.p(-34, -8), "w " + r2(P["wt"]), ha="right", size=E.S25)
sh.text(*vv.p(-20, 8), "щель в экране", size=E.S25)

# ---------------------------------------------------------------- перечень и ТТ
rows = [["1", "Плата питания RO4003C 0,813: линия снизу, экран со щелью сверху", "1"],
        ["2", "Плата нижнего патча RO4003C 0,813, патч сверху", "1"],
        ["3", "Плата верхнего патча RO4003C 0,813, патч сверху", "1"],
        ["4", "Стойка полиамид М3, %s и %s" % (n(round(h1 - tb, 2)), n(round(h2 - tb, 2))), "4+4"],
        ["5", "Розетка SMA торцевая 50 Ом", "1"],
        ["6", "Винт М3 полиамид", "8"]]
sh.table(26, 52, ["Поз.", "Наименование", "Кол."], rows, [10, 152, 14], h=6, title="Составные части")
sh.tnotes([
    "Материал плат RO4003C (εr 3,55 для расчёта), толщина 0,813 мм, медь 35 мкм с одной стороны "
    "(плата 1 с двух сторон).",
    "Патчи, щель и линия выполнены по центру плат; оси патчей, щели и линии совпадают, смещение не более 0,2 мм.",
    "Высоты над экраном выдержать стойками: %s±0,2 и %s±0,2 мм. Стойки и винты только диэлектрические." %
    (n(h1), n(h1 + h2)),
    "Вход 50 Ом: розетка SMA на торце платы 1, центральный контакт на линию, корпус на экран.",
    "Полоса 1365-1635 МГц, КСВН не более 1,4 (расчёт CST: 1,15), КУ 8,8-9,5 дБи, поляризация линейная по оси линии.",
    "Размеры для справок."], x=233, y=64, width=178)
issues = sh.check()
print("check:", issues)
from matplotlib.backends.backend_pdf import PdfPages
with PdfPages(str(OUT / (CODE + ".pdf"))) as pdf:
    sh.save(pdf, str(OUT / (CODE + ".png")), dpi=130)
sh.to_dxf(str(OUT / (CODE + ".dxf")))
print("ok")
