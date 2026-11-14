# -*- coding: utf-8 -*-
"""Перерисовка листов 03_Чертежи пакетов rodarr по ЕСКД (без CST: геометрия из STL пакета, параметры из макроса .bas).

  python redraw_gost.py [arr8 cross48 ps_dual ps_toroid rad_rect rad_tri] [--out <папка>]

Без --out пишет прямо в 03_Чертежи пакетов в «Антенны в продакшн» (PDF + PNG 110 dpi + DXF листа, те же имена);
DXF «1-1» (контуры для станка) и прочие файлы не трогает. Печатает наезды (sh.check())."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import draw_rodarr as D  # noqa: E402
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702

LIB = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн")
DATA = Path(__file__).resolve().parent.parent / "data"
PK = {
    "arr8": ("ФАР_1x8_стержни_ФВ-тороид_скан±30_13.6-15ГГц_14.3ГГц", "Решётка_1x8_луч30_CST2024.bas", "Чертежи_ФАР_1x8.pdf"),
    "cross48": ("ФАР_крест48_стержни_ФВ-двухмодовый_вентили_скан±30_13.6-15ГГц_14.3ГГц", "Крест48_излучатели_CST2024.bas",
                "Чертежи_крест48.pdf"),
    "ps_dual": ("ФВ_двухмодовый_стержень3.2_скобы_Li-феррит_13.6-15ГГц_14.3ГГц", "PS_dual_final_CST2024.bas",
                "Чертежи_ФВ_двухмодовый.pdf"),
    "ps_toroid": ("ФВ_тороид_волновод10x5_Li-феррит_13.6-15ГГц_14.3ГГц", "PS_toroid_CST2024.bas", "Чертежи_ФВ_тороид.pdf"),
    "rad_rect": ("Излучатель_стержень_сетка12x10_Rexolite_13.6-15ГГц_14.3ГГц", "Ячейка_rect_CST2024.bas",
                 "Чертежи_излучатель_rect.pdf"),
    "rad_tri": ("Излучатель_стержень_треуг-сетка11x9_±45°_Rexolite_13.6-15ГГц_14.3ГГц", "Ячейка_tri_CST2024.bas",
                "Чертежи_излучатель_tri.pdf"),
}


def cross_layout():
    lay = json.load(open(DATA / "layout_cross4.json"))
    nx, ny = lay["layout"]
    xy = np.array([((ix - (nx - 1) / 2) * lay["dx"], (iy - (ny - 1) / 2) * lay["dy"]) for ix, iy in lay["cells"]])
    rx, ry = abs(xy[:, 0]).max() + 6, abs(xy[:, 1]).max() + 5
    W = (0.35 + 0.65 * np.cos(np.pi * xy[:, 0] / (2 * rx)) ** 2) * (0.35 + 0.65 * np.cos(np.pi * xy[:, 1] / (2 * ry)) ** 2)
    return xy, W, rx, ry


def build(tag):
    name, bas, pdf = PK[tag]
    root = _libpath.pkg_dir(name, LIB)
    P = D.R.params_bas(root / "02_CST" / bas)
    if tag == "ps_toroid":
        sh = D.sheets_ps_toroid(root, P)
    elif tag == "ps_dual":
        import draw_ps_dual
        sh = draw_ps_dual.sheets_ps_dual(root, P)
    elif tag in ("rad_rect", "rad_tri"):
        import draw_rad
        sh = draw_rad.sheets_rad(root, P, tag[4:])
    elif tag == "arr8":
        import draw_arrays
        m30 = [P["msign%d" % (i + 1)] * P["mlev%d" % (i + 1)] for i in range(int(P["N"]))]
        sh = draw_arrays.sheets_arr8(root, P, m30)
    else:
        import draw_arrays
        xy, W, rx, ry = cross_layout()
        sh = draw_arrays.sheets_cross48(root, P, xy, W, rx, ry)
    return root, pdf, sh


def main():
    argv = sys.argv[1:]
    out = None
    if "--out" in argv:
        i = argv.index("--out")
        out = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    args = argv
    tags = args or list(PK)
    total = 0
    for tag in tags:
        root, pdf, sheets = build(tag)
        od = (out / tag) if out else (root / "03_Чертежи")
        od.mkdir(parents=True, exist_ok=True)
        bad = D.save_all(sheets, od, pdf, log=lambda s: print("  ", s))
        (od / "README.txt").write_text(D.readme_text(tag, root.name), encoding="utf-8")
        total += len(bad)
        print("%-10s листов %d, наездов %d -> %s" % (tag, len(sheets), len(bad), od), flush=True)
    print("всего наездов:", total)


if __name__ == "__main__":
    main()
