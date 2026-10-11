# -*- coding: utf-8 -*-
"""Проверка макроса .bas в ПУСТОМ проекте своего DE: новый проект -> сохранить в папку проверки, DXF рядом (папка DXF),
выполнить макрос, выгрузить параметры, тела (габариты, объём, материал), порты, мониторы; сравнить с эталонным
списком тел (info.txt сконвертированного/расчётного проекта).
  bas_check.py file.bas ref_info.txt [dir]"""
import atexit
import re
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

bas = Path(sys.argv[1]).resolve()
ref = Path(sys.argv[2]).resolve()
tmp = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else Path(r"C:\WORK\prod\viv24\bascheck")
if tmp.exists():
    shutil.rmtree(tmp)
tmp.mkdir(parents=True)
shutil.copytree(Path(r"C:\WORK\prod\viv24\in\DXF_corr"), tmp / "DXF")
code = bas.read_text(encoding="ascii")
caps = re.findall(r'AddToHistory "([^"]+)"', code)
pars = re.findall(r'StoreParameter "([^"]+)", "([^"]+)"', code)
print("в макросе: %d пунктов истории, %d параметров" % (len(caps), len(pars)), flush=True)
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
atexit.register(de.close)
prj = de.new_mws()
prj.save(str(tmp / "bas_check.cst"), allow_overwrite=True)
t0 = time.time()
prj.schematic.execute_vba_code(code, timeout=1800)
print("макрос выполнен за %.0f с" % (time.time() - t0), flush=True)
fn = tmp / "info.txt"
vba = r'''Sub Main()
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
    Print #h, "SOLID " & nm & " | " & Solid.GetMaterialNameForShape(nm) & " | x " & CStr(x1) & " " & CStr(x2) & " | y " & CStr(y1) & " " & CStr(y2) & " | z " & CStr(z1) & " " & CStr(z2) & " | V=" & CStr(Solid.GetVolume(nm))
  Next i
  Print #h, "FMIN " & CStr(Solver.GetFmin) & " FMAX " & CStr(Solver.GetFmax)
  Print #h, "SOLVERTYPE " & GetSolverType()
  Print #h, "MONITORS " & Monitor.GetNumberOfMonitors
  Dim np As Long, s As String, k As Long
  np = 0
  Port.StartPortNumberIteration
  For k = 1 To 20
    s = CStr(Port.GetNextPortNumber())
    If s = "" Or s = "-1" Or s = "0" Then Exit For
    np = np + 1
  Next k
  Print #h, "PORTS " & np & " (" & s & ")"
  Close #h
End Sub
''' % fn
prj.schematic.execute_vba_code(vba, timeout=600)
prj.save()
got = fn.read_text(errors="replace").replace(",", ".")
print(got)


def solids(txt):
    out = {}
    for ln in txt.splitlines():
        if ln.startswith("SOLID "):
            p = [s.strip() for s in ln[6:].split("|")]
            nums = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", " ".join(p[2:5]))]
            vol = float(p[5].split("=")[1])
            out[p[0]] = (p[1], nums, vol)
    return out


A, B = solids(ref.read_text(errors="replace").replace(",", ".")), solids(got)
print("тел: эталон %d, макрос %d" % (len(A), len(B)))
bad = 0
for k, (mat, bb, vol) in A.items():
    if k not in B:
        print("  НЕТ тела", k); bad += 1; continue
    m2, bb2, v2 = B[k]
    dbb = max(abs(a - b) for a, b in zip(bb, bb2))
    dv = abs(vol - v2) / max(vol, 1e-9)
    if m2 != mat or dbb > 1e-3 or dv > 1e-3:
        print("  РАЗЛИЧИЕ", k, mat, m2, "dbb=%.4g dV=%.2g%%" % (dbb, 100 * dv)); bad += 1
for k in B:
    if k not in A:
        print("  ЛИШНЕЕ тело", k); bad += 1
print("ИТОГ:", "совпадает" if bad == 0 else "различий %d" % bad)
prj.close()
