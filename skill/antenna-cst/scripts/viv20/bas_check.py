# -*- coding: utf-8 -*-
"""Проверка макроса: строит модель макросом и построителем viv20.build в двух новых проектах (без решателя), сравнивает объёмы тел."""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\viv20")
import viv20 as vv  # noqa: E402
import cst.interface as ci  # noqa: E402

BAS = Path(r"C:\WORK\viv20\out\Вивальди_L_вариант20_build_CST2024.bas")
D = Path(r"C:\WORK\viv20\bascheck")
D.mkdir(exist_ok=True)


def volumes(prj, name):
    f = D / ("vol_%s.txt" % name)
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim h As Integer, i As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  For i = 0 To Solid.GetNumberOfShapes - 1\n'
        '    Print #h, Solid.GetNameOfShapeFromIndex(i) & "|" & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n'
        '  Next i\n  Close #h\nEnd Sub\n' % f, timeout=900)
    out = {}
    for line in f.read_text(errors="replace").splitlines():
        k, v = line.split("|")
        out[k] = float(v.replace(",", "."))
    return out


de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    p1 = de.new_mws()
    p1.save(str(D / "by_bas.cst"), allow_overwrite=True)
    p1.schematic.execute_vba_code(BAS.read_text(encoding="cp1251"), timeout=1800)
    p1.save()
    v1 = volumes(p1, "bas")
    p1.close()
    p2 = de.new_mws()
    p2.save(str(D / "by_py.cst"), allow_overwrite=True)
    P = dict(vv.DEFAULT)
    P.update(json.load(open(r"C:\WORK\viv20\v20_final.json", encoding="utf-8"))["P"])
    vv.build(p2, P, [], vv.dl.MESH["fdx"])
    p2.save()
    v2 = volumes(p2, "py")
    p2.close()
finally:
    de.close()
ok = True
for k in sorted(set(v1) | set(v2)):
    a, b = v1.get(k), v2.get(k)
    d = None if a is None or b is None else abs(a - b) / max(abs(b), 1e-9)
    ok &= d is not None and d < 1e-6
    print("%-14s макрос %-14s построитель %-14s %s" % (k, a, b, "совпадает" if d is not None and d < 1e-6 else "РАЗНИЦА"))
print("ИТОГ:", "объёмы всех тел совпадают" if ok else "есть расхождения")
