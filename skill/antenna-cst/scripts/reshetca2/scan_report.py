# -*- coding: utf-8 -*-
"""Сводка сканирования: python scan_report.py base1 base2 ...  (варианты base, base_E20, base_H20, base_D20)
-> печать + итог\\Сканирование_таблица.csv"""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
from metrics import beam2d, metrics, vs_stats, W  # noqa: E402

ru = lambda s: s.replace(".", ",")
CASES = [("", "нормаль"), ("_E20", "20° E-пл."), ("_H20", "20° H-пл."), ("_D20", "20°+20° (θ 28,9°, φ 45°)")]
rows = []
for base in sys.argv[1:]:
    for suf, cname in CASES:
        n = base + suf
        if not os.path.exists("%s/%s_out/summary.json" % (W, n)):
            continue
        o = metrics(n)
        vw, vm = vs_stats(o, 33, 35)
        line = [base, cname]
        txt = "%-26s %-26s" % (base, cname)
        worst = -99
        for f in ("33", "34", "35"):
            b = beam2d(n, f)
            worst = max(worst, b["sll"])
            line += [ru("%.1f" % b["Dmax"]), "%s/%s" % (ru("%.0f" % b["th"]), ru("%.0f" % b["ph"])), ru("%.0f" % b["hpbw"]), ru("%.1f" % b["sll"])]
            txt += " | %s: %.1f дБи θ%2.0f° φ%3.0f° 2θ %2.0f° УБЛ %5.1f (у θ%.0f° φ%.0f°)" % (f, b["Dmax"], b["th"], b["ph"], b["hpbw"], b["sll"],
                                                                                    b["sll_at"][0], b["sll_at"][1])
        txt += " | КСВН 33–35 худш. %.2f" % vw
        line += [ru("%.1f" % worst), ru("%.2f" % vw)]
        rows.append(line)
        print(txt)
with open(r"C:\Users\koste\HFSS\reshetca2_review\итог\Сканирование_таблица.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["вариант", "луч"] + sum([["КНД %s, дБи" % f, "θ/φ макс. %s" % f, "2θ0,5 %s, °" % f, "УБЛ %s, дБ" % f] for f in ("33", "34", "35")], [])
               + ["худший УБЛ 33–35, дБ", "активный КСВН макс. 33–35"])
    w.writerows(rows)
