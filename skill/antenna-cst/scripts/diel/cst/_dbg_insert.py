# -*- coding: utf-8 -*-
"""Отладка: объём вставки после каждого шага построения."""
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\diel\cst")
import stand as st  # noqa: E402

LOG = Path(r"C:\WORK\diel\cst\mech\stand\dbg.txt")
if LOG.exists():
    LOG.unlink()
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    prj = de.new_mws()
    prj.save(r"C:\WORK\diel\cst\mech\stand\dbg.cst", allow_overwrite=True)
    V = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=900)
    V("\n".join('  StoreParameter "%s", "%s"' % (n, v) for n, v, _ in st.PAR))
    hist = []
    H0 = prj.model3d.add_to_history

    def H(name, code):
        H0(name, code)
        V('  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Append As #h\n'
          '  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double\n'
          '  On Error Resume Next\n'
          '  Solid.GetLooseBoundingBoxOfShape "Insert_Holder15:Holder15", x0, x1, y0, y1, z0, z1\n'
          '  Print #h, "%s: V=" & Solid.GetVolume("Insert_Holder15:Holder15") & " y " & y0 & ".." & y1\n'
          '  Close #h' % (LOG, name))
    H0("units", 'With Units\n.Geometry "mm"\nEnd With')
    st.materials(H0)
    st.insert(H, "Holder15", "Li")
finally:
    de.close()
print(LOG.read_text(encoding="cp1251", errors="replace"))
