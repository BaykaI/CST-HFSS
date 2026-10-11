import sys, glob
import cst.results as cr
for f in sorted(glob.glob(r"C:\WORK\tee5\dcps2\f*.cst")):
    try:
        m3 = cr.ProjectFile(f, allow_interactive=True).get_3d()
        ids = m3.get_run_ids(r"1D Results\S-Parameters\S2,2")
        cis = [(r, m3.get_parameter_combination(r).get("ci")) for r in ids]
        ids1 = m3.get_run_ids(r"1D Results\S-Parameters\S1,1")
        print(f.split("\\")[-1], "S22:", cis, " S11 runs:", ids1)
    except Exception as e:
        print(f, "ERR", str(e)[:100])
