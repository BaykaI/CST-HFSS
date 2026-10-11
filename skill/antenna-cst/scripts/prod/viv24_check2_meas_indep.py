# -*- coding: utf-8 -*-
"""Независимый пересчёт цифр измерения из s1p пакета и расчёта из проекта CST пакета (cst.results)."""
import numpy as np
from pathlib import Path
P = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Vivaldi_2.4GHz_91x171")
rows = [l.split() for l in open(P / "04_Характеристики/Измерения_17.09.2026/2.4ГГц.s1p", encoding="utf-8") if l.strip() and l[0] not in "!#"]
a = np.array(rows, float); f = a[:, 0] / 1e9; g = 10 ** (a[:, 1] / 20); v = (1 + g) / (1 - g)
def segs(f, v, lim):
    out = []; ok = v <= lim; i = 0
    while i < len(f):
        if ok[i]:
            j = i
            while j + 1 < len(f) and ok[j + 1]: j += 1
            lo = f[i] if i == 0 else np.interp(lim, [v[i], v[i - 1]], [f[i], f[i - 1]])
            hi = f[j] if j == len(f) - 1 else np.interp(lim, [v[j], v[j + 1]], [f[j], f[j + 1]])
            out.append((round(lo, 4), round(hi, 4))); i = j + 1
        else: i += 1
    return out
def rep(tag, f, v):
    print(tag, "точек", len(f), "%.3f-%.3f" % (f[0], f[-1]))
    print("  <=2:", segs(f, v, 2.0)); print("  <=1,5:", segs(f, v, 1.5))
    m = (f >= 2.3 - 1e-9) & (f <= 2.5 + 1e-9)
    print("  2,3-2,5: %.3f..%.3f; в 2,3/2,4/2,5: %s" % (v[m].min(), v[m].max(), ["%.3f" % np.interp(x, f, v) for x in (2.3, 2.4, 2.5)]))
    i = np.argmin(v); print("  мин %.3f на %.4f" % (v[i], f[i]))
    m = (f >= 2.85) & (f <= 3.3); i = np.argmax(v[m]); print("  пик 2,85-3,3: %.3f на %.4f" % (v[m][i], f[m][i]))
    for lo, hi in ((1.6, 1.9), (2.0, 2.2)):
        m = (f >= lo) & (f <= hi); print("  %g-%g: %.3f..%.3f" % (lo, hi, v[m].min(), v[m].max()))
rep("ИЗМЕРЕНИЕ", f, v)
import cst.results as cr
pf = cr.ProjectFile(str(P / "02_CST/Vivaldi_2.4GHz_91x171.cst"), allow_interactive=True).get_3d()
it = pf.get_result_item(r"1D Results\S-Parameters\S1,1", run_id=max(pf.get_run_ids(r"1D Results\S-Parameters\S1,1")))
fc = np.array(it.get_xdata(), float); sc = np.abs(np.array(it.get_ydata(), complex)); vc = (1 + sc) / (1 - sc)
rep("РАСЧЁТ (проект пакета)", fc, vc)
for k in ("Rad. Efficiency [1]", "Tot. Efficiency [1]"):
    p = "1D Results\Efficiencies\\" + k
    it = pf.get_result_item(p, run_id=max(pf.get_run_ids(p)))
    x = np.array(it.get_xdata()); y = np.abs(np.array(it.get_ydata(), complex))
    print(k, " ".join("%.1f:%.1f%%" % (a, 100 * b) for a, b in zip(x, y)))
for nm in ("Loss in Dielectrics", "Loss in Metals", "Power Accepted"):
    p = "1D Results\Power\Excitation [1]\\" + nm
    it = pf.get_result_item(p, run_id=max(pf.get_run_ids(p)))
    x = np.array(it.get_xdata()); y = np.array(it.get_ydata(), complex).real
    print(nm, "@2.4:", float(np.interp(2.4, x, y)))
tr = pf.get_tree_items()
print("Farfields:", len([t for t in tr if t.startswith("Farfields\\")]), [t for t in tr if t.startswith("Farfields\\")][:3])
print("run_ids S11:", pf.get_run_ids(r"1D Results\S-Parameters\S1,1"))
