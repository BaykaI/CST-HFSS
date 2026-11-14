# -*- coding: utf-8 -*-
"""Проверка зондов дальнего поля: имена результатов и совпадение с монитором."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core
import cst.results as cr

P = dict(a1=51, c1=6, a2=10, c2=1, h1=3, h2=8, xp=10)
M = core.Model("tprobe", "coarse", P)
m = M.evaluate(P, cp_check=True)
core.log(core.brief(m), M.logf)
m3 = cr.ProjectFile(str(M.path), allow_interactive=True).get_3d()
names = [n for n in m3.get_tree_items() if "Probe" in n]
core.log("зонды: " + " | ".join(names[:60]), M.logf)
for n in names[:8]:
    it = m3.get_result_item(n, run_id=max(m3.get_run_ids(n)))
    x = np.array(it.get_xdata())
    y = np.array(it.get_ydata())
    k = int(np.argmin(abs(x - 2.45)))
    core.log("%s: n=%d x[0]=%s y(2.45)=%s" % (n, len(x), x[0], y[k]), M.logf)
Et, Ep, cal, cp = m["_ff"][2.45]
core.log("монитор 2.45 (0,0): Et=%s Ep=%s; (45,0): Et=%s Ep=%s" % (Et[0, 0], Ep[0, 0], Et[9, 0], Ep[9, 0]), M.logf)
if cp is not None:
    core.log("CST cp (0,0): left %.4g right %.4g AR %.4g" % tuple(cp[0]), M.logf)
M.close()
core.log("DONE", M.logf)
