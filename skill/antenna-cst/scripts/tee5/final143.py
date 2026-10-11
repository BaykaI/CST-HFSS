# -*- coding: utf-8 -*-
"""Итоговая модель тройника на 14,3 ГГц и её контроль.

  final143.py --make            собрать tee143_final.cst из лучшей точки поиска
                                (ps143/state.json), xV3 = xV, порты на Lg = 10 мм
  final143.py <сетка> <Lg> <имя>  расчёт копии модели с заданной сеткой (шагов на
                                волну) и выносом портов Lg; КСВН, деление, развязки,
                                фазы в полосе 13,9-14,7 ГГц -> final143/<имя>.txt

Свой экземпляр CST в тихом режиме, чужие не трогаются."""
import json
import shutil
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5

import os
# вариант со штырём: TEE_VAR=cone -> модель tee143_cone, состояние ps143c
VAR = os.environ.get("TEE_VAR", "")
SRC = Path(r"C:\WORK\tee5\tee143_cone.cst" if VAR == "cone" else r"C:\WORK\tee5\tee5_final.cst")
FINAL = Path(r"C:\WORK\tee5\tee143%s_final.cst" % ("c" if VAR == "cone" else ""))
OUT = Path(r"C:\WORK\tee5\final143%s" % ("c" if VAR == "cone" else ""))
STATE = Path(r"C:\WORK\tee5\ps143%s\state.json" % ("c" if VAR == "cone" else ""))
BAND = (13.9, 14.7)


def copy_prj(src, dst):
    for p in (dst, dst.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(src, dst)
    shutil.copytree(src.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))


def make():
    st = json.loads(STATE.read_text(encoding="utf-8"))
    p = dict(st["cur"])
    copy_prj(SRC, FINAL)
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    prj = de.open_project(str(FINAL))
    t5.MESH_STEPS = 20
    t5.set_params(prj, {**dict(Lg=10, xV3="xV", f_min=13.3, f_max=15.3), **p})
    prj.save()
    de.close()
    print("tee143_final.cst собран, параметры:", json.dumps(p, ensure_ascii=False))
    print("по поиску:", st["m"])


def check(mesh, lg, name):
    OUT.mkdir(exist_ok=True)
    dst = OUT / (name + ".cst")
    copy_prj(FINAL, dst)
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    prj = de.open_project(str(dst))
    t5.V(prj, '  StoreParameter "Lg", "%s"\n  RebuildOnParametricChange False, False\n'
              '  With MeshSettings\n    .SetMeshType "Hex"\n'
              '    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n'
              '  End With\n  Mesh.Update\n  Dim ok As Boolean\n  ok = Solver.Start' % (lg, mesh, mesh), 7200)
    data = {}
    for i in range(1, 5):
        for j in range(1, 5):
            for view in ("magnitudedb", "phase"):
                fn = OUT / ("%s_%s_S%d%d.txt" % (name, view, i, j))
                t5.V(prj, '  SelectTreeItem("1D Results\\S-Parameters\\S%d,%d")\n'
                          '  Plot1D.PlotView "%s"\n'
                          '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
                          '    .FileName "%s"\n    .Execute\n  End With' % (i, j, view, fn), 900)
                data[(view, i, j)] = [(f, s) for f, s in t5.load(fn) if BAND[0] <= f <= BAND[1]]
    prj.save()
    de.close()

    worst = lambda k: max(s for _, s in data[k])
    best = lambda k: min(s for _, s in data[k])
    L = ["сетка %d шагов на волну, порты Lg = %s мм, полоса %.1f-%.1f ГГц" % (mesh, lg, *BAND),
         "КСВН (худший / лучший):"]
    for k, nm in ((1, "Н-плечо"), (2, "Е-плечо"), (3, "боковое 3"), (4, "боковое 4")):
        L.append("  порт %d %-10s %.3f / %.3f" % (k, nm, t5.vswr(worst(("magnitudedb", k, k))),
                                               t5.vswr(best(("magnitudedb", k, k)))))
    L.append("Деление (идеал -3,01 дБ):")
    for src, nm in ((1, "из Н-плеча"), (2, "из Е-плеча")):
        for d in (3, 4):
            L.append("  S%d%d %-11s %.2f ... %.2f дБ" % (d, src, nm, best(("magnitudedb", d, src)),
                                                     worst(("magnitudedb", d, src))))
    L.append("Развязки (худшее): Е/Н S21 %.1f дБ, боковые S43 %.1f дБ"
             % (worst(("magnitudedb", 2, 1)), worst(("magnitudedb", 4, 3))))
    for src, nm in ((1, "из Н-плеча"), (2, "из Е-плеча")):
        a, b = data[("phase", 3, src)], data[("phase", 4, src)]
        dif = [abs(((x[1] - y[1]) + 180) % 360 - 180) for x, y in zip(a, b)]
        am, bm = data[("magnitudedb", 3, src)], data[("magnitudedb", 4, src)]
        L.append("Фазы боковых %-11s %.1f ... %.1f град, баланс %.4f дБ"
                 % (nm, min(dif), max(dif), max(abs(x[1] - y[1]) for x, y in zip(am, bm))))
    txt = "\n".join(L)
    (OUT / (name + ".txt")).write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "--make":
        make()
    else:
        check(int(sys.argv[1]), sys.argv[2], sys.argv[3])
