# -*- coding: utf-8 -*-
"""Выгрузка диаграмм элементов в составе решётки (embedded patterns) из CST.

  export_ff.py <проект.cst> <N> [f=14.25]

Для каждого порта n: комплексные E_theta, E_phi (режим "efield") в точках:
  - полусфера: theta 0..90 шаг 2, phi 0..355 шаг 5;
  - главные сечения phi = 0/180 и 90/270, theta 0..90 шаг 1.
Плюс калибровка: реализованное усиление (лин.) и |E|^2 элемента 1 в зените ->
коэффициент перевода |sum a_n E_n|^2 / sum |a_n|^2 в реализованное усиление.
Результат: <проект>_ff.npz (theta, phi, Et[n, k], Ep[n, k], cal)."""
import sys
from pathlib import Path

import numpy as np
import cst.interface as ci

prj_path = Path(sys.argv[1])
N = int(sys.argv[2])
fq = float(sys.argv[3].split("=")[1]) if len(sys.argv) > 3 else 14.25
tmp = prj_path.with_name(prj_path.stem + "_ffexp%g" % fq)
tmp.mkdir(exist_ok=True)

pts = [(t, p) for t in range(0, 91, 2) for p in range(0, 360, 5)]
pts += [(t, p) for p in (0, 90, 180, 270) for t in range(0, 91, 1)]
th = np.array([a for a, _ in pts], float)
ph = np.array([b for _, b in pts], float)

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
prj = de.open_project(str(prj_path))
V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)

addpts = "\n".join('  FarfieldPlot.AddListEvaluationPoint %d, %d, 0, "spherical", "frequency", %g' % (t, p, fq)
                   for t, p in pts)
Et = np.zeros((N * N, len(pts)), complex)
Ep = np.zeros((N * N, len(pts)), complex)
for n in range(1, N * N + 1):
    fn = tmp / ("e%02d.txt" % n)
    V('  SelectTreeItem "Farfields\\farfield (f=%g) [%d]"\n'
      '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n%s\n'
      '  FarfieldPlot.CalculateList ""\n'
      '  Dim a, b, c, e, i As Long, h As Integer\n'
      '  a = FarfieldPlot.GetList("Spherical linear theta re")\n'
      '  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
      '  c = FarfieldPlot.GetList("Spherical linear phi re")\n'
      '  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
      '  h = FreeFile\n  Open "%s" For Output As #h\n'
      '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i)\n  Next i\n  Close #h'
      % (fq, n, addpts, fn))
    arr = np.array([[float(x.replace(",", ".")) for x in line.split()] for line in open(fn)])
    Et[n - 1] = arr[:, 0] + 1j * arr[:, 1]
    Ep[n - 1] = arr[:, 2] + 1j * arr[:, 3]
    if n % 8 == 0:
        print("выгружено %d из %d" % (n, N * N), flush=True)

# калибровка: реализованное усиление элемента 1 в зените (лин.) и |E|^2 там же
cf = tmp / "cal.txt"
V('  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n'
  '  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
  '  Dim g As Double, h As Integer\n'
  '  g = FarfieldPlot.CalculatePoint(0, 0, "spherical abs", "")\n'
  '  h = FreeFile\n  Open "%s" For Output As #h\n  Print #h, g\n  Close #h' % (fq, cf))
de.close()
g1 = float(open(cf).read().strip().replace(",", "."))
k0 = pts.index((0, 0))
e2 = abs(Et[0, k0]) ** 2 + abs(Ep[0, k0]) ** 2
cal = g1 / e2
np.savez(prj_path.with_name(prj_path.stem + ("_ff.npz" if abs(fq - 14.25) < 1e-6 else "_ff%g.npz" % fq)), theta=th, phi=ph, Et=Et, Ep=Ep, cal=cal, f=fq)
print("готово: калибровка %.4g (усиление элемента 1 в зените %.2f дБи)" % (cal, 10 * np.log10(g1)), flush=True)
