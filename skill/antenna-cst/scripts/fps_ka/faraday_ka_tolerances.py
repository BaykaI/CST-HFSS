# -*- coding: utf-8 -*-
"""Сводка вариантов ячейки (допуски и технологичные варианты): cell/var_<tag>.json (m = +1, нормальное падение)
против финальной модели cell/mp1.00.json → cell/tolerances.txt."""
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import faraday_ka_cell_post as CP  # noqa: E402
from faraday_ka_scan_post import smat  # noqa: E402

D = os.path.join(CP.ROOT, "cell")
ru = lambda x, nd=1: ("%.*f" % (nd, x)).replace(".", ",")
NAMES = {"final": "финальная модель (керамика без зазора)",
         "gap01": "воздушный зазор 0,01 мм вокруг керамики",
         "gap02": "воздушный зазор 0,02 мм вокруг керамики",
         "met02": "металлизированная керамика, зазор 0,02 мм",
         "met05": "металлизированная керамика, зазор 0,05 мм",
         "eps97": "керамика ε 9,7 (−3 %)",
         "eps103": "керамика ε 10,3 (+3 %)",
         "noabs": "без поглощающей пластины",
         "techA": "монотонный профиль: заполнение Ø2,2",
         "techB": "монотонный профиль: заполнение Ø2,2, ступень Ø2,0",
         "techAna": "монотонный профиль Ø2,2 без пластины",
         "cone12": "конус 12 мм", "cone9": "конус 9 мм", "cone21": "конус 21 мм", "cone22": "конус 22,5 мм", "cone24": "конус 24 мм", "cone27": "конус 27 мм"}


def row(fn):
    f, S = smat(json.load(open(fn)))
    r = max((CP.analyse(f, S, sg) for sg in (1, -1)), key=lambda r: r["amp"])
    i0 = int(np.argmin(abs(f - CP.F0)))
    return [ru(r["il"][i0], 2), ru(r["il"].max()), ru(r["rl"].max()), ru(np.median(r["rl"])),
            "%d" % round(100 * (r["rl"] < -15).mean()), ru(r["xp"].max())]


def main():
    files = [("final", os.path.join(D, "mp1.00.json"))]
    for fn in sorted(glob.glob(os.path.join(D, "var_*.json"))):
        tag = os.path.basename(fn)[4:-5]
        if "_t" not in tag:
            files.append((tag, fn))
    head = ["вариант", "потери 34 ГГц, дБ", "потери макс, дБ", "|Γ| макс, дБ", "|Γ| медиана, дБ",
            "доля полосы |Γ|≤−15 дБ, %", "ортог. макс, дБ"]
    lines = ["Допуски и варианты элемента в решётке (m = +1, нормальное падение, 32–36 ГГц)", " | ".join(head)]
    for tag, fn in files:
        lines.append(" | ".join([NAMES.get(tag, tag)] + row(fn)))
    open(os.path.join(D, "tolerances.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
