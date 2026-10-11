# -*- coding: utf-8 -*-
"""Проверка системы координат списка точек дальнего поля: явная установка осей (theta от +z, phi от +x)."""
import atexit
import cst.interface as ci

P = r"C:\WORK\prod\viv24\tmp\solcoef\Vivaldi_2.4GHz_91x171.cst"
de = ci.DesignEnvironment(); de.set_quiet_mode(True); atexit.register(de.close)
prj = de.open_project(P)
fn = r"C:\WORK\prod\viv24\tmp\solcoef\ff2.txt"
AX = ('  FarfieldPlot.SetAxesType "user"\n  FarfieldPlot.Phistart "1.0", "0.0", "0.0"\n  FarfieldPlot.Thetastart "0.0", "0.0", "1.0"\n'
      '  FarfieldPlot.PolarizationVector "0.0", "1.0", "0.0"\n  FarfieldPlot.SetCoordinateSystemType "spherical"\n'
      '  FarfieldPlot.SetAutomaticCoordinateSystem "False"\n')
pts = [(90, 90), (90, 270), (0, 0), (180, 0), (90, 0), (90, 180), (5, 95)]
body = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", 2.4' % p for p in pts)
prj.schematic.execute_vba_code(
    'Sub Main()\n  SelectTreeItem "Farfields\\farfield (f=2.4) [1]"\n  FarfieldPlot.Reset\n' + AX +
    '  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plot\n' + body +
    '\n  FarfieldPlot.CalculateList ""\n  Dim a, i As Long, h As Integer\n  a = FarfieldPlot.GetList("Spherical abs")\n'
    '  h = FreeFile\n  Open "%s" For Output As #h\n  For i = 0 To UBound(a)\n    Print #h, a(i)\n  Next i\n  Close #h\nEnd Sub\n' % fn, timeout=600)
import math
for p, s in zip(pts, open(fn).read().split()):
    v = float(s.replace(",", "."))
    print(p, "%.2f дБи" % (10 * math.log10(max(v, 1e-9))))
prj.close()
