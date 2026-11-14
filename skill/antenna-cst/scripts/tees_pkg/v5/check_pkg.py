# -*- coding: utf-8 -*-
"""Проверка готового пакета: (1) проект 02_CST читается cst.results и даёт тот же КСВН; (2) STEP пакета
импортируются обратно в пустой проект СВОЕГО CST: одно тело, объём как в модели."""
import atexit
import shutil
from pathlib import Path

import numpy as np
import cst.results as cr
import cst.interface as ci

PKG = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\!Элементы волноводного тракта\Тройник_v5_13.6-14.4ГГц_куб35")
W = Path(r"C:\WORK\tees_pkg\v5\work\stepcheck")
W.mkdir(exist_ok=True)

pf = cr.ProjectFile(str(PKG / "02_CST" / "Tee_v5_cube35.cst"), allow_interactive=False)
r3 = pf.get_3d()
for k in range(1, 5):
    it = r3.get_result_item("1D Results\\S-Parameters\\S%d,%d" % (k, k))
    f = np.array(it.get_xdata()); s = np.abs(np.array(it.get_ydata()))
    sel = (f >= 13.6 - 1e-9) & (f <= 14.4 + 1e-9)
    print("пакет CST: КСВН порт %d = %.4f" % (k, ((1 + s) / (1 - s))[sel].max()), flush=True)

steps = sorted((PKG / "01_STEP_STL").glob("*.stp"))
de = ci.DesignEnvironment()
atexit.register(lambda: de.close())
de.set_quiet_mode(True)
for i, st in enumerate(steps):
    a = W / ("s%d.stp" % i)
    shutil.copy2(st, a)
    prj = de.new_mws()
    log = W / ("s%d.txt" % i)
    prj.schematic.execute_vba_code(
        'Sub Main()\n  With Units\n    .Geometry "mm"\n  End With\n'
        '  With STEP\n    .Reset\n    .FileName "%s"\n    .Read\n  End With\n'
        '  Dim h As Integer, j As Integer, n As String\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double\n'
        '  Print #h, "n=" & Solid.GetNumberOfShapes\n'
        '  For j = 0 To Solid.GetNumberOfShapes - 1\n    n = Solid.GetNameOfShapeFromIndex(j)\n'
        '    Solid.GetLooseBoundingBoxOfShape n, x0, x1, y0, y1, z0, z1\n'
        '    Print #h, n & " vol=" & CStr(Solid.GetVolume(n)) & " bb=" & x0 & ".." & x1 & " " & y0 & ".." & y1 & " " & z0 & ".." & z1\n'
        '  Next j\n  Close #h\nEnd Sub\n' % (a, log), timeout=600)
    print(st.name, "|", log.read_text(encoding="cp1251", errors="replace").replace("\n", " | "), flush=True)
    prj.close()
