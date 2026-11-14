# -*- coding: utf-8 -*-
"""Проверка знака круговой поляризации: круговые компоненты CST (Spherical circular left/right) на оси
против моей формулы batch.ellip. python cpcheck.py <tag>"""
import json
import sys

import cst.interface

import batch

tag = sys.argv[1]
root = r"C:\WORK\valknut\runs\%s" % tag
o = json.load(open(root + r"\res.json", encoding="utf-8"))
print("моя формула:", batch.ellip(o), flush=True)
de = cst.interface.DesignEnvironment.new()
try:
    prj = de.open_project(root + "\\%s.cst" % tag)
    for fk in sorted(o["ff"], key=float):
        f = float(fk)
        n = "ff%d" % round(f * 1000)
        fn = root + r"\cp_%s.txt" % n
        code = ('Sub Main()\nSelectTreeItem "Farfields\\%s [1]"\n' % n +
                'FarfieldPlot.Reset\nFarfieldPlot.SetPlotMode "realized gain"\nFarfieldPlot.SetScaleLinear True\n'
                'FarfieldPlot.Plot\nFarfieldPlot.AddListEvaluationPoint 0, 0, 0, "spherical", "frequency", %g\n' % f +
                'FarfieldPlot.CalculateList ""\nDim l, r, h As Integer\n'
                'l = FarfieldPlot.GetList("Spherical circular left abs")\nr = FarfieldPlot.GetList("Spherical circular right abs")\n'
                'h = FreeFile\nOpen "%s" For Output As #h\nPrint #h, l(0) & " " & r(0)\nClose #h\nEnd Sub\n' % fn)
        try:
            prj.schematic.execute_vba_code(code, timeout=600)
            L, R = [float(x.replace(",", ".")) for x in open(fn).read().split()]
            print("%s ГГц CST: левая %.4g, правая %.4g -> %s, коэф. эллипт. %.2f" % (
                fk, L, R, "ПРАВАЯ" if R > L else "ЛЕВАЯ", abs(R ** .5 - L ** .5) / (R ** .5 + L ** .5)), flush=True)
        except Exception as e:  # noqa: BLE001
            print(fk, "ошибка", e, flush=True)
finally:
    de.close()
