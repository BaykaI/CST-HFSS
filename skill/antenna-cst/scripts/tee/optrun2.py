# -*- coding: utf-8 -*-
"""Оптимизация тройника от найденной точки (цель 2,55).

Модель magic_tee_cap: ёмкостные элементы в обоих плечах - знак, найденный
перебором (индуктивные ухудшали и Н-, и Е-плечо при любом положении).
Старт: Н-плечо на четверти волны (s1 = 7,0), Е-плечо s3 = 4,5, w2 = 1,3.

Исправлено против прошлого запуска: перед контрольным расчётом результаты
удаляются и геометрия перестраивается, иначе выгружаются старые данные.
"""
import sys
import time
from pathlib import Path

import cst.interface as ci

PRJ = Path(r"C:\WORK\tee\magic_tee_cap.cst")
LOG = PRJ.parent / "optrun2.txt"
BAND = (12.0, 16.0)

START = dict(s1=7.0, l1=1.0, w1=1.5, h=1.5, t7=0.5711, w7=1.5277,
             s3=4.5, l2=1.2686, w2=1.3, l3=3.0, N_rows=1)

# пределы вокруг найденной области; w7 > 2,5 разрушает Н-плечо (проверено)
RANGES = [("s1", 5.5, 8.5), ("l1", 0.5, 2.0), ("w1", 0.8, 2.5),
          ("h", 0.3, 3.0), ("t7", 0.5, 2.0), ("w7", 1.0, 2.5),
          ("s3", 3.0, 6.0), ("l2", 0.8, 2.5), ("w2", 0.8, 2.0)]

METHOD = sys.argv[1] if len(sys.argv) > 1 else "Trust_Region"


def vswr(s):
    g = 10 ** (s / 20.0)
    return 99.0 if g >= 0.999 else (1 + g) / (1 - g)


def solve_and_report(prj, V, tag):
    """Обязательно с удалением результатов и перестроением."""
    V("  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
      "  RebuildOnParametricChange False, False")
    V("  Dim ok As Boolean\n  ok = Solver.Start", 10800)
    out = {}
    for name, sp in (("H", "3,3"), ("E", "4,4")):
        fn = PRJ.parent / ("o2_%s_S%s.txt" % (tag, sp.replace(",", "_")))
        if fn.exists():
            fn.unlink()
        V('  SelectTreeItem("1D Results\\S-Parameters\\S%s")\n'
          '  Plot1D.PlotView "magnitudedb"\n'
          '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
          '    .FileName "%s"\n    .Execute\n  End With' % (sp, fn), 900)
        d = []
        for line in fn.read_text(errors="replace").splitlines():
            t = line.replace(",", ".").split()
            if len(t) >= 2:
                try:
                    d.append((float(t[0]), float(t[1])))
                except ValueError:
                    pass
        band = [(f, s) for f, s in d if BAND[0] <= f <= BAND[1]]
        w = max(band, key=lambda r: r[1])
        out[name] = (round(vswr(w[1]), 3), round(w[0], 2))
    return out


def main():
    for f in ci.running_design_environments():
        try:
            ci.DesignEnvironment.connect(f).close()
        except Exception:
            pass
    time.sleep(3)
    de = ci.DesignEnvironment()
    prj = de.open_project(str(PRJ))
    V = lambda code, t=7200: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

    V("\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in START.items()))
    print("старт:", solve_and_report(prj, V, "start"), flush=True)

    body = ["  With Optimizer", "    .InitParameterList"]
    for n, lo, hi in RANGES:
        body += ['    .SelectParameter "%s", True' % n,
                 '    .SetParameterMin "%g"' % lo,
                 '    .SetParameterMax "%g"' % hi]
    body.append("  End With")
    V("\n".join(body))
    V('  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
      '  Print #h, "varying=" & Optimizer.GetNumberOfVaryingParameters\n  Close #h' % LOG)
    nv = LOG.read_text(errors="replace").strip()
    print("параметров:", nv, flush=True)
    if "varying=0" in nv.replace(" ", ""):
        print("ОСТАНОВ: параметры не помечены", flush=True)
        de.close()
        return

    V('  Optimizer.SetOptimizerType "%s"' % METHOD)
    V("  Optimizer.DeleteAllGoals")
    for sp in ("S3,3", "S4,4"):
        V('  With Optimizer\n    .AddGoal "1DC Primary Result"\n'
          '    .SetGoalOperator "<"\n    .SetGoalTarget "0.1"\n'
          '    .SetGoal1DCResultName "1D Results\\S-Parameters\\%s"\n'
          '    .SetGoalScalarType "maglin"\n'
          '    .SetGoalRange "%g", "%g"\n    .SetGoalRangeType "range"\n'
          '    .SetGoalWeight "1"\n  End With' % (sp, BAND[0], BAND[1]))

    t0 = time.time()
    V("  Dim ok2 As Boolean\n  ok2 = Optimizer.Start", 36000)
    print("оптимизация завершена за %.1f мин" % ((time.time() - t0) / 60), flush=True)

    V('  Dim h2 As Integer\n  h2 = FreeFile\n  Open "%s" For Output As #h2\n' % LOG +
      "\n".join('  Print #h2, "%s=" & RestoreDoubleParameter("%s")' % (n, n) for n, _, _ in RANGES) +
      "\n  Close #h2")
    print("итоговые размеры:\n" + LOG.read_text(errors="replace").strip(), flush=True)
    print("итог:", solve_and_report(prj, V, "final"), flush=True)
    prj.save()
    de.close()


if __name__ == "__main__":
    main()
