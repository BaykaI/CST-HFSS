# -*- coding: utf-8 -*-
import sys
from pathlib import Path

import cst.interface as ci

D = Path(r"C:\WORK\diel\package_stand_v5\04_CST")
T = Path(r"C:\WORK\diel\cst\mech\bas_test")
T.mkdir(exist_ok=True)
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    for k, bas in enumerate(("Ячейка_16x8_ЭМ_CST2024.bas", "Стенд_16x8_v5_мех_CST2024.bas")):
        code = (D / bas).read_text(encoding="cp1251")
        prj = de.new_mws()
        prj.save(str(T / ("t%d.cst" % k)), allow_overwrite=True)
        prj.schematic.execute_vba_code(code, timeout=1800)
        out = T / ("t%d.txt" % k)
        prj.schematic.execute_vba_code('Sub Main()\n Dim h As Integer\n h = FreeFile\n Open "%s" For Output As #h\n'
                                       ' Print #h, "shapes=" & Solid.GetNumberOfShapes\n Close #h\nEnd Sub\n' % out, timeout=600)
        print(bas, out.read_text(encoding="cp1251").strip())
        prj.close()
finally:
    de.close()
