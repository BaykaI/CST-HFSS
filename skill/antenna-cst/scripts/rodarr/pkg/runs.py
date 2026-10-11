import sys, json
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.results as cr
for p in sys.argv[1:]:
    pf = cr.ProjectFile(r"C:\Users\koste\HFSS\CST_Ku_rod_array\%s" % p, allow_interactive=True)
    m3 = pf.get_3d()
    items = m3.get_tree_items()
    sp = [i for i in items if i.startswith("1D Results\S-Parameters")]
    print("==", p, len(items), sp[:6])
    if sp:
        ids = m3.get_run_ids(sp[0])
        print(" runs", len(ids))
        keys = sys.argv[0]
        for r in ids[-60:]:
            pc = m3.get_parameter_combination(r)
            print("  ", r, {k: pc[k] for k in pc if k in ("rb","rt","Lr","bap","hi","zi","th_s","ph_s","ph_x","Gy","dx","dy")})
