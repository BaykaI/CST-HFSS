# Калибровка: усиление по оси из зонда дальнего поля против монитора дальнего поля
import sys
import numpy as np
import cst.results as cr
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import json

tag = sys.argv[1]
path = r"C:\WORK\viv12kv\runs\%s\%s.cst" % (tag, tag)
m3 = cr.ProjectFile(path, allow_interactive=True).get_3d()
items = m3.get_tree_items()
pi = [t for t in items if "E-Farfield" in t and "(90 90 1000)(Phi)" in t and "Probe Signals" not in t][0]
it = m3.get_result_item(pi, run_id=max(m3.get_run_ids(pi)))
fp = np.array(it.get_xdata())
ep = np.array([complex(z) for z in it.get_ydata()])
print("зонд:", pi, " точек", len(fp), " f", fp[0], "..", fp[-1])
m = json.load(open(r"C:\WORK\viv12kv\runs\%s\metrics.json" % tag, encoding="utf-8"))
eta = 376.730313
for fs, G in m["G0"].items():
    f = float(fs)
    e = np.interp(f, fp, np.abs(ep))
    # реализованное усиление при падающей мощности P: G = 4 pi r^2 |E|^2 / (2 eta P); r = 1 м
    g_est = 10 * np.log10(4 * np.pi * e ** 2 / (2 * eta * 0.5))
    print("f=%5.2f  G(монитор)=%6.2f  |E|=%.4g  G(зонд, P=0,5 Вт)=%6.2f  разн=%6.2f" % (f, G, e, g_est, G - g_est))
