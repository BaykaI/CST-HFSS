# -*- coding: utf-8 -*-
"""Подгонка Нелдер–Мидом. python opt.py A|B. B: штырь питает нижний патч, верхний — пассивный."""
import lib
from lib import *
from scipy.optimize import minimize
topo = sys.argv[1]
if topo == "B":
    lib.P = P2 = r"C:\WORK\stacked15\opt\spB.cst"
    lib.LOG = r"C:\WORK\stacked15\opt\runsB.jsonl"
    x0 = dict(SP_Low=14.0, c_bot=1.5, CP_Top=14.8, c_top=1.5, Y_Smesh=-2.5)
else:
    lib.LOG = r"C:\WORK\stacked15\opt\runsA.jsonl"
    x0 = dict(SP_Low=26.67, c_bot=3.1, CP_Top=14.418, c_top=2.2, Y_Smesh=-4.9)
K = list(x0); X0 = np.array([x0[k] for k in K]); STEP = np.array([1.0, 0.5, 0.5, 0.4, 0.8])
LO = dict(SP_Low=10, c_bot=0.3, CP_Top=10, c_top=0.3, Y_Smesh=-9)
import shutil
_d = lib.P.replace(".cst", "")
shutil.rmtree(_d, ignore_errors=True)
shutil.copytree(r"C:\WORK\stacked15\orig\1,5\Stacked Patch 1,5", _d)
shutil.copy(r"C:\WORK\stacked15\orig\1,5\Stacked Patch 1,5.cst", lib.P)
de = ci.DesignEnvironment.new(); print("pid", de.pid(), flush=True)
for f in glob.glob(lib.P.replace(".cst", "") + r"\**\*.lok", recursive=True): os.remove(f)
prj = de.open_project(lib.P)
best = [1e9, None]; n = [0]
try:
    add_probe(prj)
    if topo == "B":
        add_feedB(prj)
    def J(x):
        x = np.array(x); p = {k: float(v) for k, v in zip(K, x)}
        for k in K:
            if k in LO and k != "Y_Smesh": p[k] = max(p[k], LO[k])
        p["Y_Smesh"] = float(np.clip(p["Y_Smesh"], -(p["SP_Low"] / 2 - 1.6), -0.5)) if topo == "B" else float(np.clip(p["Y_Smesh"], -(min(p["SP_Low"], p["CP_Top"]) / 2 - 1.6), -0.5))
        try:
            r = run(prj, p)
        except Exception as e:
            print("ошибка", p, e, flush=True); return 50.0
        c = cost(r); n[0] += 1
        if c < best[0]:
            best[0], best[1] = c, p
            np.savez(r"C:\WORK\stacked15\opt\best%s.npz" % topo, f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"], p=json.dumps(p))
        print("%s #%d J=%.2f КСВН=%.2f AR=%.1f [%s] %s | лучший %.2f  %.0f с" % (topo, n[0], c, r["vmax"], r["armax"],
              "/".join("%.1f" % v for v in r["arp"].values()), " ".join("%s=%.2f" % kv for kv in p.items()), best[0], r["t"]), flush=True)
        return c
    sim = np.array([X0] + [X0 + np.eye(len(K))[i] * STEP for i in range(len(K))])
    minimize(J, X0, method="Nelder-Mead", options=dict(maxfev=45, initial_simplex=sim, xatol=0.02, fatol=0.01))
    print("ЛУЧШИЙ", best, flush=True)
    prj.save()
finally:
    de.close()
print("ГОТОВО", flush=True)
