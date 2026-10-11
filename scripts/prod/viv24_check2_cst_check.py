# -*- coding: utf-8 -*-
"""Независимая проверка 02_CST пакета в СВОЁМ DE (CST 2026):
 1) копия проекта пакета открывается, есть S11 и ДН (дальнее поле считается из сохранённых результатов, без SolCoef);
    тела (габариты/объём/материал), порт, мониторы; поляризация на оси.
 2) макрос .bas пакета в ПУСТОМ проекте, сохранённом в папке ...\\02_CST рядом с копией DXF пакета (относительный путь);
    сравнение тел с проектом.
  cst_check.py [папка_пакета]"""
import atexit
import re
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

PKG = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "ffonly" else Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Vivaldi_2.4GHz_91x171")
NAME = "Vivaldi_2.4GHz_91x171"
W = Path(r"C:\WORK\prod\viv24\check2\cst")
if W.exists():
    shutil.rmtree(W)
(W / "prj").mkdir(parents=True)
shutil.copy2(PKG / "02_CST" / (NAME + ".cst"), W / "prj" / (NAME + ".cst"))
shutil.copytree(PKG / "02_CST" / NAME, W / "prj" / NAME)
bdir = W / "bas" / "02_CST"
bdir.mkdir(parents=True)
shutil.copytree(PKG / "02_CST" / "DXF", bdir / "DXF")
BAS = PKG / "02_CST" / (NAME + "_build_CST2024.bas")

INFO = r'''Sub Main()
  Dim h As Integer, i As Long, n As Long, nm As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  h = FreeFile
  Open "%s" For Output As #h
  For i = 0 To GetNumberOfParameters - 1
    Print #h, "PAR " & GetParameterName(i) & " = " & GetParameterSValue(i)
  Next i
  n = Solid.GetNumberOfShapes
  Print #h, "SOLIDS " & n
  For i = 0 To n - 1
    nm = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape nm, x1, x2, y1, y2, z1, z2
    Print #h, "SOLID " & nm & " | " & Solid.GetMaterialNameForShape(nm) & " | " & Format(x1, "0.000") & " " & Format(x2, "0.000") & " " & Format(y1, "0.000") & " " & Format(y2, "0.000") & " " & Format(z1, "0.000") & " " & Format(z2, "0.000") & " | " & Format(Solid.GetVolume(nm), "0.0000")
  Next i
  Print #h, "F " & CStr(Solver.GetFmin) & " " & CStr(Solver.GetFmax) & " SOLVER " & GetSolverType() & " MONITORS " & Monitor.GetNumberOfMonitors
  Close #h
End Sub
'''


def solids(txt):
    out = {}
    for ln in txt.splitlines():
        if ln.startswith("SOLID "):
            p = [s.strip() for s in ln[6:].split("|")]
            out[p[0]] = (p[1], p[2].replace(",", "."), p[3].replace(",", "."))
    return out


de = ci.DesignEnvironment(); de.set_quiet_mode(True)
atexit.register(de.close)
print("DE pid", de.pid(), flush=True)
# ---------------- 1) проект пакета
prj = de.open_project(str(W / "prj" / (NAME + ".cst")))
V = lambda p, code, t=900: p.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
prj.schematic.execute_vba_code(INFO % (W / "info_prj.txt"), timeout=600)
info_prj = (W / "info_prj.txt").read_text(errors="replace")
print(info_prj.splitlines()[0:3], info_prj.splitlines()[-1], flush=True)
AX = ('  FarfieldPlot.SetAxesType "user"\n  FarfieldPlot.Phistart "1.0", "0.0", "0.0"\n'
      '  FarfieldPlot.Thetastart "0.0", "0.0", "1.0"\n  FarfieldPlot.PolarizationVector "0.0", "1.0", "0.0"\n'
      '  FarfieldPlot.SetCoordinateSystemType "spherical"\n  FarfieldPlot.SetAutomaticCoordinateSystem "False"\n')
for f in (1.4, 2.3, 2.4, 2.5, 3.4):
    fn = W / ("ff_%g.txt" % f)
    pts = [(90, 90), (90, 270), (90, 0), (0, 0), (90, 83)]
    body = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (t, p, f) for t, p in pts)
    code = ('  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n' % f) + AX + (
        '  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plot\n%s\n'
        '  FarfieldPlot.CalculateList ""\n  Dim a, b, c, i As Long, h As Integer\n  a = FarfieldPlot.GetList("Spherical abs")\n'
        '  On Error Resume Next\n  b = a\n  c = a\n  b = FarfieldPlot.GetList("Spherical linear copolar abs")\n  c = FarfieldPlot.GetList("Spherical linear crosspolar abs")\n'
        '  On Error GoTo 0\n'
        '  h = FreeFile\n  Open "%s" For Output As #h\n  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i)\n  Next i\n'
        '  Close #h' % (body, fn))
    try:
        V(prj, code)
        import math
        rows = fn.read_text(errors="replace").splitlines()
        vals = []
        for r in rows[:len(pts)]:
            a, b, c = [float(x.replace(",", ".")) for x in r.split()]
            vals.append("%.2f дБи (|Eθ|²:|Eφ|² = %.3g:%.3g)" % (10 * math.log10(max(a, 1e-12)), b, c))
        print("ДН %g ГГц: +y %s; -y %s; +x %s; +z %s; th90 ph83 %s" % (f, *vals), flush=True)
    except Exception as e:
        print("ДН %g: ОШИБКА %r" % (f, e), flush=True)
prj.close()
if "ffonly" in sys.argv:
    print("ГОТОВО (только ДН)"); sys.exit(0)

# ---------------- 2) макрос в пустом проекте
code = BAS.read_text(encoding="ascii")
caps = re.findall(r'AddToHistory "([^"]+)"', code)
print("макрос: пунктов AddToHistory %d, StoreParameter %s" % (len(caps), re.findall(r'StoreParameter "([^"]+)", "([^"]+)"', code)), flush=True)
p2 = de.new_mws()
p2.save(str(bdir / "bas_test.cst"), allow_overwrite=True)
t0 = time.time()
p2.schematic.execute_vba_code(code, timeout=600)
print("макрос выполнен за %.0f с" % (time.time() - t0), flush=True)
p2.schematic.execute_vba_code(INFO % (W / "info_bas.txt"), timeout=600)
p2.save()
info_bas = (W / "info_bas.txt").read_text(errors="replace")
A, B = solids(info_prj), solids(info_bas)
bad = [k for k in A if A.get(k) != B.get(k)] + [k for k in B if k not in A]
print("тел: проект %d, макрос %d; различий %d %s" % (len(A), len(B), len(bad), bad[:5]))
print("параметры/частоты: проект", [l for l in info_prj.splitlines() if l.startswith(("PAR", "F "))])
print("                   макрос", [l for l in info_bas.splitlines() if l.startswith(("PAR", "F "))])
hist = p2.model3d.get_history_list() if hasattr(p2.model3d, "get_history_list") else None
if hist is not None:
    print("пунктов истории в новом проекте:", len(hist))
p2.close()
print("ГОТОВО")
