# -*- coding: utf-8 -*-
import numpy as np, cst.results as cr
from pathlib import Path
R = Path(r"C:\WORK\prod\viv24")
def vs(p):
    pf = cr.ProjectFile(str(p), allow_interactive=True).get_3d()
    path = r"1D Results\S-Parameters\S1,1"
    it = pf.get_result_item(path, run_id=max(pf.get_run_ids(path)))
    f = np.array(it.get_xdata(), float); g = np.abs(np.array(it.get_ydata(), complex)); return f, (1 + g) / (1 - g), pf
def segs(f, v, lim):
    out = []; ok = v <= lim; i = 0
    while i < len(f):
        if ok[i]:
            j = i
            while j + 1 < len(f) and ok[j + 1]: j += 1
            lo = f[i] if i == 0 else np.interp(lim, [v[i], v[i - 1]], [f[i], f[i - 1]])
            hi = f[j] if j == len(f) - 1 else np.interp(lim, [v[j], v[j + 1]], [f[j], f[j + 1]])
            out.append("%.3f-%.3f" % (lo, hi)); i = j + 1
        else: i += 1
    return out
for tag in ("nom", "tol_e42", "tol_e46", "tol_h143", "tol_fine"):
    f, v, pf = vs(R / "run" / tag / "Vivaldi_2.4GHz_91x171.cst")
    m = (f >= 2.3 - 1e-9) & (f <= 2.5 + 1e-9); mm = (f >= 2.85) & (f <= 3.3); k = np.argmax(v[mm])
    print(tag, "в полосе <= %.3f;" % v[m].max(), "<=1,5", segs(f, v, 1.5), "пик %.3f на %.3f" % (v[mm][k], f[mm][k]))
# исходный проект разработчика (копия src)
try:
    f, v, pf = vs(R / "src" / "Vivaldi_freq.cst")
    print("разработчик: %.3f-%.3f ГГц, КСВН %.3f..%.3f" % (f[0], f[-1], v.min(), v.max()))
    for k in ("Rad. Efficiency [1]",):
        p = "1D Results\Efficiencies\\" + k
        try:
            it = pf.get_result_item(p, run_id=max(pf.get_run_ids(p)))
            print(k, list(zip(it.get_xdata(), np.abs(np.array(it.get_ydata(), complex)).round(4))))
        except Exception as e:
            print("нет", k, e)
    print([t for t in pf.get_tree_items() if "ffic" in t or "arfield" in t][:10])
except Exception as e:
    print("разработчик: ошибка", e)
a = np.loadtxt(R / "in" / "VivaldiDN.txt", skiprows=2)
print("VivaldiDN.txt:", open(R / "in" / "VivaldiDN.txt", encoding="latin-1").readline().strip()[:200])
i = np.argmax(a[:, 2]); print("  макс %.2f при %s; строк %d" % (a[i, 2], a[i, :2], len(a)))
w = np.cos(np.radians(a[:, 1])); print("  среднее lin (вес cos(El)):", (10 ** (a[:, 2] / 10) * w).sum() / w.sum())
