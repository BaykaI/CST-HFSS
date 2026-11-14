# -*- coding: utf-8 -*-
"""Просмотр S11 (и сопротивления) сохранённого проекта: peek.py <проект.cst> [run_id]"""
import sys

import numpy as np
import cst.results as cr

m3 = cr.ProjectFile(sys.argv[1], allow_interactive=True).get_3d()
tp = "1D Results\\S-Parameters\\S1,1"
rid = int(sys.argv[2]) if len(sys.argv) > 2 else max(m3.get_run_ids(tp))
it = m3.get_result_item(tp, run_id=rid)
f = np.array(it.get_xdata(), float)
s = np.array(it.get_ydata(), complex)
try:
    zl = m3.get_result_item("1D Results\\Port Information\\Line Impedance\\1(1)", run_id=rid)
    print("Line impedance:", np.array(zl.get_ydata())[:3])
except Exception as e:
    print("нет Line Impedance", e)
z = 48.5 * (1 + s) / (1 - s)
for k in range(0, len(f), max(1, len(f) // 45)):
    print("%.3f  |S11| %6.2f дБ  Z = %7.1f %+7.1fj" % (f[k], 20 * np.log10(abs(s[k])), z[k].real, z[k].imag))
