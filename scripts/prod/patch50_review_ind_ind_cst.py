# -*- coding: utf-8 -*-
"""Независимая проверка: (а) копия производственного проекта пакета - тела, материалы, габариты, объёмы, параметры, STL меди;
(б) .bas производственной модели в пустом проекте своего DE - сверка тел/параметров с проектом."""
import atexit, json, re, shutil, sys, time
from pathlib import Path
import cst.interface as ci

PKG = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Patch_Uslot_5.0-6.0GHz_KB6160\02_CST")
NAME = sys.argv[1] if len(sys.argv) > 1 else "Patch_Uslot_5.0-6.0GHz_KB6160"
W = Path(r"C:\WORK\prod\patch50\review_ind\cst") / NAME
if W.exists():
    shutil.rmtree(W, ignore_errors=True)
W.mkdir(parents=True)
src = W / "copy.cst"
shutil.copy2(PKG / (NAME + ".cst"), src)

INFO = ('Sub Main()\n  Dim h As Integer, i As Long, n As String\n'
        '  Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double\n'
        '  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "shapes=" & Solid.GetNumberOfShapes\n'
        '  For i = 0 To Solid.GetNumberOfShapes - 1\n'
        '    n = Solid.GetNameOfShapeFromIndex(i)\n'
        '    Solid.GetLooseBoundingBoxOfShape n, x1, x2, y1, y2, z1, z2\n'
        '    Print #h, n & "|" & Solid.GetMaterialNameForShape(n) & "|" & x1 & "|" & x2 & "|" & y1 & "|" & y2 & "|" & z1 & "|" & z2 & "|" & Solid.GetVolume(n)\n'
        '  Next i\n'
        '  For i = 0 To GetNumberOfParameters - 1\n    Print #h, "P|" & GetParameterName(i) & "|" & GetParameterSValue(i) & "|" & CStr(GetParameterNValue(i))\n  Next i\n'
        '  Close #h\nEnd Sub\n')

de = ci.DesignEnvironment(); de.set_quiet_mode(True)
atexit.register(lambda: de.close() if de.is_connected() else None)
out = {}
try:
    prj = de.open_project(str(src))
    prj.schematic.execute_vba_code(INFO % (W / "prj_info.txt"), timeout=600)
    for comp, nm in (("component1", "solid2"), ("component1", "solid3"), ("component1", "solid4"), ("component1", "solid8"),
                     ("component1", "solid9"), ("component1", "solid10"), ("component1", "smapadR"), ("component1", "smapadL")):
        try:
            prj.schematic.execute_vba_code('Sub Main()\nWith STL\n  .Reset\n  .FileName "%s"\n  .Component "%s"\n  .Name "%s"\n  .ScaleToUnit True\n  .Write\nEnd With\nEnd Sub\n'
                                           % (W / (nm + ".stl"), comp, nm), timeout=300)
        except Exception as ex:
            print("stl", nm, ex)
    prj.close()
    # (б) .bas в пустом проекте
    t0 = time.time()
    prj2 = de.new_mws()
    bas = (PKG / (NAME + "_build_CST2024.bas")).read_text(encoding="utf-8", errors="replace")
    err = None
    try:
        prj2.schematic.execute_vba_code(bas, timeout=1800)
    except Exception as ex:
        err = repr(ex)
    prj2.schematic.execute_vba_code(INFO % (W / "bas_info.txt"), timeout=600)
    out["bas_err"] = err; out["bas_time"] = time.time() - t0
    prj2.save(str(W / "bas_built.cst"))
    prj2.close()
finally:
    de.close()
json.dump(out, open(W / "run.json", "w"), indent=1)
print(out)
