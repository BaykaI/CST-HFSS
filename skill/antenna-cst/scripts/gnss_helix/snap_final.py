# -*- coding: utf-8 -*-
"""Снимки итоговой модели CST: общий вид и разрез y = 0 (виден провод под обтекателем). CST-питон: python snap_final.py <tag>"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\gnss_helix")
import glib  # noqa: E402

tag = sys.argv[1]
d = glib.RUNS / tag
prj_path = d / ("gnss_%s.cst" % tag)
for lok in d.rglob("*.lok"):
    try:
        lok.unlink()
    except Exception:
        pass
de = glib.start_de()
prj = de.open_project(str(prj_path))
NL = chr(10)
shots = [("snap_3d.png", ['Plot.RestoreView "Perspective"', "Plot.ZoomToStructure"]),
         ("snap_cut.png", ['Plot.RestoreView "Front"', 'Plot.CutPlaneNormal "y"', "Plot.CutPlaneRatio 0.5",
                           'Plot.AbovePlaneMode "hide"', "Plot.ShowCutPlane True", "Plot.ZoomToStructure"]),
         ("snap_cut3d.png", ['Plot.RestoreView "Perspective"', 'Plot.CutPlaneNormal "y"', "Plot.CutPlaneRatio 0.5",
                             'Plot.AbovePlaneMode "hide"', "Plot.ShowCutPlane True", "Plot.ZoomToStructure"])]
for fn, cmds in shots:
    code = ['Plot.DrawWorkplane "false"', "Plot.DrawBox False", "Plot.ShowCutPlane False"] + cmds + \
           ["Plot.Update", 'Plot.ExportImage "%s", 1400, 1100' % (d / fn), "Plot.ShowCutPlane False"]
    try:
        glib.V(prj, NL.join("  " + c for c in code), 600)
        print("ok", fn)
    except Exception as e:
        print("снимок %s: %r" % (fn, e))
prj.close()
de.close()
