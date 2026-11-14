# -*- coding: utf-8 -*-
"""Механическая 3D-модель: кассета-ячейка 16x8 без винтов + быстрый прижим -> STEP.

КАССЕТА. Две половины A и B, разъём по плоскости x = 0 (середина широких стенок,
E-плоскость: поперечный ток TE10 там ноль, шов не излучает). В каждой половине
открытый паз a/2 x b. Половины совмещаются круглым и ромбическим штифтами Ø4
(вылет 10 мм > выступа образца 8 мм) и держатся вместе двумя парами магнитов
NdFeB Ø4x2 - ни одного винта. Контур 35x35 с фасками, 4 сквозных отверстия
Ø4,5H7 по 25x26 (рисунок фланца 16x8 ГОСТ 13317-89) - базовые, под штифты КВП.

ПРИЖИМ (схема стенда). КВП1 неподвижен, КВП2 - на каретке рельсовой направляющей.
В штатные отверстия Ø4,5 фланцев обоих КВП вставлены ступенчатые штифты (вылет
2,5 мм, Ø4,48). Рычажный прижим толкающего типа через пакет тарельчатых пружин
(~400 Н) прижимает КВП2 -> кассета -> КВП1. Смена образца: рычаг на себя
(КВП2 отходит на 5 мм), кассету вверх, раскрыть, переложить образец, закрыть,
посадить на штифты КВП1, рычаг от себя. Винты не трогаются вообще.

Оси как в ЭМ-модели (celllib.py): z - ось канала (торцы кассеты z = 0 и Lc),
x поперёк разъёма, y вдоль b (вертикально, основание стенда снизу).

python mech.py [Lc]  -> mech\\Кассета_16x8_L<Lc>.stp и mech\\Стенд_16x8_L<Lc>.stp
"""
import shutil
import sys
from pathlib import Path

import cst.interface as ci

LC = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][:1].isdigit() else 15.0
OUT = Path(r"C:\WORK\diel\cst\mech")
OUT.mkdir(exist_ok=True)
PRJ = OUT / ("mech_L%g.cst" % LC)
STEP_C = OUT / ("Кассета_16x8_L%g.stp" % LC)
STEP_F = OUT / ("Стенд_16x8_L%g.stp" % LC)
LOG = OUT / ("mech_L%g.txt" % LC)

PAR = [
    ("a", 16.0, "широкая стенка канала"), ("b", 8.0, "узкая стенка канала"),
    ("Lc", LC, "длина кассеты"),
    ("W", 35.0, "контур по x и y (фланец ГОСТ 13317-89 16x8)"), ("ch", 2.5, "фаска углов контура"),
    ("fx", 12.5, "базовые отв.: полушаг вдоль a (25/2)"), ("fy", 13.0, "базовые отв.: полушаг вдоль b (26/2)"),
    ("fd", 4.5, "базовые отв. Ø4,5H7"),
    ("ky", 7.25, "ряд штифтов и магнитов: |y|"), ("z1k", "Lc/4", "z ближнего ряда"), ("z2k", "3*Lc/4", "z дальнего ряда"),
    ("pd", 4.0, "штифт, диаметр"), ("pa", 8.5, "гнездо штифта в A"), ("pb", 11.0, "гнездо штифта в B"),
    ("pl", 18.0, "длина штифта (8 в A + 10 вылет)"),
    ("md", 4.0, "магнит NdFeB, диаметр"), ("mh", 2.0, "магнит, высота"),
    ("ga", 0.05, "зазор образца по a"),
    ("lp", 2.5, "вылет базовых штифтов КВП"), ("stroke", 5.0, "ход каретки КВП2"),
]


def brick(name, comp, mat, xr, yr, zr):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With'
            % (name, comp, mat, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))


def cyl(name, comp, mat, axis, r, rng, c1, c2, ri="0"):
    ax = {"x": ("Xrange", "Ycenter", "Zcenter"), "y": ("Yrange", "Xcenter", "Zcenter"),
          "z": ("Zrange", "Xcenter", "Ycenter")}[axis]
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
            '.OuterRadius "%s"\n.InnerRadius "%s"\n.Axis "%s"\n.%s "%s", "%s"\n.%s "%s"\n.%s "%s"\n'
            '.Segments "0"\n.Create\nEnd With' % (name, comp, mat, r, ri, axis, ax[0], rng[0], rng[1],
                                                 ax[1], c1, ax[2], c2))


def octagon(name, comp, mat, x0, x1, z0, h, half=None):
    """Восьмиугольник W x W с фасками ch (или его половина half = -1/+1), вытянутый по z от z0 на h."""
    if half:
        s = half
        pts = [("0", "-W/2"), ("%d*(W/2-ch)" % s, "-W/2"), ("%d*W/2" % s, "-W/2+ch"),
               ("%d*W/2" % s, "W/2-ch"), ("%d*(W/2-ch)" % s, "W/2"), ("0", "W/2")]
    else:
        pts = [("-W/2+ch", "-W/2"), ("W/2-ch", "-W/2"), ("W/2", "-W/2+ch"), ("W/2", "W/2-ch"),
               ("W/2-ch", "W/2"), ("-W/2+ch", "W/2"), ("-W/2", "W/2-ch"), ("-W/2", "-W/2+ch")]
    code = ['With Extrude', '.Reset', '.Name "%s"' % name, '.Component "%s"' % comp, '.Material "%s"' % mat,
            '.Mode "Pointlist"', '.Height "%s"' % h, '.Twist "0.0"', '.Taper "0.0"',
            '.Origin "0.0", "0.0", "%s"' % z0, '.Uvector "1.0", "0.0", "0.0"', '.Vvector "0.0", "1.0", "0.0"',
            '.Point "%s", "%s"' % pts[0]]
    code += ['.LineTo "%s", "%s"' % p for p in pts[1:]] + ['.LineTo "%s", "%s"' % pts[0], '.Create', 'End With']
    return "\n".join(code)


def sub(target, tool_code, tool):
    return tool_code + '\nSolid.Subtract "%s", "Cut:%s"' % (target, tool)


def cassette(H):
    H("half A", octagon("HalfA", "Cell", "AlSi10Mg", 0, 0, "0", "Lc", half=-1))
    H("half B", octagon("HalfB", "Cell", "AlSi10Mg", 0, 0, "0", "Lc", half=+1))
    H("groove A", sub("Cell:HalfA", brick("GrA", "Cut", "Vacuum", ("-a/2", "0"), ("-b/2", "b/2"), ("0", "Lc")), "GrA"))
    H("groove B", sub("Cell:HalfB", brick("GrB", "Cut", "Vacuum", ("0", "a/2"), ("-b/2", "b/2"), ("0", "Lc")), "GrB"))
    k = 0
    for half, sx in (("Cell:HalfA", "-fx"), ("Cell:HalfB", "fx")):
        for sy in ("fy", "-fy"):
            k += 1
            H("base hole %d" % k, sub(half, cyl("FH%d" % k, "Cut", "Vacuum", "z", "fd/2", ("0", "Lc"), sx, sy), "FH%d" % k))
    # штифты по одной диагонали, магниты по другой
    for y, z, nm in (("ky", "z2k", "PinRound"), ("-ky", "z1k", "PinDiamond")):
        H("pin seat A " + nm, sub("Cell:HalfA", cyl("PA" + nm, "Cut", "Vacuum", "x", "pd/2", ("-pa", "0"), y, z), "PA" + nm))
        H("pin seat B " + nm, sub("Cell:HalfB", cyl("PB" + nm, "Cut", "Vacuum", "x", "pd/2", ("0", "pb"), y, z), "PB" + nm))
        H(nm, cyl(nm, "Hardware", "Steel", "x", "pd/2", ("-(pl-pb+1)", "pb-1"), y, z))
    # ромбический штифт: лыски по z (держит поворот вокруг x, свободен вдоль диагонали)
    H("diamond flats", brick("DF1", "Cut", "Vacuum", ("-pa", "pb"), ("-ky-pd/2", "-ky+pd/2"), ("z1k+0.8", "z1k+pd")) + "\n" +
      brick("DF2", "Cut", "Vacuum", ("-pa", "pb"), ("-ky-pd/2", "-ky+pd/2"), ("z1k-pd", "z1k-0.8")) +
      '\nSolid.Subtract "Hardware:PinDiamond", "Cut:DF1"\nSolid.Subtract "Hardware:PinDiamond", "Cut:DF2"')
    for i, (y, z) in enumerate((("ky", "z1k"), ("-ky", "z2k")), 1):
        for half, xr, xm in (("A", ("-mh-0.05", "0"), ("-mh-0.05", "-0.05")), ("B", ("0", "mh+0.05"), ("0.05", "mh+0.05"))):
            H("magnet seat %s%d" % (half, i), sub("Cell:Half" + half,
                                                 cyl("MS%s%d" % (half, i), "Cut", "Vacuum", "x", "md/2+0.05", xr, y, z),
                                                 "MS%s%d" % (half, i)))
            H("magnet %s%d" % (half, i), cyl("Magnet%s%d" % (half, i), "Hardware", "NdFeB", "x", "md/2", xm, y, z))
    for i, (y0, y1) in enumerate((("W/2-1.5", "W/2"), ("-W/2", "-W/2+1.5")), 1):
        H("pry slot %d" % i, sub("Cell:HalfA", brick("PS%da" % i, "Cut", "Vacuum", ("-1.5", "0"), (y0, y1),
                                                     ("Lc/2-3", "Lc/2+3")), "PS%da" % i) + "\n" +
          sub("Cell:HalfB", brick("PS%db" % i, "Cut", "Vacuum", ("0", "1.5"), (y0, y1), ("Lc/2-3", "Lc/2+3")), "PS%db" % i))
    H("sample", brick("Sample", "Sample", "PLA", ("-a/2+ga/2", "a/2-ga/2"), ("-b/2", "b/2"), ("0", "Lc")))


def fixture(H):
    """Упрощённый стенд: КВП (условно), штифты, каретка, рельс, прижим с пружинами."""
    for nm, z0, h, zb0, zb1, zc in (("KVP1", "-5", "5", "-45", "-5", "-35"), ("KVP2", "Lc", "5", "Lc+5", "Lc+45", "Lc+35")):
        H(nm + " flange", octagon(nm, "Fixture", "Brass", 0, 0, z0, h))
        H(nm + " body", brick(nm + "_b", "Fixture", "Brass", ("-13", "13"), ("-9", "9"), (zb0, zb1)) +
          '\nSolid.Add "Fixture:%s", "Fixture:%s_b"' % (nm, nm))
        H(nm + " channel", sub("Fixture:" + nm, brick(nm + "_ch", "Cut", "Vacuum", ("-a/2", "a/2"), ("-b/2", "b/2"),
                                                      ("-45", "-5") if nm == "KVP1" else ("Lc", "Lc+45")), nm + "_ch"))
        H(nm + " connector", cyl(nm + "_sma", "Fixture", "Brass", "y", "4.5", ("9", "20"), "0", zc))
        k = 0
        for sx in ("fx", "-fx"):
            for sy in ("fy", "-fy"):
                k += 1
                zr = ("-5", "lp") if nm == "KVP1" else ("Lc-lp", "Lc+5")
                H(nm + " pin %d" % k, sub("Fixture:" + nm, cyl("%sH%d" % (nm, k), "Cut", "Vacuum", "z", "fd/2",
                                                                   ("-5", "0") if nm == "KVP1" else ("Lc", "Lc+5"), sx, sy),
                                          "%sH%d" % (nm, k)) + "\n" +
                  cyl("%sPin%d" % (nm, k), "Fixture", "Steel", "z", "2.24", zr, sx, sy))
    H("base plate", brick("Base", "Fixture", "AlSi10Mg", ("-40", "40"), ("-35", "-29"), ("-70", "Lc+100")))
    H("KVP1 bracket", brick("Bracket1", "Fixture", "AlSi10Mg", ("-13", "13"), ("-29", "-9"), ("-42", "-10")))
    H("rail", brick("Rail", "Fixture", "Steel", ("-8", "8"), ("-29", "-25"), ("Lc+2", "Lc+80")))
    H("carriage", brick("Carriage", "Fixture", "AlSi10Mg", ("-15", "15"), ("-25", "-9"), ("Lc+12", "Lc+42")))
    H("spring plate", cyl("PushPlate", "Fixture", "Steel", "z", "10", ("Lc+45", "Lc+47"), "0", "0"))
    H("disc springs", cyl("Springs", "Fixture", "Steel", "z", "8", ("Lc+47", "Lc+55"), "0", "0", ri="4.1"))
    H("plunger", cyl("Plunger", "Fixture", "Steel", "z", "4", ("Lc+47", "Lc+78"), "0", "0"))
    H("toggle clamp body", brick("Clamp", "Fixture", "Steel", ("-12", "12"), ("-29", "8"), ("Lc+78", "Lc+96")))
    H("clamp stand", brick("ClampStand", "Fixture", "AlSi10Mg", ("-12", "12"), ("-29", "-12"), ("Lc+76", "Lc+98")) +
      '\nSolid.Add "Fixture:Clamp", "Fixture:ClampStand"')
    H("clamp lever", brick("Lever", "Fixture", "Steel", ("-3", "3"), ("8", "45"), ("Lc+86", "Lc+92")))


def main():
    for p in (PRJ, PRJ.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        prj = de.new_mws()
        prj.save(str(PRJ), allow_overwrite=True)
        V = lambda c, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
        V("\n".join('  StoreParameter "%s", "%s"' % (n, v) for n, v, _ in PAR))
        H = prj.model3d.add_to_history
        H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
        for nm, col, sig in (("AlSi10Mg", "0.75, 0.77, 0.8", "2e7"), ("Steel", "0.45, 0.45, 0.5", "1.4e6"),
                             ("NdFeB", "0.3, 0.3, 0.35", "6.7e5"), ("Brass", "0.85, 0.7, 0.35", "1.5e7")):
            r, g, b_ = col.split(", ")
            H("material " + nm, 'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.Type "Lossy metal"\n'
                                '.Mu "1"\n.Sigma "%s"\n.Colour "%s", "%s", "%s"\n.Create\nEnd With' % (nm, sig, r, g, b_))
        H("material PLA", 'With Material\n.Reset\n.Name "PLA"\n.Folder ""\n.Type "Normal"\n.Epsilon "2.7"\n'
                          '.Mu "1"\n.Colour "0.95", "0.55", "0.15"\n.Create\nEnd With')
        cassette(H)
        V('  RebuildOnParametricChange False, False\n'
          '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
          '  Print #h, "shapes=" & Solid.GetNumberOfShapes\n'
          '  Print #h, "HalfA=" & Solid.GetVolume("Cell:HalfA")\n'
          '  Print #h, "HalfB=" & Solid.GetVolume("Cell:HalfB")\n'
          '  Close #h' % LOG, 1800)
        for st in (STEP_C, STEP_F):
            if st.exists():
                st.unlink()
        V('  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n  End With' % STEP_C, 900)
        fixture(H)
        V('  RebuildOnParametricChange False, False\n'
          '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Append As #h\n'
          '  Print #h, "shapes_with_fixture=" & Solid.GetNumberOfShapes\n  Close #h' % LOG, 1800)
        V('  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n  End With' % STEP_F, 900)
        prj.save()
    finally:
        de.close()
    print(LOG.read_text(encoding="cp1251", errors="replace").strip())
    for st in (STEP_C, STEP_F):
        print("STEP:", st, "%.0f КБ" % (st.stat().st_size / 1024) if st.exists() else "НЕ СОЗДАН")


if __name__ == "__main__":
    main()
