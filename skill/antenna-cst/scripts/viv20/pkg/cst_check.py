# -*- coding: utf-8 -*-
"""Проверка макроса .bas БЕЗ решателя (Solver.Start / FDSolver.Start не вызываются):
 1) копия проекта пакета (02_CST\\Вивальди_L_вариант20) -> bascheck\\ref, открыть копию в СВОЁМ экземпляре CST,
    выгрузить параметры, тела (материал, габариты, объём), порты, мониторы, тип решателя -> bascheck\\ref_info.txt;
 2) новый пустой проект bascheck\\bas\\bas_check.cst, выполнить макрос, выгрузить то же -> bascheck\\bas_info.txt;
 3) сравнить (review\\bas_check.txt). Свой DE закрывается по своему pid, чужие экземпляры не трогаются.
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" cst_check.py"""
import atexit
import os
import re
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\gostlib")
import libpath  # noqa: E402

NAME = "Вивальди_экспоненциальная_FR4_160x223_1.20-1.78ГГц_1.5ГГц"
PKG = libpath.pkg_dir(NAME)
PRJ = "Вивальди_L_вариант20"
WD = Path(r"C:\WORK\viv20\pkg\bascheck")
REV = Path(r"C:\WORK\viv20\pkg\review")
BAS = Path(sys.argv[1]) if len(sys.argv) > 1 else WD / "viv20_build_CST2024.bas"
REF = WD / "ref"
NEW = WD / "bas"

for d in (REF, NEW):
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
shutil.copy2(PKG / "02_CST" / (PRJ + ".cst"), REF / "ref.cst")
shutil.copytree(PKG / "02_CST" / PRJ, REF / "ref")
for lok in WD.rglob("*.lok"):                       # только свои копии
    lok.unlink()

DUMP = r'''Sub Main()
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
  For i = 0 To Monitor.GetNumberOfMonitors - 1
    Print #h, "MON " & Monitor.GetMonitorNameFromIndex(i) & " " & CStr(Monitor.GetMonitorFrequencyFromIndex(i))
  Next i
  Dim np As Long, s As String, k As Long
  np = 0
  Port.StartPortNumberIteration
  For k = 1 To 20
    s = CStr(Port.GetNextPortNumber())
    If s = "" Or s = "-1" Or s = "0" Then Exit For
    np = np + 1
  Next k
  Print #h, "PORTS " & np
  Close #h
End Sub
'''

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
MYPID = de.pid()
Path(r"C:\WORK\viv20\pkg\_my_cst_pid_%d.txt" % os.getpid()).write_text(str(MYPID))
print("свой DE pid", MYPID, flush=True)


def _close():
    try:
        if de.is_connected():
            de.close()
    except Exception:
        pass


atexit.register(_close)

# 1) копия проекта пакета
t0 = time.time()
prj = de.open_project(str(REF / "ref.cst"))
prj.schematic.execute_vba_code(DUMP % (REF / "ref_info.txt"), timeout=600)
# картинка модели (вид по умолчанию), если версия умеет
try:
    img = WD / "model_view.png"
    prj.schematic.execute_vba_code('Sub Main()\n  Plot.ZoomToStructure\n  StoreViewInBitmapFile "%s"\nEnd Sub\n' % img,
                                   timeout=120)
    print("картинка модели:", img.exists(), flush=True)
except Exception as e:
    print("картинка модели не сохранена:", e, flush=True)
prj.close()
print("проект пакета прочитан за %.0f с" % (time.time() - t0), flush=True)

# 2) пустой проект + макрос
code = BAS.read_bytes().decode("cp1251")
prj = de.new_mws()
prj.save(str(NEW / "bas_check.cst"), allow_overwrite=True)
t0 = time.time()
prj.schematic.execute_vba_code(code, timeout=1200)
print("макрос выполнен за %.0f с" % (time.time() - t0), flush=True)
prj.schematic.execute_vba_code(DUMP % (NEW / "bas_info.txt"), timeout=600)
prj.save()
prj.close()


# 3) сравнение
def parse(p):
    txt = p.read_text(errors="replace").replace(",", ".")
    sol, par, rest = {}, {}, []
    for ln in txt.splitlines():
        if ln.startswith("SOLID "):
            q = [s.strip() for s in ln[6:].split("|")]
            nums = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", " ".join(q[2:5]))]
            sol[q[0]] = (q[1], nums, float(q[5].split("=")[1]))
        elif ln.startswith("PAR "):
            k, v = ln[4:].split(" = ")
            par[k.strip()] = v.strip()
        else:
            rest.append(ln)
    return sol, par, rest


A, PA, RA = parse(REF / "ref_info.txt")
B, PB, RB = parse(NEW / "bas_info.txt")
out = ["Сверка макроса %s с итоговым проектом пакета (CST 2026, без решателя), %s" % (BAS.name, time.strftime("%d.%m.%Y %H:%M")),
       "Проект пакета (копия): тел %d, параметров %d; макрос в пустом проекте: тел %d, параметров %d" % (len(A), len(PA), len(B), len(PB))]
bad = 0
for k, (mat, bb, vol) in A.items():
    if k not in B:
        out.append("  НЕТ тела %s" % k)
        bad += 1
        continue
    m2, bb2, v2 = B[k]
    dbb = max(abs(a - b) for a, b in zip(bb, bb2))
    dv = abs(vol - v2) / max(vol, 1e-12)
    out.append("  %-10s %-4s V проекта %.6f мм3, V макроса %.6f мм3, dV %.1e %%, габарит %s, d габарита %.1e мм"
               % (k, mat, vol, v2, 100 * dv, " ".join("%.4f" % v for v in bb), dbb))
    if m2 != mat or dbb > 1e-4 or dv > 1e-6:
        out.append("    РАЗЛИЧИЕ")
        bad += 1
for k in B:
    if k not in A:
        out.append("  ЛИШНЕЕ тело %s" % k)
        bad += 1
for k in sorted(set(PA) | set(PB)):
    if PA.get(k) is None or PB.get(k) is None or abs(float(PA[k]) - float(PB[k])) > 1e-9 * max(1, abs(float(PA[k]))):
        out.append("  параметр %s: проект %s, макрос %s" % (k, PA.get(k), PB.get(k)))
        bad += 1
ra = [x for x in RA if not x.startswith("SOLIDS")]
rb = [x for x in RB if not x.startswith("SOLIDS")]
if ra != rb:
    out.append("  РАЗЛИЧИЕ прочего: проект %s / макрос %s" % (ra, rb))
    bad += 1
out.append("  прочее (одинаково у обоих): " + "; ".join(ra))
out.append("ИТОГ: " + ("совпадает (тела, материалы, объёмы, габариты, параметры, порт, мониторы, решатель)" if bad == 0
                       else "различий %d" % bad))
REV.mkdir(exist_ok=True)
(REV / "bas_check.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out), flush=True)
_close()
print("свой DE закрыт", flush=True)
