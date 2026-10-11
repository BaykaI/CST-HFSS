# -*- coding: utf-8 -*-
"""Снимки модели из CST: вид в перспективе и разрезы.

  snap.py <проект.cst> <префикс_png> [cut]
"""
import sys
import time
from pathlib import Path

import cst.interface as ci

prj_path, pref = sys.argv[1], sys.argv[2]
cut = "cut" in sys.argv[3:]
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
prj = de.open_project(prj_path)
V = lambda code, t=600: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
if "noair" in sys.argv[3:]:        # только на копии - блок воздуха заслоняет модель
    V('  On Error Resume Next\n  Solid.Delete "Air:Air"')
V('  SelectTreeItem("Components")\n  Plot.DrawBox False\n  Plot.SetGradientBackground True\n'
  '  Plot.ShowTextbox False\n  Plot.WireFrame False')
shots = [("persp", 'Plot.RestoreView "Perspective"\nPlot.Rotate "down"\nPlot.Rotate "down"'),
         ("top", 'Plot.RestoreView "Top"')]
if cut:
    shots.append(("cut", 'Plot.RestoreView "Front"\nPlot.CutPlaneNormal "y"\nPlot.CutPlaneRatio 0.5\n'
                         'Plot.ShowCutPlane True\nPlot.AbovePlaneMode "hide"'))
for name, view in shots:
    V('  %s\n  Plot.ZoomToStructure\n  Plot.Update\n  Plot.ExportImage "%s_%s.png", 1400, 1000' % (
        view.replace("\n", "\n  "), pref, name))
    time.sleep(1)
de.close()
for name, _ in shots:
    p = Path("%s_%s.png" % (pref, name))
    print(p, p.exists() and p.stat().st_size)
