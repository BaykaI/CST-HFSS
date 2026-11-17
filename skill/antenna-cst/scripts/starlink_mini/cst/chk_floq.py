# -*- coding: utf-8 -*-
"""Частоты среза высших мод Флоке (проверка типа решётки): chk_floq.py tag"""
import sys

import cst.results as cr

tag = sys.argv[1]
m3 = cr.ProjectFile(r"C:\WORK\starlink_mini\cst\runs\%s\%s.cst" % (tag, tag), allow_interactive=True).get_3d()
for k in range(3, int(sys.argv[2]) + 1 if len(sys.argv) > 2 else 11):
    t = "1D Results\\Port Information\\Cutoff Frequency\\Zmax(%d)" % k
    it = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
    y = it.get_ydata()
    y = y if isinstance(y, (list, tuple)) else [y]
    print("мода %d: срез %.2f ГГц" % (k, float(y[len(y) // 2])))
print("теория: треугольная сетка с шагом 12,3 -> 6 мод на 28,16 ГГц; прямоугольная 12,3 x 10,65 -> 2 моды 24,37, затем 28,16")
