# -*- coding: utf-8 -*-
"""Доводка: минимум КСВН и минимум эллиптичности на 5,1 ГГц, КСВН <= 1,5 в 4,9–5,3, полоса AR <= 3,1 симметрично вокруг 5,1."""
from ms import *
from scipy.optimize import minimize
P = D + r"\ms.cst"
K = ["Lp", "c", "d", "p", "w"]
X0 = np.array([12.15, 3.75, 4.85, 7.62, 6.25])
STEP = np.array([0.15, 0.15, 0.25, 0.15, 0.15])
NFEV = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def J_of(r):
    f, v, fp, ar = r["f"], r["vswr"], r["fp"], r["ar"]
    b = (f >= 4.9) & (f <= 5.3)
    m = (fp >= 4.8) & (fp <= 5.4)
    far = fp[m][np.argmin(ar[m])]
    fv = f[b][np.argmin(v[b])]
    c1 = (fp >= 5.03) & (fp <= 5.17)
    return (3 * max(0, v[b].max() - 1.5) + 10 * max(0, abs(far - 5.1) - 0.01) + 5 * max(0, abs(fv - 5.1) - 0.02)
            + max(0, ar[c1].max() - 3.1) + 0.05 * ar[(fp >= 5.0) & (fp <= 5.2)].mean()), far, fv


for fl in glob.glob(D + r"\ms\**\*.lok", recursive=True):
    os.remove(fl)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
best = [1e9, None]
n = [0]
try:
    prj = de.open_project(P)

    def J(x):
        p = {k: float(round(v, 3)) for k, v in zip(K, x)}
        p["w"] = min(p["w"], p["p"] - 0.25)
        try:
            r = run(prj, P, p, D + r"\center.jsonl")
        except Exception as e:
            print("ошибка", p, e, flush=True)
            return 50.0
        j, far, fv = J_of(r)
        n[0] += 1
        if j < best[0]:
            best[:] = [j, p]
            np.savez(D + r"\center_best.npz", f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"], p=json.dumps(p))
        print("#%d J=%.2f | мин. AR на %.3f, мин. КСВН на %.3f | КСВН(4,9–5,3)≤%.2f | AR 4,9/5,0/5,1/5,2/5,3: %s | %s | %s | лучший %.2f" % (
            n[0], j, far, fv, r["vmax"], "/".join("%.1f" % v for v in r["arp"].values()),
            " ".join("%s=%.2f" % kv for kv in p.items()), bands(r), best[0]), flush=True)
        return j
    sim = np.array([X0] + [X0 + np.eye(len(K))[i] * STEP for i in range(len(K))])
    minimize(J, X0, method="Nelder-Mead", options=dict(maxfev=NFEV, initial_simplex=sim, xatol=0.01, fatol=0.005))
finally:
    de.close()
print("ГОТОВО", best, flush=True)
