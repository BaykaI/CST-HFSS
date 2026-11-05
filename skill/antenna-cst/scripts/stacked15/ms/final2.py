# -*- coding: utf-8 -*-
"""Итоговая точка: обычная сетка и мелкая сетка (проверка сходимости), ДН на 4,9/5,0/5,1/5,2/5,3 ГГц, КУ, КПД."""
import shutil
from ms2 import *
BEST = dict(Lp=12.229, c=4.523, ls=2.772, ws_=0.944, wF=2.583, wl=2.111, p=7.674, g=1.274, s=1.525)
SRC = D + r"\ms2.cst"
P = D + r"\final2.cst"
shutil.rmtree(D + r"\final2", ignore_errors=True)
shutil.copytree(D + r"\ms2", D + r"\final2", ignore=shutil.ignore_patterns("*.lok"))
shutil.copy(SRC, P)
pts = [(0, 0)] + [(t, p) for p in (0, 90, 180, 270) for t in range(2, 181, 2)]
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
res = {}
try:
    prj = de.open_project(P)
    r = run(prj, P, BEST)
    res["normal"] = dict(vmax=r["vmax"], arp=r["arp"], bands=bands(r))
    np.savez(D + r"\final2_normal.npz", f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"])
    print("обычная сетка:", line(r), {k: round(v, 2) for k, v in r["arp"].items()}, flush=True)
    prj.model3d.add_to_history("fine mesh", 'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%\n.Set "StepsPerWaveNear", "25"\n'
                                            '.Set "StepsPerWaveFar", "25"\n.Set "StepsPerBoxNear", "30"\n.Set "StepsPerBoxFar", "3"\nEnd With')
    r = run(prj, P, dict(BEST, t=0.0350001))           # новый набор параметров, чтобы CST не взял результат из кэша
    res["fine"] = dict(vmax=r["vmax"], arp=r["arp"], bands=bands(r))
    np.savez(D + r"\final2_fine.npz", f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"])
    print("мелкая сетка:", line(r), {k: round(v, 2) for k, v in r["arp"].items()}, flush=True)
    ff = {}
    for f in FF:
        n = "ff%d" % round(f * 1000)
        fn = D + r"\ff2_%s.txt" % n
        add = "\n".join('FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, p, f) for t, p in pts)
        code = ('Sub Main()\nSelectTreeItem "Farfields\\%s [1]"\nFarfieldPlot.Reset\nFarfieldPlot.SetPlotMode "realized gain"\n'
                'FarfieldPlot.SetScaleLinear True\nFarfieldPlot.SetAxesType "user"\nFarfieldPlot.Phistart "1", "0", "0"\n'
                'FarfieldPlot.Thetastart "0", "0", "1"\nFarfieldPlot.Plot\n%s\nFarfieldPlot.CalculateList ""\nDim l, r, h As Integer, i As Long\n'
                'l = FarfieldPlot.GetList("Spherical circular left abs")\nr = FarfieldPlot.GetList("Spherical circular right abs")\n'
                'h = FreeFile\nOpen "%s" For Output As #h\nPrint #h, FarfieldPlot.GetRadiationEfficiency & " " & FarfieldPlot.GetTotalEfficiency\n'
                'For i = 0 To UBound(l)\nPrint #h, l(i) & " " & r(i)\nNext i\nClose #h\nEnd Sub\n') % (n, add, fn)
        prj.schematic.execute_vba_code(code, timeout=900)
        L = [ln.replace(",", ".").split() for ln in open(fn)]
        eff = list(map(float, L[0]))
        a = np.array([[float(x) for x in q] for q in L[1:]])
        ff["%g" % f] = dict(pts=pts, L=a[:, 0].tolist(), R=a[:, 1].tolist(), rad=eff[0], tot=eff[1])
        g = a[0]
        print("%.1f ГГц: КУ на оси LHCP %.2f / RHCP %.2f дБи, КПД изл %.2f, полный %.2f" % (
            f, 10 * np.log10(max(g[0], 1e-9)), 10 * np.log10(max(g[1], 1e-9)), eff[0], eff[1]), flush=True)
    json.dump(ff, open(D + r"\ff_final2.json", "w"))
    json.dump(res, open(D + r"\final.json", "w"), ensure_ascii=False, indent=1)
finally:
    de.close()
print("ГОТОВО", flush=True)
