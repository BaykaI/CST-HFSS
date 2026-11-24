# -*- coding: utf-8 -*-
"""Выгрузка 3D-моделей варианта элемента: ячейка (элемент) и вся решётка 473 элемента.
  export_3d.py <metrics.json|best.json> <папка> [cell] [array]
Для каждой модели: проект CST (.cst), STEP всех тел (.stp), STL по телам (папка stl_*), картинки (img_*).
Расчётные части (воздух над ячейкой, порты, граничные условия) в STEP не попадают: воздух удаляется,
порты и границы не являются телами. Решатель не запускается."""
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import arr  # noqa: E402
import cell  # noqa: E402

src, out = sys.argv[1], Path(sys.argv[2])
what = set(sys.argv[3:]) or {"cell", "array"}
js = json.load(open(src, encoding="utf-8"))
P = dict(cell.DEFAULT)
P.update(js.get("params") or js.get("P") or js)
P.update(theta=0.0, phi=0.0)
out.mkdir(parents=True, exist_ok=True)
log = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)


def vba(prj, code, timeout=3600):
    prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=timeout)


def shapes(prj, d):
    f = d / "_shapes.txt"
    vba(prj, 'Dim h As Integer, i As Long\nh = FreeFile\nOpen "%s" For Output As #h\n'
             'For i = 0 To Solid.GetNumberOfShapes - 1\n'
             '  Print #h, Solid.GetNameOfShapeFromIndex(i) & "|" & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n'
             'Next i\nClose #h' % f, 600)
    rows = [l.split("|") for l in f.read_text(encoding="cp1251", errors="replace").splitlines() if "|" in l]
    f.unlink()
    return [(n, float(v.replace(",", "."))) for n, v in rows]


def export(prj, d, base):
    vba(prj, 'With STEP\n.Reset\n.FileName "%s"\n.WriteAll\nEnd With' % (d / (base + ".stp")), 3600)
    sd = d / ("stl_" + base)
    sd.mkdir(exist_ok=True)
    sh = shapes(prj, d)
    for n, v in sh:
        comp, nm = n.rsplit(":", 1)
        fn = sd / (n.replace(":", "__").replace("/", "_") + ".stl")
        try:
            vba(prj, 'With STL\n.Reset\n.FileName "%s"\n.Component "%s"\n.Name "%s"\n.ScaleToUnit True\n.Write\nEnd With'
                % (fn, comp, nm), 1200)
        except Exception as e:
            log("  STL не записан:", n, repr(e)[:120])
    return sh


def pictures(prj, d, base, views):
    img = d / ("img_" + base)
    img.mkdir(exist_ok=True)
    for view, nm, cut in views:
        cp = ('Plot.CutPlaneNormal "%s"\nPlot.CutPlaneRatio 0.5\nPlot.AbovePlaneMode "hide"\nPlot.ShowCutPlane True\n'
              'Plot.RestoreView "Right"\n' % cut) if cut else 'Plot.ShowCutPlane False\nPlot.RestoreView "%s"\n' % view
        try:
            vba(prj, 'SelectTreeItem "Components"\nPlot.DrawBox False\nPlot.WireFrame False\n%s'
                     'Plot.ZoomToStructure\nPlot.Update\nPlot.ExportImage "%s", 2000, 1400\nPlot.ShowCutPlane False'
                % (cp, img / (nm + ".png")), 900)
        except Exception as e:
            log("  картинка", nm, repr(e)[:120])


de = cell.start_de(clean=False)
summary = {"src": str(src), "P": P}

if "cell" in what:
    d = out / "element"
    d.mkdir(exist_ok=True)
    t0 = time.time()
    prj = de.new_mws()
    prj.save(str(d / "element.cst"), allow_overwrite=True)
    z = cell.build(prj, P, "fd")
    # только физические тела: воздух над ячейкой и воздух вокруг шайбы удаляются; нижняя земля резонатора L5
    # (в расчёте это граничное условие electric) добавляется листом меди
    PL, PDY = cell.lattice_xy(P)
    vba(prj, 'On Error Resume Next\nComponent.Delete "air"\nSolid.Delete "stack:SpacerBg"')
    prj.model3d.add_to_history("L5 ground for export", cell._brick("L5", "metal", "PEC", -PL / 2, PL / 2, -PDY / 2, PDY / 2,
                                                                      P["zL5"] - P["tcu"], P["zL5"]))
    prj.save()
    sh = export(prj, d, "element")
    pictures(prj, d, "element", [("Perspective", "perspective", None), ("Front", "top", None), ("Front", "cut_x", "x"),
                                 ("Front", "cut_y", "y")])
    prj.save()
    prj.close()
    summary["element"] = dict(z=z, shapes=sh, minutes=(time.time() - t0) / 60)
    log("элемент: %d тел, %.1f мин" % (len(sh), (time.time() - t0) / 60))

if "array" in what:
    d = out / "array"
    d.mkdir(exist_ok=True)
    t0 = time.time()
    pts = arr.lattice("all")
    A = dict(sel="all", sheet=1, fmin=10.0, fmax=15.5, ff=[], margin=3.0, pstep=4.0, gnpt=8)
    prj = de.new_mws()
    prj.save(str(d / "array.cst"), allow_overwrite=True)
    info = arr.build(prj, P, pts, A)
    vba(prj, 'On Error Resume Next\nSolid.Delete "stack:SpacerBg"')       # воздух вокруг шайб не физическое тело
    prj.save()
    log("решётка построена: %d элементов, %.1f мин" % (len(pts), (time.time() - t0) / 60))
    sh = export(prj, d, "array")
    pictures(prj, d, "array", [("Perspective", "perspective", None), ("Front", "top", None)])
    prj.save()
    prj.close()
    summary["array"] = dict(n=len(pts), info=info, shapes=sh, minutes=(time.time() - t0) / 60)
    log("решётка: %d тел, %.1f мин" % (len(sh), (time.time() - t0) / 60))

(out / "export_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
log("готово")
