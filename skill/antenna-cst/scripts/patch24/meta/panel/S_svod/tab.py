# -*- coding: utf-8 -*-
"""Сводная таблица готовых прогонов (только чтение runs/<тег>/data.npz и metrics.json).
  tab.py [тег ...]   (без аргументов - все прогоны)
Колонки: полоса K<=1,4 вокруг 2,45; связная полоса КЭ>=0,7 на оси вокруг максимума КЭ (а не только вокруг 2,45),
её ширина; максимум КЭ на оси и где; худшие КЭ ось/конус в 2,40-2,50; D_полн и D_R в зените на 2,45; доля вверх нет."""
import glob
import json
import os
import sys

import numpy as np

RUNS = r"C:\WORK\patch24\meta\runs"


def band_around(x, ok, i0):
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(x) - 1 and ok[hi + 1]:
        hi += 1
    return float(x[lo]), float(x[hi])


def row(tag):
    d = np.load(os.path.join(RUNS, tag, "data.npz"))
    m = json.load(open(os.path.join(RUNS, tag, "metrics.json"), encoding="utf-8"))
    f, s = d["f"], d["s11"]
    g = np.abs(s)
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    fa, ra = d["probe_0_0_f"], d["probe_0_0_r"]
    cone = None
    for kk in d.files:
        if kk.startswith("probe_45_") and kk.endswith("_r"):
            r = np.interp(fa, d[kk[:-2] + "_f"], d[kk])
            cone = r if cone is None else np.minimum(cone, r)
    i45 = int(np.argmin(np.abs(f - 2.45)))
    kb = band_around(f, k <= 1.4, i45)
    sel = (fa >= 2.2) & (fa <= 2.75)
    im = int(np.argmax(np.where(sel, ra, -9)))
    eb = band_around(fa, ra >= 0.7, im)
    sb = (fa >= 2.40 - 1e-9) & (fa <= 2.50 + 1e-9)
    sk = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)
    ffq = d["ff_freqs"]
    j = int(np.argmin(np.abs(ffq - 2.45)))
    Dt = 10 * np.log10(d["grz"][j] / d["tot"][j])
    DR = m.get("D_R_dbi", {}).get("2.450", float("nan"))
    fmt = lambda b: "-" if not b else "%.3f-%.3f(%3d)" % (b[0], b[1], round(1000 * (b[1] - b[0])))
    print("%-20s K<=1,4 %-20s КЭ>=0,7 ось %-20s КЭmax %.2f@%.3f | 2,40-2,50: Kmax %.2f КЭось min %.2f конус min %.2f | "
          "Dполн %.2f D_R %.2f" % (tag, fmt(kb), fmt(eb), ra[im], fa[im], k[sk].max(), ra[sb].min(), cone[sb].min(), Dt, DR))


tags = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RUNS, "*", "metrics.json")))
for t in tags:
    try:
        row(t)
    except Exception as e:
        print("%-20s ошибка %r" % (t, e))
