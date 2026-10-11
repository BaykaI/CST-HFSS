"""Pattern search of the 2-D-scan element in the planar 12 x dy lattice (unit cell, FD solver).
cost = max( VSWR(0,0)/1.25 , VSWR(30,90)/1.5 , VSWR(30,0)/1.5 )  (worst over 13.585-15.015 GHz).
usage: python rc_opt2.py <de_pid> <project_suffix> '<x0 json>' [iters]"""
import sys, json, math
from cstlib import *
import rad_cell as rc

pid, suf = int(sys.argv[1]), sys.argv[2]
X = json.loads(sys.argv[3])
ITERS = int(sys.argv[4]) if len(sys.argv) > 4 else 3
FIXED = {"dy": 10.0, "hi2": 0.02, "zi2": 13.0}
STEP = {"hi": 0.2, "zi": 1.0, "bap": 0.5, "Lfl": 1.5, "rb": 0.2, "rt": 0.5, "Lr": 3.0, "Lc": 1.0}
LIM = {"hi": (0.05, 1.5), "zi": (8.0, 14.0), "bap": (6.0, 9.4), "Lfl": (2.0, 7.5), "rb": (3.4, 4.4),
       "rt": (0.5, 3.4), "Lr": (8.0, 28.0), "Lc": (0.2, 5.0)}
SCANS = [((0, 0), 1.25), ((30, 90), 1.5), ((30, 0), 1.5)]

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
for k, v in FIXED.items():
    prj.model3d.StoreParameter(k, v)
log = open(os.path.join(ROOT, "results", f"rc_opt2_log{suf}.txt"), "a")
cache = {}


def vswr(par, th, ph):
    prj.model3d.StoreParameter("th_s", th)
    prj.model3d.StoreParameter("ph_s", ph)
    prj.model3d.full_history_rebuild()
    prj.model3d.run_solver()
    f, s = read_1d(PRJ, r"1D Results\S-Parameters\S1(1),1(1)", match=dict(par, th_s=th, ph_s=ph))
    w = max(abs(z) for x, z in zip(f, s) if 13.585 <= x <= 15.015)
    return (1 + w) / (1 - w)


def cost(x):
    if x["zi"] - 0.25 < x["Lfl"] + 2.0:        # keep the diaphragm >= 2 mm below the flare
        return 99.0
    key = tuple(round(x[k], 3) for k in sorted(x))
    if key in cache:
        return cache[key]
    for k, v in x.items():
        prj.model3d.StoreParameter(k, v)
    par = dict(FIXED, **x)
    vs, c = [], 0.0
    for (th, ph), tgt in SCANS:
        v = vswr(par, th, ph)
        vs.append(v)
        c = max(c, v / tgt)
        if c > 1.35:                          # clearly worse: skip remaining scans
            break
    cache[key] = c
    msg = f"{json.dumps({k: round(v, 3) for k, v in x.items()})}  VSWR(0,30E,30H)={[round(v, 3) for v in vs]}  cost={c:.3f}"
    print(msg, flush=True); log.write(msg + "\n"); log.flush()
    return c


best = cost(X)
for it in range(ITERS):
    improved = False
    for k in X:
        for sgn in (+1, -1):
            y = dict(X); y[k] = round(min(max(X[k] + sgn * STEP[k], LIM[k][0]), LIM[k][1]), 3)
            if y[k] == X[k]:
                continue
            c = cost(y)
            if c < best - 0.003:
                best, X, improved = c, y, True
                while True:
                    z = dict(X); z[k] = round(min(max(X[k] + sgn * STEP[k], LIM[k][0]), LIM[k][1]), 3)
                    if z[k] == X[k]:
                        break
                    cz = cost(z)
                    if cz < best - 0.003:
                        best, X = cz, z
                    else:
                        break
                break
    if not improved:
        STEP = {k: v / 2 for k, v in STEP.items()}
    print(f"iter {it}: best {best:.3f} {X}", flush=True)
json.dump({"x": X, "fixed": FIXED, "cost": best}, open(os.path.join(ROOT, "results", f"rc_opt2_best{suf}.json"), "w"))
prj.model3d.Save()
