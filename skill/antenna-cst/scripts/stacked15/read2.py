import sys, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries")
import cst.results as cr, numpy as np
m3 = cr.ProjectFile(r"C:\WORK\stacked15\work\Stacked Patch 1,5.cst", allow_interactive=True).get_3d()
def get(tp):
    it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
    return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])
out = {}
f, s = get("1D Results\S-Parameters\S1,1"); out["f"] = f.tolist(); out["s"] = [[z.real, z.imag] for z in s]
for tp in m3.get_tree_items():
    if tp.startswith("1D Results\Probes") and "arfield" in tp: print(tp)
    if tp.startswith("1D Results\Probes") and "arfield" in tp and "Signal" not in tp:
        x, y = get(tp); out[tp] = [x.tolist(), [[z.real, z.imag] for z in y]]
json.dump(out, open(r"C:\WORK\stacked15\res2.json", "w"))
