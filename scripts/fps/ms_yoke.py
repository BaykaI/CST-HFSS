# -*- coding: utf-8 -*-
"""Магнитостатика защёлки фазовращателя Фарадея: остаточное состояние стержня (литиевый феррит,
прямоугольная петля, 4πMr = 2200 Гс, Hc ~ hc Э) в магнитной цепи из двух П-образных скоб
2300НМС1 по сторонам ±y. Скобы касаются стержня площадками длиной Lc на концах участка Фарадея
через зазор dg (металлизация + клей), моделируется слоем tg с μ = tg/dg.
Нелинейно: кривая размагничивания J(H) стержня и B(H) скоб. Без тока - состояние после
насыщающего импульса (рабочая точка на спинке петли).

  ms_yoke.py <метка> dg=0.01 Lc=4 hs=1.5 tb=1.5 wy=3.4 hc=1.5 yoke=1
Выход: out/<метка>_ms.json - Bz по сечениям стержня, средняя m = <Bz>/Br."""
import json
import os
import shutil
import sys
from pathlib import Path

import cst.interface as ci

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
P = dict(s=3.4, Lf=32.0, Lc=4.0, hs=1.5, tb=1.5, wy=3.4, dg=0.01, tg=0.1, hc=1.5, Br=0.22, yoke=1.0,
         air=12.0, lin=0.0, murec=1.5, Le=0.0, mue=10.0, yoke4=0.0)
P.update({k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:] if "=" in a)})
P["mug"] = P["tg"] / P["dg"] if P["dg"] > 0 else 2300.0
prj_path = W / "work" / (tag + "_ms.cst")
def extract(prj, V):
    """B и H в стержне на сетке 5x5 по сечениям z (ASCIIExport по файлу точек)."""
    zs = [0.5, 2.0, P["Lc"], 8.0, P["Lf"] / 2, P["Lf"] - 8.0, P["Lf"] - P["Lc"], P["Lf"] - 2.0, P["Lf"] - 0.5]
    pts = [(x, y, z) for z in zs for x in (-1.36, -0.68, 0, 0.68, 1.36) for y in (-1.36, -0.68, 0, 0.68, 1.36)]
    pf = W / "work" / (tag + "_pts.txt")
    pf.write_text("\n".join("%g %g %g" % p for p in pts) + "\n")
    res = {"params": P, "z": zs}
    for fld in ("B", "H"):
        of = W / "work" / ("%s_ms_%s.txt" % (tag, fld))
        if of.exists():
            of.unlink()
        V('  SelectTreeItem "2D/3D Results\\%s-Field [Ms]"\n  With ASCIIExport\n    .Reset\n    .FileName "%s"\n'
          '    .SetPointFile "%s"\n    .Execute\n  End With' % (fld, of, pf))
        rows = []
        for line in of.read_text(errors="ignore").splitlines():
            v = line.replace(",", ".").split()
            try:
                rows.append([float(q) for q in v])
            except ValueError:
                continue
        rows = [r for r in rows if len(r) >= 6]
        by = {}
        for r in rows:
            by.setdefault(min(zs, key=lambda q: abs(q - r[2])), []).append(r[5])
        res[fld + "z_mean"] = [sum(by[z]) / len(by[z]) if z in by else None for z in zs]
        res[fld + "z_min"] = [min(by[z]) if z in by else None for z in zs]
    (W / "out" / (tag + "_ms.json")).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(tag, "m=Bz/Br:", " ".join("%.3f" % (b / P["Br"]) for b in res["Bz_mean"]))
    print(tag, "Hz, Э  :", " ".join("%.2f" % (h / 79.577) for h in res["Hz_mean"]))


if len(sys.argv) > 2 and sys.argv[2] == "extract":
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        prj = de.open_project(str(prj_path))
        V = lambda c, t=3600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
        extract(prj, V)
    finally:
        de.close()
    sys.exit()
for p in (prj_path, prj_path.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()

# кривая размагничивания стержня J(H), H в А/м (1 Э = 79.577 А/м); прямоугольная петля
hc = P["hc"] * 79.577
Br = P["Br"]
JH = [(-1.25 * hc, 0.0), (-1.1 * hc, 0.15 * Br), (-1.0 * hc, 0.45 * Br), (-0.9 * hc, 0.75 * Br),
      (-0.75 * hc, 0.92 * Br), (-0.5 * hc, 0.975 * Br), (-0.25 * hc, 0.993 * Br), (0.0, Br)]
# 2300НМС1 (25 °C): μнач ~2300, Bs ~0.47 Т
BH = [(0, 0), (5, 0.0145), (10, 0.029), (20, 0.058), (40, 0.115), (60, 0.17), (80, 0.22), (100, 0.26),
      (150, 0.32), (200, 0.355), (300, 0.395), (500, 0.43), (1000, 0.465), (2000, 0.485), (5000, 0.505),
      (20000, 0.53)]


def mat_hard(name):
    pts = "\n".join(' .AddNonlinearCurveValue "%g", "%g"' % (h, j) for h, j in JH)
    return ('With Material\n .Reset\n .Name "%s"\n .FrqType "all"\n .Type "Normal"\n'
            ' .MaterialUnit "Geometry", "mm"\n .Epsilon "15"\n .Mu "1"\n .NonlinearMeasurementError "1e-3"\n'
            ' .ResetHBList\n .SetNonlinearCurveType "Hard-Magnetic-JH"\n%s\n .GenerateNonlinearCurve\n'
            ' .Colour "0.55", "0.25", "0.25"\n .Create\nEnd With' % (name, pts))


def mat_soft(name):
    pts = "\n".join(' .AddHBValue "%g", "%g"' % hb for hb in BH)
    return ('With Material\n .Reset\n .Name "%s"\n .FrqType "all"\n .Type "Nonlinear"\n'
            ' .SetMaterialUnit "Hz", "mm"\n .Mue "2300"\n .NonlinearMeasurementError "1e-2"\n .Kappa "0"\n'
            ' .ResetHBList\n%s\n .Colour "0.3", "0.3", "0.3"\n .Create\nEnd With' % (name, pts))


def mat_lin(name, mu, col="0.8"):
    return ('With Material\n .Reset\n .Name "%s"\n .FrqType "all"\n .Type "Normal"\n .Epsilon "1"\n'
            ' .Mu "%s"\n .Colour "%s", "0.7", "0.3"\n .Create\nEnd With' % (name, mu, col))


def brick(name, mat, x1, x2, y1, y2, z1, z2):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "MS"\n.Material "%s"\n.Xrange "%s", "%s"\n'
            '.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n' % (name, mat, x1, x2, y1, y2, z1, z2))


de = ci.DesignEnvironment()
import atexit
atexit.register(lambda: de.close() if de.is_connected() else None)
de.set_quiet_mode(True)
prj = de.new_ems()
prj.save(str(prj_path), allow_overwrite=True)
V = lambda c, t=3600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in P.items()))
H = prj.model3d.add_to_history
H("solver type", 'ChangeSolverType "LF MStatic"')
H("units", 'With Units\n.Geometry "mm"\n.Frequency "Hz"\n.Time "s"\n.Current "A"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n'
                '.XminSpace "air"\n.XmaxSpace "air"\n.YminSpace "air"\n.YmaxSpace "air"\n'
                '.ZminSpace "air"\n.ZmaxSpace "air"\nEnd With')
H("materials", (mat_lin("LiF", "murec") if P["lin"] else mat_hard("LiF")) + "\n" + mat_soft("M2300") + "\n" + mat_lin("gapmat", "mug"))
H("rod", brick("rod", "LiF", "-s/2", "s/2", "-s/2", "s/2", "0", "Lf"))
H("magnet", 'With Magnet\n.Reset\n.Name "Mrod"\n.SetMagnetType "Constant"\n.MagDir "0", "0", "1"\n' +
            ('.Remanence "Br"\n' if P["lin"] else '') + '.InverseDir "False"\n.Face "MS:rod", "1"\n.Transformable "True"\n.Create\nEnd With')
if P.get("Le", 0) > 0:
    # продолжение стержня за участком Фарадея (пластины, буферы): размагниченный феррит, μ = mue
    H("rod ext", mat_lin("ext", "mue", "0.6") + "\n" +
      brick("extA", "ext", "-s/2", "s/2", "-s/2", "s/2", "-Le", "0") +
      brick("extB", "ext", "-s/2", "s/2", "-s/2", "s/2", "Lf", "Lf+Le"))
if P["yoke"] > 0:
    g = ""
    sides = [("y", 1, "p"), ("y", -1, "n")] + ([("x", 1, "xp"), ("x", -1, "xn")] if P.get("yoke4", 0) else [])
    for ax, sg, nm in sides:
        y0 = "s/2" if sg > 0 else "-s/2"
        f = lambda e: "(%s)+(%d)*(%s)" % (y0, sg, e)
        yr = lambda a, b: (f(a), f(b)) if sg > 0 else (f(b), f(a))
        # поперечные диапазоны: вдоль стенки (ширина wy) и от стенки наружу
        tr = lambda a, b: (("-wy/2", "wy/2") + yr(a, b)) if ax == "y" else (yr(a, b) + ("-wy/2", "wy/2"))
        for end, (z1, z2) in (("a", ("0", "Lc")), ("b", ("Lf-Lc", "Lf"))):
            g += brick("gap%s%s" % (nm, end), "gapmat", *tr("0", "tg"), z1, z2)
            g += brick("leg%s%s" % (nm, end), "M2300", *tr("tg", "tg+hs"), z1, z2)
        g += brick("bar%s" % nm, "M2300", *tr("tg+hs", "tg+hs+tb"), "0", "Lf")
    H("yokes", g)
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("air space", 'With Background\n.XminSpace "air"\n.XmaxSpace "air"\n.YminSpace "air"\n.YmaxSpace "air"\n'
               '.ZminSpace "air"\n.ZmaxSpace "air"\nEnd With')
V('  With MStaticSolver\n    .Reset\n    .Method "Tetrahedral Mesh"\n    .Accuracy "1e-6"\n'
  '    .TetSolverOrder "2"\n    .TetAdaption "True"\n    .TetAdaptionMinCycles "2"\n    .TetAdaptionMaxCycles "6"\n'
  '    .TetAdaptionAccuracy "0.01"\n    .UseMaxNumberOfThreads "True"\n  End With')
prj.save()
V("  MStaticSolver.Start", 7200)
prj.save()
extract(prj, V)

de.close()
