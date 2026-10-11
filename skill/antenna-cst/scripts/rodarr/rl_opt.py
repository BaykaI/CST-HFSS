"""Pattern-search optimisation of the rod radiator unit cell.
Cost = worst |S11| (dB) in 13.585-15.015 GHz at broadside, plus a penalty on the worst |S11|
at 30 deg H-plane scan exceeding a target (evaluated every candidate when W30 > 0)."""
import sys, json, math
from cstlib import *
import rad_lin as rc

X = json.loads(os.environ.get("X0", '{"bap": 10.0, "Lfl": 6.0, "rb": 5.0, "rt": 1.5, "Lr": 20.0, "Lc": 2.0}'))
STEP = {"bap": 0.8, "Lfl": 1.5, "rb": 0.4, "rt": 0.4, "Lr": 2.0, "Lc": 1.0, "hi": 0.3, "zi": 1.0}
LIM = {"bap": (5.5, 11.8), "Lfl": (1.0, 9.0), "rb": (2.5, 5.9), "rt": (0.3, 4.0), "Lr": (4.0, 30.0), "Lc": (0.2, 8.0),
       "hi": (0.05, 1.9), "zi": (7.0, 15.0)}
T0 = float(os.environ.get("T0", "-20"))
W30 = float(os.environ.get("W30", "0"))
TGT30 = float(os.environ.get("TGT30", "-15"))

de, prj = de_for(rc.PRJ)
log = open(os.path.join(ROOT, "results", "rl_opt_log.txt"), "a")
cache = {}


CUR = dict(X)


def worst(th, ph):
    phx = 360 * 12.0 / (299.792458 / 14.3) * math.sin(math.radians(th))
    prj.model3d.StoreParameter("th_s", th)
    prj.model3d.StoreParameter("ph_x", phx)
    prj.model3d.full_history_rebuild()
    prj.model3d.run_solver()
    f, s = rc.s11(match=dict(CUR, th_s=th, ph_x=phx))
    w, _ = rc.summary(f, s)
    return 20 * math.log10(w)


def cost(x):
    if x.get("zi", 99) - 0.25 < x.get("Lfl", 0) + 0.5:
        return 99.0
    key = tuple(round(x[k], 3) for k in sorted(x))
    if key in cache:
        return cache[key]
    for k, v in x.items():
        prj.model3d.StoreParameter(k, v)
    CUR.clear(); CUR.update(x)
    w0 = worst(0, 0)
    c = w0
    w30 = None
    if W30 > 0:
        w30 = worst(30, 0)
        c = max(w0 - T0, w30 - TGT30)
    cache[key] = c
    msg = f"{json.dumps({k: round(v, 3) for k, v in x.items()})}  w0={w0:.2f}" + (f" w30H={w30:.2f}" if w30 else "") + f"  cost={c:.2f}"
    print(msg, flush=True)
    log.write(msg + "\n"); log.flush()
    return c


best = cost(X)
for it in range(int(os.environ.get("ITERS", "6"))):
    improved = False
    for k in X:
        for sgn in (+1, -1):
            y = dict(X)
            y[k] = min(max(X[k] + sgn * STEP[k], LIM[k][0]), LIM[k][1])
            if y[k] == X[k]:
                continue
            c = cost(y)
            if c < best - 0.05:
                best, X = c, y
                improved = True
                # keep moving in the same direction while it helps
                while True:
                    z = dict(X)
                    z[k] = min(max(X[k] + sgn * STEP[k], LIM[k][0]), LIM[k][1])
                    if z[k] == X[k]:
                        break
                    cz = cost(z)
                    if cz < best - 0.05:
                        best, X = cz, z
                    else:
                        break
                break
    if not improved:
        STEP = {k: v / 2 for k, v in STEP.items()}
        print("step halved", STEP, flush=True)
    print(f"iter {it}: best {best:.2f}  {X}", flush=True)

with open(os.path.join(ROOT, "results", os.environ.get("OUT", "rl_opt_best.json")), "w") as f:
    json.dump({"x": X, "cost": best}, f)
for k, v in X.items():
    prj.model3d.StoreParameter(k, v)
prj.model3d.Save()
