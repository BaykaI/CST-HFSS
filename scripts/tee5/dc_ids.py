import cst.results as cr
pf = cr.ProjectFile(r"C:\WORK\tee5\dc143\tee143.cst", allow_interactive=True)
m3 = pf.get_3d()
for p in ("1D Results\S-Parameters\S1,1", "1D Results\S-Parameters\S2,2"):
    ids = m3.get_run_ids(p)
    print(p, ids)
    for r in ids:
        print("  ", r, m3.get_parameter_combination(r))
