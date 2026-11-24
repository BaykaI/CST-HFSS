# -*- coding: utf-8 -*-
"""Полюс u + общий сдвиг мод патча (нагрузка платой петли) : K_стU и КЭ в 2,40-2,50."""
import itertools
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
from zmodel import run  # noqa: E402

for dfu, dfv in ((0.0, 0.0), (-0.010, -0.010), (-0.020, -0.020), (-0.030, -0.020), (-0.010, 0.0), (-0.020, -0.010)):
    rows = []
    for fbu, ku, qbu, z in itertools.product(np.arange(2.45, 2.81, 0.025), (0.04, 0.05, 0.06, 0.07, 0.08, 0.10),
                                            (6.0, 10.0, 16.0), (0.3, 0.6, 0.9)):
        r = run(fbu, ku, qbu, z, dfu=dfu, dfv=dfv, verbose=False)
        rows.append((r["KEmin"], r["Kmax"], fbu, ku, qbu, z, r))
    rows.sort(key=lambda t: max(0, 0.72 - t[0]) * 2 + max(0, t[1] - 1.35))
    print("сдвиг мод патча u %+.0f v %+.0f МГц: лучшие (цель КЭmin >= 0,72, Kmax <= 1,35)" % (1000 * dfu, 1000 * dfv))
    for kem, km, fbu, ku, qbu, z, r in rows[:5]:
        print("  f_bu %.3f k_u %.2f Q_bu %4.1f z %.1f | КЭmin %.2f Kmax %.2f | K 2,35..2,55 %s | КЭ>=0,7 %s | K<=1,4 %s" % (
            fbu, ku, qbu, z, kem, km, "/".join("%.2f" % x for x in r["K_at"]),
            "-" if r["KE07"] is None else "%.3f-%.3f" % r["KE07"], "-" if r["K14"] is None else "%.3f-%.3f" % tuple(r["K14"])))
# без полюса, только сдвиг: для сравнения
print("\nБез полюса u, только сдвиг мод:")
for dfu, dfv in ((0.0, 0.0), (-0.010, -0.010), (-0.020, -0.020)):
    r = run(3.5, 0.0, 6.0, 0.0, dfu=dfu, dfv=dfv, verbose=False)
    print("  сдвиг %+.0f/%+.0f: КЭmin %.2f Kmax %.2f КЭ>=0,7 %s" % (1000 * dfu, 1000 * dfv, r["KEmin"], r["Kmax"],
                                                                "-" if r["KE07"] is None else "%.3f-%.3f" % r["KE07"]))
