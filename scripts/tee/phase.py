# -*- coding: utf-8 -*-
"""Фаза деления. У магического тройника из Н-плеча боковые плечи возбуждаются
синфазно, из Е-плеча - противофазно. Без этой проверки совпадение модулей
ничего не доказывает."""
import time
from pathlib import Path

import cst.interface as ci

PROJECT = Path(r"C:\WORK\tee\magic_tee.cst")
EXPORT = PROJECT.parent / "export"


def read(fn):
    pts = []
    for line in Path(fn).read_text(errors="replace").splitlines():
        t = line.replace(",", ".").split()
        if len(t) >= 2:
            try:
                pts.append((float(t[0]), float(t[1])))
            except ValueError:
                pass
    return pts


def at(pts, f):
    return min(pts, key=lambda r: abs(r[0] - f))[1]


for f in ci.running_design_environments():
    try:
        ci.DesignEnvironment.connect(f).close()
    except Exception:
        pass
time.sleep(3)
de = ci.DesignEnvironment()
prj = de.open_project(str(PROJECT))

data = {}
for pn in ("1,3", "2,3", "1,4", "2,4"):
    fn = EXPORT / ("P_S%s.txt" % pn.replace(",", "_"))
    prj.schematic.execute_vba_code(
        'Sub Main()\n  SelectTreeItem("1D Results\\S-Parameters\\S%s")\n'
        '  Plot1D.PlotView "phase"\n'
        '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
        '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n' % (pn, fn), timeout=900)
    data[pn] = read(fn)
de.close()

print("частота   фаза S1,3  фаза S2,3   разница |   фаза S1,4  фаза S2,4   разница")
print("-" * 76)
for f in (12.0, 13.5, 15.0, 16.5, 18.0):
    dh = abs(at(data["1,3"], f) - at(data["2,3"], f))
    de_ = abs(at(data["1,4"], f) - at(data["2,4"], f))
    print("%5.1f ГГц %9.1f %10.1f %10.1f | %10.1f %10.1f %10.1f"
          % (f, at(data["1,3"], f), at(data["2,3"], f), dh,
             at(data["1,4"], f), at(data["2,4"], f), de_))
print("\nожидание: разница из Н-плеча 0 град (синфазно),"
      " из Е-плеча 180 град (противофазно)")
