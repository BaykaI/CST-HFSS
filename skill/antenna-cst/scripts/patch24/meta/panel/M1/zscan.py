# -*- coding: utf-8 -*-
"""Совместный перебор полюса u: K_стU (импеданс через подогнанную цепь b0) и КЭ (поле) в 2,40-2,50.
Ищем область, где K_стU <= 1,4 и КЭ >= 0,7 одновременно."""
import itertools
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
from zmodel import run  # noqa: E402

rows = []
for fbu, ku, qbu, z in itertools.product(np.arange(2.40, 2.81, 0.025), (0.04, 0.06, 0.08, 0.10, 0.12, 0.15),
                                        (4.0, 6.0, 10.0, 16.0), (0.3, 0.6, 0.9)):
    r = run(fbu, ku, qbu, z, verbose=False)
    rows.append((r["KEmin"], r["Kmax"], fbu, ku, qbu, z, r))
print("Лучшие по сумме штрафов J = max(0, 0,7-КЭmin) + max(0, Kmax-1,4):")
rows.sort(key=lambda t: max(0, 0.7 - t[0]) + max(0, t[1] - 1.4))
for kem, km, fbu, ku, qbu, z, r in rows[:15]:
    print("  f_bu %.3f k_u %.2f Q_bu %4.1f z %.1f | КЭmin %.2f Kmax %.2f | K 2,35..2,55 %s | КЭ>=0,7 %s" % (
        fbu, ku, qbu, z, kem, km, "/".join("%.2f" % x for x in r["K_at"]),
        "-" if r["KE07"] is None else "%.3f-%.3f" % r["KE07"]))
print("\nЛучшие по КЭ при Kmax <= 1,4:")
sel = [t for t in rows if t[1] <= 1.4]
sel.sort(key=lambda t: -t[0])
for kem, km, fbu, ku, qbu, z, r in sel[:10]:
    print("  f_bu %.3f k_u %.2f Q_bu %4.1f z %.1f | КЭmin %.2f Kmax %.2f | КЭ>=0,7 %s" % (
        fbu, ku, qbu, z, kem, km, "-" if r["KE07"] is None else "%.3f-%.3f" % r["KE07"]))
print("\nЛучшие по K при КЭmin >= 0,7:")
sel = [t for t in rows if t[0] >= 0.7]
sel.sort(key=lambda t: t[1])
for kem, km, fbu, ku, qbu, z, r in sel[:10]:
    print("  f_bu %.3f k_u %.2f Q_bu %4.1f z %.1f | КЭmin %.2f Kmax %.2f | K 2,35..2,55 %s" % (
        fbu, ku, qbu, z, kem, km, "/".join("%.2f" % x for x in r["K_at"])))
