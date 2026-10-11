# -*- coding: utf-8 -*-
"""Независимая проверка: проект 02_CST открывается в своём DE, тела/параметры/мониторы; .bas в пустом проекте."""
import json, sys, os, time, traceback
import cst.interface as ci
W = r"C:\WORK\prod\patch22\verify_geom"
PRJ = os.path.join(W, "cst", "Patch_Uslot_2.2-2.9GHz_KB6160.cst")
ASIS = os.path.join(W, "cst", "Patch_Uslot_ishodnaya_model.cst")
BAS = os.path.join(W, "cst", "Patch_Uslot_2.2-2.9GHz_KB6160_build_CST2024.bas")
VB = r'''Sub Main()
 Dim n As Long, i As Long, nm As String
 Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double
 Open "%OUT%" For Output As #1
 n = Solid.GetNumberOfShapes
 For i = 0 To n - 1
   nm = Solid.GetNameOfShapeFromIndex(i)
   Solid.GetLooseBoundingBoxOfShape nm, x0, x1, y0, y1, z0, z1
   Print #1, "S|" & nm & "|" & Solid.GetMaterialNameForShape(nm) & "|" & CStr(x0) & "|" & CStr(x1) & "|" & CStr(y0) & "|" & CStr(y1) & "|" & CStr(z0) & "|" & CStr(z1) & "|" & CStr(Solid.GetVolume(nm))
 Next
 n = GetNumberOfParameters
 For i = 0 To n - 1
   Print #1, "P|" & GetParameterName(i) & "|" & CStr(GetParameterNValue(i)) & "|" & GetParameterSValue(i)
 Next
 n = Monitor.GetNumberOfMonitors
 For i = 0 To n - 1
   Print #1, "M|" & Monitor.GetMonitorNameFromIndex(i) & "|" & Monitor.GetMonitorTypeFromIndex(i) & "|" & CStr(Monitor.GetMonitorFrequencyFromIndex(i))
 Next
 Print #1, "F|" & CStr(Solver.GetFmin) & "|" & CStr(Solver.GetFmax)
 Close #1
End Sub
'''
def dump(prj, out):
    if os.path.exists(out): os.remove(out)
    prj.schematic.execute_vba_code(VB.replace("%OUT%", out), timeout=600)
    return open(out, encoding="cp1251", errors="replace").read()
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
rep = {}
try:
    t = time.time()
    prj = de.open_project(PRJ)
    rep["prod_open_s"] = round(time.time() - t, 1)
    rep["prod"] = dump(prj, os.path.join(W, "dump_prod.txt"))
    prj.close()
    prj = de.open_project(ASIS)
    rep["asis"] = dump(prj, os.path.join(W, "dump_asis.txt"))
    prj.close()
    prj = de.new_mws()
    prj.save(os.path.join(W, "bas_empty", "bas_empty.cst"), allow_overwrite=True)
    bas = open(BAS, encoding="ascii").read()
    t = time.time()
    try:
        prj.schematic.execute_vba_code(bas, timeout=1800)
        rep["bas_ok"] = True
    except Exception as e:
        rep["bas_ok"] = False; rep["bas_err"] = repr(e)
    rep["bas_s"] = round(time.time() - t, 1)
    rep["bas"] = dump(prj, os.path.join(W, "dump_bas.txt"))
    try:
        hl = prj.model3d.get_history_list() if hasattr(prj.model3d, "get_history_list") else None
        rep["bas_hist_n"] = len(hl) if hl else None
    except Exception as e:
        rep["bas_hist_err"] = repr(e)
    prj.save(); prj.close()
except Exception:
    rep["exc"] = traceback.format_exc()
finally:
    de.close()
json.dump(rep, open(os.path.join(W, "cst_check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE", {k: v for k, v in rep.items() if k not in ("prod", "asis", "bas")})
