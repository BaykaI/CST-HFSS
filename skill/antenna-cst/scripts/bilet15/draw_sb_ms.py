# -*- coding: utf-8 -*-
"""Сборочный чертёж двухплатной антенны на FR4 (экран / FR4 h1 / патч с полосковой линией / воздух / FR4 tb2 /
пассивный патч), A3, ЕСКД (gostlib/eskd.py).
  draw_sb_ms.py params.json -> out\\чертёж\\МГТУ.464656.502 СБ.{pdf,png,dxf}"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\bilet15")
import eskd as E
import dplib as dl
from matplotlib.backends.backend_pdf import PdfPages

P = dict(dl.DEFAULT)
P.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
OUT = Path(r"C:\WORK\bilet15\out\чертёж")
OUT.mkdir(parents=True, exist_ok=True)
CODE = "МГТУ.464656.502 СБ"
n = E.num


def r2(x):
    return n(round(x, 2))


BX, BY = P["Bx"] / 2, P["By"] / 2
yp, h1, h2, tb = P["yp"], P["h1"], P["h2"], P["tb2"]
ye0 = yp - P["Ly1"] / 2 - P["lt"]
ys1, ys2 = ye0 - P["l1"], ye0 - P["l1"] - P["l2"]
yin = yp - P["Ly1"] / 2 + P["ins"]
yb, yt = yp - P["Ly1"] / 2, yp + P["Ly1"] / 2
SX, SY = BX - 8, BY - 8                          # стойки по углам
air = h2 - tb

sh = E.Sheet("A3", title="Антенна печатная\nдвухслойная L-диапазона", code=CODE, scale="1:2")

# ---------------------------------------------------------------- вид сверху 1:2
vt = E.V(sh, 95, 222, 0.5)
vt.rect(-BX, -BY, BX, BY)
vt.rect(-P["Wx2"] / 2, yp - P["Ly2"] / 2, P["Wx2"] / 2, yp + P["Ly2"] / 2)
x0, x1 = -P["Wx1"] / 2, P["Wx1"] / 2
for a, b in (((x0, yb), (x1, yb)), ((x1, yb), (x1, yt)), ((x1, yt), (x0, yt)), ((x0, yt), (x0, yb)),
             ((-P["w"] / 2, -BY), (-P["w"] / 2, yb)), ((P["w"] / 2, -BY), (P["w"] / 2, yb))):
    vt.hidden(a, b)
vt.center((-BX - 4, yp), (BX + 4, yp))
vt.center((0, -BY - 4), (0, BY + 4))
for sx in (-1, 1):
    for sy in (-1, 1):
        vt.circle(sx * SX, sy * SY, 1.6)
vt.dim((-BX, -BY), (BX, -BY), -10, n(2 * BX), tpos=0.72)
vt.dim((-BX, -BY), (-BX, BY), -9, n(2 * BY), orient="v")
vt.dim((-P["Wx2"] / 2, yp + P["Ly2"] / 2), (P["Wx2"] / 2, yp + P["Ly2"] / 2), 7, r2(P["Wx2"]), tpos=0.75)
vt.dim((P["Wx2"] / 2, yp - P["Ly2"] / 2), (P["Wx2"] / 2, yp + P["Ly2"] / 2), 7, r2(P["Ly2"]), orient="v")
vt.dim((SX, -SY), (SX, SY), 12, n(2 * SY), orient="v")
vt.dim((-P["Wx2"] / 2, 0), (-P["Wx2"] / 2, yp), 4, n(yp), orient="v")
sh.leader(vt.p(25, yp + 10), (150, 268), "2", arrow=False, dot=True)
sh.leader(vt.p(SX, -SY), (150, 168), "3", arrow=False, dot=True)
E.cutmark(sh, vt.p(0, BY + 6), (0, -1), "А", (1, 0), inner=True)
E.cutmark(sh, vt.p(0, -BY - 6), (0, 1), "А", (1, 0), inner=True)

# ---------------------------------------------------------------- разрез А-А 1:1 (y вдоль листа, z вверх)
vs = E.V(sh, 122, 132, 1.0)
E.view_label(sh, 48, 168, "А–А", "1:1")
vs.rect(-BY, 0, BY, h1, hatch="////")                                   # плата 1
vs.line((-BY, 0), (BY, 0), 0.9)                                          # экран
vs.line((-BY, h1), (yt, h1), 0.9)                                        # линия + патч
vs.rect(-BY, h1 + air, BY, h1 + h2, hatch="////")                        # плата 2
vs.line((yp - P["Ly2"] / 2, h1 + h2), (yp + P["Ly2"] / 2, h1 + h2), 0.9)
for y in (-SY, SY):
    vs.line((y - 1.6, h1), (y - 1.6, h1 + air), E.LW_THIN, ls=E.LS_PHANTOM)
    vs.line((y + 1.6, h1), (y + 1.6, h1 + air), E.LW_THIN, ls=E.LS_PHANTOM)
vs.dim((BY, 0), (BY, h1), 6, n(h1), orient="v")
vs.dim((BY, h1), (BY, h1 + air), 6, r2(air), orient="v")
vs.dim((BY, h1 + air), (BY, h1 + h2), 14, n(tb), orient="v")
vs.dim((yp - P["Ly2"] / 2, h1 + h2), (yp + P["Ly2"] / 2, h1 + h2), 5, r2(P["Ly2"]))
vs.dim((yb, h1), (yt, h1), 4, r2(P["Ly1"]))
sh.leader(vs.p(-60, h1 / 2), (52, 122), "1", arrow=False, dot=True)
sh.leader(vs.p(-60, h1 + h2 - tb / 2), (78, 160), "2", arrow=False, dot=True)
sh.leader(vs.p(SY, h1 + 5), (218, 126), "3", arrow=False, dot=True)
sh.leader(vs.p(-BY + 1, h1), (26, 152), "вход 50 Ом", ha="left", size=E.S25)

# ---------------------------------------------------------------- вид Б: плата 1 сверху (без платы 2), 1:1
vb = E.V(sh, 330, 196, 1.0)
E.view_label(sh, 330, 283, "Б", "1:1")
sh.text(330, 277, "(плата 1 без платы 2, фрагмент)", size=E.S25)
vb.line((-38, -BY), (38, -BY), E.LW_MAIN)
for x in (-38, 38):
    vb.line((x, -BY), (x, yt + 6), E.LW_THIN, ls=(0, (6, 2)))
w, gi = P["w"], P["gi"]
vb.poly([(x0, yb), (-w / 2 - gi, yb), (-w / 2 - gi, yin), (w / 2 + gi, yin), (w / 2 + gi, yb), (x1, yb), (x1, yt),
         (x0, yt)])
for ww, a, b in ((w, -BY, ys2), (P["w2"], ys2, ys1), (P["w1"], ys1, ye0), (w, ye0, yin)):
    vb.rect(-ww / 2, a, ww / 2, b)
vb.center((0, -BY - 3), (0, yt + 9))
vb.dim((x0, yt), (x1, yt), 5, r2(P["Wx1"]))
vb.dim((x1, yb), (x1, yt), 6, r2(P["Ly1"]), orient="v")
xr = 4.0
vb.dim((w / 2, -BY), (w / 2, ys2), xr + 12, r2(ys2 + BY), orient="v")
vb.dim((P["w2"] / 2, ys2), (P["w2"] / 2, ys1), xr + 8, r2(P["l2"]), orient="v")
vb.dim((P["w1"] / 2, ys1), (P["w1"] / 2, ye0), xr + 5, r2(P["l1"]), orient="v")
vb.dim((-w / 2 - gi, yb), (-w / 2 - gi, yin), -14, r2(P["ins"]), orient="v")
sh.leader(vb.p(-w / 2, -BY + 6), vb.p(-30, -BY + 12), "w " + r2(w), ha="right", size=E.S25)
sh.leader(vb.p(-P["w2"] / 2, (ys2 + ys1) / 2), vb.p(-30, (ys2 + ys1) / 2 + 4), "w " + r2(P["w2"]), ha="right",
          size=E.S25)
sh.leader(vb.p(-P["w1"] / 2, (ys1 + ye0) / 2), vb.p(-30, (ys1 + ye0) / 2 + 4), "w " + r2(P["w1"]), ha="right",
          size=E.S25)

# ---------------------------------------------------------------- перечень и ТТ
rows = [["1", "Плата 1: FR4 %s, медь 35 мкм с двух сторон (снизу экран, сверху патч и линия)" % n(h1), "1"],
        ["2", "Плата 2: FR4 %s, медь 35 мкм сверху (пассивный патч)" % n(tb), "1"],
        ["3", "Стойка полиамид М3 высотой %s" % r2(air), "4"],
        ["4", "Винт М3 полиамид", "8"]]
sh.table(26, 52, ["Поз.", "Наименование", "Кол."], rows, [10, 152, 14], h=6, title="Составные части")
sh.tnotes([
    "Платы FR4 (εr 4,5, tg δ 0,022) по ряду толщин Резонита; медь 35 мкм.",
    "Плата 2 устанавливается над платой 1 на стойках поз. 3 (отверстия под М3 в 8 мм от краёв плат); патчи и линия на одной оси, смещение не более 0,2 мм.",
    "Расстояние между платами %s±0,2 мм. Стойки и винты только диэлектрические." % r2(air),
    "Вход 50 Ом: на конце полоски шириной %s мм у края платы 1, экран - нижняя медь платы 1. Вырез под вставку шириной %s мм." % (r2(w), r2(w + 2 * gi)),
    "Полоса 1365-1635 МГц, КСВН не более 1,4 (расчёт CST: 1,33), КУ 6,5-7,6 дБи, поляризация линейная по оси линии.",
    "Размеры для справок."], x=233, y=64, width=178)
print("check:", sh.check())
with PdfPages(str(OUT / (CODE + ".pdf"))) as pdf:
    sh.save(pdf, str(OUT / (CODE + ".png")), dpi=130)
sh.to_dxf(str(OUT / (CODE + ".dxf")))
print("ok")
