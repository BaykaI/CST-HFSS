# -*- coding: utf-8 -*-
"""Печатные детали PETG (P1S, стол 256x256) по расчётной модели серии V:
1) колпак 124x124x37 (стенка и крыша 2 мм) с фланцем 156x156x2 на грани куба, 4 отв. ⌀3,6 под М3 из ПА66 (+-70, +-70);
2) юбка 250x250 двумя одинаковыми половинами 250x125 (стык по оси x, на изделие 2 шт.): дно 2 мм от 156,4 до 250,
   рамка высотой 20 мм от 160 до 250, в каждой половине 2 отв. ⌀4,8 под М4 ПА66 (+-112,5; 112,5) с цековкой ⌀9,5x5.
   Целиком 250x250 с острыми углами задевает запретную зону стола P1S (передний левый угол) и коробится;
   половины печатаются с запасом. Стык половин 0 мм по дну, в расчётной модели юбка сплошная (щель в диэлектрике вне
   поля антенны не влияет).
Вместе дают ту же геометрию, что XB_C35SK (дно 124..250 + юбка 160..250 высотой 20) с зазором 0,2 мм по стыку."""
import cadquery as cq
from pathlib import Path
OUT = Path(__file__).parent


def cap(stops=False):
    body = cq.Workplane("XY").rect(124, 124).extrude(37)
    body = body.cut(cq.Workplane("XY").rect(120, 120).extrude(35))
    fl = cq.Workplane("XY").rect(156, 156).extrude(2).cut(cq.Workplane("XY").rect(120, 120).extrude(2))
    body = body.union(fl)
    pts = [(sx * 70, sy * 70) for sx in (-1, 1) for sy in (-1, 1)]
    body = body.cut(cq.Workplane("XY").pushPoints(pts).circle(1.8).extrude(2))
    if stops:                         # упоры прижима ⌀10 от крыши (z 35) до z 19,4, под ними бамперы ⌀10 x 3 (сжатие 0,9)
        sp = [(sx * 46, sy * 46) for sx in (-1, 1) for sy in (-1, 1)]
        body = body.union(cq.Workplane("XY").workplane(offset=Z_STOP).pushPoints(sp).circle(5.0).extrude(35.0 - Z_STOP))
    return body


Z_STOP = 19.4                         # торец упора: верх головки винта (17,33 в среднем) + бампер 3 сжатый до 2,07


def frame():
    """Рамка установки 119,6 x 119,6 x 2 с окном 100,6: снаружи её центрируют стенки колпака (120), внутри она держит
    нижнюю плату 100 x 100. Наружные углы срезаны 1 мм (внутренние углы колпака печатаются со скруглением),
    в углах окна разгрузочные отверстия ⌀2 под острые углы платы."""
    b = cq.Workplane("XY").rect(119.6, 119.6).extrude(2.0).edges("|Z").chamfer(1.0)
    b = b.cut(cq.Workplane("XY").rect(100.6, 100.6).extrude(2.0))
    return b.cut(cq.Workplane("XY").pushPoints([(sx * 50.3, sy * 50.3) for sx in (-1, 1) for sy in (-1, 1)])
                 .circle(1.0).extrude(2.0))


def cap_print():
    """Колпак с упорами в положении печати: крышей на стол (z 0), фланец сверху."""
    return cap(True).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, 37))


def skirt_half():
    """Половина y >= 0, в координатах изделия (стык по y = 0)."""
    fl = cq.Workplane("XY").rect(250, 250).extrude(2).cut(cq.Workplane("XY").rect(156.4, 156.4).extrude(2))
    fr = cq.Workplane("XY").rect(250, 250).extrude(20).cut(cq.Workplane("XY").rect(160, 160).extrude(20))
    b = fl.union(fr)
    b = b.intersect(cq.Workplane("XY").center(0, 62.5).rect(250, 125).extrude(20))
    pts = [(sx * 112.5, 112.5) for sx in (-1, 1)]
    b = b.cut(cq.Workplane("XY").pushPoints(pts).circle(2.4).extrude(20))
    b = b.cut(cq.Workplane("XY").workplane(offset=15).pushPoints(pts).circle(4.75).extrude(5))
    return b


if __name__ == "__main__":
    for name, f in (("колпак_124x124x37", cap), ("колпак_124x124x37_упоры", lambda: cap(True)),
                    ("колпак_124x124x37_упоры_для_печати", cap_print), ("рамка_119,6x119,6x2", frame),
                    ("юбка_половина_250x125x20", skirt_half)):
        s = f()
        v = s.val().Volume() / 1000.0
        bb = s.val().BoundingBox()
        cq.exporters.export(s, str(OUT / (name + ".stl")), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(s, str(OUT / (name + ".step")))
        print(name, "габарит %.1f x %.1f x %.1f, объём %.0f см3, PETG 100%% %.0f г" % (bb.xlen, bb.ylen, bb.zlen, v,
                                                                                         v * 1.27))
