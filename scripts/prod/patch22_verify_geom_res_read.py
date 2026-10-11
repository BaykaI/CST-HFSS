# -*- coding: utf-8 -*-
import cst.results as cr, numpy as np, sys
for name in ("Patch_Uslot_2.2-2.9GHz_KB6160", "Patch_Uslot_ishodnaya_model"):
    path = r"C:\WORK\prod\patch22\verify_geom\cst\%s.cst" % name
    pf = cr.ProjectFile(path, allow_interactive=True)
    p3 = pf.get_3d()
    items = p3.get_tree_items()
    print("####", name, "items", len(items))
    for it in items:
        if True:
            print("  ", it)
    print("run ids", p3.get_run_ids(r"1D Results\S-Parameters\S1,1"))
    for rid in p3.get_run_ids(r"1D Results\S-Parameters\S1,1")[-1:]:
        r = p3.get_result_item(r"1D Results\S-Parameters\S1,1", run_id=rid)
        f = np.array(r.get_xdata()); s = np.array(r.get_ydata())
        m = np.abs(s); v = (1 + m) / (1 - m)
        sel = (f >= 2.2 - 1e-9) & (f <= 2.9 + 1e-9)
        i = np.argmax(v[sel])
        print("  run", rid, "f", f[0], f[-1], len(f), "VSWR max %.4f at %.4f" % (v[sel][i], f[sel][i]))
        for ff in (2.2, 2.35, 2.55, 2.7, 2.9):
            j = np.argmin(abs(f - ff)); print("     %.3f VSWR %.3f" % (f[j], v[j]))
