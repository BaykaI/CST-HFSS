# -*- coding: utf-8 -*-
import atexit, cst.interface as ci
from pathlib import Path
W = Path(r"C:\WORK\prod\viv24\check2\cst")
de = ci.DesignEnvironment(); de.set_quiet_mode(True); atexit.register(de.close)
prj = de.open_project(str(W / "prj" / "Vivaldi_2.4GHz_91x171.cst"))
names = ["Spherical theta", "Spherical phi", "Spherical theta re", "Spherical phi re", "Spherical Theta Abs", "Spherical  theta abs",
         "Spherical abs theta", "Abs Theta", "Abs Phi", "Ludwig3 horizontal abs", "Ludwig 3 horizontal abs", "Ludwig3 vertical abs",
         "Spherical linear copolar abs", "Spherical linear crosspolar abs", "Ludwig2ae azimuth abs", "Spherical Abs", "Point_T"]
fn = W / "ffnames.txt"
code = 'Sub Main()\n SelectTreeItem "Farfields\farfield (f=2.4) [1]"\n FarfieldPlot.Reset\n FarfieldPlot.SetAxesType "user"\n FarfieldPlot.Phistart "1.0", "0.0", "0.0"\n FarfieldPlot.Thetastart "0.0", "0.0", "1.0"\n FarfieldPlot.PolarizationVector "0.0", "1.0", "0.0"\n FarfieldPlot.SetCoordinateSystemType "spherical"\n FarfieldPlot.SetAutomaticCoordinateSystem "False"\n FarfieldPlot.SetPlotMode "realized gain"\n FarfieldPlot.Plot\n FarfieldPlot.AddListEvaluationPoint 90, 90, 0, "spherical", "frequency", 2.4\n FarfieldPlot.CalculateList ""\n Dim h As Integer, a\n h = FreeFile\n Open "%s" For Output As #h\n On Error Resume Next\n' % fn
for n in names:
    code += ' a = Empty\n Err.Clear\n a = FarfieldPlot.GetList("%s")\n If Err.Number = 0 Then\n  Print #h, "%s = " & a(0)\n Else\n  Print #h, "%s : err"\n End If\n' % (n, n, n)
code += ' Close #h\nEnd Sub\n'
prj.schematic.execute_vba_code(code, timeout=600)
print(fn.read_text(errors="replace"))
prj.close()
