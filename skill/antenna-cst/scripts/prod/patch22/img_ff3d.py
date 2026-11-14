# -*- coding: utf-8 -*-
"""3D ДН (реализованное усиление) на 2,2/2,55/2,9 ГГц, вид сбоку (ось z вверх, вид "Bottom" CST) -> runs/<tag>/img/ff3d_*.png
  img_ff3d.py <tag>"""
import sys
sys.path.insert(0, r"C:\WORK\prod\patch22")
import p22lib as L

tag = sys.argv[1]
d = L.RUNS / tag / "img"; d.mkdir(parents=True, exist_ok=True)
de = L.start_de()
prj = de.open_project(str(L.RUNS / tag / (tag + ".cst")))
try:
    for fr in L.FF_FREQS:
        p = d / ("ff3d_%.3f.png" % fr)
        L.V(prj, '  SelectTreeItem "Components"\n  Plot.RestoreView "Bottom"\n  Plot.ZoomToStructure\n'
                 '  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n  FarfieldPlot.Plottype "3D"\n'
                 '  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear False\n  FarfieldPlot.Plot\n'
                 '  Plot.RestoreView "Bottom"\n  Plot.Update\n  Plot.ExportImage "%s", 1400, 1100' % (fr, p), 600)
        print(fr, p.exists())
finally:
    prj.close(); de.close()
