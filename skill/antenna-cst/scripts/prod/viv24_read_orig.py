# -*- coding: utf-8 -*-
"""Выгрузить результаты исходного расчёта разработчика (CST 2020, FD 2,3-2,5 ГГц) из сконвертированной копии."""
import numpy as np
import cst.results as cr

P = r"C:\WORK\prod\viv24\conv\Vivaldi_freq.cst"
pf = cr.ProjectFile(P, allow_interactive=True)
m3 = pf.get_3d()
out = {}
for key, path in (("s11", r"1D Results\S-Parameters\S1,1"), ("erad", r"1D Results\Efficiencies\Rad. Efficiency [1]"),
                  ("etot", r"1D Results\Efficiencies\Tot. Efficiency [1]"), ("zl", r"1D Results\Port Information\Line Impedance\1(1)"),
                  ("zref", r"1D Results\Reference Impedance\ZRef 1(1)")):
    ids = m3.get_run_ids(path)
    it = m3.get_result_item(path, run_id=ids[-1])
    x = np.array(it.get_xdata()); y = np.array(it.get_ydata())
    out[key + "_f"] = x; out[key] = y
    print(key, "runs", ids, "n", len(x), "f", x[0], x[-1], "y0", y[0], "ymid", y[len(y) // 2])
np.savez(r"C:\WORK\prod\viv24\res\orig_fd.npz", **out)
s = out["s11"]; v = (1 + abs(s)) / (1 - abs(s))
print("VSWR orig 2.3-2.5: min %.3f max %.3f" % (v.min(), v.max()))
for f0 in (2.3, 2.35, 2.4, 2.45, 2.5):
    i = np.argmin(abs(out["s11_f"] - f0)); print(f0, "VSWR %.3f" % v[i], "S11 dB %.2f" % (20 * np.log10(abs(s[i]))))
