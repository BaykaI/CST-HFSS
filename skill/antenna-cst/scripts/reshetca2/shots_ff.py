# -*- coding: utf-8 -*-
"""Снимки 3D-ДН из CST для решений «широкий луч» (готовые результаты в work/v_*.cst): python shots_ff.py -> paper\\shots\\ff_<имя>.png"""
import os
import sys

sys.path.insert(0, r"C:\Program Files\CST Studio Suite 2026\Python")
import cst.interface as ci  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "paper", "shots")
MODELS = ["v_C3_uni", "v_C3_w4_both", "v_C3_w3_both", "v_B4_w3_both", "v_C1_w3_both"]
VBA = r'''Sub Main()
  On Error Resume Next
  Plot.DrawBox False
  Plot.DrawWorkplane False
  SelectTreeItem("Farfields\farfield (f=34) [arr]")
  With FarfieldPlot
    .Reset
    .Plottype "3d"
    .SetPlotMode "directivity"
    .SetScaleLinear False
    .SetLogRange 30
    .Plot
  End With
  Plot.RestoreView "Perspective"
  Plot.ZoomToStructure
  Plot.Update
  Plot.StoreImage "%s", 1400, 1100
End Sub
'''
for name in MODELS:
    cst = os.path.join(HERE, "work", name + ".cst")
    de = ci.DesignEnvironment.new()
    de.set_quiet_mode(True)
    prj = de.open_project(cst)
    f1 = os.path.join(OUT, "ff_" + name + ".png")
    prj.schematic.execute_vba_code(VBA % f1, timeout=600)
    prj.close()
    de.close()
    print(name, os.path.exists(f1), flush=True)
