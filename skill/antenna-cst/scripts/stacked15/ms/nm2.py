# -*- coding: utf-8 -*-
"""Подгонка модели с кольцами (ms2): минимумы КСВН и эллиптичности у 5,1 ГГц, КСВН <= 1,5 в 4,9–5,3, широкая полоса AR <= 3,1."""
from ms2 import *
from scipy.optimize import minimize
P = D + r"\ms2.cst"
K = ["Lp", "c", "ls", "ws_", "wF", "wl", "p", "g", "s"]
STARTS = json.loads(os.environ["NM_STARTS"])
STEP = np.array([0.3, 0.25, 0.6, 0.15, 0.3, 0.4, 0.3, 0.15, 0.15])
NFEV = int(sys.argv[1]) if len(sys.argv) > 1 else 60
TAG = os.environ.get("NM_TAG", "nm2r")
F0 = float(os.environ.get("NM_F0", "5.1"))          # куда ставить минимумы


def J_of(r):
    f, v, fp, ar = r["f"], r["vswr"], r["fp"], r["ar"]
    b = (f >= 4.9) & (f <= 5.3)
    m = (fp >= 4.8) & (fp <= 5.4)
    far = fp[m][np.argmin(ar[m])]
    fv = f[b][np.argmin(v[b])]
    a1 = (fp >= 4.9) & (fp <= 5.3)
    c1 = (fp >= F0 - 0.1) & (fp <= F0 + 0.1)
    return (3 * max(0, v[b].max() - 1.5) + 3 * max(0, abs(far - F0) - 0.02) + 2 * max(0, abs(fv - F0) - 0.04)
            + max(0, ar[c1].max() - 3.1) + 0.15 * np.mean(np.maximum(0, ar[a1] - 3.1))), far, fv


def clip(p):
    p["c"] = max(0.5, min(p["c"], p["Lp"] / 2 - p["wF"] / 2 - 0.3))
    p["ws_"] = max(0.2, p["ws_"])
    p["ls"] = max(0.5, min(p["ls"], (p["Lp"] - 1.0) * 1.41 - 2 * p["c"]))
    p["wl"] = max(0.6, p["wl"])
    p["g"] = max(0.2, p["g"])
    p["s"] = max(0.25, min(p["s"], (p["p"] - p["g"]) / 2 - 0.4))
    return p


for fl in glob.glob(D + r"\ms2\**\*.lok", recursive=True):
    os.remove(fl)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
gb = [1e9, None, None]
try:
    prj = de.open_project(P)
    for name, x0 in STARTS.items():
        n = [0]

        def J(x):
            p = clip({k: float(round(v, 3)) for k, v in zip(K, x)})
            try:
                r = run(prj, P, p, D + "\\%s.jsonl" % TAG)
            except Exception as e:
                print("ошибка", p, str(e)[-200:], flush=True)
                return 50.0
            j, far, fv = J_of(r)
            n[0] += 1
            if j < gb[0]:
                gb[:] = [j, p, name]
                np.savez(D + "\\%s_best.npz" % TAG, f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"], p=json.dumps(p))
            print("%s #%d J=%.2f | мин AR %.3f, мин КСВН %.3f | КСВН(4,9–5,3)≤%.2f | AR 4,9/5,0/5,1/5,2/5,3: %s | %s | %s | лучший %.2f (%s)" % (
                name, n[0], j, far, fv, r["vmax"], "/".join("%.1f" % v for v in r["arp"].values()),
                " ".join("%s=%.2f" % kv for kv in p.items()), bands(r), gb[0], gb[2]), flush=True)
            return j
        X0 = np.array([x0[k] for k in K])
        sim = np.array([X0] + [X0 + np.eye(len(K))[i] * STEP for i in range(len(K))])
        minimize(J, X0, method="Nelder-Mead", options=dict(maxfev=NFEV, initial_simplex=sim, xatol=0.01, fatol=0.005))
finally:
    de.close()
print("ГОТОВО", gb, flush=True)
