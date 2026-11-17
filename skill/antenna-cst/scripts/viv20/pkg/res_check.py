# -*- coding: utf-8 -*-
"""Чтение результатов проекта пакета без решателя (cst.results, копия проекта bascheck\ref)."""
import sys
import numpy as np
import cst.results as cr
sys.stdout.reconfigure(encoding="utf-8")
pf = cr.ProjectFile(r"C:\WORK\viv20\pkg\bascheck\ref\ref.cst", allow_interactive=True)
m = pf.get_3d()
items = m.get_tree_items()
print(len(items), [i for i in items if "S-Param" in i or "Efficien" in i][:10])
r = m.get_result_item(r"1D Results\S-Parameters\S1,1")
f = np.array(r.get_xdata()); s = np.array(r.get_ydata())
g = np.abs(s); v = (1 + g) / (1 - g)
sel = (f >= 1.3125) & (f <= 1.6875)
print("точек", len(f), "f %.3f..%.3f" % (f[0], f[-1]), "K_стU макс в полосе %.4f" % v[sel].max())
ff = [i for i in items if i.startswith("Farfields")]
print("ДН:", ff[:10])
