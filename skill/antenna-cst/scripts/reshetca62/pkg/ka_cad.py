# -*- coding: utf-8 -*-
"""3D-модели четырёх излучателей (CadQuery, системный Python): стержень ABS (тело вращения), ячейка плиты d×d×T с каналом
⌀5,8 и (у исходного и E1) гнездом ⌀7,2; сборка STEP, стержень STL; половинки для разреза; картинки VTK.
  python ka_cad.py -> pkg\\out\\<key>\\{cad, stl, img}"""
import sys

import cadquery as cq

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\reshetca62\pkg")
sys.path.insert(0, r"C:\WORK\viv7kv\parts")
from ka_def import RAD, geom, OUT  # noqa: E402
import render as R  # noqa: E402

ABS = (0.96, 0.94, 0.86)
MET = (0.78, 0.80, 0.84)


def rod_solid(g):
    zb = g["zb"]
    pts = [(0.0, zb)] + [(r, zb + s) for s, r in g["prof"]] + [(0.0, zb + g["prof"][-1][0])]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def plate_solid(g):
    d, T = g["d"], g["T"]
    p = cq.Workplane("XY").box(d, d, T, centered=(True, True, False)).translate((0, 0, -T))
    p = p.cut(cq.Workplane("XY").circle(g["Rc"]).extrude(T + 2).translate((0, 0, -T - 1)))
    if g["Rp"]:
        p = p.cut(cq.Workplane("XY").circle(g["Rp"]).extrude(-g["zp"] + 1).translate((0, 0, g["zp"])))
    return p


def half(w):
    """Половина тела (y ≤ 0) - для разреза плоскостью yz... т.е. вид внутрь вдоль y."""
    big = cq.Workplane("XY").box(200, 100, 200).translate((0, 50, 0))
    return w.cut(big)


for key, rd in RAD.items():
    g = geom(key)
    o = OUT / key
    for sub in ("cad", "stl", "img"):
        (o / sub).mkdir(parents=True, exist_ok=True)
    rod, plate = rod_solid(g), plate_solid(g)
    asm = cq.Assembly(name="radiator_%s" % key)
    asm.add(plate, name="plate_cell", color=cq.Color(*MET))
    asm.add(rod, name="rod_ABS", color=cq.Color(*ABS))
    asm.save(str(o / "cad" / "assembly.step"))
    cq.exporters.export(rod, str(o / "cad" / "rod.step"))
    cq.exporters.export(plate, str(o / "cad" / "plate_cell.step"))
    cq.exporters.export(rod, str(o / "stl" / "rod.stl"), tolerance=0.01, angularTolerance=0.08)
    cq.exporters.export(plate, str(o / "stl" / "plate.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(half(rod), str(o / "stl" / "rod_half.stl"), tolerance=0.01, angularTolerance=0.08)
    cq.exporters.export(half(plate), str(o / "stl" / "plate_half.stl"), tolerance=0.02, angularTolerance=0.1)
    vol = rod.val().Volume()
    R.STL = o / "stl"
    R._cache.clear()
    shots = [("Модель_перспектива.png", [("plate", MET), ("rod", ABS)], dict(view=(0.62, -0.62, 0.48), up=(0, 0, 1), zoom=1.05)),
             ("Модель_разрез.png", [("plate_half", MET), ("rod_half", ABS)], dict(view=(0.22, 1.0, 0.12), up=(0, 0, 1), zoom=1.1))]
    for fn, items, kw in shots:
        img, _ = R.render(items, size=(900, 1300), **kw)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.imsave(str(o / "img" / fn), img)
    print(key, "объём стержня %.1f мм³, масса ABS %.2f г" % (vol, vol * 1.04e-3), "->", o)
