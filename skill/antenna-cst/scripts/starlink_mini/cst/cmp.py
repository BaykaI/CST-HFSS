# -*- coding: utf-8 -*-
"""Сводка вариантов: полное отражение на мост, AR, частоты минимумов |S11|,|S22| (резонансы щелей).
  cmp.py tag1 tag2 ..."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import post  # noqa: E402


def mins(f, s, thr=-6):
    d = 20 * np.log10(np.abs(s))
    return [f[i] for i in range(1, len(f) - 1) if d[i] < d[i - 1] and d[i] <= d[i + 1] and d[i] < thr]


print("%-14s %6s %6s %6s %6s  %s" % ("вариант", "K_пр", "K_пер", "КЭ_пр", "КЭ_пер", "мин. полного отражения R, ГГц | S21 пр/пер, дБ"))
for t in sys.argv[1:]:
    try:
        o, m = post.analyze(t)
    except Exception as e:  # noqa: BLE001
        print(t, "нет данных", e)
        continue
    f = o["f"]
    rx, tx = (f >= 10.7) & (f <= 12.7), (f >= 14.0) & (f <= 14.5)
    eR, eL = o["eR"], o["eL"]
    ke = lambda ar: 10 ** (-ar / 20)
    print("%-14s %6.2f %6.2f %6.2f %6.2f  %s | %.1f / %.1f" % (
        t, post.vs(eR)[rx].max(), post.vs(eL)[tx].max(), ke(o["AR_R"][rx].max()), ke(o["AR_L"][tx].max()),
        " ".join("%.2f" % v for v in mins(f, eR, thr=-8)),
        20 * np.log10(abs(o["s12"][rx]).max()), 20 * np.log10(abs(o["s12"][tx]).max())))
