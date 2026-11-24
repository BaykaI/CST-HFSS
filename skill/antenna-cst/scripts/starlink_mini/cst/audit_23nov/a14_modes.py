# -*- coding: utf-8 -*-
"""Сравнение расчётов с 6 и 2 модами Флоке при 55° (прежняя раскладка, та же сетка решётки); мощность в высших модах."""
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(r"C:\WORK\starlink_mini\cst\runs")
for a, b in (("chk_tri_phi90", "s2_t55_p090"), ("chk_tri_phi0", "s2_t55_p000")):
    za = np.load(ROOT / a / "data.npz"); zb = np.load(ROOT / b / "data.npz")
    pa = json.load(open(ROOT / a / "metrics.json", encoding="utf-8"))["params"]
    pb = json.load(open(ROOT / b / "metrics.json", encoding="utf-8"))["params"]
    diff = {k: (pa.get(k), pb.get(k)) for k in set(pa) | set(pb) if pa.get(k) != pb.get(k)}
    print("=====", a, "(мод %s)" % pa["nfl"], "против", b, "(мод %s); отличия параметров:" % pb["nfl"], diff)
    f = za["f"]
    print("  ключи 6 мод:", [k for k in za.files if k.startswith("SZmax")])
    for lo, hi in ((10.0, 12.7), (12.7, 14.5), (14.5, 15.2), (15.2, 15.45), (15.45, 15.5)):
        sel = (f >= lo) & (f <= hi)
        d = max(np.abs(za[k][sel] - zb[k][sel]).max() for k in ("S11_11", "S11_21", "S21_11", "S21_21"))
        dt = max(np.abs(np.abs(za[k][sel]) - np.abs(zb[k][sel])).max() for k in ("SZmax1_11", "SZmax1_21", "SZmax2_11", "SZmax2_21"))
        hm = [k for k in za.files if k.startswith("SZmax") and k[5] in "3456"]
        ph = max((np.abs(za[k][sel]) ** 2).max() for k in hm) if hm else 0.0
        # суммарная мощность в высших модах по каждому входу
        psum = 0.0
        for port in ("11", "21"):
            s = sum(np.abs(za[k][sel]) ** 2 for k in hm if k.endswith("_" + port))
            psum = max(psum, float(np.max(s)))
        print("  %5.2f-%5.2f ГГц: макс |ΔS| (порты) %.4f; макс Δ|S_Флоке осн.| %.4f; макс. мощность в одной высшей моде %.4f, сумма по высшим до %.4f" % (
            lo, hi, d, dt, ph, psum))
    # баланс мощности для расчёта с 2 модами около порога
    for z, nm in ((za, a), (zb, b)):
        for port in ("11", "21"):
            refl = np.abs(z["S11_" + port]) ** 2 + np.abs(z["S21_" + port]) ** 2
            rad = sum(np.abs(z[k]) ** 2 for k in z.files if k.startswith("SZmax") and k.endswith("_" + port))
            loss = 1 - refl - rad
            i1 = int(np.argmin(np.abs(f - 15.40))); i2 = int(np.argmin(np.abs(f - 15.49)))
            print("    %s вход %s: 1 - отраж. - излуч.(учтённые моды): на 15,40 ГГц %.3f, на 15,49 ГГц %.3f" % (nm, port[0], loss[i1], loss[i2]))
