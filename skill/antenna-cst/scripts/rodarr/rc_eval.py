"""Evaluate the planar unit cell (12 x dy lattice) for a parameter set and a list of scan directions.
usage: python rc_eval.py <de_pid> <project_suffix> <tag> '<json params>' "th,ph;th,ph"
Prints worst VSWR in 13.585-15.015 GHz and the frequency of the largest |S11| in 13-15.6 GHz."""
import sys, json, math
from cstlib import *
import rad_cell as rc

pid, suf, tag = int(sys.argv[1]), sys.argv[2], sys.argv[3]
par = json.loads(sys.argv[4])
scans = [tuple(float(v) for v in t.split(",")) for t in sys.argv[5].split(";")]
PRJ = rc.PRJ.replace(".cst", f"{suf}.cst")
de = cst.interface.DesignEnvironment.connect(pid)
prj = None
for p in de.list_open_projects():
    if os.path.normcase(p) == os.path.normcase(PRJ):
        prj = de.get_open_project(p)
    else:
        pr = de.get_open_project(p)
        while pr.model3d.is_solver_running():
            time.sleep(5)
        pr.save(); pr.close()
prj = prj or de.open_project(PRJ)
for k, v in par.items():
    prj.model3d.StoreParameter(k, v)
logf = open(os.path.join(ROOT, "results", "rc_eval_log.txt"), "a")
res = {}
for th, ph in scans:
    prj.model3d.StoreParameter("th_s", th)
    prj.model3d.StoreParameter("ph_s", ph)
    prj.model3d.full_history_rebuild()
    t0 = time.time()
    prj.model3d.run_solver()
    f, s = read_1d(PRJ, r"1D Results\S-Parameters\S1(1),1(1)", match=dict(par, th_s=th, ph_s=ph))
    g = [abs(z) for z in s]
    w = max(gg for x, gg in zip(f, g) if 13.585 <= x <= 15.015)
    imax = max(range(len(g)), key=lambda i: g[i])
    res[f"{th},{ph}"] = {"f": f, "s11": [[z.real, z.imag] for z in s]}
    msg = (f"{tag} {json.dumps(par)} scan=({th:.0f},{ph:.0f}) VSWRmax_band={(1+w)/(1-w):.3f} "
           f"|S11|max={20*math.log10(g[imax]):.1f} dB @ {f[imax]:.2f} GHz  ({time.time()-t0:.0f}s)")
    print(msg, flush=True); logf.write(msg + "\n"); logf.flush()
json.dump({"par": par, "res": res}, open(os.path.join(ROOT, "results", f"rce_{tag}.json"), "w"))
prj.model3d.Save()
