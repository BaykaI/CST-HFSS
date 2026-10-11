# -*- coding: utf-8 -*-
import cst.results as cr, numpy as np
for name in ("Patch_Uslot_2.2-2.9GHz_KB6160", "Patch_Uslot_ishodnaya_model"):
    p3 = cr.ProjectFile(r"C:\WORK\prod\patch22\verify_geom\cst\%s.cst" % name, allow_interactive=True).get_3d()
    print("##", name)
    for it in (r"1D Results\Efficiencies\Rad. Efficiency [1]", r"1D Results\Efficiencies\Tot. Efficiency [1]"):
        rid = p3.get_run_ids(it)[-1]
        r = p3.get_result_item(it, run_id=rid); f = np.array(r.get_xdata()); y = np.array(r.get_ydata())
        if np.iscomplexobj(y): y = np.abs(y)
        sel = (f >= 2.2) & (f <= 2.9)
        print(" ", it[-26:], "run", rid, "n", len(f), "min %.4f max %.4f" % (y[sel].min(), y[sel].max()), "f", f[sel][[0, -1]])
    it = r"Tables\1D Results\Gain (IEEE),Phi=0.0,Max. Value (Subrange)"
    try:
        rid = p3.get_run_ids(it)[-1]; r = p3.get_result_item(it, run_id=rid)
        f = np.array(r.get_xdata()); y = np.array(r.get_ydata()).real
        print("  GainIEEE table", list(zip(np.round(f, 3), np.round(y, 3)))[:40])
    except Exception as e: print(" table err", e)
