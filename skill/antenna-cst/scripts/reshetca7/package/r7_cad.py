# -*- coding: utf-8 -*-
"""3D-модели пяти излучателей reshetca7 (CadQuery, системный Python 3.12): стержень (тело вращения из сегментов diel - как в CST),
трубка ⌀7/⌀6,2 (z = -34…-2) и пластина 30×30×2 с отверстием ⌀6,2 (z = -2…0); сборка STEP, стержень STEP/STL; виды VTK.
  python r7_cad.py [ключи] -> package\\out\\<key>\\{cad, stl, img}"""
import sys

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\reshetca7\package")
sys.path.insert(0, r"C:\WORK\viv7kv\parts")
from r7_def import RAD, geom, OUT, RG, WALL, ZF, TP, PS  # noqa: E402
import render as R  # noqa: E402

ABS = (0.97, 0.77, 0.44)
MET = (0.78, 0.80, 0.84)


def rod_solid(g):
    zb = g["zb"]
    pr = g["prof"]
    pts = [(0.0, zb)] + [(max(r, 1e-3), zb + s) for s, r in pr] + [(0.0, zb + pr[-1][0])]
    if pts[1][0] < 0.06:                  # острая вершина внутреннего конуса (r 0,05) - контур через ось
        pts = pts[1:]
        pts[0] = (0.0, pts[0][1])
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def tube_solid():
    return cq.Workplane("XY").circle(RG + WALL).circle(RG).extrude(-TP - ZF).translate((0, 0, ZF))


def plate_solid():
    p = cq.Workplane("XY").box(PS, PS, TP, centered=(True, True, False)).translate((0, 0, -TP))
    return p.cut(cq.Workplane("XY").circle(RG).extrude(TP + 2).translate((0, 0, -TP - 1)))


def half(w):
    big = cq.Workplane("XY").box(200, 100, 300).translate((0, 50, 0))
    return w.cut(big)


def build(key):
    g = geom(key)
    o = OUT / key
    for sub in ("cad", "stl", "img"):
        (o / sub).mkdir(parents=True, exist_ok=True)
    rod, tube, plate = rod_solid(g), tube_solid(), plate_solid()
    asm = cq.Assembly(name="radiator_%s" % key)
    asm.add(plate, name="plate", color=cq.Color(*MET))
    asm.add(tube, name="tube", color=cq.Color(*MET))
    asm.add(rod, name="rod_eps2_4", color=cq.Color(*ABS))
    asm.save(str(o / "cad" / "assembly.step"))
    cq.exporters.export(rod, str(o / "cad" / "rod.step"))
    cq.exporters.export(rod, str(o / "stl" / "rod.stl"), tolerance=0.005, angularTolerance=0.05)
    for nm, w in (("tube", tube), ("plate", plate)):
        cq.exporters.export(w, str(o / "stl" / (nm + ".stl")), tolerance=0.02, angularTolerance=0.1)
    for nm, w in (("rod", rod), ("tube", tube), ("plate", plate)):
        cq.exporters.export(half(w), str(o / "stl" / (nm + "_half.stl")), tolerance=0.01, angularTolerance=0.08)
    vol = rod.val().Volume()
    R.STL = o / "stl"
    R._cache.clear()
    shots = [("Модель_перспектива.png", [("plate", MET), ("tube", MET), ("rod", ABS)], dict(view=(0.62, -0.62, 0.48), up=(0, 0, 1), zoom=1.0)),
             ("Модель_разрез.png", [("plate_half", MET), ("tube_half", MET), ("rod_half", ABS)], dict(view=(0.22, 1.0, 0.12), up=(0, 0, 1), zoom=1.05))]
    for fn, items, kw in shots:
        img, _ = R.render(items, size=(900, 1300), **kw)
        plt.imsave(str(o / "img" / fn), img)
    print(key, "объём стержня %.1f мм³" % vol, "->", o)
    return vol


if __name__ == "__main__":
    for k in (sys.argv[1:] or RAD):
        build(k)
