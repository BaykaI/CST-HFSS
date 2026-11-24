# -*- coding: utf-8 -*-
"""Снимки окна CST для презентации: элемент и вся решётка Starlink Mini (вариант export_3d\\o9_036).
  shots.py element|array
Работает на КОПИИ проекта в shots\\, решатель не запускается. Цвета материалов задаются для наглядности,
расчётный объём воздуха и порты из копии убираются, слои снимаются по очереди."""
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

ROOT = Path(r"C:\WORK\starlink_mini\cst")
SRC = ROOT / "export_3d" / "o9_036"
OUT = ROOT / "shots"
OUT.mkdir(exist_ok=True)
what = sys.argv[1]
log = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)


def mat(name, r, g, b, tr):
    return ('With Material\n.Name "%s"\n.Colour "%g", "%g", "%g"\n.Transparency "%d"\n.ChangeColour\nEnd With\n'
            % (name, r, g, b, tr))


def colors(tb, ts, tf, th, tr):
    return ('On Error Resume Next\n' + mat("PEC", 0.83, 0.55, 0.20, 0) + mat("Board", 0.13, 0.45, 0.27, tb)
            + mat("Spacer", 0.22, 0.22, 0.25, ts) + mat("Film", 0.9, 0.9, 0.95, tf)
            + mat("Honey", 0.96, 0.90, 0.66, th) + mat("Radome", 0.75, 0.82, 0.90, tr)
            + 'Plot.DrawWorkplane "False"\nPlot.DrawBox False\nPlot.WireFrame False\n'
              'Plot.SetGradientBackground False\nPlot.SetBackgroundcolor "1", "1", "1"\n')


def vba(prj, code, timeout=1800):
    prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=timeout)


def shot(prj, name, view, w=2100, h=1400, wait=1.5):
    f = OUT / (name + ".png")
    tmp = OUT / "_warm.png"
    vba(prj, 'On Error Resume Next\nSelectTreeItem "Components"\n%s\nPlot.ZoomToStructure\nPlot.Update\n'
             'Plot.ExportImage "%s", 300, 200' % (view, tmp))
    time.sleep(wait)
    vba(prj, 'On Error Resume Next\nPlot.Update\nPlot.ExportImage "%s", %d, %d' % (f, w, h))
    log("  ", f.name, f.exists() and f.stat().st_size)


def rot(steps):
    """Повороты от вида Front (x вправо, y вверх, z на зрителя)."""
    s = 'Plot.RestoreView "Front"\n'
    for d, a in steps:
        s += 'Plot.RotationAngle %g\nPlot.Rotate "%s"\n' % (a, d)
    return s


def delete(prj, *names, timeout=1800):
    vba(prj, 'On Error Resume Next\n' + "\n".join('Solid.Delete "%s"' % x for x in names), timeout)


V = rot([("CounterClockwise", 30), ("Up", 62)])
V2 = rot([("CounterClockwise", 30), ("Up", 40)])
TOP = 'Plot.RestoreView "Front"\n'
if what in ("element", "array"):
    de = cell.start_de(clean=False)
if what == "element":
    dst = OUT / "element_view.cst"
    shutil.copy2(SRC / "element" / "element.cst", dst)
    prj = de.open_project(str(dst))
    vba(prj, 'On Error Resume Next\nComponent.Delete "air"\nSolid.Delete "stack:SpacerBg"\n'
             'Port.Delete "1"\nPort.Delete "2"\nPort.Delete "3"\nPort.Delete "4"')
    vba(prj, colors(35, 0, 95, 92, 80))
    shot(prj, "element_1_общий_вид", V)
    delete(prj, "stack:Radome", "stack:HC2", "stack:HC1", "stack:Film1", "stack:Film2")
    shot(prj, "element_2_без_обтекателя_и_сот", V)
    shot(prj, "element_3_сверху", TOP)
    delete(prj, "metal:Patch2")
    shot(prj, "element_4_нижний_патч_и_сетка", V)
    delete(prj, "metal:Patch1", "metal:Grid", "stack:Spacer")
    shot(prj, "element_5_земля_со_щелями", V)
    delete(prj, "metal:L1")
    vba(prj, colors(70, 0, 95, 92, 80))
    shot(prj, "element_6_линии_и_забор", V2)
    shot(prj, "element_7_линии_сверху", TOP)
    prj.close()
elif what == "array":
    dst = OUT / "array_view.cst"
    shutil.copy2(SRC / "array" / "array.cst", dst)
    prj = de.open_project(str(dst))
    delete(prj, "stack:SpacerBg", "stack:Radome", "stack:HC1", "stack:HC2", "stack:Film1", "stack:Film2", timeout=3600)
    vba(prj, 'On Error Resume Next\nDim i As Long\nFor i = 1 To 1892\nPort.Delete CStr(i)\nNext i', 3600)
    log("порты удалены")
    prj.save()
    prj.close()
    prj = de.open_project(str(dst))
    vba(prj, 'On Error Resume Next\nPlot.WireFrame True\nPlot.Update')
    vba(prj, 'On Error Resume Next\nPlot.WireFrame False\nPlot.Update')
    vba(prj, colors(0, 0, 95, 92, 80))
    shot(prj, "array_1_общий_вид", V, 2400, 1600, wait=40)
    shot(prj, "array_3_полого", rot([("CounterClockwise", 25), ("Up", 72)]), 2400, 1400, wait=40)
    shot(prj, "array_2_сверху", TOP, 2400, 1900, wait=40)
    prj.close()
if what in ("element", "array"):
    de.close()
    log("готово")
