# -*- coding: utf-8 -*-
"""Проверка выгруженного STEP: читается в чистый проект CST; число тел и объёмы сравниваются с исходным проектом.
  check_export.py <file.stp> <project.cst>"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

stp, cstp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
LIST = ('  Dim h As Integer, i As Long\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  For i = 0 To Solid.GetNumberOfShapes - 1\n'
        '    Print #h, Solid.GetNameOfShapeFromIndex(i) & "|" & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n'
        '  Next i\n  Close #h\n')


def read(f):
    rows = [l.split("|") for l in f.read_text(encoding="cp1251", errors="replace").splitlines() if "|" in l]
    f.unlink()
    return [(n, float(v.replace(",", "."))) for n, v in rows]


de = cell.start_de(clean=False)
t0 = time.time()
if str(cstp).endswith(".json"):
    # сводка export_3d.py: тела и объёмы, снятые из модели перед записью STEP (ключ - третий аргумент)
    import json
    src = [tuple(x) for x in json.load(open(cstp, encoding="utf-8"))[sys.argv[3]]["shapes"]]
else:
    f1 = stp.parent / "_check_src.txt"
    prj = de.open_project(str(cstp))
    prj.schematic.execute_vba_code("Sub Main()\n" + LIST % f1 + "End Sub\n", timeout=3600)
    prj.close()
    src = read(f1)
f2 = stp.parent / "_check_stp.txt"
prj = de.new_mws()
prj.schematic.execute_vba_code('Sub Main()\n  With Units\n    .Geometry "mm"\n  End With\n'
                               '  With STEP\n    .Reset\n    .FileName "%s"\n    .Id "1"\n    .Read\n  End With\n'
                               % stp + LIST % f2 + "End Sub\n", timeout=3600)
prj.close()
got = read(f2)
a = np.array(sorted(v for _, v in src))
b = np.array(sorted(v for _, v in got))
print("%s: в проекте CST тел %d, объём %.3f мм³ | в STEP прочитано тел %d, объём %.3f мм³ | %.1f мин"
      % (stp.name, len(a), a.sum(), len(b), b.sum(), (time.time() - t0) / 60))
if len(a) == len(b):
    d = np.abs(a - b) / np.maximum(np.abs(a), 1e-9)
    print("наибольшее относительное расхождение объёмов тел: %.2e (тел нулевого объёма, листов: %d)" % (d[a > 1e-9].max(), int((a <= 1e-9).sum())))
