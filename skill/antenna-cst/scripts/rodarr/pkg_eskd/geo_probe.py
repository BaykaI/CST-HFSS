# -*- coding: utf-8 -*-
"""Проба геометрии пакетов rodarr: оболочки, габариты, объёмы групповых STL; параметры из .bas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "lib"))
import rodgost as R  # noqa: E402

LIB = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн")
for d in sorted(LIB.iterdir()):
    if not d.is_dir() or not (d.name.startswith("ФАР_") or d.name.startswith("ФВ_") or d.name.startswith("Излучатель_стержень")):
        continue
    print("=====", d.name)
    for f in sorted((d / "01_STEP_STL").glob("*.stl")):
        t = R.read_stl(f)
        sh = R.shells(t)
        g = R.Geo(d, {"x": f.stem})
        bb = g.bbox("x")
        print("  %-40s tri %6d  оболочек %3d  V=%9.2f мм3  bbox %s" % (f.stem, len(t), len(sh), g.volume("x"),
                                                                      " ".join("%.3f" % v for v in bb)))
    for b in (d / "02_CST").glob("*.bas"):
        P = R.params_bas(b)
        print("  ", b.name, {k: round(v, 4) for k, v in P.items()})
