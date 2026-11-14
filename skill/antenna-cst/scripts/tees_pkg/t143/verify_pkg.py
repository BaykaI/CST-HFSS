# -*- coding: utf-8 -*-
"""Проверка готового пакета: 1) результаты читаются из копии проекта (cst.results, без запуска DE) и совпадают с графиками;
2) STEP полости и детали — обратный импорт в пустой проект своего CST (тихий режим), объёмы; 3) s4p — КСВН из файла."""
import atexit
import json
from pathlib import Path

import numpy as np
import cst.results as cr
import cst.interface as ci

PK = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\!Элементы волноводного тракта\Тройник_14.3ГГц_13.9-14.7_куб35")
OUT = {}
prj = cr.ProjectFile(str(PK / "02_CST" / "Тройник_14.3ГГц_куб35.cst"), allow_interactive=False)
m3 = prj.get_3d()
for k in (1, 2, 3, 4):
    it = m3.get_result_item(r"1D Results\S-Parameters\S%d,%d" % (k, k))
    f = np.array(it.get_xdata())
    s = np.abs(np.array(it.get_ydata()))
    b = (f >= 13.9 - 1e-9) & (f <= 14.7 + 1e-9)
    OUT["vswr%d_prj" % k] = round(float(((1 + s[b]) / (1 - s[b])).max()), 4)

# s4p
L = [l for l in (PK / "04_Характеристики" / "S-параметры_сетка40.s4p").read_text().splitlines() if l and l[0] not in "!#"]
vals = np.array(" ".join(L).split(), float).reshape(-1, 33)
f = vals[:, 0]
b = (f >= 13.9 - 1e-9) & (f <= 14.7 + 1e-9)
for k in (1, 2, 3, 4):
    db = vals[:, 1 + 2 * ((k - 1) * 4 + (k - 1))]
    g = 10 ** (db / 20)
    OUT["vswr%d_s4p" % k] = round(float(((1 + g[b]) / (1 - g[b])).max()), 4)
OUT["s4p_points"] = len(f)

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
atexit.register(lambda: de.close())
log = Path(r"C:\WORK\tees_pkg\t143\cst\reimport.txt")
for nm in ("Тройник_14.3ГГц_куб35.stp", "Тройник_14.3ГГц_куб35_полость_воздух.stp"):
    p = de.new_mws()
    p.schematic.execute_vba_code(
        'Sub Main()\n  With Units\n    .Geometry "mm"\n  End With\n'
        '  With STEP\n    .Reset\n    .FileName "%s"\n    .Read\n  End With\n'
        '  Dim h As Integer, i As Integer\n  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double\n'
        '  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  For i = 0 To Solid.GetNumberOfShapes - 1\n'
        '    Solid.GetLooseBoundingBoxOfShape Solid.GetNameOfShapeFromIndex(i), x0, x1, y0, y1, z0, z1\n'
        '    Print #h, Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i)) & ";" & x0 & ";" & x1 & ";" & y0 & ";" & y1 & ";" & z0 & ";" & z1\n'
        '  Next i\n  Close #h\nEnd Sub\n' % (PK / "01_STEP_STL" / nm, log), timeout=600)
    OUT[nm] = log.read_text(encoding="cp1251", errors="replace").strip().splitlines()
    p.close()
print(json.dumps(OUT, ensure_ascii=False, indent=1))
