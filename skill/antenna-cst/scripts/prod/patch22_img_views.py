# -*- coding: utf-8 -*-
"""Картинки модели из рассчитанного проекта: перспектива, сверху (Front), снизу (Back) -> runs/<tag>/img/.
  img_views.py <tag>"""
import sys
sys.path.insert(0, r"C:\WORK\prod\patch22")
import p22lib as L

tag = sys.argv[1]
d = L.RUNS / tag / "img"; d.mkdir(parents=True, exist_ok=True)
de = L.start_de()
prj = de.open_project(str(L.RUNS / tag / (tag + ".cst")))
try:
    for view, nm in (("Perspective", "persp"), ("Front", "top"), ("Back", "bottom")):
        p = d / ("model_%s.png" % nm)
        L.V(prj, ' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n'
                 ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100' % (view, p), 600)
        print(nm, p.exists())
finally:
    prj.close(); de.close()
