# -*- coding: utf-8 -*-
r"""Чтение готовых 1D-результатов итогового проекта (только чтение, cst.results, без DE и решателя) -> cst/res1d.npz:
КПД излучения и полный КПД по частоте. "C:\Program Files\CST Studio Suite 2026\Python\python.exe" cst_read.py"""
import sys
import numpy as np
import cst.results as cr
sys.stdout.reconfigure(encoding="utf-8")
p = cr.ProjectFile(r"C:\WORK\viv7kv\runs\N200P2_8ba9c5d3\N200P2_8ba9c5d3.cst", allow_interactive=True).get_3d()
out = {}
for key, it in (("rad", r"1D Results\Efficiencies\Rad. Efficiency [1]"), ("tot", r"1D Results\Efficiencies\Tot. Efficiency [1]")):
    r = p.get_result_item(it)
    x, y = np.array(r.get_xdata(), float), np.array(r.get_ydata())
    out[key + "_f"], out[key] = x, (np.abs(y) if np.iscomplexobj(y) else y)
    print(key, len(x), x[:3], out[key][:3], out[key].min(), out[key].max())
np.savez(r"C:\WORK\viv7kv\pkg\cst\res1d.npz", **out)
