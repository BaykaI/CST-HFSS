# -*- coding: utf-8 -*-
"""Расчёт тройника и оценка коэффициентов передачи между всеми портами.

Идеальный магический тройник:
    S1,3 = S2,3 = -3 дБ, синфазно      (деление из Н-плеча)
    S1,4 = -S2,4 = -3 дБ, противофазно (деление из Е-плеча)
    S4,3 = 0                           (развязка Е и Н плеча)
    S2,1 = 0                           (развязка боковых плеч)
"""
import time
from pathlib import Path

import cst.interface as ci

PROJECT = Path(r"C:\WORK\tee\magic_tee.cst")
EXPORT = PROJECT.parent / "export"

# что снимаем: (S-параметр, подпись)
PAIRS = [
    ("3,3", "Н-плечо, согласование"),
    ("4,4", "Е-плечо, согласование"),
    ("1,1", "боковое плечо 1, согласование"),
    ("1,3", "Н-плечо -> боковое 1"),
    ("2,3", "Н-плечо -> боковое 2"),
    ("1,4", "Е-плечо -> боковое 1"),
    ("2,4", "Е-плечо -> боковое 2"),
    ("4,3", "развязка Е и Н плеча"),
    ("2,1", "развязка боковых плеч"),
]
SPOTS = [12.0, 13.0, 14.0, 15.0, 16.0]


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


def vswr(s):
    g = 10 ** (s / 20.0)
    return (1 + g) / (1 - g) if g < 1 else float("inf")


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
    print("решено за %.1f мин\n" % ((time.time() - t0) / 60), flush=True)

    data = {}
    for pn, _ in PAIRS:
        fn = EXPORT / ("M_S%s.txt" % pn.replace(",", "_"))
        prj.schematic.execute_vba_code(
            'Sub Main()\n  SelectTreeItem("1D Results\\S-Parameters\\S%s")\n'
            '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
            '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n' % (pn, fn), timeout=900)
        data[pn] = read(fn)
    de.close()

    head = "S-параметр  " + "".join("%9.1f" % f for f in SPOTS) + "   описание"
    print(head, flush=True)
    print("-" * len(head), flush=True)
    for pn, desc in PAIRS:
        row = "".join("%9.2f" % at(data[pn], f) for f in SPOTS)
        print("S%-10s%s   %s" % (pn, row, desc), flush=True)
    print("\n(значения в дБ на частотах 12 / 13 / 14 / 15 / 16 ГГц)", flush=True)

    print("\nСогласование по полосе 12-16 ГГц:", flush=True)
    for pn, desc in (("3,3", "Н-плечо"), ("4,4", "Е-плечо"), ("1,1", "боковое плечо")):
        band = [(f, s) for f, s in data[pn] if 12.0 <= f <= 16.0]
        w = max(band, key=lambda r: r[1])
        b = min(band, key=lambda r: r[1])
        print("  %-14s КСВН %8.2f (худший, %.2f ГГц)   %6.2f (лучший, %.2f ГГц)"
              % (desc, vswr(w[1]), w[0], vswr(b[1]), b[0]), flush=True)

    print("\nБаланс деления (идеал -3,01 дБ в оба плеча):", flush=True)
    for src, a, b in (("Н-плечо", "1,3", "2,3"), ("Е-плечо", "1,4", "2,4")):
        band = [f for f, _ in data[a] if 12.0 <= f <= 16.0]
        dis = max(abs(at(data[a], f) - at(data[b], f)) for f in band)
        loss = [(f, at(data[a], f)) for f in band]
        w = min(loss, key=lambda r: r[1])
        print("  %-8s разбаланс плеч не более %.4f дБ; худшая передача %.2f дБ на %.2f ГГц"
              % (src, dis, w[1], w[0]), flush=True)

    print("\nРазвязки по полосе:", flush=True)
    for pn, desc in (("4,3", "Е от Н плеча"), ("2,1", "боковые плечи")):
        band = [(f, s) for f, s in data[pn] if 12.0 <= f <= 16.0]
        w = max(band, key=lambda r: r[1])
        print("  %-14s худшая %.1f дБ на %.2f ГГц" % (desc, w[1], w[0]), flush=True)


if __name__ == "__main__":
    main()
