# -*- coding: utf-8 -*-
"""Картинки модели CST: перспектива, вид сверху, крупно горло (блок полупрозрачный)."""
import sys
from pathlib import Path
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

tag = sys.argv[1]
d = V.ROOT / "runs" / tag
out = V.ROOT / "report" / "shots"
out.mkdir(parents=True, exist_ok=True)
for lk in d.rglob("*.lok"):
    lk.unlink()
de = V.start_de()
prj = de.open_project(str(d / (tag + ".cst")))
Vb = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=600)
for c in ('Material.ChangeTransparency "BLK", "55"', 'Material.ChangeColour "BLK", "1", "0.75", "0.2"',
          'Material.ChangeColour "PEC", "0.6", "0.65", "0.72"', 'Material.ChangeColour "PE", "0.95", "0.95", "0.95"'):
    try:
        Vb(" " + c)
    except Exception as e:
        print("пропуск:", c, repr(e)[:80])
shots = [("Perspective", "full_persp", None), ("Front", "full_top", None)]
for view, nm, _ in shots:
    try:
        Vb(' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n Plot.ZoomToStructure\n'
           ' Plot.Update\n Plot.ExportImage "%s", 1800, 1200' % (view, out / ("%s_%s.png" % (tag, nm))))
        print("готово", nm)
    except Exception as e:
        print("картинка", nm, repr(e)[:200])
# крупно: горло и узел ввода — масштаб и сдвиг вида
for view, nm, zoom in (("Front", "throat_top", 6.0), ("Perspective", "throat_persp", 5.0)):
    try:
        Vb(' SelectTreeItem "Components"\n Plot.RestoreView "%s"\n Plot.ZoomToStructure\n Plot.SetZoom %g\n'
           ' Plot.Update\n Plot.ExportImage "%s", 1800, 1200' % (view, zoom, out / ("%s_%s.png" % (tag, nm))))
        print("готово", nm)
    except Exception as e:
        print("картинка", nm, repr(e)[:200])
prj.close()
de.close()
