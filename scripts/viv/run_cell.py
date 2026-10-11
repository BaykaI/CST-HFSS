# -*- coding: utf-8 -*-
"""Расчёт ячейки Вивальди при заданном угле сканирования (FD, тетраэдры).

  run_cell.py <проект.cst> <theta> <phi> <метка> [имя=значение ...]

Копирует проект в work/<метка>.cst, задаёт параметры, считает, выгружает
активный |S11| (волноводный порт при фазировании соседей по углу) и
передачу в плоские волны порта Флоке -> out/<метка>_*.txt, печатает
худший КСВН в полосе 13,5-15 ГГц. Свой экземпляр CST, тихий режим."""
import math
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci
import cst.results as cr

BAND = (13.5, 15.0)
W = Path(r"C:\WORK\viv")


def vswr(db):
    r = 10 ** (db / 20)
    return (1 + r) / (1 - r)


def main():
    src, theta, phi, tag = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    extra = dict(a.split("=", 1) for a in sys.argv[5:])
    dst = W / "work" / (tag + ".cst")
    dst.parent.mkdir(exist_ok=True)
    (W / "out").mkdir(exist_ok=True)
    for p in (dst, dst.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(src, dst)
    shutil.copytree(src.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    prj = de.open_project(str(dst))
    V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
    pars = dict(theta=theta, phi=phi, **extra)
    V("\n".join('  StoreParameter "%s", "%s"' % kv for kv in pars.items()) +
      "\n  RebuildOnParametricChange False, False", 1800)
    t0 = time.time()
    V("  FDSolver.Start", 7200)
    dt = (time.time() - t0) / 60
    prj.save()
    de.close()

    m3 = cr.ProjectFile(str(dst), allow_interactive=True).get_3d()
    names = [n for n in m3.get_tree_items() if n.startswith("1D Results\\S-Parameters\\")]
    res = {}
    for n in names:
        it = m3.get_result_item(n)
        x = list(it.get_xdata())
        y = [20 * math.log10(max(abs(complex(v)), 1e-12)) for v in it.get_ydata()]
        short = n.split("\\")[-1].replace(",", "_").replace("(", "").replace(")", "")
        with open(W / "out" / ("%s_%s.txt" % (tag, short)), "w") as f:
            for a, b in zip(x, y):
                f.write("%.5f %.4f\n" % (a, b))
        res[n.split("\\")[-1]] = (x, y)
    s11 = res.get("S1(1),1(1)") or res.get("S1,1")
    if s11:
        band = [v for f, v in zip(*s11) if BAND[0] <= f <= BAND[1]]
        print("%s theta=%s phi=%s: активный КСВН в полосе макс %.3f (S11 %.1f дБ), %.1f мин"
              % (tag, theta, phi, vswr(max(band)), max(band), dt), flush=True)
    print("результаты:", ", ".join(res), flush=True)


if __name__ == "__main__":
    main()
