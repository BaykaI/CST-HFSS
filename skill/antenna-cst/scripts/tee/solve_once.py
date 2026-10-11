# -*- coding: utf-8 -*-
"""Однократный расчёт тройника и печать КСВН Н-плеча и Е-плеча.

Проверка стартовой точки перед запуском оптимизатора.

    "C:\\Program Files\\CST Studio Suite 2026\\AMD64\\python\\python.bat" solve_once.py
"""
import time
from pathlib import Path

import cst.interface as ci

PROJECT = Path(r"C:\WORK\tee\magic_tee.cst")
EXPORT = PROJECT.parent / "export"


def vswr(s_db):
    g = 10 ** (s_db / 20.0)
    return (1 + g) / (1 - g)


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


def main():
    EXPORT.mkdir(exist_ok=True)
    for f in ci.running_design_environments():
        try:
            ci.DesignEnvironment.connect(f).close()
        except Exception:
            pass
    time.sleep(3)

    de = ci.DesignEnvironment()
    prj = de.open_project(str(PROJECT))

    t0 = time.time()
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = Solver.Start\nEnd Sub\n', timeout=10800)
    print("решено за %.1f мин" % ((time.time() - t0) / 60), flush=True)

    for pn in ("3,3", "4,4", "4,3"):
        fn = EXPORT / ("S%s.txt" % pn.replace(",", "_"))
        prj.schematic.execute_vba_code(
            'Sub Main()\n  SelectTreeItem("1D Results\\S-Parameters\\S%s")\n'
            '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
            '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n' % (pn, fn),
            timeout=900)
        pts = read(fn)
        if not pts:
            print("S%s: выгрузка пуста" % pn, flush=True)
            continue
        band = [(f, s) for f, s in pts if 12.0 <= f <= 18.0]
        worst = max(band, key=lambda r: r[1])
        if pn == "4,3":
            print("S4,3 (развязка плеч): худшая %.1f дБ на %.2f ГГц"
                  % (worst[1], worst[0]), flush=True)
        else:
            arm = "Н-плечо" if pn == "3,3" else "Е-плечо"
            print("%s: худший КСВН %.2f на %.2f ГГц"
                  % (arm, vswr(worst[1]), worst[0]), flush=True)

    prj.save()
    de.close()


if __name__ == "__main__":
    main()
