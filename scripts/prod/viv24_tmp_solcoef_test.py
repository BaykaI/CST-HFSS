# -*- coding: utf-8 -*-
"""Проверка: проект без файлов SolCoef*.scf - читаются ли S11 и дальнее поле."""
import atexit
import cst.interface as ci
import cst.results as cr

P = r"C:\WORK\prod\viv24\tmp\solcoef\Vivaldi_2.4GHz_91x171.cst"
m3 = cr.ProjectFile(P, allow_interactive=True).get_3d()
it = m3.get_result_item(r"1D Results\S-Parameters\S1,1", run_id=max(m3.get_run_ids(r"1D Results\S-Parameters\S1,1")))
print("S11 points", len(it.get_xdata()))
de = ci.DesignEnvironment(); de.set_quiet_mode(True); atexit.register(de.close)
prj = de.open_project(P)
fn = r"C:\WORK\prod\viv24\tmp\solcoef\ff.txt"
prj.schematic.execute_vba_code(
    'Sub Main()\n  SelectTreeItem "Farfields\\farfield (f=2.4) [1]"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
    '  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plot\n  FarfieldPlot.AddListEvaluationPoint 90, 90, 0, "spherical", "frequency", 2.4\n'
    '  FarfieldPlot.CalculateList ""\n  Dim a, h As Integer\n  a = FarfieldPlot.GetList("Spherical abs")\n'
    '  h = FreeFile\n  Open "%s" For Output As #h\n  Print #h, a(0)\n  Close #h\nEnd Sub\n' % fn, timeout=600)
print("ff 2.4 axis (lin):", open(fn).read().strip())
prj.close()
m3 = cr.ProjectFile(P, allow_interactive=True).get_3d()
print("после открытия/закрытия: S11", len(m3.get_result_item(r"1D Results\S-Parameters\S1,1", run_id=max(m3.get_run_ids(r"1D Results\S-Parameters\S1,1"))).get_xdata()))
