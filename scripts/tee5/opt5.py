# -*- coding: utf-8 -*-
"""Оптимизатор CST (Trust Region) для тройника v5 - доводка после поиска по образцу.

Честная постановка: порты вынесены на 10 мм за грани куба (Lx=Ly=Lz=27,5),
геометрия устройства в кубе 35. Четыре цели: |S_ii| < 0,07 (КСВН 1,15) в полосе.
Пределы - окно вокруг найденной точки. Перед пуском обязательно проверяется,
что изменяемых параметров больше нуля (иначе оптимизатор крутит вхолостую).
Свой экземпляр CST в тихом режиме, чужие не трогаются."""
import json
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5

SRC = Path(r"C:\WORK\tee5\tee5.cst")
DST = Path(r"C:\WORK\tee5\opt5.cst")
LOG = Path(r"C:\WORK\tee5\opt5.txt")
OUT = Path(r"C:\WORK\tee5\opt5_out")
OUT.mkdir(exist_ok=True)
STATE = Path(r"C:\WORK\tee5\ps_h\state.json")

VARY = ["xV", "yV", "xV2", "zV2", "yV3", "zV3", "r1", "h1", "x1", "x2", "z2", "h2", "hs", "ls"]
WIN = dict(xV=0.8, yV=0.4, xV2=0.8, zV2=1.5, yV3=1.0, zV3=0.6, r1=0.3, h1=0.6, x1=0.8,
           x2=0.8, z2=1.0, h2=1.2, hs=0.3, ls=1.0)
CUBE_L = 17.5
TARGET = 0.0476      # |S| -> КСВН 1,10
METHOD = sys.argv[1] if len(sys.argv) > 1 else "Trust_Region"


def main():
    st = json.loads(STATE.read_text(encoding="utf-8"))
    cur = st["cur"]
    print("старт из поиска: %s" % {k: cur[k] for k in VARY}, flush=True)

    for p in (DST, DST.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(SRC, DST)
    if SRC.with_suffix("").is_dir():
        shutil.copytree(SRC.with_suffix(""), DST.with_suffix(""), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))

    de = ci.DesignEnvironment()
    try:
        de.set_quiet_mode(True)
    except Exception:
        pass
    prj = de.open_project(str(DST))
    t5.MESH_STEPS = 20
    t5.SOLVE_TIMEOUT = 3000
    t5.set_params(prj, cur)
    # ступенька Е-плеча заподлицо с секцией: xV3 = xV (разница ширин рушит Е-плечо)
    t5.V(prj, '  StoreParameter "xV3", "xV"\n  RebuildOnParametricChange False, False')
    m0 = t5.solve_eval(prj, OUT, "start")
    print("старт: 1:%.3f 2:%.3f 3:%.3f 4:%.3f" % tuple(m0["p%d" % k][0] for k in (1, 2, 3, 4)), flush=True)

    # пределы: окно вокруг точки, но не за габарит и физические границы
    lim = {}
    for n in VARY:
        lo, hi = cur[n] - WIN[n], cur[n] + WIN[n]
        lim[n] = (max(lo, 0.2), hi)
    y1 = (8 + cur["yV"]) / 2
    lim["yV3"] = (lim["yV3"][0], min(lim["yV3"][1], 4 + CUBE_L - 1.2 - y1))
    lim["h2"] = (lim["h2"][0], min(lim["h2"][1], 4 + CUBE_L - 1.2))
    lim["ls"] = (lim["ls"][0], min(lim["ls"][1], 8 + CUBE_L - 0.8 - cur["xV"] - cur["xV2"]))

    body = ["  With Optimizer", "    .InitParameterList"]
    for n in VARY:
        body += ['    .SelectParameter "%s", True' % n,
                 '    .SetParameterMin "%.4f"' % lim[n][0],
                 '    .SetParameterMax "%.4f"' % lim[n][1]]
    body.append("  End With")
    t5.V(prj, "\n".join(body))
    t5.V(prj, '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
              '  Print #h, "varying=" & Optimizer.GetNumberOfVaryingParameters\n  Close #h' % LOG)
    nv = LOG.read_text(errors="replace").strip()
    print("изменяемых параметров:", nv, flush=True)
    if "varying=0" in nv.replace(" ", ""):
        print("ОСТАНОВ: параметры не помечены", flush=True)
        de.close()
        return

    t5.V(prj, '  Optimizer.SetOptimizerType "%s"' % METHOD)
    t5.V(prj, "  Optimizer.DeleteAllGoals")
    for k in (1, 2, 3, 4):
        t5.V(prj, '  With Optimizer\n    .AddGoal "1DC Primary Result"\n'
                  '    .SetGoalOperator "<"\n    .SetGoalTarget "%g"\n'
                  '    .SetGoal1DCResultName "1D Results\\S-Parameters\\S%d,%d"\n'
                  '    .SetGoalScalarType "maglin"\n'
                  '    .SetGoalRange "13.6", "14.4"\n    .SetGoalRangeType "range"\n'
                  '    .SetGoalWeight "1"\n  End With' % (TARGET, k, k))

    t0 = time.time()
    t5.V(prj, "  Dim ok As Boolean\n  ok = Optimizer.Start", 50000)
    print("оптимизация завершена за %.1f мин" % ((time.time() - t0) / 60), flush=True)

    t5.V(prj, '  Dim h2 As Integer\n  h2 = FreeFile\n  Open "%s" For Output As #h2\n' % LOG +
         "\n".join('  Print #h2, "%s=" & RestoreDoubleParameter("%s")' % (n, n) for n in VARY) +
         "\n  Close #h2")
    best = dict(cur)
    for line in LOG.read_text(errors="replace").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            best[k.strip()] = float(v.strip().replace(",", "."))
    best["xV3"] = "xV"                # сохранить привязку ступеньки к секции
    t5.set_params(prj, best)          # с удалением результатов и перестройкой
    m1 = t5.solve_eval(prj, OUT, "final")
    print("итог: 1:%.3f 2:%.3f 3:%.3f 4:%.3f" % tuple(m1["p%d" % k][0] for k in (1, 2, 3, 4)), flush=True)
    (OUT / "best.json").write_text(json.dumps(dict(params=best, m=m1), indent=1, ensure_ascii=False),
                                   encoding="utf-8")
    prj.save()
    de.close()


if __name__ == "__main__":
    main()
