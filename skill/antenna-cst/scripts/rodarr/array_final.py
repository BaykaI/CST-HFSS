"""Build + run a final array case in a given CST instance.
usage: python array_final.py <de_pid> <suffix> <tag> <m1,...,mN>"""
import sys, os
os.environ["ARRAY_SUFFIX"] = sys.argv[2]
from cstlib import *
import array_build as ab

de = cst.interface.DesignEnvironment.connect(int(sys.argv[1]))
for p in de.list_open_projects():
    pr = de.get_open_project(p)
    while pr.model3d.is_solver_running():
        time.sleep(5)
    pr.save()
    pr.close()
if os.path.exists(ab.PRJ):
    os.remove(ab.PRJ)
prj = ab.build(de, ab.rod_par())
mlev = [float(v) for v in sys.argv[4].split(",")]
for i, m in enumerate(mlev, start=1):
    prj.model3d.StoreParameter(f"mlev{i}", max(abs(m), 1e-3))
    prj.model3d.StoreParameter(f"msign{i}", 1.0 if m >= 0 else -1.0)
prj.model3d.full_history_rebuild()
print("built", ab.PRJ, bbox(prj, "ch1:irisT1"), bbox(prj, "ch1:tr1b1"), flush=True)
t0 = time.time()
prj.model3d.run_solver()
print(f"solved in {time.time()-t0:.0f} s", flush=True)
prj.model3d.Save()
ab.export(prj, sys.argv[3], mlev)
