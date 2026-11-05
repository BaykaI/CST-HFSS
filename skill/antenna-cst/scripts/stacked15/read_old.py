import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries")
import cst.results as cr, numpy as np
m3 = cr.ProjectFile(sys.argv[1], allow_interactive=True).get_3d()
for t in m3.get_tree_items():
    if t.startswith("1D Results"): print(t)
tp = "1D Results\S-Parameters\S1,1"
it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
f = np.array(it.get_xdata()); s = np.array([complex(z) for z in it.get_ydata()])
db = 20*np.log10(abs(s)); v=(1+abs(s))/(1-abs(s))
for i in range(0, len(f), max(1,len(f)//60)): print("%.3f %.2f %.2f" % (f[i], db[i], v[i]))
i=np.argmin(db); print("min", f[i], db[i])
