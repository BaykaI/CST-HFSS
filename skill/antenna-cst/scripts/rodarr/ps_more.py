"""Extra magnetization levels for the latching phase shifter + non-reciprocal symmetry check.
usage: python ps_more.py <de_pid> <tag> <m1,m2,...> [all]"""
import sys, json, math, cmath
from cstlib import *

PRJ = os.path.join(ROOT, "PS_twin_toroid2.cst")
de = cst.interface.DesignEnvironment.connect(int(sys.argv[1]))
prj = None
for p in de.list_open_projects():
    if os.path.normcase(p) == os.path.normcase(PRJ):
        prj = de.get_open_project(p)
    else:
        pr = de.get_open_project(p); pr.save(); pr.close()
prj = prj or de.open_project(PRJ)
both = len(sys.argv) > 4 and sys.argv[4] == "all"
prj.model3d.add_to_history(f"stimulation {'all' if both else 'port 1'}",
                           f'Solver.StimulationPort "{"All" if both else "1"}"')
names = ("S1,1", "S2,1", "S1,2", "S2,2") if both else ("S1,1", "S2,1")
out_path = os.path.join(ROOT, "results", sys.argv[2] + ".json")
res = json.load(open(out_path)) if os.path.exists(out_path) else {}
for m in [float(v) for v in sys.argv[3].split(",")]:
    lev, sg = max(abs(m), 1e-3), (1.0 if m >= 0 else -1.0)
    prj.model3d.StoreParameter("mlev", lev)
    prj.model3d.StoreParameter("msign", sg)
    prj.model3d.full_history_rebuild()
    t0 = time.time()
    prj.model3d.run_solver()
    r = {}
    for n in names:
        f, y = read_1d(PRJ, f"1D Results\\S-Parameters\\{n}", match={"mlev": lev, "msign": sg})
        r["f"] = f
        r[n.replace(",", "").lower()] = [[z.real, z.imag] for z in y]
    res[str(m)] = r
    json.dump(res, open(out_path, "w"))
    i0 = min(range(len(r["f"])), key=lambda i: abs(r["f"][i] - 14.3))
    s21 = complex(*r["s21"][i0])
    print(f"m={m:+.2f} {time.time()-t0:5.0f}s  ang(S21)={math.degrees(cmath.phase(s21)):8.2f}", flush=True)
prj.model3d.Save()
