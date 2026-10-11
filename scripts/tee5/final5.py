# -*- coding: utf-8 -*-
"""Контроль итоговой модели tee5_final.cst: расчёт как есть (сетка 30),
КСВН всех портов, деление, развязки, фазы."""
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5

PRJ = Path(r"C:\WORK\tee5\tee5_final.cst")
OUT = Path(r"C:\WORK\tee5\final")
OUT.mkdir(exist_ok=True)
BAND = (13.6, 14.4)

de = ci.DesignEnvironment()
try:
    de.set_quiet_mode(True)
except Exception:
    pass
prj = de.open_project(str(PRJ))
t5.V(prj, '  With MeshSettings\n    .SetMeshType "Hex"\n'
          '    .Set "StepsPerWaveNear", "30"\n    .Set "StepsPerWaveFar", "30"\n'
          '  End With\n  Mesh.Update\n  Dim ok As Boolean\n  ok = Solver.Start', 5400)
data = {}
for i in range(1, 5):
    for j in range(1, 5):
        for view in ("magnitudedb", "phase"):
            fn = OUT / ("%s_S%d%d.txt" % (view, i, j))
            t5.V(prj, '  SelectTreeItem("1D Results\\S-Parameters\\S%d,%d")\n'
                      '  Plot1D.PlotView "%s"\n'
                      '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
                      '    .FileName "%s"\n    .Execute\n  End With' % (i, j, view, fn), 900)
            data[(view, i, j)] = [(f, s) for f, s in t5.load(fn) if BAND[0] <= f <= BAND[1]]
prj.save()
de.close()


def worst(key):
    return max(s for _, s in data[key])


def best(key):
    return min(s for _, s in data[key])


print("КСВН в полосе 13,6-14,4 ГГц (худший / лучший):")
for k, name in ((1, "Н-плечо"), (2, "Е-плечо"), (3, "боковое 3"), (4, "боковое 4")):
    print("  порт %d %-10s %.3f / %.3f" % (k, name, t5.vswr(worst(("magnitudedb", k, k))),
                                           t5.vswr(best(("magnitudedb", k, k)))))
print("\nДеление (идеал -3,01 дБ), диапазон в полосе:")
for src, name in ((1, "из Н-плеча"), (2, "из Е-плеча")):
    for dst in (3, 4):
        print("  S%d%d %-11s %.2f ... %.2f дБ" % (dst, src, name, best(("magnitudedb", dst, src)),
                                                worst(("magnitudedb", dst, src))))
print("\nРазвязки (худшее в полосе):")
print("  Е/Н,   S21: %.1f дБ" % worst(("magnitudedb", 2, 1)))
print("  боковые S43: %.1f дБ" % worst(("magnitudedb", 4, 3)))
print("\nРазность фаз между боковыми:")
for src, name in ((1, "из Н-плеча"), (2, "из Е-плеча")):
    a, b = data[("phase", 3, src)], data[("phase", 4, src)]
    dif = [abs(((x[1] - y[1]) + 180) % 360 - 180) for x, y in zip(a, b)]
    print("  %-11s %.1f ... %.1f град" % (name, min(dif), max(dif)))
print("\nбаланс амплитуд:")
for src, name in ((1, "из Н-плеча"), (2, "из Е-плеча")):
    a, b = data[("magnitudedb", 3, src)], data[("magnitudedb", 4, src)]
    print("  %-11s %.4f дБ" % (name, max(abs(x[1] - y[1]) for x, y in zip(a, b))))
