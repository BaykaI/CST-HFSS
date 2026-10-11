# -*- coding: utf-8 -*-
"""Открыть копию проекта CST 2020 в CST 2026 (конвертация), выгрузить параметры, дерево результатов, список тел
(с габаритами и материалами), порт; сохранить. Свой DE закрывается в конце.
  inspect1.py <копия.cst> <папка_вывода>"""
import atexit
import sys
from pathlib import Path

import cst.interface as ci
import cst.results as cr

src = Path(sys.argv[1]).resolve(); out = Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
for p in src.with_suffix("").rglob("*.lok"):
    p.unlink()
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
atexit.register(de.close)
print("DE pid", de.pid() if hasattr(de, "pid") else "?", flush=True)
prj = de.open_project(str(src))
fn = out / "info.txt"
vba = r'''Sub Main()
  Dim h As Integer, i As Long, n As Long, nm As String
  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
  h = FreeFile
  Open "%s" For Output As #h
  For i = 0 To GetNumberOfParameters - 1
    Print #h, "PAR " & GetParameterName(i) & " = " & GetParameterSValue(i) & " = " & CStr(GetParameterNValue(i))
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
  Close #h
End Sub
''' % fn
prj.schematic.execute_vba_code(vba, timeout=600)
prj.save()
print(fn.read_text(errors="replace"))
pf = cr.ProjectFile(str(src), allow_interactive=True)
m3 = pf.get_3d()
items = m3.get_tree_items()
(out / "tree.txt").write_text("\n".join(items), encoding="utf-8")
print("результатов в дереве:", len(items))
print("\n".join(items))
try:
    ids = m3.get_run_ids()
    print("run ids:", ids)
except Exception as e:
    print("run ids err", e)
prj.close()
