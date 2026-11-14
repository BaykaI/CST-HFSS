# -*- coding: utf-8 -*-
"""Разбор исходной модели в своей копии: тела, материалы, габариты, объёмы (для сверки геометрии меди)."""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L

p = L.copy_src("inspect")
de = L.start_de()
try:
    prj = de.open_project(str(p))
    fn = p.parent / "info.txt"
    L.vba(prj, L.info_vba(fn), 300)
    inf = L.read_info(fn)
    print("тел:", inf["n_shapes"], "параметров:", inf["n_params"])
    for n, s in inf["shapes"].items():
        print("%-22s %-12s bb=%s vol=%.5f" % (n, s["mat"], " ".join("%.4f" % v for v in s["bb"]), s["vol"]))
    L.save_json(p.parent / "info.json", inf)
    fn2 = p.parent / "misc.txt"
    L.vba(prj, '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
               '  Print #h, "fmin=" & Solver.GetFmin & " fmax=" & Solver.GetFmax\n'
               '  Mesh.Update\n  Print #h, "cells=" & Mesh.GetNumberOfMeshCells\n'
               '  Close #h' % fn2, 900)
    print(fn2.read_text(errors="replace"))
    prj.close()
finally:
    de.close()
