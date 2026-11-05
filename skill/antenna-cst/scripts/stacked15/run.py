# -*- coding: utf-8 -*-
"""Пересчёт проекта «Stacked Patch 1,5» (копия в work): мониторы ДН по полосам, S11, КУ, эллиптичность."""
import sys, os, time, json, glob
sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries")
import numpy as np
import cst.interface as ci
P = r"C:\WORK\stacked15\work\Stacked Patch 1,5.cst"
FF = [2.62, 2.67, 2.72, 4.9, 4.95, 5.0, 5.05, 5.1, 5.15, 5.2]
for f in glob.glob(r"C:\WORK\stacked15\work\**\*.lok", recursive=True): os.remove(f)
de = ci.DesignEnvironment.new(); print("pid", de.pid(), flush=True)
try:
    prj = de.open_project(P); m = prj.model3d
    for f in FF:
        n = "ffw%d" % round(f * 1000)
        m.add_to_history("define farfield monitor: " + n,
            'With Monitor\n .Reset\n .Name "%s"\n .Domain "Frequency"\n .FieldType "Farfield"\n .MonitorValue "%g"\n'
            ' .ExportFarfieldSource "False"\n .UseSubvolume "False"\n .Create\nEnd With' % (n, f))
    t0 = time.time(); m.run_solver(); print("решатель %.0f с" % (time.time() - t0), flush=True)
    out = {}
    for f in FF:
        n = "ffw%d" % round(f * 1000); fn = r"C:\WORK\stacked15\ff_%s.txt" % n
        pts = [(0, 0)] + [(t, p) for p in (0, 90, 180, 270) for t in range(2, 181, 2)]
        add = "\n".join('FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, p, f) for t, p in pts)
        code = ('Sub Main()\nSelectTreeItem "Farfields\%s [1]"\nFarfieldPlot.Reset\nFarfieldPlot.SetPlotMode "realized gain"\n'
                'FarfieldPlot.SetScaleLinear True\nFarfieldPlot.SetAxesType "user"\n'
                'FarfieldPlot.Phistart "1", "0", "0"\nFarfieldPlot.Thetastart "0", "0", "1"\nFarfieldPlot.Plot\n%s\n'
                'FarfieldPlot.CalculateList ""\nDim l, r, h As Integer, i As Long\n'
                'l = FarfieldPlot.GetList("Spherical circular left abs")\nr = FarfieldPlot.GetList("Spherical circular right abs")\n'
                'h = FreeFile\nOpen "%s" For Output As #h\nPrint #h, FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency\n'
                'For i = 0 To UBound(l)\nPrint #h, l(i) & " " & r(i)\nNext i\nClose #h\nEnd Sub\n') % (n, add, fn)
        prj.schematic.execute_vba_code(code, timeout=900)
        L = [ln.replace(",", ".").split() for ln in open(fn)]
        eff = list(map(float, L[0])); a = np.array([[float(x) for x in r] for r in L[1:]])
        out[f] = dict(pts=pts, L=a[:, 0].tolist(), R=a[:, 1].tolist(), rad=eff[0], tot=eff[1])
    json.dump(out, open(r"C:\WORK\stacked15\ff.json", "w"))
    prj.save(); prj.close()
finally:
    de.close()
print("ГОТОВО", flush=True)
